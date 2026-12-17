# SPDX-License-Identifier: BSD-3-Clause
"""Reusable measurement instruments for analogue blocks.

Each instrument makes one measurement and returns a :class:`Result`.  It
reads plain vectors through a data source, so the same instrument works on

* a cocotbext-ams run (:class:`BridgeData`, full ngspice resolution, not the
  sync-point samples), and
* any ngspice raw file (:class:`RawData`), e.g. from a plain ``ngspice -b`` run.

A :class:`Report` collects the results and prints one table at the end.
SPICE-fragment and Verilog-A forms of the same instruments are in the
repository's ``instruments/spice`` and ``instruments/va`` folders; their
results enter the same report through :func:`parse_instr_lines` and
:class:`HeldNode`.
"""

from cocotbext.ams.instruments.base import Instrument, Result, NotMeasured
from cocotbext.ams.instruments.data import BridgeData, RawData
from cocotbext.ams.instruments.report import Report, parse_instr_lines
from cocotbext.ams.instruments.opgate import OperatingPointGate, SaturationRange
from cocotbext.ams.instruments.dc import SupplyCurrent, Offset, HeldNode
from cocotbext.ams.instruments.ac import (
    DcGain, UnityGainFrequency, GainBandwidth, PhaseMargin, GainMargin,
    CommonModeRejection, SupplyRejection, ClosedLoopBandwidth,
)
from cocotbext.ams.instruments.tran import (
    SlewRate, SettlingTime, Overshoot, ClosedLoopGain, THD, TrackingLimit,
)

__all__ = [
    "Instrument", "Result", "NotMeasured", "BridgeData", "RawData", "Report",
    "parse_instr_lines", "OperatingPointGate", "SaturationRange", "SupplyCurrent", "Offset",
    "HeldNode", "DcGain", "UnityGainFrequency", "GainBandwidth", "PhaseMargin",
    "GainMargin", "CommonModeRejection", "SupplyRejection",
    "ClosedLoopBandwidth", "SlewRate", "SettlingTime", "Overshoot",
    "ClosedLoopGain", "THD", "TrackingLimit",
]
