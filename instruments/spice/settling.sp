* instrument: settling time to within inst_tol of inst_final after a step at inst_step (ns)
.control
* source loads this file as a new, empty circuit: remove it, so the circuit under test is current again
* (first, so the commands below see the circuit's devices)
remcirc
let instr_hi = $inst_step
let instr_lo = $inst_step
* the band edges as vectors ('$inst_final-$inst_tol' would read a variable named "inst_final-")
let instr_up = $inst_final + $inst_tol
let instr_dn = $inst_final - $inst_tol
meas tran instr_hi when v($inst_out)='instr_up' cross=last from=$inst_step
meas tran instr_lo when v($inst_out)='instr_dn' cross=last from=$inst_step
if instr_lo gt instr_hi
  let instr_v = 1e9*(instr_lo - $inst_step)
else
  let instr_v = 1e9*(instr_hi - $inst_step)
end
* a monotonic step crosses only one band edge, so one failed meas is normal (it keeps
* the step time); if neither edge was crossed the output never entered the band: nan
let instr_ok = 1
if (instr_hi eq $inst_step) and (instr_lo eq $inst_step)
  let instr_ok = 0
end
if instr_ok
  echo INSTR $inst_name $&instr_v ns
else
  echo INSTR $inst_name nan ns
end
.endc
