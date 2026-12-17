* instrument: closed-loop gain, the ratio of the fundamentals of out and in at inst_f0 (signed, V/V)
* (DFT over [inst_from, inst_to]; choose a whole number of periods)
.control
* source loads this file as a new, empty circuit: remove it, so the circuit under test is current again
* (first, so the commands below see the circuit's devices)
remcirc
set instr_plot = $curplot
linearize v($inst_out) v($inst_in)
let instr_w = 2*pi*$inst_f0*time
* Hann window: zero value and slope at both ends, so the DC level gives no edge error;
* over whole periods it leaks nothing into the harmonics
let instr_m = ((time ge $inst_from) and (time le $inst_to))*(1 - cos(2*pi*(time - $inst_from)/($inst_to - $inst_from)))
let instr_oc = mean(instr_m*v($inst_out)*cos(instr_w))
let instr_os = mean(instr_m*v($inst_out)*sin(instr_w))
let instr_ic = mean(instr_m*v($inst_in)*cos(instr_w))
let instr_is = mean(instr_m*v($inst_in)*sin(instr_w))
let instr_v = (instr_oc*instr_ic + instr_os*instr_is)/(instr_ic^2 + instr_is^2)
echo INSTR $inst_name $&instr_v V/V
setplot $instr_plot
.endc
