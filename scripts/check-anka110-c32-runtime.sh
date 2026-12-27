#!/usr/bin/env bash
# TC163 laptop acceptance. Keep each suite's stdout and stderr together.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---all}
if (( $# > 1 )); then exit 2; fi
case "$mode" in
  --all|--native|--gnu|--preflight-only|--focused-only|--guest-only|--remaining|--full-regression) ;;
  *) echo "Unknown mode $mode" >&2; exit 2 ;;
esac
unset PYTHONOPTIMIZE
export PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/integer-header-build}"
export ANKA_EXECUTION_DEBUG="${ANKA_EXECUTION_DEBUG:-1}"
export ANKA_DEBUG_TIMEOUT_SECS="${ANKA_DEBUG_TIMEOUT_SECS:-1200}"
out=${TC163_OUTPUT_DIR:-"$PWD/target/c32-runtime-acceptance/$(date +%Y%m%d-%H%M%S)-$$"}
mkdir -p "$out"
export TC163_LOG_DIR="$out"
echo "TC163 $mode in $PWD"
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
    export TC163_SUITE=all
    run_gate kleis bash scripts/check-anka110-c32.sh
    run_gate native python3 scripts/test_anka110_c32_runtime.py
    run_gate calls python3 scripts/test_anka110_calls_runtime.py
    run_gate casts python3 scripts/test_anka110_object_casts_runtime.py
    run_gate uchar python3 scripts/test_anka110_uchar_compiler.py
    run_gate bootstrap python3 scripts/preflight-anka110-static-storage.py --output "$out/preflight.json"
    ;;
esac
case "$mode" in
  --gnu|--all|--full-regression)
    (
      # Isolate the laptop regex replay policy from the compiler bootstrap and VM.
      export ANKA_PP_WORKSPACE_BYTES="${ANKA_PP_WORKSPACE_BYTES-67108864}"
      export ANKA_PP_LOCATION_RECORDS="${ANKA_PP_LOCATION_RECORDS-393216}"
      export ANKA_REGEX_AUDIT_COMPILER_SOURCE_BYTES="${ANKA_REGEX_AUDIT_COMPILER_SOURCE_BYTES-2097152}"
      export ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES="${ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES-8388608}"
      export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG-$PWD/docs/pp136-workspace/diagnostic-compiler-run.conf}"
      run_gate gnu python3 scripts/test_anka110_c32_runtime.py --gnu
    )
    ;;
esac
# Keep TC163 storage and physical geometry out of all predecessor suites.
(
case "$mode" in
  --preflight-only|--focused-only|--guest-only|--all|--full-regression)
    export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG-$PWD/config/compiler-storage-tc163.conf}"
    export ANKA_COMPILER_SERVICE_MEMORY_CONFIG="${ANKA_COMPILER_SERVICE_MEMORY_CONFIG-$PWD/config/compiler-service-memory-tc163.conf}"
    echo "Compiler storage $ANKA_COMPILER_STORAGE_CONFIG"
    echo "Service geometry $ANKA_COMPILER_SERVICE_MEMORY_CONFIG"
    exact_test storage anka64::userspace_rebuild::c32_tests::tc163_storage_preflight
    exact_test batch anka64::userspace_rebuild::c32_tests::tc163_batch_storage_preflight --ignored
    ;;
esac
case "$mode" in
  --focused-only|--all|--full-regression)
    rust_gate contracts anka64::calls::tests::tc144_
    exact_test retired anka64::core::calls::tc163_pcall_refuses_retired_and_unregistered_tokens_before_dispatch
    exact_test cells anka64::fabric::structures::tc163_displaced_opaque_copy_preserves_tags_and_neighbors_on_denial
    ;;
esac
case "$mode" in
  --guest-only|--all|--full-regression)
    exact_test guest anka64::userspace_rebuild::c32_tests::tc163_guest_fixed_point_and_both_compilers --ignored
    grep -Fq 'TC163 exact fixed point AOM=' "$out/guest.log"
    grep -Fq 'TC163 both paths complete cases=19 ' "$out/guest.log"
    ;;
esac
)
case "$mode" in
  --full-regression|--remaining)
    export TC162_OUTPUT_DIR="$out/predecessors"
    run_gate predecessors bash scripts/check-anka110-realloc-runtime.sh --full-regression
    ;;
esac
echo "TC163 $mode passed. Results in $out"
