* instrument: slew rate between the first crossings of inst_a then inst_b after inst_from (V/us)
.control
* source loads this file as a new, empty circuit: remove it, so the circuit under test is current again
* (first, so the commands below see the circuit's devices)
remcirc
let instr_ta = 1e99
let instr_tb = 1e99
meas tran instr_ta when v($inst_out)=$inst_a $inst_edge=1 from=$inst_from
meas tran instr_tb when v($inst_out)=$inst_b $inst_edge=1 from=$inst_from
let instr_v = abs($inst_b - $inst_a)/(instr_tb - instr_ta)/1e6
* 1e99 marks a measurement that failed: report nan
let instr_ok = 1
if instr_ta ge 1e98
  let instr_ok = 0
end
if instr_tb ge 1e98
  let instr_ok = 0
end
if instr_ok
  echo INSTR $inst_name $&instr_v V/us
else
  echo INSTR $inst_name nan V/us
end
.endc
