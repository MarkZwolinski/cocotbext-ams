"""cocotb test for the OSDI comparator example.

The analog block is a Verilog-A comparator (cmp.va), compiled to OSDI by OpenVAF and loaded into ngspice
by .spiceinit. comp_out is V(vdd) when ain > vref, else V(vss). The test first checks both states, then
runs the same 10-bit successive-approximation search as the sar_adc example: set_analog_input() moves
vref, get_analog_voltage() reads comp_out.
"""

import cocotb
from cocotb.triggers import Timer

from cocotbext.ams import AnalogBlock, DigitalPin, MixedSignalBridge

AIN_V = 0.9
VDD = 1.8


@cocotb.test()
async def test_osdi_comparator(dut):
    """Verilog-A comparator via OSDI: both states, then a 10-bit SAR search."""

    block = AnalogBlock(
        name="dut",
        spice_file="comparator.sp",
        subcircuit="comparator",
        digital_pins={"comp_out": DigitalPin("output")},
        analog_inputs={"ain": AIN_V, "vref": VDD / 2},
        vdd=VDD,
    )
    bridge = MixedSignalBridge(dut, [block], max_sync_interval_ns=10)

    states = {}
    result = 0

    async def run():
        nonlocal result
        await Timer(500, "ns")
        # Both comparator states, well away from the threshold
        for vref in (0.5, 1.3):
            bridge.set_analog_input("dut", "vref", vref)
            await Timer(300, "ns")
            states[vref] = bridge.get_analog_voltage("dut", "comp_out")
        # 10-bit SAR search
        vref, step = VDD / 2, VDD / 4
        for bit in range(9, -1, -1):
            bridge.set_analog_input("dut", "vref", vref)
            await Timer(300, "ns")
            if bridge.get_analog_voltage("dut", "comp_out") >= VDD / 2:
                result |= 1 << bit
                vref += step
            else:
                vref -= step
            step /= 2

    cocotb.start_soon(run())
    # 500 ns init + 2 + 10 steps x 300 ns + margin
    await bridge.start(duration_ns=5_000)

    cocotb.log.info(f"comp_out at vref 0.5 V: {states.get(0.5)}, at vref 1.3 V: {states.get(1.3)}")
    assert states.get(0.5, 0) > 0.95 * VDD, f"expected comp_out high (ain > vref), got {states.get(0.5)}"
    assert states.get(1.3, VDD) < 0.05 * VDD, f"expected comp_out low (ain < vref), got {states.get(1.3)}"

    expected = int(AIN_V / VDD * 1023)
    cocotb.log.info(f"ADC result: {result}, expected: ~{expected}")
    assert abs(result - expected) < 5, f"ADC result {result} too far from expected {expected}"
