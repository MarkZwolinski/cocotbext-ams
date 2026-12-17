#!/usr/bin/env bash
# Run the SystemVerilog PLL under Verilator, then Icarus; logs run_<sim>.log; VCDs kept per simulator.
cd "$(dirname "$0")"
# Uses the repository's .venv if there is one; ngspice, openvaf-r, verilator and iverilog must be on PATH
[ -d ../../../.venv/bin ] && export PATH="$(cd ../../../.venv/bin && pwd):$PATH"
for sim in verilator icarus; do
  rm -rf sim_build results.xml
  SECONDS=0; timeout 1800 make SIM=$sim > run_$sim.log 2>&1; rc=$?
  echo "== $sim: make rc $rc after ${SECONDS}s"
  grep -E "rising edges|TESTS=|rror" run_$sim.log | cut -c1-160
  for v in pll_analog.vcd pll_top.vcd; do [ -f $v ] && mv $v ${v%.vcd}_$sim.vcd; done
done
