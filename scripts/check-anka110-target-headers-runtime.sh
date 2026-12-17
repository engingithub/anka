#!/usr/bin/env bash
# TH141: cheap native checks first; Rust and guest execution only by selection.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
mode="${1:---native}"
[[ $# -le 1 ]] || exit 2
case "$mode" in --native|--rust|--guest-only|--abi2-only|--focused-only|--full-regression) ;; *)
  echo 'Usage: bash scripts/check-anka110-target-headers-runtime.sh [--native|--rust|--guest-only|--abi2-only|--focused-only|--full-regression]' >&2; exit 2;; esac
if [[ "$mode" == --native || "$mode" == --rust ]]; then
  python3 scripts/test_anka110_target_headers.py
  python3 scripts/test_anka110_target_configuration.py
  python3 scripts/test_anka110_target_limits.py
  python3 scripts/test_anka110_dependency_headers.py
  python3 scripts/test_anka110_target_headers_runtime.py
  python3 scripts/test_anka110_preprocessing.py
  python3 scripts/test_anka110_compiler_comments.py
  python3 scripts/test_anka110_bootstrap_source.py
  python3 scripts/test_anka110_nano_target.py
  python3 scripts/test_anka110_nano_baseline.py
  python3 scripts/test_anka110_regex_audit.py
  python3 scripts/test_anka110_target_headers_runner.py
fi
if [[ "$mode" == --native ]]; then
  echo 'TH141 native checks passed. Rust and guest acceptance have not run.'
  exit 0
fi
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/target-headers-build}"
export ANKA_PREPROCESSING_CONFIG="${ANKA_PREPROCESSING_CONFIG:-$PWD/config/preprocessing.conf}"
export ANKA_COMPILER_SERVICE_MEMORY_CONFIG="${ANKA_COMPILER_SERVICE_MEMORY_CONFIG:-$PWD/config/compiler-service-memory.conf}"
# A supplied value, even an empty/invalid one, is not silently replaced.
# Custodian/retained/transient/global quotas are distinct from physical RAM.
export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG-$PWD/config/compiler-storage-large.conf}"
export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG:-$PWD/config/compiler-run.conf}"
export ANKA_APPLICATION_RUN_CONFIG="${ANKA_APPLICATION_RUN_CONFIG:-$PWD/config/application-run.conf}"
mkdir -p target/target-headers-acceptance
run() {
  local name="$1"
  shift
  python3 scripts/run-anka-debug.py --log "target/target-headers-acceptance/$name.log" -- "$@"
}
# Compile every test before spending time on any guest bootstrap.
run build cargo test --release --lib --no-run
if [[ "$mode" != --guest-only && "$mode" != --full-regression ]]; then
  run focused cargo test --release --lib th141_ -- --nocapture --test-threads=1
  run ingress cargo test --release --lib c2_preprocess_storage_ -- --nocapture --test-threads=1
  run service cargo test --release --lib c5_service_ -- --nocapture --test-threads=1
  run storage cargo test --release --lib tc126_ -- --nocapture --test-threads=1
fi
if [[ "$mode" == --rust || "$mode" == --guest-only ]]; then
  run integration cargo test --release --lib anka64::userspace_rebuild::target_headers_tests::th141_target_headers_guest_integration -- --exact --ignored --nocapture --test-threads=1
fi
if [[ "$mode" == --abi2-only ]]; then
  run abi2-continuation cargo test --release --lib anka64::userspace_rebuild::target_headers_tests::th141_target_headers_abi2_continuation -- --exact --ignored --nocapture --test-threads=1
fi
if [[ "$mode" == --full-regression ]]; then
  run regressions cargo test --release --lib -- --nocapture --test-threads=1
fi
echo "Selected TH141 checks completed ($mode). Retain logs with this source revision."
