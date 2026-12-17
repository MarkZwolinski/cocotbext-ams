"""Set-up shared by test_open_loop.py and test_closed_loop.py."""
import os
from pathlib import Path

from cocotbext.ams.instruments import Report

import opamp_bench as B

PDK = os.environ.get("PDK_ROOT", os.path.expanduser("~/pdk"))
SIM = os.environ.get("SIM", "verilator")
EXTRA = [f".lib {PDK}/sky130A/libs.tech/combined/sky130.lib.spice tt", ".temp 27",
         # the Verilog-A hold-based instruments need Gear (see instruments/va/README.md)
         ".option method=gear"]


def spice(bridge, script: str) -> list[str]:
    """Run one measurement script (measure/*.sp) in the bridge's ngspice; return its output."""
    bridge.command(f"set idir = {B.INSTRUMENTS / 'spice'}")
    return bridge.command(f"source {B.HERE / 'measure' / script}")


def finish(rep: Report, lines: list[str], tag: str, log) -> Report:
    rep.add(*B.from_instr_lines(lines))
    rep.results.sort(key=lambda r: (list(B.SPEC).index(r.name) if r.name in B.SPEC else 99, r.form))
    log.info("\n" + rep.table())
    rep.save(B.HERE / f"results_{tag}_{SIM}.json")
    return rep
