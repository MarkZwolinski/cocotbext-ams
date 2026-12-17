#!/usr/bin/env bash
# Run the PLL example under Verilator, Icarus and GHDL (VHDL); logs run_<sim>.log; VCDs kept per simulator.
cd "$(dirname "$0")"
export PATH=$HOME/Projects/cocotbext-ams/.venv/bin:/opt/eda/current/bin:$PATH
for sim in ${SIMS:-verilator icarus ghdl}; do
  rm -rf sim_build results.xml
  SECONDS=0; timeout 1800 make SIM=$sim > run_$sim.log 2>&1; rc=$?
  echo "== $sim: make rc $rc after ${SECONDS}s"
  grep -E "rising edges|TESTS=|rror" run_$sim.log | cut -c1-160
  for v in pll_analog.vcd pll_top.vcd; do [ -f $v ] && mv $v ${v%.vcd}_$sim.vcd; done
done
