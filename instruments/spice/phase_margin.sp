* instrument: phase margin, 180 + phase at the unity-gain frequency (deg)
.control
* source loads this file as a new, empty circuit: remove it, so the circuit under test is current again
* (first, so the commands below see the circuit's devices)
remcirc
let instr_ph = 180/pi*cph(v($inst_out))
let instr_p = 1e99
meas ac instr_p find instr_ph when vdb($inst_out)=0 fall=1
let instr_v = 180 + instr_p
* 1e99 marks a measurement that failed: report nan
let instr_ok = 1
if instr_p ge 1e98
  let instr_ok = 0
end
if instr_ok
  echo INSTR $inst_name $&instr_v deg
else
  echo INSTR $inst_name nan deg
end
.endc
