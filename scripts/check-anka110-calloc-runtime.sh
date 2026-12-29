#!/usr/bin/env bash
# TC171 R1. Rust stages run on the developer laptop.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---quick}
case "$mode" in
    --formal|--native|--gnu|--focused-only|--guest-only|--quick|--all) ;;
    *) echo "Unknown TC171 mode $mode" >&2; exit 2 ;;
esac
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG-$PWD/config/compiler-storage-tc163.conf}"
export ANKA_COMPILER_SERVICE_MEMORY_CONFIG="${ANKA_COMPILER_SERVICE_MEMORY_CONFIG-$PWD/config/compiler-service-memory-tc163.conf}"
policy=$PWD/config/compiler-run.conf
if [[ $mode == --gnu ]]; then policy=$PWD/docs/pp136-workspace/diagnostic-compiler-run.conf; fi
export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG-$policy}"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/integer-header-build}"
root=${TC171_RESULTS_ROOT:-"$PWD/target/calloc-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
echo "TC171 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
shasum -a 256 userspace/system/compiler/{ankacc2_stage3,ankacc2_abi2,ankald}.c \
    src/anka64/{compiler_run_config,dev_compiler/bootstrap_tables,compiler_adapter/producer,os/heap_application,scoped_pointers,userspace_rebuild,userspace_rebuild/calloc_tests}.rs \
    userspace/include/stdlib.h "$ANKA_COMPILER_RUN_CONFIG" "$ANKA_COMPILER_STORAGE_CONFIG" "$ANKA_COMPILER_SERVICE_MEMORY_CONFIG" > "$out/inputs.sha256"
case "$mode" in
    --formal|--quick|--all)
        TC171_LOG_DIR="$out/formal" bash scripts/check-anka110-calloc.sh ;;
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
        python3 scripts/test_anka110_calloc.py
        python3 scripts/test_anka110_realloc_runtime.py ;;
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
    if row['status'] and (row['status'], row['cursor'], origin.get('member'), origin.get('physical_line')) != (33, 399746, 'lib/regcomp.c', 177):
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
        rust_case compiler_run_config::tests::tc171_bootstrap_counts_and_byte_reservation_are_independent
        rust_case compiler_run_config::tests::tc135_selected_compiler_run_policy_is_valid_before_guest_bootstrap
        rust_case dev_compiler::bootstrap_tables::tests::tc135_bootstrap_extension_preserves_the_callers_byte_budget
        rust_case compiler_adapter::producer::bootstrap_limits::c3_workspace_retry_producer_fits_bootstrap_function_directory
        rust_case os::heap_application::tests::a3_malloc_zero_invalid_and_capacity_results_are_canonical_and_uncharged
        rust_case os::heap_application::tests::a3_actual_publication_zeroes_and_cpu_operations_transport_heap_pointers
        rust_case os::heap_application::tests::a3_heap_cells_reauthenticate_copies_after_free_and_scalar_overwrite
        rust_case userspace_rebuild::calloc_tests::tc171_storage_preflight ;;
esac
if [[ $mode == --guest-only || $mode == --all ]]; then
    name=tc171_guest_fixed_point_and_both_compilers
    rust_case "userspace_rebuild::calloc_tests::$name" --ignored
    grep -Fq 'TC171 exact fixed point AOM=' "$out/$name.log"
    grep -Fq 'TC171 both paths complete cases=34 ' "$out/$name.log"
fi
echo "TC171 $mode passed"
