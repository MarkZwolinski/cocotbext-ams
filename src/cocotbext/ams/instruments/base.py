# SPDX-License-Identifier: BSD-3-Clause
"""Instrument base class and result record."""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any


class NotMeasured(Exception):
    """Raised by an instrument that cannot make its measurement (with the reason)."""


@dataclass
class Result:
    """One measurement.

    ``value`` is ``None`` when the measurement could not be made; ``note``
    then says why.  ``lo``/``hi`` are spec limits (either may be ``None``);
    ``ref`` is an independent reference value, reported with the difference.
    """

    name: str
    value: float | None
    unit: str
    form: str = "python"
    lo: float | None = None
    hi: float | None = None
    ref: float | None = None
    note: str = ""
    extra: dict[str, Any] = field(default_factory=dict)

    @property
    def passed(self) -> bool | None:
        """``True``/``False`` against the limits; ``None`` if there are no limits."""
        if self.value is None or (isinstance(self.value, float) and math.isnan(self.value)):
            return False if (self.lo is not None or self.hi is not None) else None
        if self.lo is None and self.hi is None:
            return None
        return (self.lo is None or self.value >= self.lo) and (self.hi is None or self.value <= self.hi)

    def as_dict(self) -> dict[str, Any]:
        return {
            "name": self.name, "value": self.value, "unit": self.unit, "form": self.form,
            "lo": self.lo, "hi": self.hi, "ref": self.ref, "passed": self.passed,
            "note": self.note, **({"extra": self.extra} if self.extra else {}),
        }


class Instrument:
    """Base class: one instrument, one measurement.

    Subclasses set ``unit`` and implement :meth:`compute`, which reads
    vectors from ``data`` and returns the value (or raises
    :class:`NotMeasured`).  Spec limits and a reference value are optional.
    """

    unit = ""

    def __init__(self, name: str, *, lo: float | None = None, hi: float | None = None,
                 ref: float | None = None, requires: Result | None = None) -> None:
        self.name = name
        self.lo, self.hi, self.ref = lo, hi, ref
        # A gate this measurement depends on (e.g. the operating-point check
        # before an AC measurement).  If it did not pass, nothing is measured.
        self.requires = requires

    def compute(self, data: Any) -> float:  # pragma: no cover - abstract
        raise NotImplementedError

    def measure(self, data: Any) -> Result:
        res = Result(self.name, None, self.unit, lo=self.lo, hi=self.hi, ref=self.ref)
        if self.requires is not None and self.requires.passed is not True:
            res.note = f"not measured: {self.requires.name} did not pass"
            return res
        try:
            res.value = float(self.compute(data))
        except NotMeasured as exc:
            res.note = f"not measured: {exc}"
        return res
