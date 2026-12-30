#!/usr/bin/env bash
# TC178 R1. Rust stages run on the developer laptop.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---quick}
case "$mode" in
    --formal|--native|--gnu|--focused-only|--guest-only|--quick|--all) ;;
    *) echo "Unknown TC178 mode $mode" >&2; exit 2 ;;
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
root=${TC178_RESULTS_ROOT:-"$PWD/target/fallthrough-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
echo "TC178 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
shasum -a 256 userspace/system/compiler/{ankacc2_stage3,ankacc2_abi2,ankald}.c \
    config/gnulib-fallthrough.h scripts/{anka_regex_audit,test_anka110_c32case_runtime,test_anka110_fallthrough}.py src/anka64/{compiler_run_config,dev_compiler/bootstrap_tables,structures,core/tests/structures,scoped_pointers,userspace_rebuild,userspace_rebuild/compiler_cases,userspace_rebuild/fallthrough_tests}.rs \
    "$ANKA_STRUCTURES_CONFIG" "$ANKA_COMPILER_RUN_CONFIG" "$ANKA_COMPILER_STORAGE_CONFIG" "$ANKA_COMPILER_SERVICE_MEMORY_CONFIG" > "$out/inputs.sha256"
case "$mode" in
    --formal|--quick|--all)
        TC178_LOG_DIR="$out/formal" bash scripts/check-anka110-fallthrough.sh ;;
esac
case "$mode" in
    --native|--quick|--all|--guest-only)
        python3 scripts/preflight-anka110-static-storage.py --output "$out/storage.json" ;;
esac
case "$mode" in
    --native|--quick|--all)
        python3 scripts/test_anka110_fallthrough.py
        python3 scripts/test_anka110_control_flow.py
        python3 scripts/test_anka110_regex_audit.py
        python3 scripts/test_anka110_void_discard.py ;;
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
        rust_case userspace_rebuild::fallthrough_tests::tc178_storage_preflight ;;
esac
if [[ $mode == --guest-only || $mode == --all ]]; then
    name=tc178_guest_fixed_point_and_both_compilers
    rust_case "userspace_rebuild::fallthrough_tests::$name" --ignored
    grep -Fq 'TC178 exact fixed point AOM=' "$out/$name.log"
    grep -Fq 'TC178 both paths complete cases=35 ' "$out/$name.log"
fi
echo "TC178 $mode passed"
