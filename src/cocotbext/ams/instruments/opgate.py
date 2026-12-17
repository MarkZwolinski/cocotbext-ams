# SPDX-License-Identifier: BSD-3-Clause
"""Operating-point gate: check the DC operating point before AC analysis."""

from __future__ import annotations

from typing import Any

import numpy as np

from cocotbext.ams.instruments.base import Instrument, NotMeasured


class OperatingPointGate(Instrument):
    """Count the listed MOSFETs that are *not* in saturation, and check one
    node voltage is in a window.  Value = number of failures (0 = pass).

    ``devices`` are ngspice device paths without the parameter, e.g.
    ``"@m.x1.xdm.xm1.msky130_fd_pr__nfet_01v8_lvt"``; saturation means
    ``|vds| > |vdsat| + margin``.  ``node``/``window`` (optional) require
    ``window[0] <= v(node) <= window[1]``.  Pass this result as
    ``requires=`` to the AC instruments so they only measure on a checked
    operating point.
    """

    unit = "failures"

    def __init__(self, name: str, devices: list[str], *, node: str | None = None,
                 window: tuple[float, float] | None = None, margin: float = 0.0,
                 kind: str = "op", **kw: Any) -> None:
        kw.setdefault("hi", 0)
        super().__init__(name, **kw)
        self.devices, self.node, self.window, self.margin, self.kind = devices, node, window, margin, kind
        self.details: dict[str, Any] = {}

    def compute(self, data: Any) -> float:
        fails = 0
        for dev in self.devices:
            vds = abs(float(data.vec(self.kind, f"{dev}[vds]")[0]))
            vdsat = abs(float(data.vec(self.kind, f"{dev}[vdsat]")[0]))
            ok = vds > vdsat + self.margin
            self.details[dev] = {"vds": vds, "vdsat": vdsat, "saturated": ok}
            fails += not ok
        if self.node is not None and self.window is not None:
            v = float(np.real(data.vec(self.kind, self.node)[0]))
            ok = self.window[0] <= v <= self.window[1]
            self.details[self.node] = {"v": v, "window": self.window, "ok": ok}
            fails += not ok
        if not self.devices and self.node is None:
            raise NotMeasured("nothing to check")
        return fails

    def measure(self, data: Any):
        res = super().measure(data)
        res.extra = dict(self.details)
        bad = [d for d, v in self.details.items() if not (v.get("saturated", True) and v.get("ok", True))]
        if bad:
            res.note = "failing: " + ", ".join(bad)
        return res
