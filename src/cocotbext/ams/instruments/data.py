# SPDX-License-Identifier: BSD-3-Clause
"""Data sources for instruments: a cocotbext-ams run, or an ngspice raw file.

Both give vectors by analysis kind (``"tran"``, ``"op"``, ``"ac"``, ``"dc"``)
and ngspice vector name (``"v(x1.out)"``, ``"i(v.x1.vdd)"``, a bare node name,
or a device parameter such as ``"@m.x1.xm1.msky130_fd_pr__nfet_01v8[vds]"``).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import numpy as np

from cocotbext.ams.instruments.base import NotMeasured

_SCALES = {"tran": "time", "ac": "frequency", "dc": None, "op": None}


def _candidates(name: str) -> list[str]:
    n = name.strip().lower()
    out = [n]
    if n.startswith("v(") and n.endswith(")"):
        out.append(n[2:-1])
    elif not (n.startswith("i(") or n.startswith("@") or "#" in n or n in ("time", "frequency")):
        out.append(f"v({n})")
    if n.startswith("i(") and n.endswith(")"):
        out.append(n[2:-1] + "#branch")
    if n.startswith("@"):
        # ngspice writes saved device parameters to raw files as v(@dev[param])
        out.append(f"v({n})")
    return out


class BridgeData:
    """Vectors from a cocotbext-ams :class:`MixedSignalBridge` after ``start()``.

    Call :meth:`mark` right after each analysis (``"tran"`` after
    ``start()``, ``"op"`` after ``bridge.command("op")``, ...) so that later
    analyses don't hide earlier plots.
    """

    def __init__(self, bridge: Any) -> None:
        self.bridge = bridge
        self.plots: dict[str, str] = {}

    def mark(self, kind: str) -> str:
        plot = self.bridge.current_plot()
        self.plots[kind] = plot
        return plot

    def vec(self, kind: str, name: str) -> np.ndarray:
        plot = self.plots.get(kind)
        if plot is None:
            raise NotMeasured(f"no {kind} analysis has been run (or marked)")
        if name.startswith("@"):
            # A device parameter saved during the analysis (save @dev[p]) is a vector;
            # otherwise copy its present value into one
            for cand in _candidates(name):
                try:
                    return np.atleast_1d(self.bridge.get_vector(f"{plot}.{cand}"))
                except (KeyError, ValueError):
                    continue
            self.bridge.command(f"setplot {plot}")
            self.bridge.command(f"let instr_tmp = {name}")
            return np.atleast_1d(self.bridge.get_vector(f"{plot}.instr_tmp"))
        for cand in _candidates(name):
            try:
                return np.atleast_1d(self.bridge.get_vector(f"{plot}.{cand}"))
            except (KeyError, ValueError):
                continue
        raise NotMeasured(f"vector {name!r} not in plot {plot}")

    def scale(self, kind: str) -> np.ndarray:
        s = _SCALES.get(kind)
        if s is None:
            raise NotMeasured(f"{kind} has no scale vector")
        return self.vec(kind, s)


class RawData:
    """Vectors from one or more ngspice raw files (binary or ASCII).

    A file may hold several plots (e.g. ``write out.raw tran1.all op1.all
    ac1.all`` is not needed: write each plot to its own file, or let ngspice
    append them).  The last plot of each kind wins.
    """

    _KINDS = (("transient", "tran"), ("ac analysis", "ac"), ("operating point", "op"),
              ("dc transfer", "dc"))

    def __init__(self, *paths: str | Path) -> None:
        self.plots: dict[str, dict[str, np.ndarray]] = {}
        for p in paths:
            self._read(Path(p))

    def _read(self, path: Path) -> None:
        buf = path.read_bytes()
        pos = 0
        while pos < len(buf):
            hdr: dict[str, str] = {}
            names: list[str] = []
            while True:
                end = buf.index(b"\n", pos)
                line = buf[pos:end].decode("latin-1")
                pos = end + 1
                if line.startswith("Variables:"):
                    nvar = int(hdr["no. variables"])
                    for _ in range(nvar):
                        end = buf.index(b"\n", pos)
                        names.append(buf[pos:end].decode("latin-1").split()[1].lower())
                        pos = end + 1
                    continue
                if line.startswith(("Binary:", "Values:")):
                    break
                if ":" in line:
                    k, v = line.split(":", 1)
                    hdr[k.strip().lower()] = v.strip()
            nvar, npts = len(names), int(hdr["no. points"])
            cplx = "complex" in hdr.get("flags", "").lower()
            if line.startswith("Binary:"):
                width = 2 if cplx else 1
                count = nvar * npts * width
                arr = np.frombuffer(buf, dtype="<f8", count=count, offset=pos)
                pos += count * 8
                arr = arr.reshape(npts, nvar * width)
                data = arr[:, 0::2] + 1j * arr[:, 1::2] if cplx else arr
            else:
                vals: list[list[complex]] = []
                text = buf[pos:].decode("latin-1").split("\n")
                i = 0
                for _ in range(npts):
                    row = []
                    for j in range(nvar):
                        tok = text[i].split()[-1] if j == 0 else text[i].strip()
                        i += 1
                        row.append(complex(*map(float, tok.split(","))) if cplx else float(tok))
                    vals.append(row)
                    while i < len(text) and not text[i].strip():
                        i += 1
                pos = len(buf)
                data = np.array(vals)
            plotname = hdr.get("plotname", "").lower()
            kind = next((k for key, k in self._KINDS if key in plotname), plotname)
            self.plots[kind] = {n: data[:, j] for j, n in enumerate(names)}
            while pos < len(buf) and buf[pos:pos + 1] in (b"\n", b"\r"):
                pos += 1

    def vec(self, kind: str, name: str) -> np.ndarray:
        plot = self.plots.get(kind)
        if plot is None:
            raise NotMeasured(f"no {kind} plot in the raw file(s)")
        for cand in _candidates(name):
            if cand in plot:
                return plot[cand]
        raise NotMeasured(f"vector {name!r} not in the {kind} plot")

    def scale(self, kind: str) -> np.ndarray:
        s = _SCALES.get(kind)
        if s is None:
            raise NotMeasured(f"{kind} has no scale vector")
        return np.real(self.vec(kind, s))
