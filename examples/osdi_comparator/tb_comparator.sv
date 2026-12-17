// Testbench top for the OSDI comparator example.
`timescale 1ns/1ps
module tb_comparator;
    wire comp_out;
    wire ain;
    comparator dut (.comp_out(comp_out), .ain(ain));
    initial begin
        $dumpfile("tb_comparator.vcd");
        $dumpvars(0, tb_comparator);
    end
endmodule
