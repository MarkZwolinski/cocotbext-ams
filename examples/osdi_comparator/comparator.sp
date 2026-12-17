* Comparator built from a Verilog-A model (cmp.va -> cmp.osdi via OpenVAF).
*
* Port order follows the cocotbext-ams generator: output pins, then analog inputs, then vdd/vss.
* Ports: comp_out ain vref vdd vss
*
* The OSDI library must be loaded before the circuit: .spiceinit in this folder runs "osdi cmp.osdi"
* when libngspice starts. Without it, ngspice does not know the model type vcmp and the circuit fails to load.

.subckt comparator comp_out ain vref vdd vss
.model cmpmod vcmp gain=100
Ncmp ain vref comp_out vdd vss cmpmod
* DC path and cap, as in the sar_adc example
r_load comp_out vss 1Meg
c_load comp_out vss 10f
.ends comparator
