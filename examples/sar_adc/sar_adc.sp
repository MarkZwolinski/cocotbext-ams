* SAR ADC — behavioral comparator for mixed-signal co-simulation
*
* Port order matches cocotbext-ams generator convention:
*   output pins first, then analog inputs, then vdd/vss
*
* Ports: comp_out ain vref vdd vss
*
* Digital side reads:   comp_out (high when ain > vref)
* Analog inputs:        ain  — voltage to convert (set at startup)
*                       vref — DAC reference (updated each SAR step via set_analog_input)

.subckt sar_adc comp_out ain vref vdd vss

* Comparator: output high when ain > vref
* tanh with gain=100 gives ~30 mV transition band for numerical stability
e_comp comp_out vss vol='v(vdd) * (tanh((v(ain) - v(vref)) * 100) / 2 + 0.5)'

* DC path and cap prevent singular-matrix at startup
r_comp_load comp_out vss 1Meg
c_comp comp_out vss 10f

.ends sar_adc
