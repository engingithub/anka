#!/usr/bin/env bash
# TC162 laptop acceptance. Keep each suite's stdout and stderr together.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---all}
if (( $# > 1 )); then exit 2; fi
case "$mode" in
  --all|--native|--focused-only|--guest-only|--remaining|--full-regression) ;;
  *) echo "Unknown mode $mode" >&2; exit 2 ;;
esac
unset PYTHONOPTIMIZE
export PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/integer-header-build}"
export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG:-$PWD/config/compiler-storage-large.conf}"
export ANKA_EXECUTION_DEBUG="${ANKA_EXECUTION_DEBUG:-1}"
export ANKA_DEBUG_TIMEOUT_SECS="${ANKA_DEBUG_TIMEOUT_SECS:-1200}"
out=${TC162_OUTPUT_DIR:-"$PWD/target/realloc-runtime-acceptance/$(date +%Y%m%d-%H%M%S)-$$"}
mkdir -p "$out"
export TC162_LOG_DIR="$out"
echo "TC162 $mode in $PWD"
echo "Compiler storage $ANKA_COMPILER_STORAGE_CONFIG"
echo "Results $out"
run_gate() {
    local label=$1
    shift
    echo "[$(date)] $label"
    "$@" 2>&1 | tee "$out/$label.log"
}
rust_gate() {
    local label=$1 filter=$2
    shift 2
    run_gate "$label" cargo test --release --locked --lib "$filter" -- "$@" --nocapture --test-threads=1
    if ! grep -Eq 'test result: ok\. [1-9][0-9]* passed; 0 failed;' "$out/$label.log"; then
        echo "Missing passing tests for $filter" >&2
        exit 1
    fi
}
exact_test() {
    rust_gate "$@" --exact
    grep -Fq 'test result: ok. 1 passed; 0 failed;' "$out/$1.log"
}
case "$mode" in
  --native|--all|--full-regression)
    run_gate kleis bash scripts/check-anka110-realloc.sh
    run_gate native python3 scripts/test_anka110_realloc_runtime.py
    run_gate calls python3 scripts/test_anka110_calls_runtime.py
    run_gate casts python3 scripts/test_anka110_object_casts_runtime.py
    run_gate bootstrap python3 scripts/preflight-anka110-static-storage.py --output "$out/preflight.json"
    ;;
esac
case "$mode" in
  --focused-only|--all|--full-regression)
    rust_gate heap anka64::os::heap_application::tests::
    grep 'test anka64::os::heap_application::tests::realloc_cases::tc162_' "$out/heap.log" > "$out/cases.log"
    if [[ $(wc -l < "$out/cases.log") -ne 8 ]]; then
        echo 'Missing TC162 kernel tests' >&2
        exit 1
    fi
    rust_gate cleanup a238_
    rust_gate contracts anka64::calls::tests::tc144_
    exact_test storage anka64::userspace_rebuild::realloc_tests::tc162_storage_preflight
    ;;
esac
case "$mode" in
  --guest-only|--all|--full-regression)
    exact_test guest anka64::userspace_rebuild::realloc_tests::tc162_guest_fixed_point_and_both_compilers --ignored
    grep -Fq 'TC162 exact fixed point AOM=' "$out/guest.log"
    grep -Fq 'TC162 both paths complete cases=16 ' "$out/guest.log"
    ;;
esac
case "$mode" in
  --full-regression|--remaining)
    exact_test casts_guest anka64::userspace_rebuild::object_casts_tests::tc160_guest_fixed_point_and_both_compilers --ignored
    exact_test partial_store anka64::userspace_rebuild::structures_tests::partial_store::tc135_partial_store_both_compilers --ignored
    export TC159_OUTPUT_DIR="$out/predecessors"
    run_gate predecessors bash scripts/check-anka110-const-strings-runtime.sh --full-regression
    ;;
esac
echo "TC162 $mode passed. Results in $out"
