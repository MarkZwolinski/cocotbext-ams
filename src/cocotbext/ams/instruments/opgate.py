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


class SaturationRange(Instrument):
    """The last value of a swept DC source at which every device is saturated.

    Works on a DC sweep (``dc <source> <from> <to> <step>``) run with the
    devices' ``vds`` and ``vdsat`` saved (``save all @dev[vds] @dev[vdsat] ...``);
    the sweep starts inside the range (e.g. at Vcm) and goes outward.  The
    limit is interpolated where the smallest margin |vds| - |vdsat| reaches 0.
    One end of the input common-mode range of a follower, for example.
    """

    unit = "V"

    def __init__(self, name: str, devices: list[str], *, kind: str = "dc", sweep: str = "v-sweep",
                 margin: float = 0.0, **kw: Any) -> None:
        super().__init__(name, **kw)
        self.devices, self.kind, self.sweep, self.margin = devices, kind, sweep, margin
        self._note = ""

    def measure(self, data: Any):
        self._note = ""
        res = super().measure(data)
        if self._note and not res.note:
            res.note = self._note
        return res

    def compute(self, data: Any) -> float:
        x = np.real(data.vec(self.kind, self.sweep))
        m = np.full(len(x), np.inf)
        for dev in self.devices:
            vds = np.abs(np.real(data.vec(self.kind, f"{dev}[vds]")))
            vdsat = np.abs(np.real(data.vec(self.kind, f"{dev}[vdsat]")))
            m = np.minimum(m, vds - vdsat - self.margin)
        if m[0] <= 0:
            raise NotMeasured("not saturated at the start of the sweep")
        bad = np.nonzero(m <= 0)[0]
        if len(bad) == 0:
            self._note = "saturated over the whole sweep: its end reported"
            return float(x[-1])
        k = bad[0]
        return float(x[k - 1] + (x[k] - x[k - 1]) * m[k - 1] / (m[k - 1] - m[k]))
