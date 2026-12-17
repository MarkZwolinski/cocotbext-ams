# DUTh op-amp: open- and closed-loop measurements under cocotb + ngspice.
#   make MODULE=test_open_loop            (Verilator, the default)
#   make MODULE=test_closed_loop SIM=icarus
# One test per run: each starts its own ngspice instance.  run_all.sh runs both, under both simulators.
TOPLEVEL_LANG = verilog
VERILOG_SOURCES = $(PWD)/top.sv
TOPLEVEL = top
MODULE ?= test_open_loop
SIM ?= verilator

# The Verilog-A instruments: compiled before the simulation, loaded by .spiceinit
OPENVAF ?= openvaf-r
VA_DIR := $(abspath $(PWD)/../../instruments/va)
VA := va_average va_current va_slew va_settling va_overshoot va_gain va_thd va_tracking
OSDI := $(addprefix $(VA_DIR)/build/,$(addsuffix .osdi,$(VA)))
CUSTOM_SIM_DEPS += $(OSDI) $(PWD)/duth_opamp.spice

include $(shell cocotb-config --makefiles)/Makefile.sim

# After the include, so this is not make's default target
$(VA_DIR)/build/%.osdi: $(VA_DIR)/%.va $(VA_DIR)/hold.vams
	mkdir -p $(VA_DIR)/build
	cd $(VA_DIR) && $(OPENVAF) $*.va -o build/$*.osdi

# The op-amp netlist is fetched, not redistributed (see get_opamp.sh)
$(PWD)/duth_opamp.spice:
	./get_opamp.sh
