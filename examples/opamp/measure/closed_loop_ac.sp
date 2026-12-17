* closed loop, AC: closed-loop bandwidth
* Sourced after the ac analysis, with $idir set to the instruments/spice folder.
.control
* source loads this file as a new, empty circuit: remove it first (see instruments/spice/README.md)
remcirc
set inst_name = cl_bandwidth
set inst_out = x1.out_bw
set inst_level = -3
source $idir/cl_bandwidth.sp
.endc
