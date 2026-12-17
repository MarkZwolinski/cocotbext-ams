* Closed-loop fixture for the DUTh op-amp: one copy per measurement, each with its own
* supply and a 5 pF load (tt, 27 C, VDD 1.8 V, Vcm 0.9 V).
* Inputs driven from cocotb (or by PWL sources in plain_closed_loop.cir):
*   vstep  slew follower input: 0.5 V, 1.0 V at 2 us, 0.5 V at 3 us
*   vset   settling follower input: 0.85 V, 0.95 V at 2 us
*   vrup   ramp 0.9 -> 1.8 V over 10..910 us, 1 V/ms (ICMR top, swing bottom)
*   vrdn   ramp 0.9 -> 0 V over 10..910 us, 1 V/ms (ICMR bottom, swing top)
*   The ramp rate matters: the tail current collapses at low inputs, so a faster ramp
*   gives a narrower ICMR (see README).  1 V/ms is the authors' rate.
* The vdd/vss ports are the bridge's; each copy has its own supply source.
.include duth_opamp.spice
.subckt closed_loop vstep vset vrup vrdn vdd vss
* slew rate: unity follower, stepped
VDD_SR vdd_sr 0 1.8
XSR vdd_sr out_sr out_sr vstep 0 opamp_for_symbol
CL_SR out_sr 0 5p
* settling and overshoot: unity follower, 100 mV step
VDD_ST vdd_st 0 1.8
XST vdd_st out_st out_st vset 0 opamp_for_symbol
CL_ST out_st 0 5p
* gain and THD: inverting, G = -1 (100 kohm), 0.4 V sine at 100 kHz (SPICE source:
* a cocotb-driven staircase would add its own harmonics)
VDD_INV vdd_inv 0 1.8
VCM_INV cm_inv 0 0.9
VSIN vsin 0 sin(0.9 0.4 100k)
RIN_INV vsin inn_inv 100k
RF_INV inn_inv out_inv 100k
XINV vdd_inv out_inv inn_inv cm_inv 0 opamp_for_symbol
CL_INV out_inv 0 5p
* input common-mode range: unity followers on the two ramps
VDD_ICU vdd_icu 0 1.8
XICU vdd_icu out_icu out_icu vrup 0 opamp_for_symbol
CL_ICU out_icu 0 5p
VDD_ICD vdd_icd 0 1.8
XICD vdd_icd out_icd out_icd vrdn 0 opamp_for_symbol
CL_ICD out_icd 0 5p
* output swing: inverting G = -1 stages on the two ramps (out = 1.8 - vin)
VDD_SWH vdd_swh 0 1.8
VCM_SWH cm_swh 0 0.9
RIN_SWH vrdn inn_swh 100k
RF_SWH inn_swh out_swh 100k
XSWH vdd_swh out_swh inn_swh cm_swh 0 opamp_for_symbol
CL_SWH out_swh 0 5p
VDD_SWL vdd_swl 0 1.8
VCM_SWL cm_swl 0 0.9
RIN_SWL vrup inn_swl 100k
RF_SWL inn_swl out_swl 100k
XSWL vdd_swl out_swl inn_swl cm_swl 0 opamp_for_symbol
CL_SWL out_swl 0 5p
* closed-loop bandwidth: unity follower with an AC source
VDD_BW vdd_bw 0 1.8
VIN_BW in_bw 0 dc 0.9 ac 1
XBW vdd_bw out_bw out_bw in_bw 0 opamp_for_symbol
CL_BW out_bw 0 5p
* Verilog-A monitors (transient only), each result on its own node
NSLR out_sr va_slew_rise va_slew_rise_m
.model va_slew_rise_m va_slew a=0.6 b=0.9 rise=1 t_from=2u t_to=2.3u max_step=0.1n
NSLF out_sr va_slew_fall va_slew_fall_m
.model va_slew_fall_m va_slew a=0.9 b=0.6 rise=0 t_from=3u t_to=3.3u max_step=0.1n
NST1 vset out_st va_settle_1pct va_settle_1_m
.model va_settle_1_m va_settling mid=0.9 rise=1 final=0.95 tol=1m t_from=1.9u t_to=2.6u max_step=0.1n
NST2 vset out_st va_settle_01pct va_settle_01_m
.model va_settle_01_m va_settling mid=0.9 rise=1 final=0.95 tol=0.1m t_from=1.9u t_to=2.6u max_step=0.1n
NOS out_st va_overshoot va_overshoot_m
.model va_overshoot_m va_overshoot v_init=0.85 final=0.95 rise=1 t_from=2u t_to=2.6u max_step=0.1n
NGN vsin out_inv va_cl_gain va_gain_m
.model va_gain_m va_gain f0=100k t_from=10u t_to=50u
NTHD out_inv va_thd va_thd_m
.model va_thd_m va_thd f0=100k t_from=10u t_to=50u
NICU vrup out_icu va_icmr_hi va_icmr_hi_m
.model va_icmr_hi_m va_tracking gain=1 offs=0 tol=10m t_from=10u x_out=0
NICD vrdn out_icd va_icmr_lo va_icmr_lo_m
.model va_icmr_lo_m va_tracking gain=1 offs=0 tol=10m t_from=10u x_out=0
NSWH vrdn out_swh va_swing_hi va_swing_hi_m
.model va_swing_hi_m va_tracking gain=-1 offs=1.8 tol=10m t_from=10u x_out=1
NSWL vrup out_swl va_swing_lo va_swing_lo_m
.model va_swing_lo_m va_tracking gain=-1 offs=1.8 tol=10m t_from=10u x_out=1
.ends closed_loop
