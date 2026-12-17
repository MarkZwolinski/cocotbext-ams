* Open-loop fixture for the DUTh op-amp: one copy of the op-amp per measurement,
* each with its own supply sources and a 5 pF load (tt, 27 C, VDD 1.8 V, Vcm 0.9 V).
* The vdd/vss ports are the bridge's; the copies use their own sources so that
* each supply current and each supply's AC source is separate.
*
* Open-loop copies use the authors' method: Lfb (1 MH) closes the loop at DC so the
* operating point is right, and opens it for AC; Cfb (10 F) grounds the inverting
* input for AC.
.include duth_opamp.spice
.subckt open_loop vdd vss
* differential gain: AC on the non-inverting input
VDD_DM vdd_dm 0 1.8
XDM vdd_dm out_dm inn_dm inp_dm 0 opamp_for_symbol
CL_DM out_dm 0 5p
LFB_DM out_dm inn_dm 1e6
CFB_DM inn_dm 0 10
VIP_DM inp_dm 0 dc 0.9 ac 1
* common-mode gain: both inputs ride on the AC source cm
VDD_CM vdd_cm 0 1.8
XCM vdd_cm out_cm inn_cm inp_cm 0 opamp_for_symbol
CL_CM out_cm 0 5p
LFB_CM out_cm inn_cm 1e6
CFB_CM inn_cm cm 10
VCMS cm 0 dc 0 ac 1
VIP_CM inp_cm cm dc 0.9
* positive supply rejection: AC on VDD
VDD_PSP vdd_psp 0 dc 1.8 ac 1
XPSP vdd_psp out_psp inn_psp inp_psp 0 opamp_for_symbol
CL_PSP out_psp 0 5p
LFB_PSP out_psp inn_psp 1e6
CFB_PSP inn_psp 0 10
VIP_PSP inp_psp 0 0.9
* negative supply rejection: AC on VSS
VDD_PSN vdd_psn 0 1.8
VSS_PSN vss_psn 0 dc 0 ac 1
XPSN vdd_psn out_psn inn_psn inp_psn vss_psn opamp_for_symbol
CL_PSN out_psn 0 5p
LFB_PSN out_psn inn_psn 1e6
CFB_PSN inn_psn 0 10
VIP_PSN inp_psn 0 0.9
* unity follower: supply current and systematic offset
VDD_FOL vdd_fol_s 0 1.8
NIDD_FOL vdd_fol_s vdd_fol va_idd_ua va_current_m
XFOL vdd_fol out_fol out_fol inp_fol 0 opamp_for_symbol
CL_FOL out_fol 0 5p
VIP_FOL inp_fol 0 0.9
* Verilog-A monitors (transient only): the follower's offset, averaged
NAVG_OFS out_fol inp_fol va_offset_uv va_average_m
.model va_average_m va_average scale=1e6 t_from=0.5u t_to=1.5u
* ... and its supply current (uA)
.model va_current_m va_current scale=1e6 t_from=0.5u t_to=1.5u
* unity follower driven by a DC source: the ICMR from saturation (DC sweeps of VIN_SAT)
VDD_SAT vdd_sat 0 1.8
XSAT vdd_sat out_sat out_sat in_sat 0 opamp_for_symbol
CL_SAT out_sat 0 5p
VIN_SAT in_sat 0 0.9
.ends open_loop
