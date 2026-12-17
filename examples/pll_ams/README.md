# PLL: SystemVerilog or VHDL with Verilog-A, under cocotbext-ams

A phase-locked loop co-simulated with cocotbext-ams: the digital part runs in an
HDL simulator, the analogue part in ngspice, with Verilog-A models compiled by
OpenVAF and loaded through OSDI.

## Source

The PLL example is taken from:

> M. Zwolinski, *Digital System Design with SystemVerilog*, Prentice Hall Signal
> Integrity Library. Pearson Education, 2009. ISBN 9780137046317.

```bibtex
@book{zwolinski2009digital,
  title={Digital System Design with SystemVerilog},
  author={Zwolinski, M.},
  isbn={9780137046317},
  series={Prentice Hall Signal Integrity Library},
  year={2009},
  publisher={Pearson Education}
}
```

For VHDL, see also:

> M. Zwolinski, *Digital System Design with VHDL*, 2nd edition. Prentice Hall,
> 2004. ISBN 978-0130399854.

```bibtex
@book{zwolinski2004digital,
  author    = {Zwolinski, Mark},
  title     = {Digital System Design with VHDL},
  edition   = {2nd},
  publisher = {Prentice Hall},
  year      = {2004},
  isbn      = {978-0130399854}
}
```

In the SystemVerilog book the PLL is a Verilog-AMS design: `pll.va` connects a SystemVerilog
phase detector (`phase_detector.sv`) and divide-by-6 counter (`counter.sv`) to
Verilog-AMS D/A converters (`dac.va`), loop filters (`lpf.va`) and a VCO
(`vco.va`).

## The circuit

```
            +----------------+   up_d   +-----+  up   +-------+
 ref_clk -->| inA         qA |--------->| LPF |------>|       |
 100 kHz    | phase          |          +-----+       |  VCO  |---> VCO_out
            | detector       |  down_d  +-----+ down  |       |    (600 kHz
       +--->| inB         qB |--------->| LPF |------>|       |     in lock)
       |    +----------------+          +-----+       +-------+        |
       |                                                               |
       +---------- VCO_div <------- counter (N = 5: divide by 6) <-----+
```

- The phase detector is an asynchronous eight-state machine. Its outputs are
  active low: `up_d` (qA) goes low when the reference leads, `down_d` (qB) when
  the divided VCO leads.
- Each output drives a first-order low-pass filter, 1/(1 + sT) with T = 50 µs.
- The VCO runs at fnom + gain × (V(down) − V(up) − vc): 800 kHz +
  100 kHz/V × (V(down) − V(up) − 2.5 V).
- The counter divides the VCO by 6 and feeds it back to the detector. In lock
  the VCO runs at 600 kHz and the divider at the 100 kHz reference.

## Two versions

| Folder | Digital part | HDL simulators | Run |
|--------|--------------|----------------|-----|
| [`sv/`](sv/) | The book's SystemVerilog, unchanged, with `pll_top.sv` (the digital half of `pll.va`) | Verilator (default), Icarus Verilog | `make`, `make SIM=icarus`, or `./run_both.sh` |
| [`vhdl/`](vhdl/) | A VHDL translation of the same files | GHDL | `make` |

Both folders share the same analogue part (`pll_analog.sp`, `lpf.va`, `vco.va`,
`.spiceinit`) and the same test (`test_pll_ams.py`), and each is complete on
its own.

