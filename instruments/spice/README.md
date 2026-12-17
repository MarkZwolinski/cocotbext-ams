# SPICE-fragment instruments (ngspice control language)

Each file makes **one measurement**. It is a `.control` block that you `source` after the analysis it needs,
having set its parameters as ngspice variables (`set inst_name = …`). It prints one line

    INSTR <inst_name> <value> <unit>

(`nan` when the measurement could not be made). It needs nothing but ngspice: no Python and no compiled code.
It runs the same in a plain `ngspice -b` deck and through cocotbext-ams (`bridge.command("source …")`). In
Python, `cocotbext.ams.instruments.parse_instr_lines` reads the lines into the shared report.

`source` loads a file as a new circuit, even one with only a `.control` block, and makes it current, so the
circuit under test would vanish ("no such device"). Every fragment therefore starts with `remcirc`, which removes
that empty circuit; the circuit under test and the current plot are then as before.

ngspice lowercases the lines of a deck as it reads them, quotes or not (commands sent through
cocotbext-ams are not changed), so in a deck give the fragments' folder as a relative or all-lowercase
path, e.g. `set idir = ../../instruments/spice`.

Every fragment also needs `inst_name`, the label printed in the result. Node names are written without `v()`.
Each fragment leaves the current plot as it found it.

| File | Plot needed | Variables | Unit |
|---|---|---|---|
| `opgate.sp` | op | `inst_devs` (a list of device paths, e.g. `( m.x1.xd.xm1.msky130_fd_pr__nfet_01v8_lvt … )`), `inst_node`, `inst_vmin`, `inst_vmax` | failures |
| `supply_current.sp` | op | `inst_src` (a voltage source, e.g. `v.x1.vdd_fol`) | µA |
| `offset.sp` | op | `inst_out`, `inst_in` | µV |
| `dc_gain.sp` | ac | `inst_out`, `inst_f0` | dB |
| `ugf.sp` | ac | `inst_out` | MHz |
| `gbw.sp` | ac | `inst_out`, `inst_f0` | MHz |
| `phase_margin.sp` | ac | `inst_out` | deg |
| `gain_margin.sp` | ac | `inst_out` | dB |
| `rejection.sp` | ac | `inst_out` (differential response), `inst_ref` (the common-mode or supply response), `inst_f0` | dB |
| `cl_bandwidth.sp` | ac | `inst_out`, `inst_level` (dB, e.g. -3) | MHz |
| `slew.sp` | tran | `inst_out`, `inst_a`, `inst_b` (the first and second level), `inst_edge` (`rise`/`fall`), `inst_from` | V/µs |
| `settling.sp` | tran | `inst_out`, `inst_step` (step time), `inst_final`, `inst_tol` (V) | ns |
| `overshoot.sp` | tran | `inst_out`, `inst_step`, `inst_initial`, `inst_final` | % |
| `cl_gain.sp` | tran | `inst_out`, `inst_in`, `inst_f0`, `inst_from`, `inst_to` (whole periods) | V/V |
| `thd.sp` | tran | `inst_out`, `inst_f0`, `inst_from`, `inst_to`, `inst_nh` (the highest harmonic) | % |
| `sat_range.sp` | none (steps the source with `alter` + `op`) | `inst_src` (a DC source), `inst_devs`, `inst_from`, `inst_to`, `inst_step` | V |
| `va_result.sp` | tran | `inst_node` (a Verilog-A instrument's result node), `inst_unit` | as given |
| `tracking.sp` | tran | `inst_out`, `inst_in`, `inst_gain`, `inst_offs`, `inst_tol`, `inst_from`, `inst_x` (the node to report: the input node for ICMR, the output node for swing) | V |

The AC fragments assume the AC source has magnitude 1, so `v(out)` is the transfer function. Run `opgate.sp`
first and run `ac` only if it reports 0 failures.
