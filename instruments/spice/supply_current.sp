* instrument: current delivered by a supply source at the operating point (uA)
.control
* source loads this file as a new, empty circuit: remove it, so the circuit under test is current again
* (first, so the commands below see the circuit's devices)
remcirc
let instr_v = -1e6*i($inst_src)
echo INSTR $inst_name $&instr_v uA
.endc
