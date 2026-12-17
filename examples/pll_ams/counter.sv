/////////////////////////////////////////////////////////////////////
// Design unit: counter
//            :
// File name  : counter.sv
//            :
// Description: binary counter
//            :
// Limitations: None
//            :
// System     : SystemVerilog IEEE 1800-2005
//            :
// Author     : Mark Zwolinski
//            : School of Electronics and Computer Science
//            : University of Southampton
//            : Southampton SO17 1BJ, UK
//            : mz@ecs.soton.ac.uk
//
// Revision   : Version 1.0 17/09/07
/////////////////////////////////////////////////////////////////////

module counter #(parameter N = 4)
                (output reg count,
                 input  clk);

integer cnt = 0;

always_ff @(posedge clk)
    begin
    cnt <= cnt + 1;
    if (cnt == N)
      begin
      cnt <= 0;
      count <= 1'b1;
      end
    else
      count <= 1'b0;
    end

endmodule

