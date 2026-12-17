* open loop, AC: gain, UGF, GBW, margins, CMRR, PSRR
* Sourced after the ac analysis, with $idir set to the instruments/spice folder.
.control
* source loads this file as a new, empty circuit: remove it first (see instruments/spice/README.md)
remcirc
set inst_f0 = 1
set inst_out = x1.out_dm
set inst_name = dc_gain
source $idir/dc_gain.sp
set inst_name = ugf
source $idir/ugf.sp
set inst_name = gbw
source $idir/gbw.sp
set inst_name = phase_margin
source $idir/phase_margin.sp
set inst_name = gain_margin
source $idir/gain_margin.sp
set inst_name = cmrr
set inst_ref = x1.out_cm
source $idir/rejection.sp
set inst_name = psrr_p
set inst_ref = x1.out_psp
source $idir/rejection.sp
set inst_name = psrr_n
set inst_ref = x1.out_psn
source $idir/rejection.sp
.endc
