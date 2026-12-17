# PLL example, VHDL digital part: make (GHDL)
TOPLEVEL_LANG = vhdl
VHDL_SOURCES = $(PWD)/phase_detector.vhd $(PWD)/counter.vhd $(PWD)/pll_analog_stub.vhd $(PWD)/pll_top.vhd
TOPLEVEL = pll_top
MODULE = test_pll_ams

SIM ?= ghdl
GHDL_ARGS += --std=08
SIM_ARGS += --vcd=pll_top.vcd

OPENVAF ?= openvaf-r
CUSTOM_SIM_DEPS += lpf.osdi vco.osdi

include $(shell cocotb-config --makefiles)/Makefile.sim

# After the include, so these are not make's default target
%.osdi: %.va
	$(OPENVAF) $< -o $@
