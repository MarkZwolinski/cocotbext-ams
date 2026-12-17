* open loop, operating point: gate, supply current, offset
* Sourced after the op analysis, with $idir set to the instruments/spice folder.
.control
* source loads this file as a new, empty circuit: remove it first (see instruments/spice/README.md)
remcirc
set inst_name = op_gate
set inst_devs = ( m.x1.xdm.xm1.msky130_fd_pr__nfet_01v8_lvt m.x1.xdm.xm2.msky130_fd_pr__nfet_01v8_lvt m.x1.xdm.xm3.msky130_fd_pr__pfet_01v8 m.x1.xdm.xm4.msky130_fd_pr__pfet_01v8 m.x1.xdm.xm5.msky130_fd_pr__nfet_01v8 m.x1.xdm.xm6.msky130_fd_pr__nfet_01v8 m.x1.xdm.xm7.msky130_fd_pr__pfet_01v8 )
set inst_node = x1.out_dm
set inst_vmin = 0.895
set inst_vmax = 0.905
source $idir/opgate.sp
set inst_name = supply_current
set inst_src = v.x1.vdd_fol
source $idir/supply_current.sp
set inst_name = offset
set inst_out = x1.out_fol
set inst_in = x1.inp_fol
source $idir/offset.sp
.endc
