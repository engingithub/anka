#!/usr/bin/env bash
# Native diagnostics first; Rust/guest acceptance is explicitly selected locally.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
case "${1:-}" in
  '') [[ $# -eq 0 ]] || exit 2 ;;
  --rust|--stage3-only|--abi2-only|--regressions-only|--p107-only) [[ $# -eq 1 ]] || exit 2 ;;
  *) echo 'Usage: bash scripts/check-anka110-nano-adapters-runtime.sh [--rust|--stage3-only|--abi2-only|--regressions-only|--p107-only]' >&2;exit 2 ;;
esac
for check in compiler_output_retry nano_adapters nano_target nano_baseline compiler_foundations bootstrap_source compiler_output_bounds structures_compiler strings_compiler subscript types control_flow main_entry short_circuit division_remainder unary_minus comparisons compiler_comments preprocessing; do
  echo "TC139 native preflight: $check"
  python3 "scripts/test_anka110_${check}.py"
done
if [[ $# -eq 0 ]]; then
  echo 'TC139 native checks passed. Rust validation, exact fixed point and protected guest execution remain separate; run --rust locally.'
  exit 0
fi
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/compiler-strings-build}"
export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG-$PWD/config/compiler-run.conf}"
export ANKA_STRUCTURES_CONFIG="${ANKA_STRUCTURES_CONFIG-$PWD/config/structures.conf}"
export ANKA_APPLICATION_RUN_CONFIG="${ANKA_APPLICATION_RUN_CONFIG-$PWD/config/application-run.conf}"
export ANKA_NANO_ADAPTERS_CONFIG="${ANKA_NANO_ADAPTERS_CONFIG-$PWD/config/nano-adapters.conf}"
export ANKA_DEBUG_TIMEOUT_SECS="${ANKA_DEBUG_TIMEOUT_SECS:-900}"
export ANKA_PRODUCER_TIMEOUT_SECS="${ANKA_PRODUCER_TIMEOUT_SECS:-900}"
mkdir -p target/nano-adapters-acceptance
python3 scripts/test_anka110_execution_debug.py
python3 scripts/run-anka-debug.py --log target/nano-adapters-acceptance/build.log -- cargo test --release --lib --no-run
run() {
  local name="$1";shift
  python3 scripts/run-anka-debug.py --log "target/nano-adapters-acceptance/$name.log" -- \
    cargo test --release --lib "$@" -- --nocapture --test-threads=1
}
if [[ "$1" == --rust ]]; then
  run adapters tc139_
  run interfaces anka64::compiler_adapter::interfaces::tests::
  run directories anka64::os::guest_directories::tests::
  run linker anka64::ankald_tests::
  run loader anka64::os::compiler_retry::loader::tests::
  run publication anka64::os::compiler_retry::publication::tests::
fi
if [[ "$1" == --rust || "$1" == --stage3-only ]]; then
  python3 scripts/run-anka-debug.py --log target/nano-adapters-acceptance/stage3.log -- \
    cargo test --release --lib tc139_nano_adapters_stage3_guest -- --ignored --nocapture --test-threads=1
fi
if [[ "$1" == --rust || "$1" == --abi2-only ]]; then
  python3 scripts/run-anka-debug.py --log target/nano-adapters-acceptance/abi2.log -- \
    cargo test --release --lib tc139_nano_adapters_real_service -- --ignored --nocapture --test-threads=1
fi
if [[ "$1" == --rust || "$1" == --regressions-only ]]; then
  run regressions
fi
if [[ "$1" == --p107-only ]]; then
  run p107 anka64::userspace_rebuild::tests::p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address
fi
echo 'Selected TC139 laptop acceptance completed. Keep these logs with the exact source and selected configuration.'
