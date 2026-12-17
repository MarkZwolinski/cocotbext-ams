* instrument: frequency where a closed-loop response falls to inst_level dB (MHz)
.control
* source loads this file as a new, empty circuit: remove it, so the circuit under test is current again
* (first, so the commands below see the circuit's devices)
remcirc
let instr_f = 1e99
meas ac instr_f when vdb($inst_out)=$inst_level fall=1
let instr_v = instr_f/1e6
* 1e99 marks a measurement that failed: report nan
let instr_ok = 1
if instr_f ge 1e98
  let instr_ok = 0
end
if instr_ok
  echo INSTR $inst_name $&instr_v MHz
else
  echo INSTR $inst_name nan MHz
end
.endc
