* The PLL's analogue part from pll.va: loop filters L0, L1 (lpf.va) and VCO V0 (vco.va), Verilog-A via OSDI.
* D0 and D1 (dac.va) are the bridge's EXTERNAL sources on up_d and down_d (0 V / VDD = 5 V).
* Port order follows the cocotbext-ams generator: digital inputs, digital outputs, analog inputs, vdd, vss.
* lpf.osdi and vco.osdi are loaded by .spiceinit.
.subckt pll_analog up_d down_d vco_out vdd vss
.model lpf50 lpf T=50e-6
NL0 up up_d lpf50
NL1 down down_d lpf50
.model vcomod vco gain=1e5 fnom=8e5 vc=2.5
NV0 down up vco_out vcomod
.ends pll_analog
