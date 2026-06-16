// SPDX-License-Identifier: BSD-3-Clause
// Copyright (c) 2026, Matthew Guthaus
// See LICENSE for details.

// Testbench top for SAR ADC mixed-signal co-simulation example.

`timescale 1ns/1ps

module tb_sar_adc;
    wire comp_out;
    wire ain;

    sar_adc dut (
        .comp_out(comp_out),
        .ain(ain)
    );

    // Dump waveforms
    initial begin
        $dumpfile("tb_sar_adc.vcd");
        $dumpvars(0, tb_sar_adc);
    end
endmodule
