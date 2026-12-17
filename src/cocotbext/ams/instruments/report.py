# SPDX-License-Identifier: BSD-3-Clause
"""Collect instrument results and report them at the end of a simulation."""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Iterable

from cocotbext.ams.instruments.base import Result

_INSTR = re.compile(r"INSTR\s+(\S+)\s+(\S+)\s*(\S*)")


def parse_instr_lines(lines: Iterable[str], form: str = "spice") -> dict[str, tuple[float | None, str]]:
    """Read ``INSTR <name> <value> <unit>`` lines printed by SPICE fragments
    (or any other instrument that prints that format)."""
    out: dict[str, tuple[float | None, str]] = {}
    for line in lines:
        m = _INSTR.search(line)
        if m:
            try:
                val: float | None = float(m.group(2))
            except ValueError:
                val = None
            out[m.group(1)] = (val, m.group(3))
    return out


def _fmt(v: float | None) -> str:
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "-"
    a = abs(v)
    return f"{v:.4g}" if (a == 0 or 1e-3 <= a < 1e5) else f"{v:.3e}"


class Report:
    """A list of results, printed as one table and saved as JSON."""

    def __init__(self, title: str) -> None:
        self.title = title
        self.results: list[Result] = []

    def add(self, *results: Result) -> None:
        self.results.extend(results)

    def table(self) -> str:
        head = ("instrument", "form", "value", "unit", "limits", "pass", "ref", "diff")
        rows = [head]
        for r in self.results:
            lim = "" if r.lo is None and r.hi is None else f"[{_fmt(r.lo) if r.lo is not None else ''}, {_fmt(r.hi) if r.hi is not None else ''}]"
            ok = {True: "PASS", False: "FAIL", None: ""}[r.passed]
            diff = ""
            if r.ref is not None and r.value is not None and r.ref != 0:
                diff = f"{100 * (r.value - r.ref) / abs(r.ref):+.2f}%"
            rows.append((r.name, r.form, _fmt(r.value) if r.value is not None else r.note or "-",
                         r.unit, lim, ok, _fmt(r.ref) if r.ref is not None else "", diff))
        w = [max(len(str(row[i])) for row in rows) for i in range(len(head))]
        lines = [f"== {self.title} =="]
        for k, row in enumerate(rows):
            lines.append("  ".join(str(c).ljust(w[i]) for i, c in enumerate(row)).rstrip())
            if k == 0:
                lines.append("  ".join("-" * x for x in w))
        return "\n".join(lines)

    def failures(self) -> list[Result]:
        return [r for r in self.results if r.passed is False]

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps({"title": self.title,
                                          "results": [r.as_dict() for r in self.results]}, indent=1))
