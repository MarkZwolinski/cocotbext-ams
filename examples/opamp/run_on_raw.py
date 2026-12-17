"""Run the Python instruments on the raw files of the plain ngspice decks and print one
report with all three forms (Python, SPICE fragments, Verilog-A) side by side.

    ngspice -b plain_open_loop.cir > plain_open_loop.log
    ngspice -b plain_closed_loop.cir > plain_closed_loop.log
    python run_on_raw.py

This is the portability check: no cocotb, the same instruments.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from cocotbext.ams.instruments import RawData, Report  # noqa: E402

import opamp_bench as B  # noqa: E402


def main() -> int:
    rep = Report("DUTh op-amp: plain ngspice + raw files")
    ol = RawData(*(HERE / f"plain_open_loop_{k}.raw" for k in ("tran", "op", "ac")))
    op = B.open_loop_op(ol)
    rep.add(*op, *B.open_loop_ac(ol, op[0]))
    for end in ("lo", "hi"):
        rep.add(*B.open_loop_dc(RawData(HERE / f"plain_open_loop_dc_{end}.raw"), end))
    rep.add(*B.from_instr_lines((HERE / "plain_open_loop.log").read_text().splitlines()))
    cl = RawData(*(HERE / f"plain_closed_loop_{k}.raw" for k in ("tran", "op", "ac")))
    rep.add(*B.closed_loop_tran(cl, t_step=2.0005e-6))
    g = B.closed_loop_op(cl)
    rep.add(*g, *B.closed_loop_ac(cl, g[0]))
    rep.add(*B.from_instr_lines((HERE / "plain_closed_loop.log").read_text().splitlines()))
    rep.results.sort(key=lambda r: (list(B.SPEC).index(r.name) if r.name in B.SPEC else 99, r.form))
    print(rep.table())
    rep.save(HERE / "results_plain.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
