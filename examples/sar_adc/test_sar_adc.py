# SPDX-License-Identifier: BSD-3-Clause
# Copyright (c) 2026, Matthew Guthaus
# See LICENSE for details.

"""cocotb test for SAR ADC mixed-signal co-simulation example.

The analog side (ngspice) provides a behavioral comparator: comp_out goes
high when ain > vref.  The digital side (this test) implements the 10-bit
successive-approximation binary search:
  - set_analog_input() adjusts the vref threshold each step
  - dut.dut.comp_out is read directly (it is the handle the bridge Forces)
"""

import cocotb
from cocotb.triggers import Timer

from cocotbext.ams import AnalogBlock, DigitalPin, MixedSignalBridge

AIN_V = 0.9   # analog voltage to convert
VDD   = 1.8


@cocotb.test()
async def test_sar_adc(dut):
    """10-bit SAR binary search via analog vref control."""

    adc = AnalogBlock(
        name="dut",
        spice_file="sar_adc.sp",
        subcircuit="sar_adc",
        digital_pins={
            "comp_out": DigitalPin("output"),
        },
        analog_inputs={
            "ain":  AIN_V,   # the unknown voltage (fixed throughout)
            "vref": VDD / 2, # DAC threshold (updated each SAR step)
        },
        vdd=VDD,
    )

    bridge = MixedSignalBridge(dut, [adc], max_sync_interval_ns=10)

    result = 0
    vref   = VDD / 2
    step   = VDD / 4

    async def sar_search():
        nonlocal result, vref, step
        # Let the simulation initialise before starting the binary search
        await Timer(500, "ns")
        for bit in range(9, -1, -1):
            bridge.set_analog_input("dut", "vref", vref)
            # Wait for SPICE to settle and the bridge to sync comp_out
            await Timer(300, "ns")
            # Read the SPICE node voltage directly — bypasses VPI Force/read
            # limitations in Verilator.  _node_voltages["comp_out"] is
            # populated by ngspice's SendData callback at every timestep.
            comp_v = bridge.get_analog_voltage("dut", "comp_out")
            comp = 1 if comp_v >= VDD / 2 else 0
            if comp:           # ain >= vref → keep this bit, raise vref
                result |= (1 << bit)
                vref += step
            else:              # ain < vref → skip this bit, lower vref
                vref -= step
            step /= 2

    cocotb.start_soon(sar_search())
    # 500 ns init + 10 bits × 300 ns + margin
    await bridge.start(duration_ns=5_000)

    expected = int(AIN_V / VDD * 1023)
    cocotb.log.info(f"ADC result: {result}, expected: ~{expected}")
    assert abs(result - expected) < 5, (
        f"ADC result {result} too far from expected {expected}"
    )
