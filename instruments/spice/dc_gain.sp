* instrument: low-frequency gain |H(f0)| (dB)
.control
* source loads this file as a new, empty circuit: remove it, so the circuit under test is current again
* (first, so the commands below see the circuit's devices)
remcirc
let instr_v = 1e99
meas ac instr_v find vdb($inst_out) at=$inst_f0
* 1e99 marks a measurement that failed: report nan
let instr_ok = 1
if instr_v ge 1e98
  let instr_ok = 0
end
if instr_ok
  echo INSTR $inst_name $&instr_v dB
else
  echo INSTR $inst_name nan dB
end
.endc
