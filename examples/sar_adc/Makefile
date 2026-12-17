TOPLEVEL_LANG = verilog
VERILOG_SOURCES = $(PWD)/sar_adc_stub.sv $(PWD)/tb_sar_adc.sv
TOPLEVEL = tb_sar_adc
MODULE = test_sar_adc

# Use Verilator by default (EXTRA_ARGS --trace is a Verilator option; Icarus rejects it)
SIM ?= verilator
EXTRA_ARGS += --trace

include $(shell cocotb-config --makefiles)/Makefile.sim
