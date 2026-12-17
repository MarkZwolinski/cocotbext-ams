"""Open-loop measurements of the DUTh op-amp: transient, operating point and gate, then AC.

Every measurement is made in three forms where it can be (Python instruments on the
bridge's vectors, SPICE fragments, Verilog-A monitors) and reported in one table.
"""
import time

import cocotb

from cocotbext.ams import AnalogBlock, MixedSignalBridge
from cocotbext.ams.instruments import BridgeData, Report

import opamp_bench as B
from bench_common import EXTRA, finish, spice


@cocotb.test()
async def open_loop(dut):
    block = AnalogBlock(name="ol", spice_file=str(B.HERE / "open_loop.sp"), subcircuit="open_loop",
                        analog_inputs={}, vdd=1.8, tran_step="10n", extra_lines=EXTRA)
    bridge = MixedSignalBridge(dut, [block], max_sync_interval_ns=100)
    rep, lines, data = Report("DUTh op-amp, open loop"), [], BridgeData(bridge)
    t0 = time.time()

    # 1. transient from the DC operating point (uic=False); the Verilog-A monitors run here
    await bridge.start(duration_ns=2000, uic=False)
    data.mark("tran")
    lines += spice(bridge, "open_loop_tran.sp")

    # 2. operating point, then the gate
    bridge.command("op")
    data.mark("op")
    lines += spice(bridge, "open_loop_op.sp")
    op = B.open_loop_op(data)
    rep.add(*op)
    gate = op[0]

    # 3. AC, only if the operating point is right
    if gate.passed:
        bridge.command("ac dec 40 0.1 1e9")
        data.mark("ac")
        lines += spice(bridge, "open_loop_ac.sp")
    else:
        dut._log.warning(f"operating point gate failed ({gate.note}): no AC analysis")
    rep.add(*B.open_loop_ac(data, gate))

    # 4. DC: the input common-mode range from saturation; the SPICE form steps the source
    #    itself, the Python form reads DC sweeps run with the devices' vds and vdsat saved
    lines += spice(bridge, "open_loop_dc.sp")
    bridge.command(B.sat_sweep_save())
    for end, to in (("lo", 0), ("hi", 1.8)):
        bridge.command(f"dc v.x1.vin_sat 0.9 {to} {0.005 if to > 0.9 else -0.005}")
        data.mark("dc")
        rep.add(*B.open_loop_dc(data, end))

    finish(rep, lines, "open_loop", dut._log)
    dut._log.info(f"done in {time.time() - t0:.1f} s")
    assert gate.passed, f"operating point gate: {gate.note}"
    assert not rep.failures(), "spec limits: " + ", ".join(f"{r.name} ({r.form})" for r in rep.failures())
