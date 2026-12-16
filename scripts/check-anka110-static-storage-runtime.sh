#!/usr/bin/env bash
# Native diagnostics first; Rust/guest acceptance is explicitly selected locally.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
case "${1:-}" in
  '') [[ $# -eq 0 ]] || exit 2 ;;
  --rust|--resume-abi2|--linker-memory-only|--resume-linker|--resume-guest|--entry-only|--linker-only|--stage3-only|--abi2-only|--regression-fixes-only|--resume-regressions|--regressions-only|--p107-only) [[ $# -eq 1 ]] || exit 2 ;;
  *) echo 'Usage: bash scripts/check-anka110-static-storage-runtime.sh [--rust|--resume-abi2|--linker-memory-only|--resume-linker|--resume-guest|--entry-only|--linker-only|--stage3-only|--abi2-only|--regression-fixes-only|--resume-regressions|--regressions-only|--p107-only]' >&2;exit 2 ;;
esac
regression_resume=false
if [[ "${1:-}" == --regression-fixes-only || "${1:-}" == --resume-regressions ]]; then
  regression_resume=true
fi
python3 scripts/test_anka110_static_storage_regressions.py
checks=(static_storage compiler_output_retry nano_adapters nano_target nano_baseline compiler_foundations bootstrap_source compiler_output_bounds structures_compiler strings_compiler subscript types control_flow main_entry short_circuit division_remainder unary_minus comparisons compiler_comments preprocessing compiler_registry)
if [[ "${1:-}" == --resume-linker || "${1:-}" == --resume-guest || "${1:-}" == --entry-only || "${1:-}" == --linker-only ]]; then
  # The supplied laptop run passed the unchanged native/preflight prefix.
  # Recheck the affected diagnostics, then resume at the selected boundary.
  checks=(static_storage main_entry)
fi
if [[ "${1:-}" == --resume-abi2 || "${1:-}" == --linker-memory-only ]]; then
  checks=(static_storage main_entry)
fi
# New geometry policy is checked before any compiler bootstrap. The selected
# override is also consumed by native preflight and the Rust quote/run pair.
export ANKA_LINKER_MEMORY_CONFIG="${ANKA_LINKER_MEMORY_CONFIG-$PWD/config/linker-memory.conf}"
# Skip the whole native block for regression continuations. Do not use an
# empty checks array: macOS Bash 3.2 treats its expansion as unset with set -u.
if ! $regression_resume; then
  python3 scripts/test_anka110_linker_memory.py
  for check in "${checks[@]}"; do
    echo "TC140 native preflight: $check"
    python3 "scripts/test_anka110_${check}.py"
  done
fi
if ! $regression_resume && [[ "${1:-}" != --resume-linker && "${1:-}" != --resume-guest && "${1:-}" != --entry-only && "${1:-}" != --linker-only ]]; then
  python3 scripts/preflight-anka110-static-storage.py
fi
if [[ $# -eq 0 ]]; then
  echo 'TC140 native checks passed. Rust validation, exact fixed point and protected guest execution remain separate; run --rust locally.'
  exit 0
fi
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/compiler-strings-build}"
export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG-$PWD/config/compiler-run.conf}"
export ANKA_STRUCTURES_CONFIG="${ANKA_STRUCTURES_CONFIG-$PWD/config/structures.conf}"
export ANKA_APPLICATION_RUN_CONFIG="${ANKA_APPLICATION_RUN_CONFIG-$PWD/config/application-run.conf}"
export ANKA_NANO_ADAPTERS_CONFIG="${ANKA_NANO_ADAPTERS_CONFIG-$PWD/config/nano-adapters.conf}"
export ANKA_DEBUG_TIMEOUT_SECS="${ANKA_DEBUG_TIMEOUT_SECS:-900}"
export ANKA_PRODUCER_TIMEOUT_SECS="${ANKA_PRODUCER_TIMEOUT_SECS:-900}"
mkdir -p target/static-storage-acceptance
python3 scripts/test_anka110_execution_debug.py
python3 scripts/run-anka-debug.py --log target/static-storage-acceptance/build.log -- cargo test --release --lib --no-run
run() {
  local name="$1";shift
  python3 scripts/run-anka-debug.py --log "target/static-storage-acceptance/$name.log" -- \
    cargo test --release --lib "$@" -- --nocapture --test-threads=1
}
if $regression_resume || [[ "$1" == --rust || "$1" == --regressions-only ]]; then
  # Collect all independent failures, and require one actual test per exact
  # selector. Stop before the long suite if any focused check fails.
  python3 scripts/anka_static_storage_regressions.py
fi
if [[ "$1" == --resume-abi2 || "$1" == --linker-memory-only || "$1" == --abi2-only ]]; then
  # Includes real placement in both transports and a 2 MiB protected AOM through
  # the actual guest linker. No self-hosted compiler construction in this group.
  run linker_memory tc140_linker_memory_
  run linker_storage anka64::ankald::storage::tests::
  run linker_consumer anka64::os::compiler_retry::publication::consumer::
fi
if [[ "$1" == --rust ]]; then
  run statics tc140_
  run aom anka64::aom_tests::
  run frames anka64::pointer_frames::tests::
  run admission anka64::os::compiler_retry::admission::tests::
  run capture anka64::os::compiler_retry::capture::tests::
  run linker_budget anka64::ankald::run_config_tests::
  run interfaces anka64::compiler_adapter::interfaces::tests::
  run directories anka64::os::guest_directories::tests::
fi
if [[ "$1" == --resume-linker || "$1" == --linker-only ]]; then
  run linker_budget anka64::ankald::run_config_tests::
fi
if [[ "$1" == --rust || "$1" == --resume-linker || "$1" == --linker-only ]]; then
  run linker anka64::ankald_tests::
fi
if [[ "$1" == --rust || "$1" == --resume-linker || "$1" == --resume-abi2 ]]; then
  run loader anka64::os::compiler_retry::loader::tests::
  run publication anka64::os::compiler_retry::publication::tests::
fi
if [[ "$1" == --resume-linker || "$1" == --resume-guest || "$1" == --entry-only || "$1" == --stage3-only || "$1" == --abi2-only ]]; then
  # Actual linker, receipt checks, CALL/return, static loader and protected CPU,
  # using exact native-emitted inputs before any self-hosted compiler work.
  # --rust already ran these in the tc140_ group above.
  run entry tc140_entry_
fi
if [[ "$1" == --rust || "$1" == --resume-linker || "$1" == --resume-guest || "$1" == --stage3-only ]]; then
  python3 scripts/run-anka-debug.py --log target/static-storage-acceptance/stage3.log -- \
    cargo test --release --lib tc140_static_storage_stage3_guest -- --ignored --nocapture --test-threads=1
fi
if [[ "$1" == --rust || "$1" == --resume-linker || "$1" == --resume-guest || "$1" == --resume-abi2 || "$1" == --abi2-only ]]; then
  python3 scripts/run-anka-debug.py --log target/static-storage-acceptance/abi2.log -- \
    cargo test --release --lib tc140_static_storage_real_service -- --ignored --nocapture --test-threads=1
fi
if [[ "$1" == --rust || "$1" == --resume-linker || "$1" == --resume-guest || "$1" == --resume-abi2 || "$1" == --resume-regressions || "$1" == --regressions-only ]]; then
  run regressions
fi
if [[ "$1" == --p107-only ]]; then
  run p107 anka64::userspace_rebuild::tests::p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address
fi
echo 'Selected TC140 laptop acceptance completed. Keep these logs with the exact source and selected configuration.'
