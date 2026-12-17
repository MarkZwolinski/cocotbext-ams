#!/bin/bash
# Run both op-amp tests under Verilator and under Icarus; one log per run (run_<test>_<sim>.log).
# Needs the cocotbext-ams venv active and PDK_ROOT set (default ~/pdk).
cd "$(dirname "$0")"
export PDK_ROOT=${PDK_ROOT:-$HOME/pdk}
rc=0
for sim in verilator icarus; do
  for t in open_loop closed_loop; do
    rm -rf sim_build results.xml
    make MODULE=test_$t SIM=$sim > run_${t}_${sim}.log 2>&1
    r=$(grep -o "TESTS=[0-9]* PASS=[0-9]* FAIL=[0-9]*" run_${t}_${sim}.log | tail -1)
    echo "$t $sim: ${r:-no result (see run_${t}_${sim}.log)}"
    case "$r" in *FAIL=0) ;; *) rc=1 ;; esac
  done
done
rm -rf sim_build results.xml
exit $rc
