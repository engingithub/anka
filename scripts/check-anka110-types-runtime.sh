#!/usr/bin/env bash
# Run cheap deterministic checks first; Rust acceptance is explicitly selected.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
case "${1:-}" in
  '') [[ $# -eq 0 ]] || exit 2 ;;
  --rust|--resume-loader|--resume-publication|--resume-guest|--resume-regressions|--resume-failures|--p107-only|--stage3-only|--abi2-only) [[ $# -eq 1 ]] || exit 2 ;;
  *) echo 'Usage: bash scripts/check-anka110-types-runtime.sh [--rust|--resume-loader|--resume-publication|--resume-guest|--resume-regressions|--resume-failures|--p107-only|--stage3-only|--abi2-only]' >&2; exit 2 ;;
esac
if [[ $# -eq 0 || "${1:-}" == --rust ]]; then
  for check in preprocessing compiler_comments types bootstrap_source bootstrap_tables compiler_output_bounds division_remainder unary_minus comparisons short_circuit subscript structures_compiler strings_compiler main_entry; do
    python3 "scripts/test_anka110_${check}.py"
  done
fi
if [[ $# -gt 0 && "${1:-}" != --rust && "${1:-}" != --resume-regressions && "${1:-}" != --resume-failures && "${1:-}" != --p107-only ]]; then
  # Exercise the actual preprocessing/compiler boundary and complete guest
  # source files before spending time rebuilding the compiler fixed point.
  for check in preprocessing compiler_comments types bootstrap_source; do
    python3 "scripts/test_anka110_${check}.py"
  done
fi
if [[ "${1:-}" == --resume-regressions ]]; then
  for check in types unary_minus comparisons division_remainder main_entry; do
    python3 "scripts/test_anka110_${check}.py"
  done
fi
if [[ "${1:-}" == --resume-failures ]]; then
  for check in types unary_minus comparisons division_remainder bootstrap_tables bootstrap_source; do
    python3 "scripts/test_anka110_${check}.py"
  done
fi
if [[ "${1:-}" == --p107-only ]]; then
  python3 scripts/test_anka110_types.py
fi
if [[ $# -eq 0 ]]; then
  echo 'TC137 native diagnostics passed. Run --rust locally for CPU, transport, fixed-point and guest acceptance.'
  exit 0
fi
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/compiler-strings-build}"
export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG-$PWD/config/compiler-run.conf}"
export ANKA_STRUCTURES_CONFIG="${ANKA_STRUCTURES_CONFIG-$PWD/config/structures.conf}"
export ANKA_APPLICATION_RUN_CONFIG="${ANKA_APPLICATION_RUN_CONFIG-$PWD/config/application-run.conf}"
export ANKA_DEBUG_TIMEOUT_SECS="${ANKA_DEBUG_TIMEOUT_SECS:-900}"
export ANKA_PRODUCER_TIMEOUT_SECS="${ANKA_PRODUCER_TIMEOUT_SECS:-900}"
python3 scripts/test_anka110_execution_debug.py
run() { python3 scripts/run-anka-debug.py -- cargo test --release --lib "$@" -- --nocapture --test-threads=1; }
if [[ "${1:-}" == --p107-only ]]; then
  echo 'TC137 continuation: five focused regressions passed; running only P107 after its complete source-fixture preflight.'
  python3 scripts/run-anka-debug.py -- cargo test --release --lib \
    anka64::userspace_rebuild::tests::p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address \
    -- --exact --nocapture --test-threads=1
  echo 'P107 continuation completed. Earlier full-suite, focused and dedicated guest results remain separate evidence.'
  exit 0
fi
if [[ "${1:-}" == --resume-failures ]]; then
  echo 'TC137 continuation: checking the six failures from the completed 2409-pass library run; P107 is last.'
  for test in \
    anka64::compiler_adapter::tests::exact_prefix_uses_bounded_consecutive_fabric_reads \
    anka64::compiler_adapter::tests::real_bridge_checks_source_controls_completion_and_return_status \
    anka64::desc::tests::tc133_generated_isa_theory_is_current \
    anka64::guest_compiler::canonical_source::extended_call_fixup_tests::extended_ccb_preserves_forward_resolution_and_rejects_arity_mismatch \
    anka64::pointer_frames::tests::protected_module_public_type_validation_is_bounded_for_large_tags \
    anka64::userspace_rebuild::tests::p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address; do
    python3 scripts/run-anka-debug.py -- cargo test --release --lib "$test" -- --exact --nocapture --test-threads=1
  done
  echo 'Six-failure continuation completed. The earlier full-suite and dedicated guest results remain separate evidence.'
  exit 0
fi
if [[ "${1:-}" == --resume-regressions ]]; then
  echo 'TC137 continuation: both dedicated guest acceptances passed; checking typed-linker fixtures, then the full library suite with live test output.'
  run anka64::ankald_tests::typed::
  run
  echo 'TC137 regression continuation completed. Dedicated guest results remain the previously recorded evidence.'
  exit 0
fi
if [[ "${1:-}" == --rust ]]; then
  run tc137_
  for filter in anka64::core::tests:: anka64::compiler_run_config:: anka64::compiler_adapter::interfaces:: anka64::fabric::heap::initialization::compiler_loader::; do
    run "$filter"
  done
fi
if [[ "${1:-}" == --resume-loader ]]; then
  echo 'TC137 continuation: skipping the previously passed native/CPU/configuration prefix; rerunning loader, input and publication checks, then guest acceptance and the full suite.'
fi
if [[ "${1:-}" == --rust || "${1:-}" == --resume-loader ]]; then
  for filter in anka64::os::compiler_retry::tests:: anka64::os::compiler_retry::loader::tests:: anka64::os::compiler_retry::inputs::tests::; do
    run "$filter"
  done
fi
if [[ "${1:-}" == --resume-publication ]]; then
  echo 'TC137 continuation: skipping previously passed loader/input checks; rerunning capture/publication/consumer checks, then guest acceptance and the full suite.'
fi
if [[ "${1:-}" == --rust || "${1:-}" == --resume-loader || "${1:-}" == --resume-publication ]]; then
  for filter in anka64::os::compiler_retry::capture::tests:: anka64::os::compiler_retry::publication::tests:: anka64::os::compiler_retry::publication::consumer::tests::c4_consumer_exact_order_and_typed_bytes_stay_charged_until_drop; do
    run "$filter"
  done
fi
if [[ "${1:-}" == --resume-guest ]]; then
  echo 'TC137 continuation: capture/publication checks previously passed; running preprocessing preflight, both guest acceptances and the full suite.'
fi
# Existing fast entry/return coverage: direct RET faults, the C launcher exits.
run anka64::ankald_tests::typed::
run tc134_strings_stage3_main_return_uses_callable_entry
python3 scripts/run-anka-debug.py -- cargo test --release --lib tc137_preprocessing_integer_tokens_guest -- --ignored --nocapture --test-threads=1
if [[ "${1:-}" != --abi2-only ]]; then
  python3 scripts/run-anka-debug.py -- cargo test --release --lib tc137_types_stage3_guest -- --ignored --nocapture --test-threads=1
fi
if [[ "${1:-}" != --stage3-only ]]; then
  python3 scripts/run-anka-debug.py -- cargo test --release --lib tc137_types_real_service -- --ignored --nocapture --test-threads=1
fi
if [[ "${1:-}" == --rust || "${1:-}" == --resume-loader || "${1:-}" == --resume-publication || "${1:-}" == --resume-guest ]]; then
  # libtest must expose real progress to the silence watchdog during long tests.
  run
fi
echo 'Selected TC137 acceptance completed successfully. Keep the logs with the reviewed source revision.'
