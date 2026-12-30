#!/usr/bin/env bash
# TC170 R1. Rust stages run on the developer laptop.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---quick}
case "$mode" in
    --formal|--native|--gnu|--focused-only|--guest-only|--quick|--all) ;;
    *) echo "Unknown TC170 mode $mode" >&2; exit 2 ;;
esac
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG-$PWD/config/compiler-storage-tc163.conf}"
export ANKA_COMPILER_SERVICE_MEMORY_CONFIG="${ANKA_COMPILER_SERVICE_MEMORY_CONFIG-$PWD/config/compiler-service-memory-tc163.conf}"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/integer-header-build}"
root=${TC170_RESULTS_ROOT:-"$PWD/target/aggregate-parameters-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
echo "TC170 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
shasum -a 256 userspace/system/compiler/{ankacc2_stage3,ankacc2_abi2,ankald}.c \
    src/anka64/{aom,calls,calls/tests,core/calls,compiler_adapter/interfaces,compiler_adapter/interfaces/tests,scoped_pointers,userspace_rebuild,userspace_rebuild/aggregate_parameter_tests}.rs \
    "$ANKA_COMPILER_STORAGE_CONFIG" "$ANKA_COMPILER_SERVICE_MEMORY_CONFIG" > "$out/inputs.sha256"
case "$mode" in
    --formal|--quick|--all)
        TC170_LOG_DIR="$out/formal" bash scripts/check-anka110-aggregate-parameters.sh ;;
esac
case "$mode" in
    --native|--quick|--all|--guest-only)
        python3 scripts/preflight-anka110-static-storage.py --output "$out/storage.json" ;;
esac
case "$mode" in
    --native|--quick|--all)
        python3 scripts/test_anka110_aggregate_parameters.py
        python3 scripts/test_anka110_pointer_difference.py
        python3 scripts/test_anka110_unions_locale_compiler.py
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
    if (row['status'], row['cursor'], origin.get('member'), origin.get('physical_line')) == (4, 625569, 'lib/regcomp.c', 1238):
        continue
    if row['cursor'] <= 380313 or (row['status'] and
            (origin.get('member') != 'lib/regex_internal.c' or origin.get('physical_line', 0) <= 1385)):
        raise SystemExit(f'{name} progress beyond line 1385 needs review: {origin}')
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
        rust_case core::calls::tc170_carrier_must_be_an_isolated_whole_local
        rust_case calls::tests::tc170_record_pair_layout_and_packet_budget
        rust_case calls::tests::tc144_layout_register_boundary_sticky_spill_and_selected_capacity
        rust_case compiler_adapter::interfaces::tests::tc170_value_parameters_require_complete_matching_records
        rust_case compiler_adapter::interfaces::tests::c34_interfaces_call_lanes_keep_existing_protected_abi
        rust_case core::tests::structures::tc135_late_leaf_denial_preserves_entire_destination_and_tags
        rust_case core::tests::structures::tc135_copy_preserves_a_stale_pointer_without_reviving_it
        rust_case core::tests::unions::tc142_union_byte_overwrite_destroys_null_marker_and_copy_denial_is_atomic
        rust_case userspace_rebuild::aggregate_parameter_tests::tc170_storage_preflight ;;
esac
if [[ $mode == --guest-only || $mode == --all ]]; then
    name=tc170_guest_fixed_point_and_both_compilers
    rust_case "userspace_rebuild::aggregate_parameter_tests::$name" --ignored
    grep -Fq 'TC170 exact fixed point AOM=' "$out/$name.log"
    grep -Fq 'TC170 both paths complete cases=34 ' "$out/$name.log"
fi
echo "TC170 $mode passed"
