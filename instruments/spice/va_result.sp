* reader: prints the last value of a Verilog-A instrument's result node, at the end of a transient
.control
* source loads this file as a new, empty circuit: remove it, so the circuit under test is current again
* (first, so the commands below see the circuit's devices)
remcirc
let instr_n = length(time) - 1
let instr_r = v($inst_node)
let instr_v = instr_r[instr_n]
echo INSTR $inst_name $&instr_v $inst_unit
.endc
