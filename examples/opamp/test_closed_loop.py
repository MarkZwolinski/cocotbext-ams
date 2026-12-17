"""Closed-loop measurements of the DUTh op-amp: steps and ramps driven from cocotb,
a SPICE sine for gain and THD; then operating point and gate, then AC (bandwidth)."""
import time

import cocotb
from cocotb.triggers import Timer

from cocotbext.ams import AnalogBlock, MixedSignalBridge
from cocotbext.ams.instruments import BridgeData, Report

import opamp_bench as B
from bench_common import EXTRA, finish, spice

T_STEP = 2e-6   # the slew and settling steps (s)


async def drive(bridge):
    await Timer(2, "us")                 # slew 0.5 -> 1.0 V, settling 0.85 -> 0.95 V
    bridge.set_analog_input("cl", "vstep", 1.0)
    bridge.set_analog_input("cl", "vset", 0.95)
    await Timer(1, "us")                 # slew back down
    bridge.set_analog_input("cl", "vstep", 0.5)
    await Timer(7, "us")                 # ramps 0.9 -> 1.8 V and 0.9 -> 0 V over 10..910 us (1 V/ms)
    n = 900                              # 1 mV every 1 us
    for k in range(1, n + 1):
        await Timer(1, "us")
        bridge.set_analog_input("cl", "vrup", 0.9 + 0.9 * k / n)
        bridge.set_analog_input("cl", "vrdn", 0.9 - 0.9 * k / n)


@cocotb.test()
async def closed_loop(dut):
    block = AnalogBlock(name="cl", spice_file=str(B.HERE / "closed_loop.sp"), subcircuit="closed_loop",
                        analog_inputs={"vstep": 0.5, "vset": 0.85, "vrup": 0.9, "vrdn": 0.9},
                        vdd=1.8, tran_step="10n", extra_lines=EXTRA)
    bridge = MixedSignalBridge(dut, [block], max_sync_interval_ns=1000)
    rep, lines, data = Report("DUTh op-amp, closed loop"), [], BridgeData(bridge)
    t0 = time.time()

    # 1. transient from the DC operating point; the inputs are driven from cocotb
    cocotb.start_soon(drive(bridge))
    await bridge.start(duration_ns=915000, uic=False)
    data.mark("tran")
    bridge.command(f"set inst_step = {T_STEP}")
    lines += spice(bridge, "closed_loop_tran.sp")
    rep.add(*B.closed_loop_tran(data, t_step=T_STEP))

    # 2. operating point and gate (the bandwidth follower), 3. AC only if it passed
    bridge.command("op")
    data.mark("op")
    lines += spice(bridge, "closed_loop_op.sp")
    op = B.closed_loop_op(data)
    rep.add(*op)
    gate = op[0]
    if gate.passed:
        bridge.command("ac dec 40 1k 1e9")
        data.mark("ac")
        lines += spice(bridge, "closed_loop_ac.sp")
    rep.add(*B.closed_loop_ac(data, gate))

    finish(rep, lines, "closed_loop", dut._log)
    dut._log.info(f"done in {time.time() - t0:.1f} s")
    assert gate.passed, f"operating point gate: {gate.note}"
    assert not rep.failures(), "spec limits: " + ", ".join(f"{r.name} ({r.form})" for r in rep.failures())
