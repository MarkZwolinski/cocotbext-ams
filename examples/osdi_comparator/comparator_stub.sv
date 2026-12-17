// Verilog black-box stub for the comparator analog block.
// The bridge reads comp_out from SPICE and Forces it onto this reg.
module comparator(
    output reg  comp_out,  // high when ain > vref
    input  wire ain        // analog input, stays X
);
    initial comp_out = 0;
endmodule
