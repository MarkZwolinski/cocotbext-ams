* closed loop, operating point: gate on the bandwidth follower
* Sourced after the op analysis, with $idir set to the instruments/spice folder.
.control
* source loads this file as a new, empty circuit: remove it first (see instruments/spice/README.md)
remcirc
set inst_name = op_gate
set inst_devs = ( m.x1.xbw.xm1.msky130_fd_pr__nfet_01v8_lvt m.x1.xbw.xm2.msky130_fd_pr__nfet_01v8_lvt m.x1.xbw.xm3.msky130_fd_pr__pfet_01v8 m.x1.xbw.xm4.msky130_fd_pr__pfet_01v8 m.x1.xbw.xm5.msky130_fd_pr__nfet_01v8 m.x1.xbw.xm6.msky130_fd_pr__nfet_01v8 m.x1.xbw.xm7.msky130_fd_pr__pfet_01v8 )
set inst_node = x1.out_bw
set inst_vmin = 0.895
set inst_vmax = 0.905
source $idir/opgate.sp
.endc
