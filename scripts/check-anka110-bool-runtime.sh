#!/usr/bin/env bash
# Run on the developer laptop. Default to the complete TC158 sequence.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---all}
if (( $# > 1 )); then echo "Expected one optional mode." >&2; exit 2; fi
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
case "$mode" in
    --all|--tc127|--native|--focused-only|--guest-only|--full-regression) ;;
    *) echo "Usage: bash $0 [--all|--tc127|--native|--focused-only|--guest-only|--full-regression]" >&2; exit 2 ;;
esac
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR-$PWD/target/integer-header-build}"
export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG-$PWD/config/compiler-storage-large.conf}"
export ANKA_EXECUTION_DEBUG="${ANKA_EXECUTION_DEBUG-1}"
export ANKA_DEBUG_TIMEOUT_SECS="${ANKA_DEBUG_TIMEOUT_SECS-1200}"
out=${TC158_OUTPUT_DIR:-"$PWD/target/bool-runtime-acceptance/$(date +%Y%m%d-%H%M%S)-$$"}
mkdir -p "$out"
echo "TC158 $mode in $PWD"
echo "Build directory $CARGO_TARGET_DIR"
echo "Storage policy $ANKA_COMPILER_STORAGE_CONFIG"
echo "Debug timeout $ANKA_DEBUG_TIMEOUT_SECS seconds"
echo "Results $out"
run_gate() {
    local label=$1
    shift
    printf '\n[%s] %s\n' "$(date)" "$label"
    "$@" 2>&1 | tee "$out/$label.log"
}
exact_test() {
    local name=$1
    local label=${name##*::}
    shift
    run_gate "$label" cargo test --release --locked --lib "$name" -- --exact "$@" --nocapture --test-threads=1
    if ! grep -Fq 'test result: ok. 1 passed; 0 failed;' "$out/$label.log"; then
        echo "Expected exactly one passing Rust test for $name" >&2
        exit 1
    fi
}
export PYTHONUNBUFFERED=1
if [[ $mode != --focused-only && $mode != --guest-only ]]; then
    run_gate tc127 python3 scripts/test_anka110_comparisons.py Comparisons.test_comparison_is_rvalue_and_does_not_invent_null_literal
    if [[ $mode == --tc127 ]]; then
        run_gate null-literals python3 scripts/test_anka110_bool_runtime.py BooleanRuntime.test_null_literal_provenance
        exact_test anka64::userspace_rebuild::tests::p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address
        echo "TC158 $mode passed. Results in $out"
        exit 0
    fi
    run_gate generated python3 scripts/generate-anka110-bool.py --check
    run_gate inventory python3 scripts/test_anka110_bool.py
    run_gate bool python3 scripts/test_anka110_bool_runtime.py
    run_gate preprocessing python3 scripts/test_anka110_preprocessing.py
    run_gate target python3 scripts/test_anka110_target_configuration.py
    run_gate nano-header python3 scripts/test_anka110_nano_target.py
    run_gate inline python3 scripts/test_anka110_inline_functions_runtime.py
    run_gate calls python3 scripts/test_anka110_calls_runtime.py
    run_gate extended-calls python3 scripts/test_anka110_extended_calls.py
    run_gate bit-fields python3 scripts/test_anka110_bit_fields_compiler.py
    run_gate bootstrap python3 scripts/preflight-anka110-static-storage.py --output "$out/preflight.json"
fi
if [[ $mode != --native ]]; then
    run_gate build cargo test --release --locked --lib --no-run
    exact_test anka64::userspace_rebuild::bool_tests::tc158_storage_preflight
    exact_test anka64::core::calls::tc158_boolean_argument_words
    exact_test anka64::calls::tests::tc144_layout_register_boundary_sticky_spill_and_selected_capacity
    exact_test anka64::calls::tests::tc144_all_native_modules_pass_actual_rust_admission
    exact_test anka64::calls::tests::tc144_call_contract_mutations_and_limits_fail_closed
    exact_test anka64::compiler_adapter::interfaces::tests::tc156_bit_field_metadata_version_geometry_and_exact_compatibility
    if [[ $mode != --focused-only ]]; then
        exact_test anka64::userspace_rebuild::bool_tests::tc158_guest_fixed_point_and_both_compilers --ignored
    fi
fi
if [[ $mode == --full-regression ]]; then
    exact_test anka64::userspace_rebuild::inline_functions_tests::tc157_guest_fixed_point_and_both_compilers --ignored
    exact_test anka64::userspace_rebuild::calls_tests::tc144_guest_fixed_point_and_both_compilers --ignored
    exact_test anka64::userspace_rebuild::bit_fields_tests::tc156_guest_fixed_point_and_both_compilers --ignored
    run_gate regression cargo test --release --locked --lib -- --test-threads=1
fi
echo "TC158 $mode passed. Results in $out"
