* instrument: gain-bandwidth product A0 x f(-3 dB) (MHz)
.control
* source loads this file as a new, empty circuit: remove it, so the circuit under test is current again
* (first, so the commands below see the circuit's devices)
remcirc
let instr_a0 = 1e99
let instr_f3 = 1e99
meas ac instr_a0 find vdb($inst_out) at=$inst_f0
meas ac instr_f3 when vdb($inst_out)='instr_a0-3' fall=1
let instr_v = exp(instr_a0/20*ln(10))*instr_f3/1e6
* 1e99 marks a measurement that failed: report nan
let instr_ok = 1
if instr_a0 ge 1e98
  let instr_ok = 0
end
if instr_f3 ge 1e98
  let instr_ok = 0
end
if instr_ok
  echo INSTR $inst_name $&instr_v MHz
else
  echo INSTR $inst_name nan MHz
end
.endc