| File | `sv/` | `vhdl/` |
|------|-------|---------|
| Phase detector | `phase_detector.sv` (the book's) | `phase_detector.vhd` |
| Counter | `counter.sv` (the book's) | `counter.vhd` |
| Top level: reference clock, P0, A0, C0 | `pll_top.sv` | `pll_top.vhd` |
| Stub for the analogue part | `pll_analog_stub.sv` | `pll_analog_stub.vhd` |
| Analogue part (ngspice subcircuit) | `pll_analog.sp` | `pll_analog.sp` |
| Loop filter, VCO (Verilog-A) | `lpf.va`, `vco.va` | `lpf.va`, `vco.va` |
| ngspice plots | `plot_verilator.sp`, `plot_icarus.sp` | `plot_ghdl.sp` |

## What changed from the book

- **`pll.va` is split in two.** Its digital half (the 100 kHz reference clock,
  the phase detector P0 and the counter C0) is `pll_top.sv`; its analogue half
  (filters L0 and L1, VCO V0) is the subcircuit in `pll_analog.sp`, run by
  ngspice. The analogue part appears in the HDL as the black-box stub
  `pll_analog`.
- **`dac.va` is not used.** The bridge drives `up_d` and `down_d` into SPICE
  as ideal 0/5 V sources, updated at each sync point, in place of the D/A
  converters (which had a 1 ns transition and a 1 Ω output).
- **`lpf.va`:** `laplace_nd` is not supported by OpenVAF, so the same filter is
  written as `T*ddt(V(Ao)) + V(Ao) = V(Ai)`.
- **`vco.va`:** the book's VCO is Verilog-AMS, with a digital output and `#`
  delays, which Verilog-A can't express. Here it is an analogue model with the
  same frequency law: the phase is the integral of the frequency, and the
  output is a 0-5 V square wave, 2.5 + 2.5 tanh(20 sin(2π × phase)). The phase
  node has no DC solution, so the bridge's `.tran ... uic` is needed. The phase
  is kept in millivolts per cycle so ngspice's tolerances suit it.
- **Power-on state (`sv/` only).** The phase detector has no reset. Under
  Icarus its `enum` starts at X, no `case` item matches X, and it never leaves
  it; Verilator starts it at 0. The test therefore sets `P0.present_state` to
  `A` (0) at time 0. The VHDL enumeration starts at `A` by itself.
- **File order (`sv/` only).** `phase_detector.sv` and `counter.sv` have no
  `` `timescale ``. Under Icarus a file without one gets a 1 s time unit, and
  `assign #1ns` rounds to 0, so `pll_top.sv` (which has one) is compiled first.

## The VHDL translation

The translation follows the SystemVerilog closely:

- `assign #1ns present_state = next_state` becomes
  `present_state <= next_state after 1 ns` (both are inertial delays).
- `always @*` becomes a process sensitive to `present_state`, `inA` and
  `inB`, with the outputs given their defaults first, as in the original.
- The counter's parameter `N` becomes a generic; `always_ff @(posedge clk)`
  becomes `rising_edge(clk)`.
- The reference clock is `ref_clk <= not ref_clk after 5000 ns`, starting at `'0'`.

## Running

Each folder needs ngspice built with OSDI (`--enable-osdi`), `openvaf-r`
(OpenVAF-reloaded) on `PATH`, cocotb 2, and the HDL simulator. The Makefile
compiles `lpf.va` and `vco.va` to `.osdi` files, which `.spiceinit` loads into
ngspice when it starts.

```bash
cd sv && make                 # Verilator
cd sv && make SIM=icarus      # Icarus Verilog
cd sv && ./run_both.sh        # both, keeping each run's VCDs as *_<sim>.vcd
cd vhdl && make               # GHDL
```

The test runs 500 µs with a 10 ns sync interval (about 3 minutes) and checks
lock between 400 and 500 µs: the divider within 0.5 kHz of 100 kHz and the VCO
within 3 kHz of 600 kHz.

## Results

All three runs lock with the VCO at 599.5 kHz and the divider at 99.9 kHz
(400-500 µs). The loop-filter voltages are the same in all three to within
0.01 mV:

| t (µs) | 10 | 50 | 100 | 150 | 200 | 300 | 500 |
|--------|----|----|-----|-----|-----|-----|-----|
| V(up) | 0.534 | 2.094 | 3.825 | 4.380 | 4.281 | 4.525 | 4.493 |
| V(down) | 0.906 | 3.160 | 4.266 | 4.715 | 4.895 | 4.986 | 5.000 |

In lock V(up) averages 4.504 V with 102 mV ripple. The same circuit run as an
ngspice `d_cosim` netlist (no cocotb) differs by at most about 1 mV, because
cocotbext-ams applies each detector pulse to the filters only at its 10 ns sync
points.

## Viewing the waveforms

The test writes the analogue nodes to `pll_analog.vcd` (the VCO output and the
filter outputs `x1.up`, `x1.down`); the HDL simulator writes `pll_top.vcd`.
To see them in ngspice's plot windows, merge the two into an ngspice raw file
with `../vcd2raw.py`, then open the plot script in a terminal:

```bash
cd sv
./run_both.sh
python3 ../vcd2raw.py pll_analog_verilator.vcd pll_top_verilator.vcd pll_verilator.raw
ngspice -i plot_verilator.sp
```

For the VHDL version, rename the two VCDs `pll_analog_ghdl.vcd` and
`pll_top_ghdl.vcd` after `make`, then use `pll_ghdl.raw` and `plot_ghdl.sp`.

The plot scripts open four windows: the filter outputs; the clocks while
acquiring (0-30 µs) and in lock (480-500 µs); and the VCO voltage with the
detector outputs. `sv/view_analog.tcl` and `sv/view_digital.tcl` open the same
VCDs in GTKWave instead.
