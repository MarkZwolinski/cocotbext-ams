/////////////////////////////////////////////////////////////////////
// Design unit: phase_detector
//            :
// File name  : phase_detector.v
//            :
// Description: asynchronous phase detector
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
// Revision   : Version 1.0 24/07/08
/////////////////////////////////////////////////////////////////////

module phase_detector (input logic inA, inB,
                       output logic qA, qB);

enum {A, B, C, D, E, F, G, H} present_state,
                              next_state;

always @*
  begin
  next_state = present_state;
  qA = '1;
  qB = '1;

  case (present_state)
    A: if (~inA && inB)
         next_state = E;
       else if (inA && ~inB)
         next_state = B;
    B: begin
       qA = '0;
       if (~inA && inB)
         next_state = D;
       else if (inA && inB)
         next_state = C;
       end
    C: if (~inA && inB)
         next_state = D;
       else if (inA && ~inB)
         next_state = F;
    D: if (~inA && ~inB)
         next_state = A;
       else if (inA && inB)
         next_state = H;
    E: begin
       qB = '0;
       if (inA && inB)
         next_state = C;
       else if (inA && ~inB)
         next_state = F;
       end
    F: if (~inA && ~inB)
         next_state = A;
       else if (inA && inB)
         next_state = G;
    G: begin
       qB = '0;
       if (~inA && ~inB)
         next_state = E;
       else if (~inA && inB)
         next_state = D;
       end
    H: begin
       qA = '0;
       if (~inA && ~inB)
         next_state = B;
       else if (inA && ~inB)
         next_state = F;
       end
  endcase
  end

  assign #1ns present_state = next_state;

endmodule
