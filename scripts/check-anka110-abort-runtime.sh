#!/usr/bin/env bash
# TC175 R1. Rust stages run on the developer laptop.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---quick}
case "$mode" in
    --formal|--native|--gnu|--focused-only|--guest-only|--quick|--all) ;;
    *) echo "Unknown TC175 mode $mode" >&2; exit 2 ;;
esac
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG-$PWD/config/compiler-storage-tc163.conf}"
export ANKA_COMPILER_SERVICE_MEMORY_CONFIG="${ANKA_COMPILER_SERVICE_MEMORY_CONFIG-$PWD/config/compiler-service-memory-tc163.conf}"
policy=$PWD/config/compiler-run.conf
if [[ $mode == --gnu ]]; then policy=$PWD/docs/pp136-workspace/diagnostic-compiler-run.conf; fi
export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG-$policy}"
export ANKA_STRUCTURES_CONFIG="${ANKA_STRUCTURES_CONFIG-$PWD/config/structures.conf}"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/integer-header-build}"
root=${TC175_RESULTS_ROOT:-"$PWD/target/abort-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
echo "TC175 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
shasum -a 256 userspace/system/compiler/{ankacc2_stage3,ankacc2_abi2,ankald}.c \
    userspace/include/stdlib.h src/anka64/{os,os/application_run,dev_monitor,dev_runner,userspace_rebuild/compiler_cases,compiler_run_config,dev_compiler/bootstrap_tables,structures,core/tests/structures,scoped_pointers,userspace_rebuild,userspace_rebuild/abort_tests}.rs \
    "$ANKA_STRUCTURES_CONFIG" "$ANKA_COMPILER_RUN_CONFIG" "$ANKA_COMPILER_STORAGE_CONFIG" "$ANKA_COMPILER_SERVICE_MEMORY_CONFIG" > "$out/inputs.sha256"
case "$mode" in
    --formal|--quick|--all)
        TC175_LOG_DIR="$out/formal" bash scripts/check-anka110-abort.sh ;;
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
        python3 scripts/test_anka110_compiler_output_bounds.py -k test_abi2_producer_fits
        python3 scripts/test_anka110_division_remainder.py -k test_abi2_self_source
        python3 scripts/test_anka110_short_circuit.py -k test_recursive_parser_frame
        python3 scripts/test_anka110_subscript.py -k test_recursive_frame_and_bootstrap
        python3 scripts/test_anka110_abort.py
        python3 scripts/test_anka110_calloc.py
        python3 scripts/test_anka110_sizeof_strings.py
        python3 scripts/test_anka110_braced_strings.py
        python3 scripts/test_anka110_strings_compiler.py
        python3 scripts/test_anka110_static_storage.py ;;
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
        rust_case structures::tests::tc135_policy_is_strict_and_shared_with_compiler_headers
        rust_case core::tests::structures::tc135_member_view_preserves_identity_and_cannot_widen
        rust_case core::tests::structures::tc135_late_leaf_denial_preserves_entire_destination_and_tags
        rust_case core::tests::structures::tc135_confidentiality_zero_fill_does_not_initialize_automatic_members
        rust_case core::tests::structures::tc135_tracking_refusal_preserves_storage_and_retirement_reuses_capacity
        rust_case os::tests::tc175_abort_wait_and_register_contract
        rust_case userspace_rebuild::abort_tests::tc175_storage_preflight ;;
esac
if [[ $mode == --guest-only || $mode == --all ]]; then
    name=tc175_guest_fixed_point_and_both_compilers
    rust_case "userspace_rebuild::abort_tests::$name" --ignored
    grep -Fq 'TC175 exact fixed point AOM=' "$out/$name.log"
    grep -Fq 'TC175 both paths complete cases=43 ' "$out/$name.log"
fi
echo "TC175 $mode passed"
