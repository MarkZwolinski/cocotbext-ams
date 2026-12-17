"""The op-amp measurement set, shared by the cocotb tests and by run_on_raw.py.

The same instruments run on data from the bridge (BridgeData) or from raw files of a
plain ngspice run (RawData).  SPICE and Verilog-A results arrive as INSTR lines; they are
turned into report rows here, with the units, limits and reference values of spec.yaml.
"""
from __future__ import annotations

from pathlib import Path

import yaml

from cocotbext.ams.instruments import (
    THD, ClosedLoopBandwidth, ClosedLoopGain, CommonModeRejection, DcGain, GainBandwidth,
    GainMargin, Offset, OperatingPointGate, Overshoot, Result, SettlingTime, SlewRate,
    SaturationRange, SupplyCurrent, SupplyRejection, TrackingLimit, UnityGainFrequency, PhaseMargin,
    parse_instr_lines,
)

HERE = Path(__file__).resolve().parent
INSTRUMENTS = HERE.parent.parent / "instruments"
SPEC = yaml.safe_load((HERE / "spec.yaml").read_text())["measurements"]

AMP = ["xm1.msky130_fd_pr__nfet_01v8_lvt", "xm2.msky130_fd_pr__nfet_01v8_lvt",
       "xm3.msky130_fd_pr__pfet_01v8", "xm4.msky130_fd_pr__pfet_01v8",
       "xm5.msky130_fd_pr__nfet_01v8", "xm6.msky130_fd_pr__nfet_01v8",
       "xm7.msky130_fd_pr__pfet_01v8"]


def lim(name: str) -> dict:
    s = SPEC.get(name, {})
    return {"lo": s.get("lo"), "hi": s.get("hi"), "ref": s.get("ref")}


def gate(copy: str, node: str) -> OperatingPointGate:
    return OperatingPointGate("op_gate", [f"@m.x1.{copy}.{d}" for d in AMP],
                              node=f"v(x1.{node})", window=(0.895, 0.905), **lim("op_gate"))


def measure(instruments, data) -> list[Result]:
    return [i.measure(data) for i in instruments]


# --- open loop -------------------------------------------------------------------------
def open_loop_op(data) -> list[Result]:
    return measure([gate("xdm", "out_dm"),
                    SupplyCurrent("supply_current", "i(v.x1.vdd_fol)", **lim("supply_current")),
                    Offset("offset", "v(x1.out_fol)", "v(x1.inp_fol)", **lim("offset"))], data)


def open_loop_ac(data, gate_result: Result) -> list[Result]:
    g = {"requires": gate_result}
    o = "v(x1.out_dm)"
    return measure([
        DcGain("dc_gain", o, f0=1, **g, **lim("dc_gain")),
        UnityGainFrequency("ugf", o, **g, **lim("ugf")),
        GainBandwidth("gbw", o, f0=1, **g, **lim("gbw")),
        PhaseMargin("phase_margin", o, **g, **lim("phase_margin")),
        GainMargin("gain_margin", o, **g, **lim("gain_margin")),
        CommonModeRejection("cmrr", o, "v(x1.out_cm)", f0=1, **g, **lim("cmrr")),
        SupplyRejection("psrr_p", o, "v(x1.out_psp)", f0=1, **g, **lim("psrr_p")),
        SupplyRejection("psrr_n", o, "v(x1.out_psn)", f0=1, **g, **lim("psrr_n")),
    ], data)


def sat_devices(copy: str) -> list[str]:
    return [f"@m.x1.{copy}.{d}" for d in AMP]


def sat_sweep_save(copy: str = "xsat") -> str:
    """The save command for a DC sweep the saturation instruments can read."""
    return "save all " + " ".join(f"{d}[{p}]" for d in sat_devices(copy) for p in ("vds", "vdsat"))


def open_loop_dc(data, end: str) -> list[Result]:
    """One end ("lo" or "hi") of the input common-mode range from saturation, on a DC sweep of
    v.x1.vin_sat from Vcm towards that rail."""
    name = f"icmr_sat_{end}"
    return measure([SaturationRange(name, sat_devices("xsat"), **lim(name))], data)


# --- closed loop -----------------------------------------------------------------------
def closed_loop_tran(data, t_step: float) -> list[Result]:
    sr, st = "v(x1.out_sr)", "v(x1.out_st)"
    return measure([
        SlewRate("slew_rise", sr, 0.6, 0.9, rising=True, t_from=1.9e-6, t_to=2.9e-6, **lim("slew_rise")),
        SlewRate("slew_fall", sr, 0.6, 0.9, rising=False, t_from=2.9e-6, t_to=4e-6, **lim("slew_fall")),
        SettlingTime("settle_1pct", st, t_step, 1e-3, t_to=9e-6, **lim("settle_1pct")),
        SettlingTime("settle_01pct", st, t_step, 1e-4, t_to=9e-6, **lim("settle_01pct")),
        Overshoot("overshoot", st, t_step, 0.85, t_to=9e-6, **lim("overshoot")),
        ClosedLoopGain("cl_gain", "v(x1.out_inv)", "v(x1.vsin)", 100e3, t_from=10e-6, t_to=50e-6, **lim("cl_gain")),
        THD("thd", "v(x1.out_inv)", 100e3, n_harm=5, t_from=10e-6, t_to=50e-6, **lim("thd")),
        TrackingLimit("icmr_hi", "v(x1.out_icu)", "v(vrup)", t_from=10e-6, x="inp", **lim("icmr_hi")),
        TrackingLimit("icmr_lo", "v(x1.out_icd)", "v(vrdn)", t_from=10e-6, x="inp", **lim("icmr_lo")),
        TrackingLimit("swing_hi", "v(x1.out_swh)", "v(vrdn)", gain=-1, offset=1.8, t_from=10e-6, x="out", **lim("swing_hi")),
        TrackingLimit("swing_lo", "v(x1.out_swl)", "v(vrup)", gain=-1, offset=1.8, t_from=10e-6, x="out", **lim("swing_lo")),
    ], data)


def closed_loop_op(data) -> list[Result]:
    return measure([gate("xbw", "out_bw")], data)


def closed_loop_ac(data, gate_result: Result) -> list[Result]:
    return measure([ClosedLoopBandwidth("cl_bandwidth", "v(x1.out_bw)", level=-3, requires=gate_result,
                                        **lim("cl_bandwidth"))], data)


# --- SPICE and Verilog-A results -------------------------------------------------------
def from_instr_lines(lines, gate_result: Result | None = None) -> list[Result]:
    """INSTR lines -> results.  Names starting va_ are Verilog-A instruments, the rest SPICE
    fragments; units come from spec.yaml (ngspice lowercases the ones it prints)."""
    out = []
    for name, (value, unit) in parse_instr_lines(lines).items():
        form, base = ("verilog-a", name[3:]) if name.startswith("va_") else ("spice", name)
        r = Result(base, value, SPEC.get(base, {}).get("unit", unit), form=form, **lim(base))
        if value is None:
            r.note = "not measured"
        out.append(r)
    return out
