* instrument: operating-point gate (failures = devices not saturated + node outside window)
.control
* source loads this file as a new, empty circuit: remove it, so the circuit under test is current again
* (first, so the commands below see the circuit's devices)
remcirc
let instr_fail = 0
foreach instr_d $inst_devs
  * a device that cannot be read counts as a failure (vds 0, vdsat 1)
  let instr_vds = 0
  let instr_vdsat = 1
  let instr_vds = abs(@{$instr_d}[vds])
  let instr_vdsat = abs(@{$instr_d}[vdsat])
  if instr_vds le instr_vdsat
    let instr_fail = instr_fail + 1
    echo INSTR_NOTE $inst_name not saturated: $instr_d
  end
end
let instr_v = v($inst_node)
if (instr_v lt $inst_vmin) or (instr_v gt $inst_vmax)
  let instr_fail = instr_fail + 1
  echo INSTR_NOTE $inst_name $inst_node outside window
end
echo INSTR $inst_name $&instr_fail failures
.endc
