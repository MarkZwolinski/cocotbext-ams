* instrument: output minus input at the operating point (uV)
.control
* source loads this file as a new, empty circuit: remove it, so the circuit under test is current again
* (first, so the commands below see the circuit's devices)
remcirc
let instr_v = 1e6*(v($inst_out)-v($inst_in))
echo INSTR $inst_name $&instr_v uV
.endc
