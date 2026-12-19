#!/usr/bin/env bash
# TC144 extended-calls check. Full output goes to logs; the terminal gets a short summary.
# Usage: scripts/run_tc144.sh [kleis|cargo|tests|all]   (default: all)
set -u
cd "$(dirname "$0")/.."
mkdir -p docs/tc144_logs
L=docs/tc144_logs
rc=0

step() { # name, logfile, command...
  local name=$1 log=$2; shift 2
  if "$@" >"$log" 2>&1; then echo "PASS  $name"; else echo "FAIL  $name  (see $log)"; tail -n 15 "$log"; rc=1; fi
}

run_kleis() {
  # Real gate = `kleis test` (as scripts/check-anka108-gates.py). `kleis check` only parses.
  # Families: *_core (definitions, kleis check), plain (positive), *_false_witnesses (hostile).
  # TC146 signals are gated here too so one command checks every Kleis file of this series.
  for t in anka110_extended_calls_core anka110_extended_calls anka110_extended_calls_false_witnesses \
           anka110_extended_calls_aom_core anka110_extended_calls_aom anka110_extended_calls_aom_false_witnesses \
           anka110_extended_calls_block_core anka110_extended_calls_block anka110_extended_calls_block_false_witnesses \
           anka110_extended_calls_block_threats_core anka110_extended_calls_block_threats anka110_extended_calls_block_threats_false_witnesses \
           anka110_signals_core anka110_signals anka110_signals_false_witnesses; do
    f="theories/$t.kleis"; log="$L/$t.log"
    n=$(grep -c '^example "' "$f")
    kleis test "$f" >"$log" 2>&1; krc=$?
    case "$t" in *_core) core=1 ;; *) core=0 ;; esac
    if [ "$core" -eq 1 ]; then
      # Definitions only: no examples, so parse/type check is the whole check.
      step "kleis check $t" "$log" kleis check "$f"
    elif [[ "$t" == *_false_witnesses ]]; then
      d=$(grep -c 'Assertion disproved by Z3' "$log")
      if [ "$n" -gt 0 ] && [ "$d" -eq "$n" ] && grep -q "0/$n examples passed" "$log" \
         && ! grep -q -E 'Assertion unknown|Assertion failed' "$log"; then
        echo "PASS  kleis test $t ($d/$n disproved)"
      else echo "FAIL  kleis test $t ($d/$n disproved, see $log)"; tail -n 15 "$log"; rc=1; fi
    else
      if [ "$krc" -eq 0 ] && [ "$n" -gt 0 ] && grep -q "$n examples passed" "$log"; then
        echo "PASS  kleis test $t ($n positive witnesses)"
      else echo "FAIL  kleis test $t (see $log)"; tail -n 15 "$log"; rc=1; fi
    fi
  done
}

run_cargo() {
  step "cargo build"      "$L/cargo_build.log" cargo build --release
  step "cargo test (aom)" "$L/cargo_aom.log"   cargo test aom
}

run_tests() {
  step "python TC144 tests" "$L/py_tc144.log" python3 scripts/test_anka110_extended_calls.py -v
  grep -E "^(test_|Ran |OK|FAILED)" "$L/py_tc144.log" | tail -n 12
}

case "${1:-all}" in
  kleis) run_kleis ;;
  cargo) run_cargo ;;
  tests) run_tests ;;
  all)   run_kleis; run_cargo; run_tests ;;
  *) echo "usage: $0 [kleis|cargo|tests|all]"; exit 2 ;;
esac
exit $rc
