<p align="center">
  <img src="docs/logo.svg" alt="cocotbext-ams" width="480">
</p>

<h1 align="center">cocotbext-ams</h1>

<p align="center">
  <strong>An analog simulator bridge for <a href="https://github.com/cocotb/cocotb">cocotb</a> — open-source mixed-signal co-simulation</strong>
</p>

<p align="center">
  <a href="https://github.com/VLSIDA/cocotbext-ams">Upstream: VLSIDA/cocotbext-ams</a> ·
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-BSD--3--Clause-green" alt="License"></a>
</p>

---

> **This is a fork of [VLSIDA/cocotbext-ams](https://github.com/VLSIDA/cocotbext-ams).** It adds Verilator
> support for analog outputs, Verilog-A models through OSDI, a PLL example that runs under Verilator, Icarus
> and GHDL (VHDL), and plotting in ngspice. See [Changes in this fork](#changes-in-this-fork). The PyPI
> package `cocotbext-ams` is the upstream version, without these changes.

## Table of Contents

- [Overview](#overview)
- [Changes in this fork](#changes-in-this-fork)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Quick Start](#quick-start)
- [Verilog-A models (OSDI)](#verilog-a-models-osdi)
- [VHDL designs (GHDL)](#vhdl-designs-ghdl)
- [Viewing waveforms](#viewing-waveforms)
- [API Reference](#api-reference)
- [Tutorial: PWM DAC with SAR Controller](docs/tutorial/index.md)
- [Examples](#examples)
- [Architecture Details](#architecture-details)
- [Troubleshooting](#troubleshooting)

## Overview

cocotbext-ams synchronizes cocotb's digital simulation with an analog SPICE
simulator through the simulator's shared library. It supports **ngspice**
(default) and **Xyce** (Sandia's open-source parallel SPICE), so SPICE
netlists — and, with ngspice, Verilog-A models compiled by OpenVAF — can be
co-simulated with Verilog, SystemVerilog or VHDL designs using only
open-source tools.

### How it works

```
cocotb testbench (Python async)
       |
       v
MixedSignalBridge (orchestrator)
  |-- reads HDL signals via cocotb handles
  |-- converts digital <-> analog (threshold-based)
  '-- drives simulator via SimulatorInterface
       |                         |
       v                         v
  HDL Simulator              libngspice.so  or  libxycecinterface.so
  (Verilator, Icarus, GHDL)  (ngspice 45+)     (Xyce 7+)
```

The HDL simulator is the master; the analog simulator runs in its own thread
and hands control back to cocotb at **sync points**:

- **Digital → Analog:** `ValueChange` monitor coroutines update the SPICE
  voltage sources as soon as an HDL signal changes.
- **Analog → Digital:** at each sync point the bridge compares every analog
  output with its threshold and writes the result onto the HDL stub's output.
- **Sync interval:** sync points come every `max_sync_interval_ns` (default
  100 ns). In this fork the event-driven crossing detection is turned off
  (see [Changes in this fork](#changes-in-this-fork)), so this interval is
  also how quickly an analog output reaches the digital side.

**Supported analog simulators:**
- **ngspice** (default) — callback-driven through libngspice's shared library API
- **Xyce** — explicit stepping through Xyce's C interface (`xyce_simulateUntil()`)

**HDL simulators tested in this fork:** Verilator 5.049, Icarus Verilog 13
(devel) and GHDL 7 (devel) for VHDL, all with cocotb 2.0.1 and ngspice 47.

**Signal bridging:**
- **Digital → Analog:** logic 1/0 mapped to VDD/VSS by voltage sources in SPICE
- **Analog → Digital:** SPICE node voltage compared with a threshold (optional
  hysteresis); the result is written onto the HDL stub's output
- **Analog-only pins:** stay undriven in the HDL, fully simulated in SPICE

**Waveform output:** pass `analog_vcd="file.vcd"` to record SPICE node
voltages as `real` VCD signals, with the digitized outputs as `wire` signals.
See [Viewing waveforms](#viewing-waveforms).

![PWM DAC Waveforms](docs/tutorial/images/pwm_dac_waveforms.png)

*SAR ADC binary search from the [tutorial](docs/tutorial/index.md):
RC-filtered DAC output converging to vin (top), comparator output q, SAR value
register, and done signal (bottom).*

## Changes in this fork

| Change | Why |
|--------|-----|
| **Analog outputs are written, not forced** (`_read_analog_outputs` in `_bridge.py`) | Verilator ignores a VPI `Force` on an ordinary signal, so analog outputs never reached the digital logic. A plain write (deposit) works in Verilator, Icarus and GHDL; the stub's output has no other driver, so the value holds until the next sync point. |
| **Upstream pull request #2 merged** (bridge robustness, by LewisLiuLiuLiu) | Catches `CancelledError`/`RuntimeError` in the ngspice callback and at shutdown, never waits less than 1 ps, and **turns off event-driven threshold-crossing detection** (`_check_crossings` returns at once) to cut sync overhead. Analog outputs therefore reach the digital side only at the sync interval, and the digitized `wire` signals in the analog VCD stay 0. |
| **Examples fixed and run under Verilator** (`examples/pll`, `examples/sar_adc`) | The SAR ADC was redesigned around a behavioral comparator; both write VCD traces. |
| **New example: `examples/osdi_comparator`** | A Verilog-A comparator compiled by OpenVAF and loaded into ngspice through OSDI. |
| **New example: `examples/pll_ams`** | A PLL with a SystemVerilog phase detector and counter, Verilog-A loop filters and VCO, run under Verilator, Icarus and GHDL (VHDL version), with ngspice plots. |

## Prerequisites

- **Python** >= 3.10
- **cocotb** >= 2.0
- **ngspice** shared library (`libngspice.so` / `libngspice.dylib`), built with
  OSDI support if you use Verilog-A models, *or* the **Xyce** shared library
  (`libxycecinterface.so`)
- An HDL simulator supported by cocotb: **Verilator** (5.x, with `--timing`
  for `#` delays), **Icarus Verilog**, or **GHDL** for VHDL
- For Verilog-A models: **OpenVAF** — the examples use
  [OpenVAF-reloaded](https://github.com/arpadbuermen/OpenVAF) (`openvaf-r`)

### Installing ngspice

**Ubuntu/Debian:**
```bash
sudo apt-get install libngspice0-dev
```

**Fedora/RHEL:**
```bash
sudo dnf install libngspice-devel
```

**macOS (Homebrew):**
```bash
brew install ngspice
```

**Conda (any platform):**
```bash
conda install -c conda-forge ngspice
```

#### Building ngspice from source

If your distribution doesn't package the shared library, or you need a
specific version (the examples here were run with ngspice 47):

```bash
cd ngspice
mkdir build && cd build
../configure --with-ngshared --enable-xspice --enable-cider --enable-osdi
make -j$(nproc) && sudo make install
```

`--enable-osdi` is needed for Verilog-A models compiled by OpenVAF.

### Installing Xyce

Xyce is an open-source parallel SPICE simulator from Sandia National
Laboratories. To use it with cocotbext-ams, you need the shared library build
(`libxycecinterface.so`). See the
[Xyce building guide](https://xyce.sandia.gov/documentation-tutorials/building-guide/);
enable the shared library when building:

```bash
cmake -DBUILD_SHARED_LIBS=ON ...
```

If the library is in a non-standard location, pass the path explicitly:

```python
bridge = MixedSignalBridge(dut, blocks, simulator_lib="/path/to/libxycecinterface.so")
```

## Installation

From this fork:

```bash
pip install git+https://github.com/MarkZwolinski/cocotbext-ams.git
```

For local development:

```bash
git clone https://github.com/MarkZwolinski/cocotbext-ams.git
pip install -e cocotbext-ams
```

`pip install cocotbext-ams` installs the upstream release from PyPI, without
this fork's changes.

## Quick Start

### 1. Write your SPICE subcircuit

```spice
* my_block.sp
.subckt my_block clk data_in data_out ain vdd vss
* ... your analog circuit ...
.ends my_block
```

The port order must follow the bridge's netlist generator: digital inputs,
digital outputs, analog inputs, then `vdd` and `vss`.

### 2. Write a black-box stub for the HDL side

```verilog
module my_block(
    input  wire       clk,
    input  wire       data_in,
    output reg        data_out,   // written by the bridge at each sync point
    input  wire       ain         // analog-only, stays undriven
);
    initial data_out = 1'b0;
endmodule
```

Analog outputs must be variables with no other driver (`output reg` in
Verilog, an undriven `out std_logic` port in VHDL), so the value the bridge
writes holds until the next sync point.

### 3. Write your cocotb test

```python
import cocotb
from cocotb.clock import Clock
from cocotb.triggers import Timer
from cocotbext.ams import AnalogBlock, DigitalPin, MixedSignalBridge

@cocotb.test()
async def test_my_block(dut):
    block = AnalogBlock(
        name="dut",
        spice_file="my_block.sp",
        subcircuit="my_block",
        digital_pins={
            "clk":      DigitalPin("input"),
            "data_in":  DigitalPin("input"),
            "data_out": DigitalPin("output"),
        },
        analog_inputs={"ain": 0.9},
        vdd=1.8,
    )

    bridge = MixedSignalBridge(dut, [block], max_sync_interval_ns=10)

    # Start clocks and observer coroutines BEFORE bridge.start(): start()
    # runs the whole co-simulation and returns when it has finished.
    cocotb.start_soon(Clock(dut.clk, 100, "ns").start())

    async def stimulus():
        await Timer(1, "us")
        bridge.set_analog_input("dut", "ain", 1.2)   # change an analog input
    cocotb.start_soon(stimulus())

    await bridge.start(duration_ns=50_000, analog_vcd="analog.vcd")

    print(bridge.get_analog_voltage("dut", "data_out"))
```

`bridge.start()` loads the circuit and runs the co-simulation for
`duration_ns`; anything that must happen during the run has to be started with
`cocotb.start_soon()` beforehand.

#### Using Xyce instead of ngspice

```python
block = AnalogBlock(
    name="dut",
    spice_file="my_block.sp",
    subcircuit="my_block",
    digital_pins={...},
    analog_inputs={"ain": 0.9},
    vdd=1.8,
    simulator="xyce",              # use Xyce instead of ngspice
)

bridge = MixedSignalBridge(dut, [block],
                           simulator_lib="/path/to/libxycecinterface.so")
await bridge.start(duration_ns=50_000)
```

The bridge generates a Xyce-compatible netlist (YDAC devices, `.TRAN`,
`.PRINT TRAN`) and drives the simulation through Xyce's explicit stepping API.

## Verilog-A models (OSDI)

ngspice can load Verilog-A models compiled to OSDI by OpenVAF. The bridge has
no option for this, but libngspice reads a `.spiceinit` file from the folder
it runs in when it starts, which is enough:

```
* .spiceinit (in the folder where make runs)
osdi cmp.osdi
```

Use `osdi` there, not `pre_osdi`: `pre_osdi` works only in a netlist's
`.control` block. Instantiate the model in the subcircuit with an `N` device;
the model type is the Verilog-A module's name (here `vcmp`):

```spice
.subckt comparator comp_out ain vref vdd vss
.model cmpmod vcmp gain=100
Ncmp ain vref comp_out vdd vss cmpmod
.ends comparator
```

Build the `.osdi` file from the Makefile, with the rule **after** cocotb's
`include` so it doesn't become make's default target:

```make
CUSTOM_SIM_DEPS += cmp.osdi
include $(shell cocotb-config --makefiles)/Makefile.sim

cmp.osdi: cmp.va
	openvaf-r cmp.va -o cmp.osdi
```

OpenVAF accepts Verilog-A only: no digital Verilog-AMS constructs (`always`,
`initial`, `#` delays, `reg`, `===`) and no `laplace_nd` (write the filter
with `ddt` instead). See `examples/osdi_comparator` and `examples/pll_ams`.

## VHDL designs (GHDL)

The bridge works with GHDL through cocotb's VPI interface. Set
`TOPLEVEL_LANG = vhdl`, list the files in `VHDL_SOURCES`, and run with
`SIM=ghdl`; GHDL needs `--std=08` for most current VHDL:

```make
TOPLEVEL_LANG = vhdl
VHDL_SOURCES = $(PWD)/my_block_stub.vhd $(PWD)/top.vhd
GHDL_ARGS += --std=08
SIM_ARGS += --vcd=top.vcd
```

The stub's analog outputs are `out std_logic` ports with no driver, so the
value the bridge writes holds:

```vhdl
entity pll_analog is
  port (up_d, down_d : in  std_logic;
        vco_out      : out std_logic := '0');
end entity pll_analog;

architecture stub of pll_analog is
begin
end architecture stub;
```

GHDL writes VHDL names in lower case and its VCD in femtoseconds (Verilator and
Icarus write picoseconds). See `examples/pll_ams/vhdl` (`make`).

## Viewing waveforms

The analog VCD (`analog_vcd=`) holds the SPICE node voltages as `real`
signals; the HDL simulator writes its own digital VCD (`--trace` for
Verilator, `$dumpvars` for Icarus, `--vcd=` for GHDL). Two ways to view them:

- **A VCD viewer** (Surfer, GTKWave): load both files. Fine for digital
  signals; real-valued signals are drawn coarsely.
- **ngspice's own plot windows**, which draw analog waveforms better:
  `examples/pll_ams/vcd2raw.py` merges the analog and digital VCDs into one
  ngspice raw file (digital signals as 0/VDD steps, reading each file's
  timescale), and the `plot_<sim>.sp` script in the example's `sv/` or `vhdl/`
  folder loads it and opens the plots:

  ```bash
  cd examples/pll_ams/sv
  python3 ../vcd2raw.py pll_analog_verilator.vcd pll_top_verilator.vcd pll_verilator.raw
  ngspice -i plot_verilator.sp
  ```

  Run ngspice in a terminal: in batch mode, or with its input redirected,
  `plot` is ignored.

## API Reference

### `DigitalPin(direction, width=1, vdd=1.8, vss=0.0, threshold=None, hysteresis=0.0)`

Configures how a pin is bridged between the digital and analog domains.

| Parameter    | Description |
|--------------|-------------|
| `direction`  | `"input"` (digital drives analog) or `"output"` (analog drives digital) |
| `width`      | Bit width. Multi-bit pins get one SPICE source/probe per bit. |
| `vdd`        | Logic-high voltage level |
| `vss`        | Logic-low voltage level |
| `threshold`  | Voltage threshold for A/D conversion. Default: `(vdd + vss) / 2` |
| `hysteresis` | Total hysteresis band. When > 0, rising transitions require `>= threshold + hysteresis/2` and falling transitions require `< threshold - hysteresis/2`. Default: `0.0` |

### `AnalogBlock(name, spice_file, subcircuit, ...)`

Describes an analog block (SPICE subcircuit) to be co-simulated.

| Parameter       | Description |
|-----------------|-------------|
| `name`          | Instance name of the stub in the HDL hierarchy (e.g. `"A0"`, `"dut.u_analog"`) |
| `spice_file`    | Path to the SPICE netlist |
| `subcircuit`    | Name of the `.subckt` |
| `digital_pins`  | `dict[str, DigitalPin]` — pin name to configuration |
| `analog_inputs` | `dict[str, float]` — analog input name to initial voltage (changeable at runtime) |
| `vdd`           | Supply voltage (default 1.8) |
| `vss`           | Ground voltage (default 0.0) |
| `tran_step`     | SPICE transient step size (default `"0.1n"`) |
| `extra_lines`   | Additional SPICE lines for the generated netlist (e.g. `.include` for PDK libraries, `.save v(x1.node)` to record internal nodes) |
| `simulator`     | `"ngspice"` (default) or `"xyce"` |

### `MixedSignalBridge(dut, analog_blocks, max_sync_interval_ns=100.0, simulator_lib=None)`

The main orchestrator.

| Parameter | Description |
|-----------|-------------|
| `dut` | cocotb DUT handle |
| `analog_blocks` | List of `AnalogBlock` descriptions |
| `max_sync_interval_ns` | Time between sync points in nanoseconds (default 100.0) |
| `simulator_lib` | Path to the simulator shared library (auto-detected if None) |

| Method | Description |
|--------|-------------|
| `await start(duration_ns, analog_vcd=None, vcd_nodes=None)` | Load the circuit and run the co-simulation for `duration_ns`. `analog_vcd="file.vcd"` records analog waveforms; `vcd_nodes` adds SPICE nodes beyond the output pins (subcircuit nodes as `"x1.node"`). |
| `await stop()` | Halt the simulation early |
| `set_analog_input(block, name, voltage)` | Change an analog input voltage at runtime |
| `get_analog_voltage(block, node)` | Probe any SPICE node voltage |

> **Migration note:** the old `ngspice_lib` parameter still works but emits a
> `DeprecationWarning`. Rename it to `simulator_lib`.

### Sync interval selection

With event-driven crossing detection turned off, `max_sync_interval_ns` is the
time resolution with which analog outputs reach the digital side:

- **1-10 ns:** for analog outputs that clock digital logic (the PLL example uses
  10 ns for a 600 kHz VCO)
- **100 ns (default):** for slowly changing analog outputs
- **1000+ ns:** for analog-only probing with `get_analog_voltage()`

Smaller intervals cost more sync points; below about 1 ns the run becomes very slow.

## Tutorial

**[PWM DAC with SAR Controller](docs/tutorial/index.md)** — a complete
walkthrough of a mixed-signal co-simulation: a hardware SAR controller
binary-searches PWM duty cycles through an RC filter and a sky130 latch
comparator to find the voltage matching a reference. It covers both data
paths, runtime analog control, VCD export and waveform viewing.

## Examples

Each example runs with `make` in its folder: Verilator by default, GHDL for `examples/pll_ams/vhdl`.

| Example | What it shows | Simulators |
|---------|---------------|------------|
| [`examples/sar_adc/`](examples/sar_adc/) | 10-bit SAR conversion: behavioral SPICE comparator, binary search in Python with `set_analog_input()` and `get_analog_voltage()` | Verilator |
| [`examples/pll/`](examples/pll/) | Charge-pump PLL with a behavioral VCO, read through `get_analog_voltage()` | Verilator |
| [`examples/osdi_comparator/`](examples/osdi_comparator/) | Verilog-A comparator (`cmp.va`) compiled by OpenVAF and loaded through `.spiceinit`; a 10-bit SAR search on it | Verilator |
| [`examples/pll_ams/sv/`](examples/pll_ams/sv/) | PLL from Zwolinski, *Digital System Design with SystemVerilog* (2009): SystemVerilog phase detector and divide-by-6 counter, Verilog-A loop filters and VCO through OSDI; checks lock at 600 kHz / 100 kHz; ngspice plots | Verilator, Icarus (`SIM=icarus`) |
| [`examples/pll_ams/vhdl/`](examples/pll_ams/vhdl/) | The same PLL with a VHDL version of the phase detector and counter | GHDL |

For the PLL, `examples/pll_ams/sv/run_both.sh` runs the SystemVerilog version
under Verilator and Icarus and keeps each one's VCDs; `make` in
`examples/pll_ams/vhdl` runs the VHDL version under GHDL. See
[`examples/pll_ams/README.md`](examples/pll_ams/README.md). In all three the loop locks with the VCO at 599.5 kHz
and the divider at 99.9 kHz (400-500 µs), and the loop-filter voltages agree
to within 0.01 mV. The same design run as an ngspice `d_cosim` netlist
differs by at most about 1 mV, from the 10 ns sync interval.

## Architecture Details

### Simulator abstraction

Both ngspice and Xyce inherit from `SimulatorInterface`, which holds the
shared state (voltage source values, node voltages, crossing detection, VCD
writer) and the common logic (`_check_crossings()`, `_write_vcd()`).
Subclasses implement the simulator-specific ctypes wrapper and control flow.

### Thread model

The bridge uses cocotb's `@bridge` / `@resume` mechanism. Both simulators run
a blocking simulation in a `@bridge` thread and call a `@resume` function at
sync points:

**ngspice:**

1. `@bridge` runs ngspice's blocking `tran` command in a dedicated thread.
2. `GetVSRCData` fires on every ngspice evaluation step, reading the
   `_vsrc_values` dict (updated asynchronously by the `ValueChange` monitors).
3. `SendData` fires after each accepted timestep with the node voltages.
4. `GetSyncData` fires at each internal timestep. When the sync interval has
   elapsed, it calls a `@resume` function that blocks the ngspice thread and
   hands control to the cocotb scheduler.

**Xyce:**

1. `@bridge` runs an explicit stepping loop in a dedicated thread.
2. At each step: push source values with `xyce_updateTimeVoltagePairs()`,
   advance with `xyce_simulateUntil()`, read voltages with
   `xyce_obtainResponse()`.
3. At sync intervals, call the same `@resume` function as ngspice.

**Common to both:**

5. The cocotb scheduler writes the new digital values onto the HDL stubs and
   advances digital time by the elapsed SPICE time with `await Timer(...)`.
6. When the `@resume` function returns, the simulator thread resumes.

Upstream also triggers a sync whenever an analog output crosses its threshold;
this fork (through pull request #2) disables that, so syncs happen only at the
interval.

### Netlist augmentation

The bridge generates a wrapper SPICE deck around the user's subcircuit, with
simulator-specific syntax:

| Feature | ngspice | Xyce |
|---------|---------|------|
| Runtime sources | `v_name node 0 dc 0 external` | `YDAC v_name DAC node 0` |
| Output probing | `.save v(node)` | `.PRINT TRAN v(node)` |
| Transient analysis | `.tran step stop uic` | `.TRAN step stop` |
| End marker | `.end` | `.END` |

Power supplies are standard DC sources in both formats. The subcircuit is
instantiated as `x1`, so its internal nodes are `x1.<node>`.

### Vector name normalization

ngspice may report vector names with plot prefixes (e.g. `tran1.v(d0)`) or
wrapped in `v()`. The bridge normalizes lookups so you can query by bare node
name (`d0`), `v(d0)`, or the full qualified name. Xyce stores both the
expression form and the bare name.

## Troubleshooting

### Simulator library not found

```
FileNotFoundError: Cannot find libngspice shared library.
```

Install the ngspice or Xyce shared library (see [Prerequisites](#prerequisites)).
If it is in a non-standard location, pass the path explicitly:

```python
bridge = MixedSignalBridge(dut, blocks, simulator_lib="/path/to/libngspice.so")
```

### Signal not found

```
AttributeError: Cannot find signal 'q' on block 'dut.u_analog'
```

The block name must match the HDL hierarchy. If the stub module `pwm_dac` is
instantiated as `u_analog` inside a `dut` wrapper, use `name="dut.u_analog"`.
The pin name must match a port of the stub.

### Analog output never reaches the digital logic (Verilator)

Upstream forces analog outputs with `Force`, which Verilator ignores on an
ordinary signal (and handles unreliably even with `/*verilator forceable*/`).
This fork writes the value instead. If you use upstream with Verilator, read
analog results with `get_analog_voltage()`.

### State machine stuck at X (Icarus)

A SystemVerilog `enum` starts at X in Icarus (0 in Verilator). If a state
machine has no reset, no `case` item matches X and it never leaves it. Give
it a reset, or set the state from the test at time 0
(`dut.P0.present_state.value = 0`), as `examples/pll_ams/sv` does. A VHDL
enumeration starts at its first value, so the VHDL version needs neither.

### `#` delays ignored (Icarus)

Under Icarus a file without `` `timescale `` gets a 1 s time unit, and `#1ns`
rounds to 0. Put a file with a `` `timescale `` first in `VERILOG_SOURCES`.

### Coroutines don't run

`await bridge.start(...)` runs the whole co-simulation. Clocks, stimulus and
watchers must be started with `cocotb.start_soon()` before it.

### Counting edges on an analog output

The bridge rewrites each analog output at every sync point. Under Icarus every
rewrite of an unchanged 1 fires `RisingEdge`. Count edges with `ValueChange`
and compare with the previous value instead (see `examples/pll_ams`).

### Sawtooth on filtered output

If an RC filter output looks like a sawtooth instead of a smooth DC level, the
PWM period is too close to the RC time constant. It should be at least 10-40x
smaller than τ:

- τ = 10 kΩ × 1 nF = 10 µs → PWM period ≤ 1 µs (≥ 1 MHz clock)
- τ = 10 kΩ × 100 pF = 1 µs → PWM period ≤ 100 ns (≥ 10 MHz clock)

### Simulation hangs or crawls

1. **Missing `ValueChange` support:** some simulators don't support
   `ValueChange`. The bridge logs a warning and falls back to sync-point
   updates.
2. **Too small a sync interval:** values below about 1 ns make the run very slow.
3. **No DC solution:** a node with no DC path (e.g. a VCO's phase integrator)
   can stop ngspice at its first timestep. The bridge's `.tran` uses `uic`;
   also give such nodes a well-scaled state (the PLL example's VCO keeps its
   phase in millivolts per cycle).
4. **Convergence:** complex circuits may fail to converge. Check the cocotb log
   for `ngspice: stderr` warnings or Xyce error messages.

### Debugging

```python
import logging
logging.getLogger("cocotbext.ams").setLevel(logging.DEBUG)
```

turns on the bridge's debug messages.
