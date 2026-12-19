#!/usr/bin/env bash
# TC144 / AOM v5 verification. Full logs go to docs/tc144_logs/; the report is short.
# Usage: scripts/verify_tc144_aom.sh [rust|python|theory|all]   (default: all)
# Output: tc144_aom_report.txt in the repo root (paste that back).
set -u
cd "$(dirname "$0")/.."
L=docs/tc144_logs
OUT=tc144_aom_report.txt
mkdir -p "$L"
: > "$OUT"
rc=0

say() { echo "$*" | tee -a "$OUT"; }

run_rust() {
  # One cargo run per filter so a failure in one group does not hide the others.
  for f in aom_tests ankald_tests pointer_frames; do
    log="$L/rust_$f.log"
    cargo test --release "anka64::$f" >"$log" 2>&1
    # The crate has a second, empty test binary; report the line that ran tests.
    res=$(grep -E "^test result" "$log" | grep -v " 0 passed; 0 failed" | head -n 1)
    [ -z "$res" ] && res="NO TESTS RAN"
    if grep -q -E "^test .* FAILED" "$log" || [ "$res" = "NO TESTS RAN" ] || ! echo "$res" | grep -q "test result: ok"; then
      say "FAIL  rust $f :: $res"; rc=1
      grep -E "^test .* FAILED" "$log" | sed 's/^/        /' | tee -a "$OUT"
      # First panic message per failing test (short).
      grep -E -A1 "panicked at" "$log" | grep -v -E "^--$|RUST_BACKTRACE" | cut -c1-200 \
        | sed 's/^/        /' | head -n 40 | tee -a "$OUT"
    else
      say "PASS  rust $f :: $res"
    fi
  done
}

run_python() {
  for t in test_anka110_extended_calls test_anka110_compact_regressions test_anka110_compact_runtime \
           test_anka110_main_entry test_anka110_nano_adapters test_anka110_structures_compiler; do
    log="$L/py_$t.log"
    (cd scripts && python3 -m unittest "$t" -v) >"$log" 2>&1
    last=$(grep -E "^(OK|FAILED)" "$log" | tail -n 1)
    ran=$(grep -E "^Ran " "$log" | tail -n 1)
    if [ "${last%% *}" = "OK" ]; then say "PASS  python $t :: $ran $last"
    else say "FAIL  python $t :: $ran ${last:-no result}"; rc=1
      grep -E "^(FAIL|ERROR):|AssertionError|Error:" "$log" | cut -c1-200 | sed 's/^/        /' | head -n 25 | tee -a "$OUT"
    fi
  done
}

run_theory() {
  for t in anka110_extended_calls anka110_extended_calls_aom; do
    f="theories/$t.kleis"; n=$(grep -c '^example "' "$f")
    kleis test "$f" >"$L/$t.log" 2>&1
    if grep -q "$n examples passed" "$L/$t.log"; then say "PASS  kleis $t ($n positive)"
    else say "FAIL  kleis $t"; rc=1; tail -n 12 "$L/$t.log" | tee -a "$OUT"; fi
  done
  for t in anka110_extended_calls_false_witnesses anka110_extended_calls_aom_false_witnesses; do
    f="theories/$t.kleis"; n=$(grep -c '^example "' "$f")
    kleis test "$f" >"$L/$t.log" 2>&1
    d=$(grep -c 'Assertion disproved by Z3' "$L/$t.log")
    if [ "$d" -eq "$n" ] && grep -q "0/$n examples passed" "$L/$t.log"; then say "PASS  kleis $t ($d/$n disproved)"
    else say "FAIL  kleis $t ($d/$n disproved)"; rc=1; fi
  done
}

case "${1:-all}" in
  rust) run_rust ;;
  python) run_python ;;
  theory) run_theory ;;
  all) run_theory; run_rust; run_python ;;
  *) echo "usage: $0 [rust|python|theory|all]"; exit 2 ;;
esac
say "exit: $rc"
exit $rc
