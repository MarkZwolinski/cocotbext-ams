# GTKWave: the digital side of the PLL (Icarus trace pll_top.vcd)
set sigs [list pll_top.ref_clk pll_top.up_d pll_top.down_d pll_top.VCO_out pll_top.VCO_div]
gtkwave::addSignalsFromList $sigs
gtkwave::setZoomFactor -24
gtkwave::/Time/Zoom/Zoom_Best_Fit
