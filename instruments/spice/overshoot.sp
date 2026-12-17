* instrument: overshoot after a step, as a percentage of the step inst_initial -> inst_final (%)
.control
* source loads this file as a new, empty circuit: remove it, so the circuit under test is current again
* (first, so the commands below see the circuit's devices)
remcirc
let instr_pk = 1e99
if $inst_final gt $inst_initial
  meas tran instr_pk max v($inst_out) from=$inst_step
else
  meas tran instr_pk min v($inst_out) from=$inst_step
end
let instr_v = 100*(instr_pk - $inst_final)/($inst_final - $inst_initial)
* 1e99 marks a measurement that failed: report nan
let instr_ok = 1
if instr_pk ge 1e98
  let instr_ok = 0
end
if instr_ok
  echo INSTR $inst_name $&instr_v %
else
  echo INSTR $inst_name nan %
end
.endc
