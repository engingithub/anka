#!/usr/bin/env bash
# TC135: cheap compiler diagnostics before any real guest bootstrap.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
# The partial-store regression needs the shared fixed point and both producers.
run_tc135_partial_store() (
  export CARGO_TARGET_DIR="${CARGO_TARGET_DIR-$PWD/target/integer-header-build}"
  export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG-$PWD/config/compiler-storage-large.conf}"
  export ANKA_EXECUTION_DEBUG="${ANKA_EXECUTION_DEBUG-1}"
  export ANKA_DEBUG_TIMEOUT_SECS="${ANKA_DEBUG_TIMEOUT_SECS-1200}"
  mkdir -p target/tc135-partial-store
  local log name marker
  log=$(mktemp "$PWD/target/tc135-partial-store/guest-XXXXXX")
  echo "TC135 partial-store log $log"
  name=anka64::userspace_rebuild::structures_tests::partial_store::tc135_partial_store_both_compilers
  cargo test --release --locked --lib "$name" -- --exact --ignored --nocapture --test-threads=1 2>&1 | tee "$log"
  for marker in 'TC135-copy exact fixed point AOM=' \
                'TC135 checked copy=6 remaining=8 committed=false verified_bytes=64' \
                'TC135-copy both paths complete cases=2 ' \
                'test result: ok. 1 passed; 0 failed;'; do
    grep -Fq "$marker" "$log" || { echo "Missing TC135 result $marker" >&2; exit 1; }
  done
)
case "${1:-}" in
  --partial-store-only) [[ $# -eq 1 ]] || exit 2; run_tc135_partial_store; exit 0 ;;
  '') [[ $# -eq 0 ]] || exit 2 ;;
  --rust|--resume-loader|--guest-only|--stage3-only|--abi2-only|--regressions-only) [[ $# -eq 1 ]] || exit 2 ;;
  *) echo 'Usage: bash scripts/check-anka110-structures-runtime.sh [--partial-store-only|--rust|--resume-loader|--guest-only|--stage3-only|--abi2-only|--regressions-only]' >&2; exit 2 ;;
esac
# The original modes check the predecessor compiler's complete input before
# spending time on Rust construction and fixed-point/guest execution.
python3 scripts/test_anka110_bootstrap_source.py
python3 scripts/test_anka110_main_entry.py
if [[ $# -eq 0 || "${1:-}" == --rust ]]; then
  for check in compiler_foundations structures_compiler compiler_output_bounds bootstrap_tables bootstrap_symbols short_circuit subscript division_remainder strings_compiler compiler_registry guest_files_compiler directories_compiler; do
    python3 "scripts/test_anka110_${check}.py"
  done
fi
if [[ $# -eq 0 ]]; then
  echo 'TC135 native diagnostics passed. Run --rust for protected guest acceptance; Kleis evidence is the separate structures gate.'
  exit 0
fi
# Reuse the accepted strings build cache; CARGO_TARGET_DIR remains selectable.
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/compiler-strings-build}"
export ANKA_PRODUCER_TIMEOUT_SECS="${ANKA_PRODUCER_TIMEOUT_SECS:-900}"
export ANKA_APPLICATION_RUN_CONFIG="${ANKA_APPLICATION_RUN_CONFIG-$PWD/config/application-run.conf}"
export ANKA_STRUCTURES_CONFIG="${ANKA_STRUCTURES_CONFIG-$PWD/config/structures.conf}"
export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG-$PWD/config/compiler-run.conf}"
for policy in "$ANKA_APPLICATION_RUN_CONFIG" "$ANKA_STRUCTURES_CONFIG" "$ANKA_COMPILER_RUN_CONFIG"; do
  [[ -r "$policy" ]] || { echo "Cannot read policy: $policy" >&2; exit 2; }
done
python3 scripts/test_anka110_execution_debug.py
if [[ "${1:-}" == --regressions-only ]]; then
  # Latest full run: three legacy assertions failed, then the direct concurrent
  # malloc fixture was silent. Check those paths before another full prefix.
  for filter in anka64::aom_tests:: anka64::os::compiler_retry::producer_tests::entry_tests:: p107_concurrent_fixture_bounds_trace_with_increasing_work; do
    python3 scripts/run-anka-debug.py -- cargo test --release --lib "$filter" -- --nocapture --test-threads=1
  done
  python3 scripts/run-anka-debug.py -- cargo test --release --lib anka64::userspace_rebuild::tests::p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address -- --exact --nocapture --test-threads=1
  echo 'Focused full-suite regressions passed. Full library and separate ignored guest acceptance remain required.'
  exit 0
fi
python3 scripts/run-anka-debug.py -- cargo test --release --lib tc135_ -- --nocapture --test-threads=1
if [[ "${1:-}" == --rust ]]; then
  # Pointer representation, heap accounting and request transport changed.
  for filter in anka64::core::tests anka64::scoped_pointers:: anka64::fabric::heap:: anka64::pointer_frames:: anka64::dev_compiler::bootstrap_tables:: anka64::os::compiler_retry::loader::tests anka64::compiler_adapter::tests; do
    python3 scripts/run-anka-debug.py -- cargo test --release --lib "$filter" -- --nocapture --test-threads=1
  done
fi
if [[ "${1:-}" == --resume-loader ]]; then
  # Earlier native/core/heap suites passed in the supplied laptop run.
  # Repeat the corrected publication path, then continue the remaining gates.
  for filter in anka64::os::compiler_retry::loader::tests anka64::compiler_adapter::tests; do
    python3 scripts/run-anka-debug.py -- cargo test --release --lib "$filter" -- --nocapture --test-threads=1
  done
fi
if [[ "${1:-}" != --abi2-only ]]; then
  python3 scripts/run-anka-debug.py -- cargo test --release --lib anka64::userspace_rebuild::structures_tests::tc135_structures_stage3_guest -- --exact --ignored --nocapture --test-threads=1
fi
if [[ "${1:-}" != --stage3-only ]]; then
  python3 scripts/run-anka-debug.py -- cargo test --release --lib tc135_structures_real_service -- --ignored --nocapture --test-threads=1
fi
case "${1:-}" in
  --rust|--guest-only|--resume-loader) run_tc135_partial_store ;;
esac
echo 'Selected TC135 checks passed. Preserve TC134 and C3.3–C3.5 guest regressions and run the complete release library suite before merge.'
