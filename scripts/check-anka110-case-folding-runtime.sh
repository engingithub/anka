#!/usr/bin/env bash
# TC183 R1. Rust stages run on the developer laptop.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---quick}
if (( $# > 1 )); then exit 2; fi
case "$mode" in
    --formal|--native|--gnu|--focused-only|--guest-only|--quick|--all) ;;
    *) echo "Unknown TC183 mode $mode" >&2; exit 2 ;;
esac
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG-$PWD/config/compiler-storage-tc163.conf}"
export ANKA_COMPILER_SERVICE_MEMORY_CONFIG="${ANKA_COMPILER_SERVICE_MEMORY_CONFIG-$PWD/config/compiler-service-memory-tc163.conf}"
policy=$PWD/config/compiler-run.conf
if [[ $mode == --gnu ]]; then policy=$PWD/docs/pp136-workspace/regex-providers-compiler-run.conf; fi
export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG-$policy}"
export ANKA_STRUCTURES_CONFIG="${ANKA_STRUCTURES_CONFIG-$PWD/config/structures.conf}"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/integer-header-build}"
root=${TC183_RESULTS_ROOT:-"$PWD/target/case-folding-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
echo "TC183 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
shasum -a 256 userspace/system/compiler/{ankacc2_stage3,ankacc2_abi2,ankald}.c \
    third_party/gnu-regex/{build,index-port,case-folding-port}.json third_party/dependencies.lock.json scripts/{anka_regex_index,anka_regex_case_folding,test_anka110_regex_index_gnu}.py \
    theories/anka110_case_folding{,_core}.kleis scripts/{test_anka110_regex_providers.py,test_anka110_case_folding.py,check-anka110-case-folding.sh} \
    config/gnulib-fallthrough.h scripts/{anka_regex_audit,test_anka110_c32case_runtime,test_anka110_regex_index}.py src/anka64/{compiler_run_config,dev_compiler/bootstrap_tables,structures,core/tests/structures,scoped_pointers,userspace_rebuild,userspace_rebuild/c32_tests,userspace_rebuild/compiler_cases,userspace_rebuild/case_folding_tests}.rs \
    "$ANKA_STRUCTURES_CONFIG" "$ANKA_COMPILER_RUN_CONFIG" "$ANKA_COMPILER_STORAGE_CONFIG" "$ANKA_COMPILER_SERVICE_MEMORY_CONFIG" > "$out/inputs.sha256"
case "$mode" in
    --formal|--quick|--all)
        TC183_LOG_DIR="$out/formal" bash scripts/check-anka110-case-folding.sh ;;
esac
case "$mode" in
    --native|--quick|--all|--guest-only)
        python3 scripts/preflight-anka110-static-storage.py --output "$out/storage.json" ;;
esac
case "$mode" in
    --native|--quick|--all)
        python3 scripts/test_anka110_bootstrap_source.py
        python3 scripts/test_anka110_case_folding.py
        python3 scripts/test_anka110_struct_values.py
        python3 scripts/test_anka110_postfix_chain.py
        python3 scripts/test_anka110_control_flow.py
        python3 scripts/test_anka110_callback_storage.py
        python3 scripts/test_anka110_regex_index.py
        python3 scripts/test_anka110_regex_audit.py ;;
esac
if [[ $mode == --gnu ]]; then
    export ANKA_PP_WORKSPACE_BYTES="${ANKA_PP_WORKSPACE_BYTES-67108864}"
    export ANKA_PP_LOCATION_RECORDS="${ANKA_PP_LOCATION_RECORDS-393216}"
    export ANKA_REGEX_AUDIT_COMPILER_SOURCE_BYTES="${ANKA_REGEX_AUDIT_COMPILER_SOURCE_BYTES-2097152}"
    export ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES="${ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES-12582912}"
    TC179_RESULTS_ROOT="$out/gnu" bash scripts/check-anka110-regex-index-runtime.sh --gnu
    python3 scripts/test_anka110_regex_providers.py --case-folding "$out/providers.json"
fi
rust_case() {
    local name=$1
    shift
    cargo test --release --locked --lib "anka64::$name" -- --exact --nocapture --test-threads=1 "$@" \
        2>&1 | tee "$out/${name##*::}.log"
    grep -Fq 'test result: ok. 1 passed; 0 failed' "$out/${name##*::}.log"
}
case "$mode" in
    --quick|--focused-only|--guest-only|--all)
        rust_case compiler_run_config::tests::tc135_selected_compiler_run_policy_is_valid_before_guest_bootstrap
        rust_case structures::tests::tc135_policy_is_strict_and_shared_with_compiler_headers
        rust_case core::tests::structures::tc135_member_view_preserves_identity_and_cannot_widen
        rust_case core::tests::structures::tc135_late_leaf_denial_preserves_entire_destination_and_tags
        rust_case core::tests::structures::tc135_confidentiality_zero_fill_does_not_initialize_automatic_members
        rust_case core::tests::structures::tc135_tracking_refusal_preserves_storage_and_retirement_reuses_capacity
        rust_case userspace_rebuild::case_folding_tests::tc183_storage_preflight ;;
esac
if [[ $mode == --guest-only || $mode == --all ]]; then
    name=tc183_guest_fixed_point_and_both_compilers
    rust_case "userspace_rebuild::case_folding_tests::$name" --ignored
    grep -Fq 'TC183 exact fixed point AOM=' "$out/$name.log"
    grep -Fq 'TC183 both paths complete cases=29 ' "$out/$name.log"
fi
echo "TC183 $mode passed"
