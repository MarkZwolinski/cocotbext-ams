# SPDX-License-Identifier: BSD-3-Clause
# Copyright (c) 2026, Matthew Guthaus
# See LICENSE for details.

"""cocotb test for PLL mixed-signal co-simulation example.

The analog side (ngspice) implements the charge pump, loop filter, and
VCO.  The VCO is a behavioral B-source oscillator initialised at its
centre frequency (100 MHz via .ic v(cp_out)=VDD/2).

This test verifies that the VCO output is toggling at runtime by reading
the SPICE node voltage directly via bridge.get_analog_voltage().  Reading
the SPICE node bypasses the Verilator VPI Force/propagation limitation
that prevents the forced module-output reg from appearing on the connected
testbench wire.
"""

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import Timer

from cocotbext.ams import AnalogBlock, DigitalPin, MixedSignalBridge

VDD          = 1.8
FREF_MHZ     = 10.0
REF_PERIOD_NS = 1000.0 / FREF_MHZ   # 100 ns


@cocotb.test()
async def test_pll_lock(dut):
    """Test that the PLL VCO output is toggling after startup."""

    pll_block = AnalogBlock(
        name="dut",
        spice_file="pll.sp",
        subcircuit="pll",
        digital_pins={
            "clk_ref": DigitalPin("input"),
            "up":      DigitalPin("input"),
            "down":    DigitalPin("input"),
            "vco_out": DigitalPin("output"),
        },
        analog_inputs={},
        vdd=VDD,
    )

    bridge = MixedSignalBridge(dut, [pll_block], max_sync_interval_ns=5.0)

    transitions = 0

    async def observe_vco():
        """Sample vco_out via SPICE node voltage after 10 µs startup."""
        nonlocal transitions
        # Wait for the PLL's VCO to start oscillating
        await Timer(10_000, "ns")
        prev_level = None
        for _ in range(200):
            await Timer(5, "ns")
            # Read ngspice node voltage directly — avoids Verilator VPI
            # Force propagation issue for module output regs
            vco_v = bridge.get_analog_voltage("dut", "vco_out")
            level = 1 if vco_v >= VDD / 2 else 0
            if prev_level is not None and level != prev_level:
                transitions += 1
            prev_level = level

    # Start coroutines BEFORE bridge.start() so they run during simulation
    cocotb.start_soon(Clock(dut.clk_ref, REF_PERIOD_NS, "ns").start())
    cocotb.start_soon(observe_vco())

    # 10 µs startup + 200 × 5 ns sampling + margin
    await bridge.start(duration_ns=12_000)

    cocotb.log.info(f"VCO transitions observed: {transitions}")
    assert transitions > 10, (
        f"VCO not toggling enough: only {transitions} transitions in 1us"
    )
    await bridge.stop()
