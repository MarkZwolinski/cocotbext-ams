* open loop, transient: the Verilog-A results
* Sourced after the tran analysis, with $idir set to the instruments/spice folder.
.control
* source loads this file as a new, empty circuit: remove it first (see instruments/spice/README.md)
remcirc
set inst_name = va_offset
set inst_node = x1.va_offset_uv
set inst_unit = uV
source $idir/va_result.sp
set inst_name = va_supply_current
set inst_node = x1.va_idd_ua
set inst_unit = uA
source $idir/va_result.sp
.endc
