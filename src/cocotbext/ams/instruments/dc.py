# SPDX-License-Identifier: BSD-3-Clause
"""DC instruments (operating point), and reading a held Verilog-A result."""

from __future__ import annotations

from typing import Any

import numpy as np

from cocotbext.ams.instruments.base import Instrument, NotMeasured


class SupplyCurrent(Instrument):
    """Current delivered by a supply source at the operating point, in µA.

    ``source`` is the ngspice branch vector, e.g. ``"i(v.x1.vdd_fol)"``.
    ngspice reports a source's current flowing into its + terminal, so the
    delivered current is its negative.
    """

    unit = "uA"

    def __init__(self, name: str, source: str, *, kind: str = "op", **kw: Any) -> None:
        super().__init__(name, **kw)
        self.source, self.kind = source, kind

    def compute(self, data: Any) -> float:
        return -float(np.real(data.vec(self.kind, self.source)[0])) * 1e6


class Offset(Instrument):
    """Output minus input at the operating point (a follower's systematic
    offset), in µV."""

    unit = "uV"

    def __init__(self, name: str, out: str, inp: str, *, kind: str = "op", **kw: Any) -> None:
        super().__init__(name, **kw)
        self.out, self.inp, self.kind = out, inp, kind

    def compute(self, data: Any) -> float:
        vo = float(np.real(data.vec(self.kind, self.out)[0]))
        vi = float(np.real(data.vec(self.kind, self.inp)[0]))
        return (vo - vi) * 1e6


class HeldNode(Instrument):
    """The final value of a node on which a Verilog-A instrument holds its
    result, times ``scale`` (so its value enters the same report)."""

    def __init__(self, name: str, node: str, unit: str, *, scale: float = 1.0,
                 kind: str = "tran", **kw: Any) -> None:
        super().__init__(name, **kw)
        self.node, self.unit, self.scale, self.kind = node, unit, scale, kind

    def compute(self, data: Any) -> float:
        v = data.vec(self.kind, self.node)
        if len(v) == 0:
            raise NotMeasured(f"{self.node} is empty")
        return float(np.real(v[-1])) * self.scale

    def measure(self, data: Any):
        res = super().measure(data)
        res.form = "verilog-a"
        return res
