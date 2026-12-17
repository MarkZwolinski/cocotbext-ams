# SPDX-License-Identifier: BSD-3-Clause
"""Frequency-domain instruments: run on an AC plot, after a checked operating point.

``out`` is the complex response node (the AC source has magnitude 1, so
``v(out)`` is the transfer function).  Pass the operating-point gate's
result as ``requires=`` so nothing is measured on a wrong operating point.
"""

from __future__ import annotations

from typing import Any

import numpy as np

from cocotbext.ams.instruments.base import Instrument, NotMeasured


def _db(h: np.ndarray) -> np.ndarray:
    return 20 * np.log10(np.abs(h))


def _phase_deg(h: np.ndarray) -> np.ndarray:
    return np.degrees(np.unwrap(np.angle(h)))


def _crossing(f: np.ndarray, y: np.ndarray, level: float, falling: bool = True) -> float:
    """First frequency where y crosses level (log-frequency interpolation)."""
    s = y - level
    idx = np.nonzero((s[:-1] > 0) & (s[1:] <= 0) if falling else (s[:-1] < 0) & (s[1:] >= 0))[0]
    if len(idx) == 0:
        raise NotMeasured(f"no {'falling' if falling else 'rising'} crossing of {level:g}")
    i = idx[0]
    lf0, lf1 = np.log10(f[i]), np.log10(f[i + 1])
    frac = s[i] / (s[i] - s[i + 1])
    return float(10 ** (lf0 + frac * (lf1 - lf0)))


def _at(f: np.ndarray, y: np.ndarray, f0: float) -> float:
    return float(np.interp(np.log10(f0), np.log10(f), y))


class _AcInstrument(Instrument):
    def __init__(self, name: str, out: str, *, kind: str = "ac", **kw: Any) -> None:
        super().__init__(name, **kw)
        self.out, self.kind = out, kind

    def _fh(self, data: Any, node: str | None = None) -> tuple[np.ndarray, np.ndarray]:
        f = np.real(data.scale(self.kind))
        h = data.vec(self.kind, node or self.out)
        if not np.iscomplexobj(h):
            raise NotMeasured(f"{node or self.out} is not complex: not an AC plot?")
        return f, h


class DcGain(_AcInstrument):
    """Low-frequency gain |H(f0)| in dB (f0 default 1 Hz, as a DC estimate)."""

    unit = "dB"

    def __init__(self, name: str, out: str, *, f0: float = 1.0, **kw: Any) -> None:
        super().__init__(name, out, **kw)
        self.f0 = f0

    def compute(self, data: Any) -> float:
        f, h = self._fh(data)
        return _at(f, _db(h), self.f0)


class UnityGainFrequency(_AcInstrument):
    """Frequency where |H| falls through 0 dB, in MHz."""

    unit = "MHz"

    def compute(self, data: Any) -> float:
        f, h = self._fh(data)
        return _crossing(f, _db(h), 0.0) / 1e6


class GainBandwidth(_AcInstrument):
    """Gain-bandwidth product A0 x f(-3 dB), in MHz (A0 taken at f0)."""

    unit = "MHz"

    def __init__(self, name: str, out: str, *, f0: float = 1.0, **kw: Any) -> None:
        super().__init__(name, out, **kw)
        self.f0 = f0

    def compute(self, data: Any) -> float:
        f, h = self._fh(data)
        g = _db(h)
        a0 = _at(f, g, self.f0)
        return 10 ** (a0 / 20) * _crossing(f, g, a0 - 3.0) / 1e6


class PhaseMargin(_AcInstrument):
    """180 degrees plus the phase at the unity-gain frequency."""

    unit = "deg"

    def compute(self, data: Any) -> float:
        f, h = self._fh(data)
        fu = _crossing(f, _db(h), 0.0)
        return 180.0 + _at(f, _phase_deg(h), fu)


class GainMargin(_AcInstrument):
    """Minus the gain (dB) where the phase falls through -180 degrees."""

    unit = "dB"

    def compute(self, data: Any) -> float:
        f, h = self._fh(data)
        f180 = _crossing(f, _phase_deg(h), -180.0)
        return -_at(f, _db(h), f180)


class CommonModeRejection(_AcInstrument):
    """CMRR = |A_dm / A_cm| at f0, in dB: ``out`` is the differential-gain
    response, ``cm_out`` the response to a common-mode source."""

    unit = "dB"

    def __init__(self, name: str, out: str, cm_out: str, *, f0: float = 1.0, **kw: Any) -> None:
        super().__init__(name, out, **kw)
        self.cm_out, self.f0 = cm_out, f0

    def compute(self, data: Any) -> float:
        f, hd = self._fh(data)
        _, hc = self._fh(data, self.cm_out)
        return _at(f, _db(hd), self.f0) - _at(f, _db(hc), self.f0)


class SupplyRejection(_AcInstrument):
    """PSRR = |A_dm / A_supply| at f0, in dB: ``sup_out`` is the response to
    an AC source on one supply."""

    unit = "dB"

    def __init__(self, name: str, out: str, sup_out: str, *, f0: float = 1.0, **kw: Any) -> None:
        super().__init__(name, out, **kw)
        self.sup_out, self.f0 = sup_out, f0

    def compute(self, data: Any) -> float:
        f, hd = self._fh(data)
        _, hs = self._fh(data, self.sup_out)
        return _at(f, _db(hd), self.f0) - _at(f, _db(hs), self.f0)


class ClosedLoopBandwidth(_AcInstrument):
    """Frequency where a closed-loop response falls to ``level`` dB (default
    -3 dB absolute, as for a follower), in MHz."""

    unit = "MHz"

    def __init__(self, name: str, out: str, *, level: float = -3.0, **kw: Any) -> None:
        super().__init__(name, out, **kw)
        self.level = level

    def compute(self, data: Any) -> float:
        f, h = self._fh(data)
        return _crossing(f, _db(h), self.level) / 1e6
