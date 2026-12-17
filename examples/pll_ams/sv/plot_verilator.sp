PLL plots from the cocotbext-ams Verilator run (pll_verilator.raw, made by ../vcd2raw.py)
* Interactive: ngspice -i plot_verilator.sp (needs a terminal: plot is ignored in batch mode)
.control
load pll_verilator.raw
* clocks stacked: ref_clk + 12 V, vco_div + 6 V, vco_out (digital, 0/5 V) as is
let ref_s = ref_clk + 12
let div_s = vco_div + 6
plot up down title 'Verilator: loop filter outputs up, down (V)'
plot ref_s div_s vco_out xlimit 0 30u title 'Verilator: clocks while acquiring, 0-30 us (ref_clk +12 V, vco_div +6 V)'
plot ref_s div_s vco_out xlimit 480u 500u title 'Verilator: clocks in lock, 480-500 us (ref_clk +12 V, vco_div +6 V)'
plot vco_v up_d down_d xlimit 480u 500u title 'Verilator: VCO voltage and detector outputs, 480-500 us'
.endc
.end
