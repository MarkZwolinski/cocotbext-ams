* closed loop, transient: the Verilog-A results, then slew, settling, overshoot, gain, THD, ICMR, swing
* Sourced after the tran analysis, with $idir set to the instruments/spice folder.
.control
* source loads this file as a new, empty circuit: remove it first (see instruments/spice/README.md)
remcirc
set inst_name = va_slew_rise
set inst_node = x1.va_slew_rise
set inst_unit = V/us
source $idir/va_result.sp
set inst_name = va_slew_fall
set inst_node = x1.va_slew_fall
set inst_unit = V/us
source $idir/va_result.sp
set inst_name = va_settle_1pct
set inst_node = x1.va_settle_1pct
set inst_unit = ns
source $idir/va_result.sp
set inst_name = va_settle_01pct
set inst_node = x1.va_settle_01pct
set inst_unit = ns
source $idir/va_result.sp
set inst_name = va_overshoot
set inst_node = x1.va_overshoot
set inst_unit = %
source $idir/va_result.sp
set inst_name = va_cl_gain
set inst_node = x1.va_cl_gain
set inst_unit = V/V
source $idir/va_result.sp
set inst_name = va_thd
set inst_node = x1.va_thd
set inst_unit = %
source $idir/va_result.sp
set inst_name = va_icmr_hi
set inst_node = x1.va_icmr_hi
set inst_unit = V
source $idir/va_result.sp
set inst_name = va_icmr_lo
set inst_node = x1.va_icmr_lo
set inst_unit = V
source $idir/va_result.sp
set inst_name = va_swing_hi
set inst_node = x1.va_swing_hi
set inst_unit = V
source $idir/va_result.sp
set inst_name = va_swing_lo
set inst_node = x1.va_swing_lo
set inst_unit = V
source $idir/va_result.sp
* SPICE-fragment results on the same transient
set inst_out = x1.out_sr
set inst_from = 1.9u
set inst_name = slew_rise
set inst_a = 0.6
set inst_b = 0.9
set inst_edge = rise
source $idir/slew.sp
set inst_name = slew_fall
set inst_from = 2.9u
set inst_a = 0.9
set inst_b = 0.6
set inst_edge = fall
source $idir/slew.sp
set inst_out = x1.out_st
* the step time ($inst_step) is set by the caller: 2u from cocotb, 2.0005u for the PWL edge
set inst_final = 0.95
set inst_name = settle_1pct
set inst_tol = 1m
source $idir/settling.sp
set inst_name = settle_01pct
set inst_tol = 0.1m
source $idir/settling.sp
set inst_name = overshoot
set inst_initial = 0.85
source $idir/overshoot.sp
set inst_out = x1.out_inv
set inst_in = x1.vsin
set inst_f0 = 100k
set inst_from = 10u
set inst_to = 50u
set inst_name = cl_gain
source $idir/cl_gain.sp
set inst_name = thd
set inst_nh = 5
source $idir/thd.sp
set inst_tol = 10m
set inst_from = 10u
set inst_gain = 1
set inst_offs = 0
set inst_name = icmr_hi
set inst_out = x1.out_icu
set inst_in = vrup
set inst_x = vrup
source $idir/tracking.sp
set inst_name = icmr_lo
set inst_out = x1.out_icd
set inst_in = vrdn
set inst_x = vrdn
source $idir/tracking.sp
set inst_gain = -1
set inst_offs = 1.8
set inst_name = swing_hi
set inst_out = x1.out_swh
set inst_in = vrdn
set inst_x = x1.out_swh
source $idir/tracking.sp
set inst_name = swing_lo
set inst_out = x1.out_swl
set inst_in = vrup
set inst_x = x1.out_swl
source $idir/tracking.sp
.endc
