* instrument: tracking limit; error = out - (inst_gain*in + inst_offs); the last value of node inst_x
* (the input or the output node) before |error - error(inst_from)| exceeds inst_tol (V)
.control
* source loads this file as a new, empty circuit: remove it, so the circuit under test is current again
* (first, so the commands below see the circuit's devices)
remcirc
let instr_e = v($inst_out) - ($inst_gain*v($inst_in) + $inst_offs)
let instr_e0 = 1e99
meas tran instr_e0 find instr_e at=$inst_from
let instr_d = abs(instr_e - instr_e0)
let instr_t = 1e99
meas tran instr_t when instr_d=$inst_tol rise=1 from=$inst_from
let instr_x = v($inst_x)
let instr_v = 1e99
if instr_t lt 1e98
  meas tran instr_v find instr_x at=instr_t
else
  * the error never left the band: the limit is beyond the sweep; report its last value
  * (as the Python TrackingLimit does).  (meas ... at=1e99 crashes ngspice.)
  let instr_n = length(instr_x) - 1
  let instr_v = instr_x[instr_n]
  echo INSTR_NOTE $inst_name never left the band: last value reported
end
* 1e99 marks a measurement that failed: report nan
let instr_ok = 1
if instr_e0 ge 1e98
  let instr_ok = 0
end
if instr_v ge 1e98
  let instr_ok = 0
end
if instr_ok
  echo INSTR $inst_name $&instr_v V
else
  echo INSTR $inst_name nan V
end
.endc
