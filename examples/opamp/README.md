# Op-amp spec measurements: reusable instruments under cocotb + ngspice

A transistor-level two-stage op-amp (14 MOSFETs, sky130) is measured against its spec, open and closed loop.
Each measurement is made by small **reusable instruments** in three forms, which report together at the end
of the test:

| Form | Where | Runs in | Measures |
|---|---|---|---|
| Python | `src/cocotbext/ams/instruments/` | any Python, on bridge vectors or ngspice raw files | everything (op, AC, transient) |
| SPICE fragments | `instruments/spice/*.sp` | ngspice alone (`source`) | everything |
| Verilog-A monitors | `instruments/va/*.va` (OpenVAF → OSDI) | any OSDI simulator, during the transient | transient only |

Each instrument makes one measurement and is configured only with node names, a time window and levels.
Results go into one table: value, unit, spec limits with PASS/FAIL (limits in `spec.yaml`, empty until you
set them), and the difference from a reference value.

## The op-amp
- **Design:** two-stage Miller-compensated op-amp by Pantelis Fraidakis and Iason Dimopoulos (DUTh-FET Lab,
  Democritus University of Thrace), from the DUTh IC Design Course:
  [JasonDim/duth-sky130-opamp-tinytapeout](https://github.com/JasonDim/duth-sky130-opamp-tinytapeout)
  at commit `50cf373`.
  - It has 7 amplifier transistors (an LVT NMOS input pair, a PMOS mirror, the tail, and the second stage),
    R5 + C1 Miller compensation, and 7 transistors of beta-multiplier bias and start-up.
- **The netlist is not in this repository.** The circuit is course material, published in that repository
  with permission but not relicensed (its `NOTICE.md`, part 2). `get_opamp.sh` downloads it from the pinned
  commit, checks its SHA-256, and writes `duth_opamp.spice`. `make` runs it when the file is missing.
- **Conditions:** tt, 27 °C, VDD 1.8 V, CL 5 pF, Vcm 0.9 V. These are the authors' conditions.
- **Reference values** (`spec.yaml`): the authors' pre-layout simulation results. They are a second
  simulation, so they check the instruments and the test benches, not the design.

## Running
Needs the sky130 PDK, ngspice 47 with OSDI support, OpenVAF-reloaded (`openvaf-r`), Verilator or Icarus,
and the cocotbext-ams venv with numpy and PyYAML.

    export PDK_ROOT=~/pdk        # sky130A, open_pdks 0536d02d (ciel: ciel enable --pdk-family sky130 ...)
    make MODULE=test_open_loop                 # Verilator (default)
    make MODULE=test_closed_loop SIM=icarus
    ./run_all.sh                               # both tests, both simulators

Without cocotb (portability check): the same fixtures, the same SPICE and Verilog-A instruments, and the
Python instruments on the raw files:

    ngspice -b plain_open_loop.cir > plain_open_loop.log
    ngspice -b plain_closed_loop.cir > plain_closed_loop.log
    python run_on_raw.py

## Test benches
One netlist per test, with one copy of the op-amp per measurement. Each copy has its own supply sources and
a 5 pF load, so one `op` and one `ac` cover every copy.

- **`open_loop.sp`**, using the authors' method: Lfb (1 MH) closes the loop at DC, and Cfb (10 F) grounds
  the inverting input at AC.
  - The copies: differential gain, common-mode gain, AC on VDD, AC on VSS, and a follower for the supply
    current and offset.
- **`closed_loop.sp`:**
  - followers for slew rate (0.5 ↔ 1.0 V) and settling (100 mV step);
  - an inverting G = −1 stage driven by a SPICE sine (0.4 V, 100 kHz) for gain and THD;
  - followers on two ramps for the ICMR;
  - inverting stages on the same ramps for the output swing;
  - a follower with an AC source for the closed-loop bandwidth.
  - cocotb drives the steps and the ramps. The ramps run at 1 V/ms, the authors' rate, as a 1 mV staircase
    (1 mV resolution on the ICMR and swing limits).
- **`open_loop.sp`** also has a follower driven by a DC source, `VIN_SAT`, for the ICMR from saturation (below).
- **Order in each test:**
  1. A transient from the DC operating point (`bridge.start(uic=False)`), with the Verilog-A monitors running.
  2. `op` and the operating-point gate: M1–M7 must be saturated (|vds| > |vdsat|) and the output within
     5 mV of Vcm.
  3. `ac`, only if the gate passed; otherwise every AC instrument reports "not measured".
  4. Open loop only: the DC sweeps for the ICMR from saturation.

  The extra analyses run in the same ngspice instance after the transient (`bridge.command`).

## Results (Verilator and Icarus give identical numbers)

| Measurement | Python | SPICE | Verilog-A | Reference |
|---|---|---|---|---|
| Supply current (µA) | 196.3 | 196.3 | 196.3 | 196.3 |
| Offset, follower (µV) | 3.246 | 3.246 | 3.246 | 3.246 |
| DC gain (dB) | 72.45 | 72.45 | – | 72.45 |
| UGF / GBW (MHz) | 14.88 / 16.41 | 14.88 / 16.41 | – | 14.88 / 16.41 |
| Phase / gain margin | 63.61° / 23.03 dB | same | – | 63.61° / 23.03 dB |
| CMRR / PSRR+ / PSRR− (dB, 1 Hz) | 68.44 / 83.28 / 71.47 | same | – | 68.44 / 83.28 / 71.47 |
| Slew rate rise / fall (V/µs) | 17.04 / 12.28 | 17.04 / 12.28 | 17.14 / 12.35 | 17.01 / 12.27 |
| Settling 1 % / 0.1 % (ns) | 47.50 / 56.23 | 47.56 / 56.40 | 47.54 / 56.34 | 47.75 / 56.25 |
| Overshoot (%) | 4.148 | 4.158 | 4.158 | 4.152 |
| Closed-loop gain (V/V) | −0.99915 | −0.99915 | −0.99915 | – |
| THD, harmonics 2–5 (%) | 0.0011 | 0.0011 | 0.0012 | – |
| Closed-loop bandwidth (MHz) | 24.01 | 24.02 | – | 24.02 |
| Output swing (V), 1 V/ms | 0.0071 – 1.745 | same | same | 0.0072 – 1.745 |
| ICMR (V), follower error within 10 mV, 1 V/ms | 0.2296 – 1.425 | same | same | 0.2298 – 1.425 |
| the same two under cocotb (1 mV staircase) | swing 0.0071 – 1.744; ICMR 0.231 – 1.419 | same | same | |
| ICMR (V), M1–M7 saturated (DC) | 0.717 – 1.186 | 0.717 – 1.186 | – | – |

- **Output swing, bottom:** the output stays within 10 mV of its ideal value to the end of the ramp, so the
  figure is the output there (the SPICE fragment says so in a note); the authors' value is the same.
- **Two ICMR figures, because the ramp rate matters.** As the input falls, the tail transistor M5 leaves
  saturation at 0.717 V, and its current collapses (30 µA at 0.9 V, 3.8 µA at 0.5 V, 4 nA at 0.23 V). The
  follower still tracks at DC, but ever more slowly, so the 10 mV-error limit depends on how fast the input
  ramps:

  | Ramp | ICMR bottom |
  |---|---|
  | 20 V/ms | 0.345 V |
  | 1 V/ms (the authors') | 0.230 V |
  | 0.1 V/ms | 0.149 V |
  | DC sweep | 0.079 V |

  At the top, the input pair M1/M2 leaves saturation at 1.186 V. The ramp figure is kept for comparison with
  the authors; the saturation figure (instrument `SaturationRange` / `sat_range.sp`) does not depend on any
  rate, and is where the amplifier still has its designed gain and speed.
- **Staircase versus smooth ramp:** the figures above the cocotb row come from the plain decks' PWL ramps.
  cocotb drives the ramps as 1 mV steps; near the limits the slowed follower lags each step, which moves the
  limits by up to 6 mV.
- **Run times:** plain ngspice: open loop 20 s with the DC sweeps, closed loop 31 s (915 µs transient).
  Under cocotb: open loop 21 s, closed loop 51 s; Verilator and Icarus give identical numbers.

## Which form works best for what
- **SPICE fragments** are the most portable: they need only ngspice, and they cover op, AC and transient
  measurements with `meas` and the control language. Their limits are in the control language itself:
  - `source` loads a file as a new circuit, so every fragment starts with `remcirc`;
  - variable names run into a following `-`, so expressions with variables go into vectors first;
  - a failed `meas` must be caught (the fragments print `nan`).
- **Python** is the most flexible: numpy for interpolation and FFTs, and readable code. It works on the
  bridge's vectors or on raw files from any ngspice run. It needs Python and numpy, and it measures only after
  the run.
- **Verilog-A** measures *during* the transient and runs in any OSDI simulator, unchanged, beside the circuit.
  It suits time-domain checks. Its limits:
  - transient only;
  - OpenVAF keeps no state between time steps, so state is held on internal nodes (see
    `instruments/va/README.md`);
  - it needs `.option method=gear`;
  - its resolution is set by `max_step` (about 0.5–0.8 % on slew rate here).
- **Recommendation:** SPICE fragments for AC and DC specs; Python for anything needing interpolation or
  spectra; Verilog-A where the measurement must live in the netlist or run in another simulator.

## Files
- **Fixtures:** `open_loop.sp`, `closed_loop.sp`, plus `.spiceinit` (sky130 settings and the OSDI
  instruments).
- **Instrument calls:**
  - `measure/*.sp`: the SPICE and Verilog-A calls for each fixture and analysis, shared by the tests and the
    plain decks;
  - `opamp_bench.py`: the Python set, shared by the tests and `run_on_raw.py`.
- **Tests:** `test_open_loop.py`, `test_closed_loop.py` and `bench_common.py`.
- **Plain ngspice:** `plain_open_loop.cir`, `plain_closed_loop.cir` and `run_on_raw.py`.
- **Spec and netlist:** `spec.yaml` (references and limits) and `get_opamp.sh` (fetches the netlist).
