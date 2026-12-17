// Black-box stub for the PLL's analogue part. The bridge drives up_d and down_d into SPICE as 0/5 V and
// writes vco_out from the VCO output (threshold 2.5 V) at each sync point.
module pll_analog (
    input  wire up_d,
    input  wire down_d,
    output reg  vco_out
);
  initial vco_out = 1'b0;
endmodule
