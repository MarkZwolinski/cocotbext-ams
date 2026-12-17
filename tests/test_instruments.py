"""Instruments on synthetic data with known answers."""

import math
import shutil
import subprocess

import numpy as np
import pytest

from cocotbext.ams.instruments import (
    THD, ClosedLoopBandwidth, ClosedLoopGain, CommonModeRejection, DcGain, GainBandwidth,
    GainMargin, Offset, OperatingPointGate, Overshoot, PhaseMargin, RawData, Report, Result,
    SaturationRange, SettlingTime, SlewRate, SupplyCurrent, SupplyRejection, TrackingLimit, UnityGainFrequency,
    parse_instr_lines,
)


class Fake:
    def __init__(self, **plots):
        self.plots = plots

    def vec(self, kind, name):
        from cocotbext.ams.instruments.base import NotMeasured
        try:
            return np.atleast_1d(self.plots[kind][name])
        except KeyError:
            raise NotMeasured(name)

    def scale(self, kind):
        return self.plots[kind]["time" if kind == "tran" else "frequency"]


F = np.logspace(-1, 9, 4001)


def ac(**h):
    return Fake(ac={"frequency": F, **h})


def test_one_pole():
    a0, fp = 1000.0, 1e3
    d = ac(out=a0 / (1 + 1j * F / fp))
    assert DcGain("a0", "out", f0=0.1).measure(d).value == pytest.approx(60.0, abs=1e-3)
    assert UnityGainFrequency("u", "out").measure(d).value == pytest.approx(fp * math.sqrt(a0**2 - 1) / 1e6, rel=1e-3)
    # -3.0 dB point (as ngspice meas "a0db-3"), not exactly 1/sqrt(2)
    assert GainBandwidth("g", "out", f0=0.1).measure(d).value == pytest.approx(math.sqrt(10**0.3 - 1), rel=1e-3)
    pm = 180 - math.degrees(math.atan(math.sqrt(a0**2 - 1)))
    assert PhaseMargin("pm", "out").measure(d).value == pytest.approx(pm, abs=0.05)


def test_three_poles_gain_margin():
    d = ac(out=4.0 / (1 + 1j * F / 1e3) ** 3)
    assert GainMargin("gm", "out").measure(d).value == pytest.approx(20 * math.log10(8 / 4), abs=0.01)


def test_rejection_and_closed_loop_bandwidth():
    d = ac(dm=1000 + 0j * F, cm=0.01 + 0j * F, ps=0.1 + 0j * F, fol=1 / (1 + 1j * F / 1e7))
    assert CommonModeRejection("c", "dm", "cm").measure(d).value == pytest.approx(100.0)
    assert SupplyRejection("p", "dm", "ps").measure(d).value == pytest.approx(80.0)
    assert ClosedLoopBandwidth("b", "fol").measure(d).value == pytest.approx(10.0 * math.sqrt(10**0.3 - 1), rel=1e-3)


def test_gate_blocks_ac():
    op = Fake(op={"@m1[vds]": 0.05, "@m1[vdsat]": 0.2, "@m2[vds]": 1.0, "@m2[vdsat]": 0.2, "out": 0.9})
    gate = OperatingPointGate("op", ["@m1", "@m2"], node="out", window=(0.85, 0.95)).measure(op)
    assert gate.value == 1 and gate.passed is False and "@m1" in gate.note
    r = DcGain("a0", "out", requires=gate).measure(ac(out=1000 + 0 * F))
    assert r.value is None and "not measured" in r.note
    ok = OperatingPointGate("op", ["@m2"], node="out", window=(0.85, 0.95)).measure(op)
    assert ok.passed is True


def test_dc():
    op = Fake(op={"i(vdd)": -196e-6, "out": 0.900003, "in": 0.9})
    assert SupplyCurrent("i", "i(vdd)").measure(op).value == pytest.approx(196.0)
    assert Offset("o", "out", "in").measure(op).value == pytest.approx(3.0, abs=1e-6)


T = np.linspace(0, 10e-6, 200001)


def tran(**v):
    return Fake(tran={"time": T, **v})


def test_slew_rise_and_fall():
    rise = np.clip((T - 1e-6) / 1e-6, 0, 1)
    d = tran(out=rise, fall=1 - rise)
    assert SlewRate("sr", "out", 0.2, 0.8).measure(d).value == pytest.approx(1.0, rel=1e-4)
    assert SlewRate("sf", "fall", 0.2, 0.8, rising=False).measure(d).value == pytest.approx(1.0, rel=1e-4)


