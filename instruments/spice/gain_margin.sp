* instrument: gain margin, minus the gain where the phase falls through -180 deg (dB)
.control
* source loads this file as a new, empty circuit: remove it, so the circuit under test is current again
* (first, so the commands below see the circuit's devices)
remcirc
let instr_ph = 180/pi*cph(v($inst_out))
let instr_g = 1e99
meas ac instr_g find vdb($inst_out) when instr_ph=-180 fall=1
let instr_v = -instr_g
* 1e99 marks a measurement that failed: report nan
let instr_ok = 1
if instr_g ge 1e98
  let instr_ok = 0
end
if instr_ok
  echo INSTR $inst_name $&instr_v dB
else
  echo INSTR $inst_name nan dB
end
.endc
