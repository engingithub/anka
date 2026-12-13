#!/usr/bin/env bash
# PP136 implementation checks. The default runs no Rust or guest compilation.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
case "${1:-}" in
  '') [[ $# -eq 0 ]] || exit 2 ;;
  --rust|--resume|--guest-only|--integration-only|--p107-only) [[ $# -eq 1 ]] || exit 2 ;;
  *) echo 'Usage: bash scripts/check-anka110-preprocessing-runtime.sh [--rust|--resume|--guest-only|--integration-only|--p107-only]' >&2; exit 2 ;;
esac
if [[ $# -eq 0 || "${1:-}" == --rust ]]; then
  python3 scripts/test_anka110_compiler_foundations.py
  python3 scripts/test_anka110_compiler_comments.py
  python3 scripts/test_anka110_preprocessing.py
  python3 scripts/generate-anka110-preprocessing-fixtures.py --check
  python3 scripts/test_anka110_nano_baseline.py
  python3 scripts/test_anka110_bootstrap_comparisons.py
  python3 scripts/test_anka110_bootstrap_source.py
  python3 scripts/test_anka110_bootstrap_symbols.py
  python3 scripts/test_anka110_bootstrap_tables.py
  python3 scripts/test_anka110_compiler_output_bounds.py
  python3 scripts/test_anka110_execution_debug.py
fi
if [[ $# -eq 0 ]]; then
  echo 'PP136 native checks passed. Real guest and Rust regression acceptance require --rust.'
  exit 0
fi
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/preprocessing-build}"
export ANKA_PREPROCESSING_CONFIG="${ANKA_PREPROCESSING_CONFIG-$PWD/config/preprocessing.conf}"
export ANKA_APPLICATION_RUN_CONFIG="${ANKA_APPLICATION_RUN_CONFIG-$PWD/config/application-run.conf}"
export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG-$PWD/config/compiler-run.conf}"
for configuration in "$ANKA_PREPROCESSING_CONFIG" "$ANKA_APPLICATION_RUN_CONFIG" "$ANKA_COMPILER_RUN_CONFIG"; do
  [[ -r "$configuration" ]] || { echo "Cannot read configuration: $configuration" >&2; exit 2; }
done
mkdir -p target/preprocessing-acceptance
if [[ "${1:-}" == --p107-only ]]; then
  python3 scripts/test_anka110_preprocessing.py Preprocessing.test_p107_heap_return_modules_are_complete_source_files
  python3 scripts/run-anka-debug.py --log target/preprocessing-acceptance/p107-regression.log -- \
    cargo test --release --lib anka64::userspace_rebuild::tests::p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address \
      -- --exact --nocapture --test-threads=1
  echo 'P107 fixture preflight and exact guest regression passed; other acceptance checks were not rerun.'
  exit 0
fi
# Catch the first bootstrap edge and its selected policy before either long run.
python3 scripts/run-anka-debug.py --log target/preprocessing-acceptance/bootstrap-source.log -- \
  cargo test --release --lib pp136_bootstrap_ -- --nocapture --test-threads=1
if [[ "${1:-}" != --integration-only ]]; then
  python3 scripts/run-anka-debug.py --log target/preprocessing-acceptance/guest.log -- \
    cargo test --release --lib pp136_guest_conformance -- --ignored --nocapture --test-threads=1
fi
if [[ "${1:-}" != --guest-only ]]; then
  python3 scripts/run-anka-debug.py --log target/preprocessing-acceptance/integration.log -- \
    cargo test --release --lib pp136_rebuild_integration -- --ignored --nocapture --test-threads=1
fi
if [[ "${1:-}" == --rust || "${1:-}" == --resume ]]; then
  python3 scripts/run-anka-debug.py --log target/preprocessing-acceptance/regressions.log -- \
    cargo test --release --lib -- --nocapture --test-threads=1
  if [[ "${1:-}" == --rust ]]; then
    echo 'PP136 native, guest, integration and release library regressions passed.'
  else
    echo 'PP136 guest, integration and release library regressions passed; native checks were previously run.'
  fi
else
  echo 'Selected PP136 guest check passed; complete acceptance still requires --rust.'
fi
