* instrument: rejection ratio |H_out / H_ref| at f0 (dB): CMRR with ref = the common-mode response, PSRR with ref = a supply response
.control
* source loads this file as a new, empty circuit: remove it, so the circuit under test is current again
* (first, so the commands below see the circuit's devices)
remcirc
let instr_a = 1e99
let instr_b = 1e99
meas ac instr_a find vdb($inst_out) at=$inst_f0
meas ac instr_b find vdb($inst_ref) at=$inst_f0
let instr_v = instr_a - instr_b
* 1e99 marks a measurement that failed: report nan
let instr_ok = 1
if instr_a ge 1e98
  let instr_ok = 0
end
if instr_b ge 1e98
  let instr_ok = 0
end
if instr_ok
  echo INSTR $inst_name $&instr_v dB
else
  echo INSTR $inst_name nan dB
end
.endc