def test_settling_and_overshoot():
    tau, ts = 100e-9, 1e-6
    x = np.clip(T - ts, 0, None)
    d = tran(exp=np.where(T < ts, 0, 1 - np.exp(-x / tau)),
             ring=np.where(T < ts, 0, 1 - np.exp(-x / tau) * np.cos(2 * np.pi * 5e6 * x)))
    assert SettlingTime("s", "exp", ts, 0.01, final=1.0).measure(d).value == pytest.approx(tau * math.log(100) * 1e9, rel=1e-3)
    peak = d.plots["tran"]["ring"].max()
    assert Overshoot("o", "ring", ts, 0.0, final=1.0).measure(d).value == pytest.approx(100 * (peak - 1), rel=1e-6)


def test_gain_and_thd():
    f0 = 1e6
    w = 2 * np.pi * f0 * T
    d = tran(inp=0.9 + 0.1 * np.sin(w),
             out=0.9 - 0.098 * np.sin(w) + 0.001 * np.sin(2 * w) + 0.0005 * np.sin(3 * w + 0.3))
    assert ClosedLoopGain("g", "out", "inp", f0, t_from=1e-6, t_to=9e-6).measure(d).value == pytest.approx(-0.98, rel=1e-5)
    thd = math.hypot(0.001, 0.0005) / 0.098 * 100
    assert THD("thd", "out", f0, t_from=1e-6, t_to=9e-6).measure(d).value == pytest.approx(thd, rel=1e-4)


def test_tracking_limit():
    vin = 0.9 + 0.9 * T / T[-1]
    d = tran(inp=vin, out=np.minimum(vin, 1.5 + 0.2 * np.tanh((vin - 1.5) / 0.02) * 0.1))
    lim = TrackingLimit("icmr", "out", "inp", tol=0.010).measure(d).value
    assert 1.49 < lim < 1.53


def test_report_and_instr_lines():
    rep = Report("t")
    rep.add(Result("a", 1.0, "V", lo=0.5, ref=1.1), Result("b", None, "V", note="not measured: x", hi=1))
    text = rep.table()
    assert "PASS" in text and "FAIL" in text and "-9.09%" in text
    assert parse_instr_lines(["INSTR dc_gain 72.4 dB"])["dc_gain"] == (72.4, "dB")


@pytest.mark.skipif(shutil.which("ngspice") is None, reason="needs ngspice")
def test_rawdata_from_ngspice(tmp_path):
    (tmp_path / "t.cir").write_text(
        "* raw\nV1 in 0 dc 1 ac 1\nR1 in out 1k\nC1 out 0 1n\n.control\n"
        "op\nwrite op.raw\nac dec 20 1 1e9\nwrite ac.raw\ntran 1n 5u\nwrite tran.raw\n.endc\n.end\n")
    subprocess.run(["ngspice", "-b", "t.cir"], cwd=tmp_path, capture_output=True, check=True)
    d = RawData(tmp_path / "op.raw", tmp_path / "ac.raw", tmp_path / "tran.raw")
    assert float(d.vec("op", "out")[0]) == pytest.approx(1.0)
    fc = 1 / (2 * math.pi * 1e3 * 1e-9) / 1e6
    assert ClosedLoopBandwidth("b", "v(out)").measure(d).value == pytest.approx(fc, rel=0.01)
    assert d.scale("tran")[-1] == pytest.approx(5e-6)


def test_saturation_range():
    # a sweep from 0.9 V down: device a's margin reaches 0 at 0.7 V, device b's at 0.5 V
    x = np.linspace(0.9, 0.0, 181)
    dc = {"v-sweep": x,
          "@a[vds]": 0.3 * np.ones_like(x), "@a[vdsat]": 0.3 - (x - 0.7),
          "@b[vds]": -(0.2 + (x - 0.5)), "@b[vdsat]": -0.2 * np.ones_like(x)}
    r = SaturationRange("lo", ["@a", "@b"]).measure(Fake(dc=dc))
    assert r.value == pytest.approx(0.7, abs=1e-9)
    # never leaves saturation: the end of the sweep, with a note
    dc["@a[vdsat]"] = 0.1 * np.ones_like(x)
    dc["@b[vds]"] = -np.ones_like(x)
    r = SaturationRange("lo", ["@a", "@b"]).measure(Fake(dc=dc))
    assert r.value == pytest.approx(0.0) and "whole sweep" in r.note
    # not saturated at the start
    dc["@a[vds]"] = 0.05 * np.ones_like(x)
    assert SaturationRange("lo", ["@a"]).measure(Fake(dc=dc)).value is None
