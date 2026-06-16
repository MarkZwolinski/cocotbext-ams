# Session Summary — 2026-06-16

## Tasks completed

### 1. Improved CLAUDE.md (`7ef6db9`)

Added missing details to the project AI guidance file:

- Noted that `mypy` and `ruff` are not included in the `[dev]` extras and must be installed separately.
- Documented the public runtime API (`MixedSignalBridge.start/stop`, `set_analog_input`, `get_analog_voltage`).
- Added the Verilog stub requirement: analog output pins must be declared `reg` (not `wire`) so cocotb's `Force`/`Release` can drive them.
- Added a debug logging hint (`logging.getLogger("cocotbext.ams").setLevel(logging.DEBUG)`).

### 2. Fixed both integration examples (`2f84efe`)

Both examples were broken and required significant redesign.

**PLL (`examples/pll/`)**

- SPICE subcircuit had port `ref_clk` but the Verilog stub and netlist generator used `clk_ref`; renamed to match.
- Removed unused `fb_clk` port from `.subckt` header.
- Rewrote `test_pll.py`: started `Clock` and the VCO observation coroutine *before* `bridge.start()` (coroutines started after `bridge.start()` run too late — simulation is already complete). Read VCO output via `bridge.get_analog_voltage("dut", "vco_out")` to bypass the Verilator VPI `Force` propagation issue (forced `output reg` values don't appear on connected testbench wires).
- Changed Makefile default from `SIM=icarus` to `SIM=verilator`.

**SAR ADC (`examples/sar_adc/`)**

- Original design had floating output nodes (`d0`–`d9` disconnected from SPICE), and the test coroutines were started after `bridge.start()` returned.
- Complete redesign: behavioral comparator between `ain` and `vref` (both `analog_inputs`), single 1-bit `comp_out` digital output.
- Test implements 10-bit binary search in Python: each step calls `bridge.set_analog_input("dut", "vref", vref)`, waits 300 ns for SPICE to settle, then reads `bridge.get_analog_voltage("dut", "comp_out")` directly — bypassing VPI entirely.
- Result on first run: 511 (expected ~511 for 0.9 V input with 1.8 V VDD).

**Key lessons learned:**
- `Force` on a Verilator module's `output reg` does not propagate to connected testbench wires; use `bridge.get_analog_voltage()` instead of VPI reads for analog→digital values.
- Coroutines that interact with simulation must be started with `cocotb.start_soon()` *before* `await bridge.start()`.
- OSS-CAD-Suite's bundled `vvp` has a GLIBC mismatch with the venv's cocotb libs; use `SIM=verilator`.

### 3. Enabled VCD trace output (`d5657b3`)

Added `EXTRA_ARGS += --trace` to both Makefiles. This passes `--trace` to Verilator at compile time (enabling `VM_TRACE=1`) and at runtime, generating `tb_pll.vcd` and `tb_sar_adc.vcd`.

## Final test results

| Example | Result | Note |
|---------|--------|------|
| `examples/sar_adc` | PASS | ADC result 511, expected ~511 |
| `examples/pll` | PASS | 118 VCO transitions observed (>10 required) |
