# SPDX-License-Identifier: BSD-3-Clause
"""Time-domain instruments: run on a transient plot at full ngspice resolution."""

from __future__ import annotations

from typing import Any

import numpy as np

from cocotbext.ams.instruments.base import Instrument, NotMeasured


def _crossings(t: np.ndarray, v: np.ndarray, level: float, rising: bool) -> np.ndarray:
    s = v - level
    idx = np.nonzero((s[:-1] < 0) & (s[1:] >= 0) if rising else (s[:-1] > 0) & (s[1:] <= 0))[0]
    frac = s[idx] / (s[idx] - s[idx + 1])
    return t[idx] + frac * (t[idx + 1] - t[idx])


class _TranInstrument(Instrument):
    def __init__(self, name: str, out: str, *, t_from: float = 0.0, t_to: float | None = None,
                 kind: str = "tran", **kw: Any) -> None:
        super().__init__(name, **kw)
        self.out, self.t_from, self.t_to, self.kind = out, t_from, t_to, kind

    def _tv(self, data: Any, node: str | None = None) -> tuple[np.ndarray, np.ndarray]:
        t = np.real(data.scale(self.kind))
        v = np.real(data.vec(self.kind, node or self.out))
        m = (t >= self.t_from) & (t <= (self.t_to if self.t_to is not None else t[-1]))
        if m.sum() < 3:
            raise NotMeasured(f"fewer than 3 points in [{self.t_from:g}, {self.t_to}]")
        return t[m], v[m]


class SlewRate(_TranInstrument):
    """Slope between the first crossings of ``lo`` and ``hi`` (rising) or of
    ``hi`` and ``lo`` (falling) after ``t_from``, in V/µs (positive)."""

    unit = "V/us"

    def __init__(self, name: str, out: str, v_lo: float, v_hi: float, *, rising: bool = True,
                 **kw: Any) -> None:
        # v_lo/v_hi: the two voltage levels; lo/hi (in **kw) are spec limits, as everywhere
        super().__init__(name, out, **kw)
        self.v_lo, self.v_hi, self.rising = v_lo, v_hi, rising

    def compute(self, data: Any) -> float:
        t, v = self._tv(data)
        a, b = (self.v_lo, self.v_hi) if self.rising else (self.v_hi, self.v_lo)
        ta, tb = _crossings(t, v, a, self.rising), _crossings(t, v, b, self.rising)
        if len(ta) == 0 or len(tb) == 0:
            raise NotMeasured("the edge does not cross both levels")
        tb = tb[tb > ta[0]]
        if len(tb) == 0:
            raise NotMeasured("second level not crossed after the first")
        return abs(b - a) / (tb[0] - ta[0]) / 1e6


class SettlingTime(_TranInstrument):
    """Time from ``t_step`` until the output stays within ``tol`` volts of
    its final value (``final``, or the last sample), in ns."""

    unit = "ns"

    def __init__(self, name: str, out: str, t_step: float, tol: float, *,
                 final: float | None = None, **kw: Any) -> None:
        kw.setdefault("t_from", t_step)
        super().__init__(name, out, **kw)
        self.t_step, self.tol, self.final = t_step, tol, final

    def compute(self, data: Any) -> float:
        t, v = self._tv(data)
        fin = v[-1] if self.final is None else self.final
        out = np.nonzero(np.abs(v - fin) > self.tol)[0]
        if len(out) == 0:
            return 0.0
        k = out[-1]
        if k + 1 >= len(t):
            raise NotMeasured("still outside the band at the end of the window")
        # interpolate the last exit from the band
        e0, e1 = abs(v[k] - fin) - self.tol, abs(v[k + 1] - fin) - self.tol
        tk = t[k] + (t[k + 1] - t[k]) * e0 / (e0 - e1) if e0 != e1 else t[k + 1]
        return (tk - self.t_step) * 1e9


