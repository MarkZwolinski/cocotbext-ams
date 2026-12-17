* instrument: total harmonic distortion of out at inst_f0, harmonics 2..inst_nh (%)
* (DFT over [inst_from, inst_to]; choose a whole number of periods)
.control
* source loads this file as a new, empty circuit: remove it, so the circuit under test is current again
* (first, so the commands below see the circuit's devices)
remcirc
set instr_plot = $curplot
linearize v($inst_out)
let instr_w = 2*pi*$inst_f0*time
* Hann window: zero value and slope at both ends, so the DC level gives no edge error;
* over whole periods it leaks nothing into the harmonics
let instr_m = ((time ge $inst_from) and (time le $inst_to))*(1 - cos(2*pi*(time - $inst_from)/($inst_to - $inst_from)))
let instr_c = mean(instr_m*v($inst_out)*cos(instr_w))
let instr_s = mean(instr_m*v($inst_out)*sin(instr_w))
let instr_h1 = instr_c^2 + instr_s^2
let instr_hs = 0
let instr_k = 2
while instr_k le $inst_nh
  let instr_c = mean(instr_m*v($inst_out)*cos(instr_k*instr_w))
  let instr_s = mean(instr_m*v($inst_out)*sin(instr_k*instr_w))
  let instr_hs = instr_hs + instr_c^2 + instr_s^2
  let instr_k = instr_k + 1
end
let instr_v = 100*sqrt(instr_hs/instr_h1)
echo INSTR $inst_name $&instr_v %
setplot $instr_plot
.endc
