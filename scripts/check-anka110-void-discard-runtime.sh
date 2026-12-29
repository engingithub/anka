#!/usr/bin/env bash
# TC167. Rust stages are for the developer laptop.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---quick}
case "$mode" in
    --formal|--native|--quick|--guest-only|--all) ;;
    *) echo "Expected --formal, --native, --quick, --guest-only or --all" >&2; exit 2 ;;
esac
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG:-$PWD/config/compiler-storage-tc163.conf}"
export ANKA_COMPILER_SERVICE_MEMORY_CONFIG="${ANKA_COMPILER_SERVICE_MEMORY_CONFIG:-$PWD/config/compiler-service-memory-tc163.conf}"
root=${TC167_RESULTS_ROOT:-"$PWD/target/void-discard-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
echo "TC167 logs in $out"
exec > >(tee "$out/run.log") 2>&1
if [[ $mode != --guest-only && $mode != --native ]]; then
    TC167_LOG_DIR="$out/formal" bash scripts/check-anka110-void-discard.sh
fi
if [[ $mode == --formal ]]; then exit 0; fi
python3 scripts/preflight-anka110-static-storage.py --output "$out/preflight.json"
if [[ $mode != --guest-only ]]; then
    python3 scripts/test_anka110_void_discard.py
    python3 scripts/test_anka110_object_casts_runtime.py
fi
if [[ $mode == --native ]]; then exit 0; fi
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/integer-header-build}"
rust_case() {
    local name=$1
    shift
    cargo test --release --locked --lib "anka64::userspace_rebuild::void_discard_tests::$name" \
        -- --exact --nocapture --test-threads=1 "$@" 2>&1 | tee "$out/$name.log"
    grep -Fq 'test result: ok. 1 passed; 0 failed' "$out/$name.log"
}
rust_case tc167_storage_preflight
if [[ $mode == --guest-only || $mode == --all ]]; then
    name=tc167_guest_fixed_point_and_both_compilers
    rust_case "$name" --ignored
    grep -Fq 'TC167 exact fixed point AOM=' "$out/$name.log"
    grep -Fq 'TC167 both paths complete cases=20 ' "$out/$name.log"
fi
echo "TC167 $mode passed"
