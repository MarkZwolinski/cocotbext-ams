* open loop, DC: the input common-mode range from saturation
* The follower XSAT's input source is stepped from Vcm outward; each end is the last input at which
* every amplifier MOSFET (M1-M7) is saturated.  Needs no analysis before it.
* Sourced with $idir set to the instruments/spice folder.
.control
* source loads this file as a new, empty circuit: remove it first (see instruments/spice/README.md)
remcirc
set inst_src = v.x1.vin_sat
set inst_devs = ( m.x1.xsat.xm1.msky130_fd_pr__nfet_01v8_lvt m.x1.xsat.xm2.msky130_fd_pr__nfet_01v8_lvt m.x1.xsat.xm3.msky130_fd_pr__pfet_01v8 m.x1.xsat.xm4.msky130_fd_pr__pfet_01v8 m.x1.xsat.xm5.msky130_fd_pr__nfet_01v8 m.x1.xsat.xm6.msky130_fd_pr__nfet_01v8 m.x1.xsat.xm7.msky130_fd_pr__pfet_01v8 )
set inst_from = 0.9
set inst_step = 0.005
set inst_name = icmr_sat_lo
set inst_to = 0
source $idir/sat_range.sp
set inst_name = icmr_sat_hi
set inst_to = 1.8
source $idir/sat_range.sp
.endc