class Overshoot(_TranInstrument):
    """Peak beyond the final value after a step, as a percentage of the step
    (``initial`` -> final value, ``final`` or the last sample)."""

    unit = "%"

    def __init__(self, name: str, out: str, t_step: float, initial: float, *,
                 final: float | None = None, **kw: Any) -> None:
        kw.setdefault("t_from", t_step)
        super().__init__(name, out, **kw)
        self.initial, self.final = initial, final

    def compute(self, data: Any) -> float:
        t, v = self._tv(data)
        fin = v[-1] if self.final is None else self.final
        step = fin - self.initial
        if step == 0:
            raise NotMeasured("zero step")
        peak = v.max() if step > 0 else v.min()
        return 100.0 * (peak - fin) / step


def _fundamentals(t: np.ndarray, v: np.ndarray, f0: float, n_harm: int,
                  per_period: int = 512) -> np.ndarray:
    """Complex amplitudes of harmonics 1..n_harm over the whole periods in [t0, t1]."""
    periods = int(np.floor((t[-1] - t[0]) * f0 + 1e-9))
    if periods < 1:
        raise NotMeasured("the window holds less than one period")
    n = periods * per_period
    tu = t[0] + np.arange(n) / (per_period * f0)
    vu = np.interp(tu, t, v)
    spec = np.fft.rfft(vu) / n * 2
    return np.array([spec[k * periods] for k in range(1, n_harm + 1)])


class ClosedLoopGain(_TranInstrument):
    """Ratio of the fundamentals of ``out`` and ``inp`` at ``f0`` (signed:
    the real part of the complex ratio), in V/V."""

    unit = "V/V"

    def __init__(self, name: str, out: str, inp: str, f0: float, **kw: Any) -> None:
        super().__init__(name, out, **kw)
        self.inp, self.f0 = inp, f0

    def compute(self, data: Any) -> float:
        t, vo = self._tv(data)
        _, vi = self._tv(data, self.inp)
        ho = _fundamentals(t, vo, self.f0, 1)[0]
        hi = _fundamentals(t, vi, self.f0, 1)[0]
        return float(np.real(ho / hi))


class THD(_TranInstrument):
    """Total harmonic distortion of ``out`` at ``f0`` (harmonics 2..n_harm),
    by FFT over whole periods in the window, in %."""

    unit = "%"

    def __init__(self, name: str, out: str, f0: float, *, n_harm: int = 9, **kw: Any) -> None:
        super().__init__(name, out, **kw)
        self.f0, self.n_harm = f0, n_harm

    def compute(self, data: Any) -> float:
        t, v = self._tv(data)
        h = np.abs(_fundamentals(t, v, self.f0, self.n_harm))
        return 100.0 * float(np.sqrt(np.sum(h[1:] ** 2)) / h[0])


class TrackingLimit(_TranInstrument):
    """How far a stage tracks its ideal transfer during a slow ramp.

    The error is ``v(out) - (gain * v(inp) + offset)``.  Scanning in time
    from ``t_from``, the limit is the last value of the ``x`` node (``"out"``
    or ``"inp"``) before ``|error - error(t_from)|`` exceeds ``tol``, in V.
    ICMR: follower, gain 1, x = "inp".  Output swing: inverting unity-gain
    stage, gain -1, offset 2*Vcm, x = "out".
    """

    unit = "V"

    def __init__(self, name: str, out: str, inp: str, *, gain: float = 1.0, offset: float = 0.0,
                 tol: float = 0.010, x: str = "inp", **kw: Any) -> None:
        super().__init__(name, out, **kw)
        self.inp, self.gain, self.offset, self.tol, self.x = inp, gain, offset, tol, x

    def compute(self, data: Any) -> float:
        t, vo = self._tv(data)
        _, vi = self._tv(data, self.inp)
        err = vo - (self.gain * vi + self.offset)
        bad = np.nonzero(np.abs(err - err[0]) > self.tol)[0]
        xs = vi if self.x == "inp" else vo
        if len(bad) == 0:
            return float(xs[-1])
        if bad[0] == 0:
            raise NotMeasured("outside the tolerance at the start")
        return float(xs[bad[0] - 1])
