#!/usr/bin/env python3
"""Merge the PLL example's VCDs into one ngspice raw file (binary), for plotting in ngspice.

    vcd2raw.py pll_analog_SIM.vcd pll_top_SIM.vcd out.raw

Analogue (cocotbext-ams VCD, real values): vco_out, x1.up, x1.down -> vco_v, up, down (V).
Digital (HDL simulator VCD, top-level wires of pll_top): ref_clk, up_d, down_d, VCO_out, VCO_div -> ref_clk,
up_d, down_d, vco_out, vco_div as 0/5 V
(X or Z -> 2.5 V). The time grid is every analogue sample plus each digital change, with the old value
repeated just before it, so digital edges plot as vertical steps.
"""
import struct
import sys

VDD = 5.0
ANALOG = {"vco_out": "vco_v", "x1.up": "up", "x1.down": "down"}
DIGITAL = {"ref_clk": "ref_clk", "up_d": "up_d", "down_d": "down_d", "VCO_out": "vco_out", "VCO_div": "vco_div"}


def read_vcd(path, wanted, top_only):
    """Return {name: [(t_ps, value), ...]} for the wanted names. top_only: only signals of the top scope."""
    ids, out, depth, t = {}, {n: [] for n in wanted}, 0, 0
    scale, in_ts = 1.0, False           # times are converted to ps; GHDL writes fs, Verilator/Icarus ps
    with open(path) as f:
        for line in f:
            p = line.split()
            if not p:
                continue
            if p[0] == "$timescale" or in_ts:
                words = " ".join(p).replace("$timescale", "").replace("$end", "").split()
                if words:
                    txt = "".join(words)
                    num = "".join(c for c in txt if c.isdigit()) or "1"
                    unit = txt[len(num):]
                    scale = int(num) * {"fs": 1e-3, "ps": 1.0, "ns": 1e3, "us": 1e6, "ms": 1e9, "s": 1e12}[unit]
                in_ts = "$end" not in p
                continue
            if p[0] == "$scope":
                depth += 1
            elif p[0] == "$upscope":
                depth -= 1
            elif p[0] == "$var":
                name, kind = p[4], p[1]
                # analogue file: its real signals (it also has a digitised vco_out wire: skip it);
                # digital file: wires of the top scope only (sub-module ports repeat the names)
                # names in any case: GHDL writes VHDL names in lower case (vco_div for VCO_div)
                name = {w.lower(): w for w in wanted}.get(name.lower(), name)
                if name in wanted and (kind == "real" if not top_only else depth == 1):
                    ids[p[3]] = name
            elif line[0] == "#":
                t = int(line[1:]) * scale
            elif line[0] == "r" and len(p) == 2 and p[1] in ids:
                out[ids[p[1]]].append((t, float(p[0][1:])))
            elif line[0] in "01xXzZ" and len(p) == 1 and line[1:].strip() in ids:
                v = {"0": 0.0, "1": VDD}.get(line[0], VDD / 2)
                out[ids[line[1:].strip()]].append((t, v))
    return out


def main(analog_vcd, digital_vcd, raw):
    a = read_vcd(analog_vcd, ANALOG, top_only=False)
    d = read_vcd(digital_vcd, DIGITAL, top_only=True)
    for name, ch in list(a.items()) + list(d.items()):
        if not ch:
            sys.exit(f"{name}: no values found")
    grid = set()
    for ch in a.values():
        grid.update(t for t, _ in ch)
    for ch in d.values():
        for t, _ in ch:
            grid.add(t)
            if t > 0:
                grid.add(t - 0.5)        # 0.5 ps before the change: the old value, so the edge is a step
    grid = sorted(grid)

    def hold(ch):                        # sample-and-hold onto the grid
        vals, i, cur = [], 0, ch[0][1]
        for t in grid:
            while i < len(ch) and ch[i][0] <= t:
                cur = ch[i][1]
                i += 1
            vals.append(cur)
        return vals

    names = [ANALOG[n] for n in ANALOG] + [DIGITAL[n] for n in DIGITAL]
    cols = [hold(a[n]) for n in ANALOG] + [hold(d[n]) for n in DIGITAL]
    with open(raw, "wb") as f:
        head = ["Title: PLL (cocotbext-ams) from %s and %s" % (analog_vcd, digital_vcd),
                "Date: converted by vcd2raw.py", "Plotname: Transient Analysis", "Flags: real",
                "No. Variables: %d" % (len(names) + 1), "No. Points: %d" % len(grid), "Variables:",
                "\t0\ttime\ttime"]
        head += ["\t%d\t%s\tvoltage" % (k + 1, n) for k, n in enumerate(names)]
        f.write(("\n".join(head) + "\nBinary:\n").encode())
        for k, t in enumerate(grid):
            f.write(struct.pack("<%dd" % (len(cols) + 1), t * 1e-12, *(c[k] for c in cols)))
    print(f"{raw}: {len(grid)} points, {', '.join(names)}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
