// The digital side of the PLL (pll.va in Zwolinski 2009; see ../README.md): reference clock, phase detector P0, counter C0.
// The analogue part (L0, L1, V0; D0 and D1 are the bridge's own 0/5 V sources) is the stub pll_analog,
// simulated in ngspice by cocotbext-ams.
`timescale 1 ns / 100 ps
module pll_top;
  wire up_d, down_d, VCO_out, VCO_div;
  reg ref_clk;

  initial
    begin
    ref_clk = 1'b0;
    forever
      #5000 ref_clk = ~ref_clk;
    end

  phase_detector P0 (.inA(ref_clk), .inB(VCO_div),
                     .qA(up_d), .qB(down_d));
  pll_analog A0 (.up_d(up_d), .down_d(down_d), .vco_out(VCO_out));
  counter #(5) C0 (.clk(VCO_out), .count(VCO_div));

  initial begin
    $dumpfile("pll_top.vcd");
    $dumpvars(0, pll_top);
  end
endmodule
