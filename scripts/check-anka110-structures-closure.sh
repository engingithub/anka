#!/usr/bin/env bash
# TC135 integration correction and the remaining, explicitly separated acceptance.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
mode="${1:---full}"
[[ $# -le 1 ]] || exit 2
case "$mode" in
  --native|--focused|--full|--resume-rust) ;;
  *) echo 'Usage: bash scripts/check-anka110-structures-closure.sh [--native|--focused|--full|--resume-rust]' >&2; exit 2 ;;
esac
if [[ "$mode" != --resume-rust ]]; then
  bash scripts/check-anka110-structures-runtime.sh
fi
if [[ "$mode" == --native ]]; then exit 0; fi
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/compiler-strings-build}"
export ANKA_PRODUCER_TIMEOUT_SECS="${ANKA_PRODUCER_TIMEOUT_SECS:-900}"
export ANKA_APPLICATION_RUN_CONFIG="${ANKA_APPLICATION_RUN_CONFIG-$PWD/config/application-run.conf}"
export ANKA_STRUCTURES_CONFIG="${ANKA_STRUCTURES_CONFIG-$PWD/config/structures.conf}"
export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG-$PWD/config/compiler-run.conf}"
for policy in "$ANKA_APPLICATION_RUN_CONFIG" "$ANKA_STRUCTURES_CONFIG" "$ANKA_COMPILER_RUN_CONFIG"; do
  [[ -r "$policy" ]] || { echo "Cannot read policy: $policy" >&2; exit 2; }
done
if [[ "$mode" != --resume-rust ]]; then
  python3 scripts/test_anka110_execution_debug.py
fi
# Check request migration and the reported failure before any long bootstrap.
for filter in anka64::fabric::heap::initialization::compiler_loader::request_profile_tests:: anka64::os::compiler_retry::loader::tests:: anka64::os::compiler_retry::inputs::tests:: anka64::os::compiler_retry::flow::tests:: anka64::os::compiler_retry::jobs::tests:: anka64::os::compiler_retry::publication::; do
  python3 scripts/run-anka-debug.py -- cargo test --release --lib "$filter" -- --nocapture --test-threads=1
done
if [[ "$mode" == --focused ]]; then
  for filter in tc135_ anka64::os::compiler_retry::registry_config:: anka64::core::local_initialization_tests::; do
    python3 scripts/run-anka-debug.py -- cargo test --release --lib "$filter" -- --nocapture --test-threads=1
  done
  echo 'Focused integration checks passed. Full library and explicit guest acceptance remain --full.'
  exit 0
fi
# This includes all ordinary focused checks; ignored guests must run separately.
python3 scripts/run-anka-debug.py -- cargo test --release --lib -- --nocapture --test-threads=1
for filter in tc135_ tc134_ c31_real_workspace_compiler c32_real_source_growth_compiler c3_workspace_retry_real_compiler c33_real_recursive_struct_declarations c34_real_wide_struct_types c35_real_typed_modules_and_heap_list; do
  python3 scripts/run-anka-debug.py -- cargo test --release --lib "$filter" -- --ignored --nocapture --test-threads=1
done
if [[ "$mode" == --resume-rust ]]; then
  echo 'TC135 Rust continuation passed: request checks, complete release library, and explicit guests. Native/watchdog checks were not rerun.'
else
  echo 'TC135 closure passed: native checks, complete release library, TC135/TC134 guests, and workspace/source/typed-module guests.'
fi
