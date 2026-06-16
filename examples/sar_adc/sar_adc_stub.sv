// SPDX-License-Identifier: BSD-3-Clause
// Copyright (c) 2026, Matthew Guthaus
// See LICENSE for details.

// Verilog black-box stub for the SAR ADC analog block.
// The bridge reads comp_out from SPICE and Forces it onto this reg.
// ain is analog-only and stays X in the digital domain.

module sar_adc(
    output reg  comp_out,  // comparator result: high when ain > vref
    input  wire ain        // analog input — stays X
);
    initial comp_out = 0;
endmodule
