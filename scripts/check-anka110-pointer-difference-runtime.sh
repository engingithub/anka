#!/usr/bin/env bash
# TC169 R1. Rust stages run on the developer laptop.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---quick}
case "$mode" in
    --formal|--native|--gnu|--focused-only|--guest-only|--quick|--all) ;;
    *) echo "Unknown TC169 mode $mode" >&2; exit 2 ;;
esac
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG-$PWD/config/compiler-storage-tc163.conf}"
export ANKA_COMPILER_SERVICE_MEMORY_CONFIG="${ANKA_COMPILER_SERVICE_MEMORY_CONFIG-$PWD/config/compiler-service-memory-tc163.conf}"
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/integer-header-build}"
root=${TC169_RESULTS_ROOT:-"$PWD/target/pointer-difference-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
echo "TC169 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
shasum -a 256 userspace/system/compiler/ankacc2_{stage3,abi2}.c \
    src/anka64/{core/structures,os/structures,scoped_pointers,userspace_rebuild/pointer_difference_tests}.rs \
    "$ANKA_COMPILER_STORAGE_CONFIG" "$ANKA_COMPILER_SERVICE_MEMORY_CONFIG" > "$out/inputs.sha256"
case "$mode" in
    --formal|--quick|--all)
        TC169_LOG_DIR="$out/formal" bash scripts/check-anka110-pointer-difference.sh ;;
esac
case "$mode" in
    --native|--quick|--all|--guest-only)
        python3 scripts/preflight-anka110-static-storage.py --output "$out/storage.json" ;;
esac
case "$mode" in
    --native|--quick|--all)
        python3 scripts/test_anka110_pointer_difference.py
        python3 scripts/test_anka110_pointer_order.py
        python3 scripts/test_anka110_void_discard.py
        python3 scripts/test_anka110_object_casts_runtime.py ;;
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
    if row['cursor'] <= 362068 or (row['status'] and
            (origin.get('member') != 'lib/regex_internal.c' or origin.get('physical_line', 0) <= 720)):
        raise SystemExit(f'{name} progress beyond line 720 needs review: {origin}')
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
        rust_case os::structures::tc168_saved_order_operands_require_both_tags_and_exact_words
        rust_case os::structures::tc169_saved_stride_requires_plain_nonzero_scalar
        rust_case core::structures::tc169_signed_element_boundaries
        rust_case core::tests::structures::tc168_order_exact_views_and_current_context
        rust_case core::tests::structures::tc169_difference_exact_views_and_current_context
        rust_case core::tests::unions::tc168_order_checks_active_ancestry_without_reading_a_value
        rust_case core::tests::unions::tc169_difference_requires_active_ancestry
        rust_case userspace_rebuild::pointer_difference_tests::tc169_storage_preflight ;;
esac
if [[ $mode == --guest-only || $mode == --all ]]; then
    name=tc169_guest_fixed_point_and_both_compilers
    rust_case "userspace_rebuild::pointer_difference_tests::$name" --ignored
    grep -Fq 'TC169 exact fixed point AOM=' "$out/$name.log"
    grep -Fq 'TC169 both paths complete cases=29 ' "$out/$name.log"
fi
echo "TC169 $mode passed"
