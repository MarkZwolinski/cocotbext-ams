TOPLEVEL_LANG = verilog
VERILOG_SOURCES = $(PWD)/comparator_stub.sv $(PWD)/tb_comparator.sv
TOPLEVEL = tb_comparator
MODULE = test_comparator

# Verilator by default (EXTRA_ARGS --trace is a Verilator option)
SIM ?= verilator
EXTRA_ARGS += --trace

# Compile the Verilog-A comparator before the simulation runs (.spiceinit loads it)
OPENVAF ?= openvaf-r
CUSTOM_SIM_DEPS += cmp.osdi

include $(shell cocotb-config --makefiles)/Makefile.sim

# After the include, so this is not make's default target
cmp.osdi: cmp.va
	$(OPENVAF) cmp.va -o cmp.osdi
