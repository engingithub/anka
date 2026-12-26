#!/usr/bin/env bash
# Run on the developer laptop. Default to the complete TC159 sequence.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---all}
if (( $# > 1 )); then echo "Expected one optional mode." >&2; exit 2; fi
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1
case "$mode" in
    --all|--native|--focused-only|--guest-only|--full-regression) ;;
    *) echo "Usage: bash $0 [--all|--native|--focused-only|--guest-only|--full-regression]" >&2; exit 2 ;;
esac
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR-$PWD/target/integer-header-build}"
export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG-$PWD/config/compiler-storage-large.conf}"
export ANKA_EXECUTION_DEBUG="${ANKA_EXECUTION_DEBUG-1}"
export ANKA_DEBUG_TIMEOUT_SECS="${ANKA_DEBUG_TIMEOUT_SECS-1200}"
out=${TC159_OUTPUT_DIR:-"$PWD/target/const-strings-runtime-acceptance/$(date +%Y%m%d-%H%M%S)-$$"}
mkdir -p "$out"
echo "TC159 $mode in $PWD"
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
    run_gate generated python3 scripts/generate-anka110-const-strings.py --check
    run_gate inventory python3 scripts/test_anka110_const_strings.py
    run_gate library python3 scripts/test_anka110_strings_library.py
    run_gate tc159 python3 scripts/test_anka110_const_strings_runtime.py
    run_gate strings python3 scripts/test_anka110_strings_compiler.py
    run_gate bytes python3 scripts/test_anka110_byte_access_compiler.py
    run_gate preprocessing python3 scripts/test_anka110_preprocessing.py
    run_gate types python3 scripts/test_anka110_types.py
    run_gate tc127 python3 scripts/test_anka110_comparisons.py Comparisons.test_comparison_is_rvalue_and_does_not_invent_null_literal
    run_gate bool python3 scripts/test_anka110_bool_runtime.py
    run_gate calls python3 scripts/test_anka110_calls_runtime.py
    run_gate inline python3 scripts/test_anka110_inline_functions_runtime.py
    run_gate bootstrap python3 scripts/preflight-anka110-static-storage.py --output "$out/preflight.json"
fi
if [[ $mode != --native ]]; then
    run_gate build cargo test --release --locked --lib --no-run
    if [[ $mode != --guest-only ]]; then
        exact_test anka64::userspace_rebuild::const_strings_tests::tc159_storage_preflight
        exact_test anka64::compiler_adapter::interfaces::tests::tc159_qualifiers_survive_link_admission
        exact_test anka64::core::calls::tc158_boolean_argument_words
        exact_test anka64::calls::tests::tc144_layout_register_boundary_sticky_spill_and_selected_capacity
        exact_test anka64::calls::tests::tc144_all_native_modules_pass_actual_rust_admission
        exact_test anka64::calls::tests::tc144_call_contract_mutations_and_limits_fail_closed
        exact_test anka64::userspace_rebuild::tests::p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address
    fi
    if [[ $mode != --focused-only ]]; then
        exact_test anka64::userspace_rebuild::const_strings_tests::tc159_guest_fixed_point_and_both_compilers --ignored
        guest_log="$out/tc159_guest_fixed_point_and_both_compilers.log"
        grep -Fq 'TC159 exact fixed point AOM=' "$guest_log"
        grep -Fq 'TC159 both paths complete cases=19 ' "$guest_log"
    fi
fi
if [[ $mode == --full-regression ]]; then
    exact_test anka64::userspace_rebuild::byte_access_tests::ba155_guest_fixed_point_and_both_compilers --ignored
    exact_test anka64::userspace_rebuild::bool_tests::tc158_guest_fixed_point_and_both_compilers --ignored
    exact_test anka64::userspace_rebuild::calls_tests::tc144_guest_fixed_point_and_both_compilers --ignored
    run_gate regression cargo test --release --locked --lib -- --test-threads=1
fi
echo "TC159 $mode passed. Results in $out"
