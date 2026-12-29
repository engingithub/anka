#!/usr/bin/env bash
# TC166. Run only on the developer's laptop.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---quick}
if (( $# > 1 )); then exit 2; fi
case "$mode" in
  --quick|--formal|--native|--gnu|--focused-only|--guest-only|--all|--remaining|--full-regression|--library-only) ;;
  *) echo "Unknown mode $mode" >&2; exit 2 ;;
esac
unset PYTHONOPTIMIZE
export PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/integer-header-build}"
export ANKA_EXECUTION_DEBUG="${ANKA_EXECUTION_DEBUG:-1}"
export ANKA_DEBUG_TIMEOUT_SECS="${ANKA_DEBUG_TIMEOUT_SECS:-1200}"
root=${TC166_RESULTS_ROOT:-"$PWD/target/wide-constants-runtime-acceptance"}
mkdir -p "$root"
root=$(cd "$root" && pwd)
out=$(mktemp -d "$root/$(date +%Y%m%d-%H%M%S)-XXXXXX")
export TC166_OUTPUT_DIR="$out"
finish() {
    local rc=$?
    trap - EXIT
    printf 'Exit %s\n' "$rc" >> "$out/run.log"
    if (cd "$root" && python3 -m zipfile -c "$out.zip" "${out##*/}"); then
        printf 'Results %s.zip\n' "$out"
    else
        echo "Could not archive logs in $out" >&2
        if (( rc == 0 )); then rc=1; fi
    fi
    exit "$rc"
}
trap finish EXIT
say() { printf '%s\n' "$*" | tee -a "$out/run.log"; }
gate() {
    local name=$1
    shift
    say "[$(date)] $name"
    "$@" 2>&1 | tee "$out/$name.log" | tee -a "$out/run.log"
}
rust() {
    local name=$1 filter=$2
    shift 2
    gate "$name" cargo test --release --locked --lib "$filter" -- "$@" --nocapture --test-threads=1
    grep -Eq 'test result: ok\. [1-9][0-9]* passed; 0 failed;' "$out/$name.log" ||
        { say "No passing tests for $filter"; exit 1; }
}
profiles() {
    export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG-$PWD/config/compiler-storage-tc163.conf}"
    export ANKA_COMPILER_SERVICE_MEMORY_CONFIG="${ANKA_COMPILER_SERVICE_MEMORY_CONFIG-$PWD/config/compiler-service-memory-tc163.conf}"
    cp "$ANKA_COMPILER_STORAGE_CONFIG" "$out/compiler-storage.txt"
    cp "$ANKA_COMPILER_SERVICE_MEMORY_CONFIG" "$out/compiler-service.txt"
    cp "${ANKA_COMPILER_RUN_CONFIG-$PWD/config/compiler-run.conf}" "$out/compiler-run.txt"
    say "Compiler storage $ANKA_COMPILER_STORAGE_CONFIG"
    say "Service geometry $ANKA_COMPILER_SERVICE_MEMORY_CONFIG"
}
say "TC166 $mode in $PWD"
say "Logs $out"
git rev-parse HEAD | tee "$out/head.txt" | tee -a "$out/run.log"
shasum -a 256 scripts/check-anka110-wide-constants*.sh scripts/test_anka110_{wide_constants,goto,c32case}_runtime.py \
    theories/anka110_wide_constants*.kleis userspace/system/compiler/{ankapp,ankald,ankacc2_stage3,ankacc2_abi2}.c \
    src/anka64/{userspace_rebuild.rs,userspace_rebuild/wide_constants_tests.rs,userspace_rebuild/compiler_cases.rs} > "$out/inputs.sha256"
case "$mode" in
  --formal|--quick|--all|--full-regression)
    TC166_LOG_DIR="$out/kleis" TC166_SUITE=all gate formal bash scripts/check-anka110-wide-constants.sh
    grep -Fq 'TC166 R1 all passed 291 assertions and disproved 291 negations.' "$out/formal.log"
    ;;
esac
case "$mode" in
  --native|--quick|--all|--full-regression)
    (
      profiles
      gate preflight python3 scripts/preflight-anka110-static-storage.py --output "$out/preflight.json"
      gate native python3 scripts/test_anka110_wide_constants_runtime.py
      gate goto python3 scripts/test_anka110_goto_runtime.py
      gate control python3 scripts/test_anka110_control_flow.py
      gate calls python3 scripts/test_anka110_calls_runtime.py
    )
    ;;
esac
case "$mode" in
  --gnu|--quick|--all|--full-regression)
    (
      export ANKA_PP_WORKSPACE_BYTES="${ANKA_PP_WORKSPACE_BYTES-67108864}"
      export ANKA_PP_LOCATION_RECORDS="${ANKA_PP_LOCATION_RECORDS-393216}"
      export ANKA_REGEX_AUDIT_COMPILER_SOURCE_BYTES="${ANKA_REGEX_AUDIT_COMPILER_SOURCE_BYTES-2097152}"
      export ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES="${ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES-8388608}"
      export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG-$PWD/docs/pp136-workspace/diagnostic-compiler-run.conf}"
      export TC164_OUTPUT_DIR="$out"
      cp "$ANKA_COMPILER_RUN_CONFIG" "$out/gnu-compiler-run.txt"
      gate gnu python3 scripts/test_anka110_c32case_runtime.py --tc166-gnu
    )
    ;;
esac
(
case "$mode" in
  --focused-only|--guest-only|--quick|--all|--full-regression) profiles ;;
esac
case "$mode" in
  --focused-only|--quick|--all|--full-regression)
    rust storage anka64::userspace_rebuild::wide_constants_tests::tc166_storage_preflight --exact
    rust partial tc165_failed_second_entry_closes_actual_frame
    rust lifetime tc138_
    rust contracts anka64::calls::tests::tc144_
    rust retired anka64::core::calls::tc163_pcall_refuses_retired_and_unregistered_tokens_before_dispatch --exact
    rust cells anka64::fabric::structures::tc163_displaced_opaque_copy_preserves_tags_and_neighbors_on_denial --exact
    rust geometry anka64::cc2_fixed_point::tests::p106_fixed_point_requires_
    ;;
esac
case "$mode" in
  --guest-only|--all|--full-regression)
    if [[ ! -s "$out/preflight.json" ]]; then
        gate preflight python3 scripts/preflight-anka110-static-storage.py --output "$out/preflight.json"
    fi
    rust guest anka64::userspace_rebuild::wide_constants_tests::tc166_guest_fixed_point_and_both_compilers --ignored --exact
    grep -Fq 'TC166 exact fixed point AOM=' "$out/guest.log"
    grep -Fq 'TC166 both paths complete cases=18 ' "$out/guest.log"
    ;;
esac
)
case "$mode" in
  --library-only)
    gate library cargo test --release --locked --lib -- --test-threads=1
    grep -Eq 'test result: ok\. [1-9][0-9]* passed; 0 failed;' "$out/library.log"
    ;;
  --remaining|--full-regression)
    # TC165's original GNU gate expected a rejection at line 510.
    # TC166 --quick checks the same unmodified unit through that token.
    export TC165_RESULTS_ROOT="$out/predecessors"
    gate tc165-guest bash scripts/check-anka110-goto-runtime.sh --guest-only
    gate predecessors bash scripts/check-anka110-goto-runtime.sh --remaining
    ;;
esac
say "TC166 $mode passed. Results in $out"
