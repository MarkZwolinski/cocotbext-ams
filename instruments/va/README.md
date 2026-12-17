# Verilog-A instruments (OpenVAF / OSDI)

Each module makes **one measurement** during a transient and holds the result as a voltage on its output
node `res`, which you read at the end of the simulation: with `../spice/va_result.sp` (prints an `INSTR` line),
with `HeldNode` in Python, or with any simulator's own tools. The modules are passive monitors: their inputs
draw no current (except `va_current`, which sits in series with a supply).

Compile with OpenVAF-reloaded (`openvaf-r x.va -o build/x.osdi`), then load the `.osdi` file in ngspice with
`osdi file` in `.spiceinit`, or `pre_osdi file` in a `.control` block, and instantiate it as an N device:

    N1 out res m_slew
    .model m_slew va_slew a=0.6 b=0.9 rise=1 t_from=2u t_to=2.3u max_step=0.1n

| Module | Ports | Measures | Unit on `res` |
|---|---|---|---|
| `va_average` | a, b, res | Hann-weighted mean of V(a,b) over [t_from, t_to], times `scale` (offset) | as scaled |
| `va_current` | p, n, res | Hann-weighted mean current p→n (1 mΩ sense), times `scale` (supply current) | as scaled |
| `va_slew` | out, res | slew rate between levels a and b (rise=1 or 0) inside the window | V/µs |
| `va_settling` | in, out, res | from the input step (last time in is before `mid`) to the last time \|out − final\| > tol | ns |
| `va_overshoot` | out, res | peak (or trough) beyond `final`, relative to the step `final − v_init` | % |
| `va_gain` | in, out, res | ratio of the fundamentals at f0 (signed), Hann-windowed Fourier integrals | V/V |
| `va_thd` | out, res | harmonics 2–5 against the fundamental at f0, Hann-windowed | % |
| `va_tracking` | in, out, res | the last value of in (x_out=0) or out (x_out=1) before \|e − e(t_from)\| > tol, e = out − (gain·in + offs) (ICMR, output swing) | V |

## What OpenVAF / OSDI allows, and how the modules work round it
- No `@(cross())`, no `last_crossing()`, and no variable keeps its value from one time step to the next
  (`@(initial_step)` runs at every evaluation). So state lives in **node voltages**: `hold.vams` defines a
  track-and-hold on an internal node (1 pF, switched 1 MS / 1 fS). Times are held in µs: a value in seconds
  would be below ngspice's voltage tolerance.
- `$bound_step` works: inside its window each module limits the time step (`max_step`, or `1/(f0·pts)`), which
  sets its resolution; outside the window the simulator is free.
- Fourier-type modules use a **Hann window** (1 − cos): it starts and ends at zero with zero slope, so the DC
  level gives no error at the window edges, and over whole periods it leaks nothing into the harmonics.
- A 0 V source between two terminals (`V(p,n) <+ 0`) does not conduct through OSDI in ngspice, so
  `va_current` uses a 1 mΩ resistor.
- **Use `.option method=gear`** with the hold-based modules (slew, settling, overshoot, tracking). With the
  default trapezoidal integration the hold capacitor's current rings each time the node switches between
  tracking and holding, and the held value moves by up to 1–2 ns (settling 45.9 ns instead of 47.5 ns).
- A hold condition must not depend on the hold node itself: Newton flips at the switch and the transient
  stops with "timestep too small".

The results are transient only: there is no Verilog-A form of the AC measurements.
