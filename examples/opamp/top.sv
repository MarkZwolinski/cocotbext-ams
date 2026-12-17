// No digital pins: the op-amp is purely analogue; cocotb only orchestrates.
// One public signal so Verilator keeps the (otherwise empty) top module.
module top;
  logic alive /*verilator public*/ = 1'b1;
endmodule
