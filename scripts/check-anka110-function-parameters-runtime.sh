#!/usr/bin/env bash
# TC172 R1. Rust stages run on the developer laptop.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---quick}
case "$mode" in
    --formal|--native|--gnu|--focused-only|--guest-only|--quick|--all) ;;
    *) echo "Unknown TC172 mode $mode" >&2; exit 2 ;;
esac
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG-$PWD/config/compiler-storage-tc163.conf}"
export ANKA_COMPILER_SERVICE_MEMORY_CONFIG="${ANKA_COMPILER_SERVICE_MEMORY_CONFIG-$PWD/config/compiler-service-memory-tc163.conf}"
policy=$PWD/config/compiler-run.conf
if [[ $mode == --gnu ]]; then policy=$PWD/docs/pp136-workspace/diagnostic-compiler-run.conf; fi
export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG-$policy}"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/integer-header-build}"
root=${TC172_RESULTS_ROOT:-"$PWD/target/function-parameters-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
echo "TC172 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
shasum -a 256 userspace/system/compiler/{ankacc2_stage3,ankacc2_abi2,ankald}.c \
    src/anka64/{compiler_run_config,dev_compiler/bootstrap_tables,calls,calls/tests,core/calls,scoped_pointers,userspace_rebuild,userspace_rebuild/function_parameter_tests}.rs \
    "$ANKA_COMPILER_RUN_CONFIG" "$ANKA_COMPILER_STORAGE_CONFIG" "$ANKA_COMPILER_SERVICE_MEMORY_CONFIG" > "$out/inputs.sha256"
case "$mode" in
    --formal|--quick|--all)
        TC172_LOG_DIR="$out/formal" bash scripts/check-anka110-function-parameters.sh ;;
esac
case "$mode" in
    --native|--quick|--all|--guest-only)
        python3 scripts/preflight-anka110-static-storage.py --output "$out/storage.json" ;;
esac
case "$mode" in
    --native|--quick|--all)
        python3 scripts/test_anka110_bootstrap_tables.py
        python3 scripts/test_anka110_bootstrap_source.py
        python3 scripts/test_anka110_compiler_comments.py -k test_bootstrap_source_matches_selected_function_profile
        python3 scripts/test_anka110_function_parameters.py
        python3 scripts/test_anka110_calls_runtime.py ;;
esac
if [[ $mode == --gnu ]]; then
    TC166_RESULTS_ROOT="$out/gnu" bash scripts/check-anka110-wide-constants-runtime.sh --gnu
    python3 - "$out/gnu" <<'PY'
import json, sys
from pathlib import Path
path, = Path(sys.argv[1]).glob('*/stock-regex.json')
record = json.loads(path.read_text())
for name in ('stage3', 'abi2'):
    row = record['paths'][name]
    origin = row['origin'] or {}
    if row['status'] and (row['status'], row['cursor'], origin.get('member'), origin.get('physical_line')) != (9, 688480, 'lib/regcomp.c', 2614):
        raise SystemExit(f'{name} GNU regex diagnostic changed: {origin}')
    print(name, 'GNU regex cursor', row['cursor'], 'status', row['status'], origin)
PY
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
        rust_case compiler_run_config::tests::tc144_call_policy_is_independent_exact_and_never_clamped
        rust_case calls::tests::tc144_layout_register_boundary_sticky_spill_and_selected_capacity
        rust_case calls::tests::tc144_call_contract_mutations_and_limits_fail_closed
        rust_case calls::tests::tc144_retained_call_budget_is_checked_without_mutation
        rust_case os::compiler_retry::publication::tests::tc144_publication_binds_every_selected_call_limit
        rust_case compiler_adapter::interfaces::tests::c34_interfaces_call_lanes_keep_existing_protected_abi
        rust_case userspace_rebuild::function_parameter_tests::tc172_storage_preflight ;;
esac
if [[ $mode == --guest-only || $mode == --all ]]; then
    name=tc172_guest_fixed_point_and_both_compilers
    rust_case "userspace_rebuild::function_parameter_tests::$name" --ignored
    grep -Fq 'TC172 exact fixed point AOM=' "$out/$name.log"
    grep -Fq 'TC172 both paths complete cases=45 ' "$out/$name.log"
fi
echo "TC172 $mode passed"
