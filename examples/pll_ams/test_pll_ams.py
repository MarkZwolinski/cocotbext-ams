"""cocotb test for the PLL from examples/pll (Verilog-AMS + SystemVerilog) under cocotbext-ams.

Digital (Verilator or Icarus: pll_top.sv; GHDL: the VHDL translation, pll_top.vhd): the reference clock
(100 kHz), phase_detector and counter #(5).
Analogue (ngspice): loop filters and VCO as Verilog-A (OSDI). The loop should lock with the counter output
VCO_div at the reference frequency, 100 kHz, and the VCO at 6 x 100 kHz.
"""

import cocotb
from cocotb.triggers import ValueChange
from cocotb.utils import get_sim_time

from cocotbext.ams import AnalogBlock, DigitalPin, MixedSignalBridge

VDD = 5.0
DURATION_NS = 500_000


def freq_khz(times_ns, t0, t1):
    e = [t for t in times_ns if t0 <= t < t1]
    return (len(e) - 1) / (e[-1] - e[0]) * 1e6 if len(e) > 2 else 0.0


@cocotb.test()
async def test_pll_lock(dut):
    """The PLL locks: VCO_div at 100 kHz and the VCO at 600 kHz, 400-500 us."""

    block = AnalogBlock(
        name="A0",
        spice_file="pll_analog.sp",
        subcircuit="pll_analog",
        digital_pins={
            "up_d": DigitalPin("input", vdd=VDD),
            "down_d": DigitalPin("input", vdd=VDD),
            "vco_out": DigitalPin("output", vdd=VDD),
        },
        vdd=VDD,
        tran_step="2n",
        # The bridge saves only its output pins; also save the loop-filter outputs (L0, L1) for the VCD
        extra_lines=[".save v(x1.up) v(x1.down)"],
    )
    bridge = MixedSignalBridge(dut, [block], max_sync_interval_ns=10)

    edges = {"VCO_div": [], "VCO_out": [], "ref_clk": []}

    async def watch(name):
        # Count real 0 -> 1 changes only: the bridge re-forces vco_out at every sync point, and under Icarus
        # each re-force of an unchanged 1 also fires RisingEdge.
        sig = getattr(dut, name)
        last = None
        while True:
            await ValueChange(sig)
            v = str(sig.value)
            if v == "1" and last == "0":
                edges[name].append(get_sim_time("ns"))
            last = v

    for name in edges:
        cocotb.start_soon(watch(name))

    # Power-on state for the phase detector, which has no reset: start in A (0). In a four-state simulator
    # (Icarus) its enum starts at X, no case item matches X, and it stays X; Verilator starts it at 0 anyway.
    # Not needed for the VHDL translation (SIM=ghdl): a VHDL enumeration starts at its leftmost value, A.
    if "ghdl" not in cocotb.SIM_NAME.lower():
        dut.P0.present_state.value = 0
        dut.P0.next_state.value = 0

    await bridge.start(duration_ns=DURATION_NS, analog_vcd="pll_analog.vcd", vcd_nodes=["x1.up", "x1.down"])

    for name, e in edges.items():
        cocotb.log.info(f"{name}: {len(e)} rising edges, {freq_khz(e, 400_000, 500_000):.1f} kHz at 400-500 us")
    div = freq_khz(edges["VCO_div"], 400_000, 500_000)
    vco = freq_khz(edges["VCO_out"], 400_000, 500_000)
    assert abs(div - 100) < 0.5, f"VCO_div at {div:.1f} kHz, want 100"
    assert abs(vco - 600) < 3, f"VCO at {vco:.1f} kHz, want 600"
