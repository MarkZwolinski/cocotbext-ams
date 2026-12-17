# PLL example, SystemVerilog digital part: make (Verilator) or make SIM=icarus
TOPLEVEL_LANG = verilog
# pll_top.sv first: its `timescale must reach phase_detector.sv and counter.sv (they have none; under
# Icarus a file without one gets 1 s precision and "#1ns" rounds to 0)
VERILOG_SOURCES = $(PWD)/pll_top.sv $(PWD)/phase_detector.sv $(PWD)/counter.sv $(PWD)/pll_analog_stub.sv
TOPLEVEL = pll_top
MODULE = test_pll_ams

SIM ?= verilator
# --timing for the # delays (ref_clk, phase_detector's assign #1ns)
ifeq ($(SIM),verilator)
EXTRA_ARGS += --trace --timing -Wno-fatal
endif

OPENVAF ?= openvaf-r
CUSTOM_SIM_DEPS += lpf.osdi vco.osdi

include $(shell cocotb-config --makefiles)/Makefile.sim

# After the include, so these are not make's default target
%.osdi: %.va
	$(OPENVAF) $< -o $@
