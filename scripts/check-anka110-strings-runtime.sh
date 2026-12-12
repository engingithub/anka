#!/usr/bin/env bash
# TC134 strings: one formal/native/guest acceptance entry point.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
case "${1:-}" in
  '') [[ $# -eq 0 ]] || exit 2 ;;
  --rust|--guest-only|--stage3-only|--regressions-only) [[ $# -eq 1 ]] || exit 2 ;;
  *) echo 'Usage: bash scripts/check-anka110-strings-runtime.sh [--rust|--guest-only|--stage3-only|--regressions-only]' >&2; exit 2 ;;
esac
if [[ $# -eq 0 || "${1:-}" == --rust ]]; then
bash scripts/check-anka110-strings.sh
python3 scripts/test_anka110_bootstrap_comparisons.py
python3 scripts/test_anka110_compiler_output_bounds.py
python3 scripts/test_anka110_strings_compiler.py
python3 scripts/test_anka110_strings_library.py
# Bootstrap grammar, complete producer frames and earlier expression support.
python3 scripts/test_anka110_bootstrap_tables.py
python3 scripts/test_anka110_short_circuit.py
python3 scripts/test_anka110_compiler_registry.py
python3 scripts/test_anka110_comparisons.py
python3 scripts/test_anka110_subscript.py
python3 scripts/test_anka110_division_remainder.py
python3 scripts/test_anka110_guest_files_compiler.py
python3 scripts/test_anka110_directories_compiler.py
fi
if [[ $# -eq 0 ]]; then
  echo 'TC134 formal/native checks passed. Rust and real guest acceptance require --rust on the laptop.'
  exit 0
fi
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/compiler-strings-build}"
export ANKA_PRODUCER_TIMEOUT_SECS="${ANKA_PRODUCER_TIMEOUT_SECS:-900}"
export ANKA_APPLICATION_RUN_CONFIG="${ANKA_APPLICATION_RUN_CONFIG-$PWD/config/application-run.conf}"
if [[ ! -r "$ANKA_APPLICATION_RUN_CONFIG" ]]; then
  echo "Cannot read application run configuration: $ANKA_APPLICATION_RUN_CONFIG" >&2
  exit 2
fi
# Fast capture/config/runner regressions precede either complete CC2 bootstrap.
if [[ "${1:-}" == --regressions-only ]]; then
python3 scripts/test_anka110_compiler_registry.py
cargo test --release --lib tc134_compiler_registry_ -- --nocapture --test-threads=1
else
python3 scripts/test_anka110_execution_debug.py
python3 scripts/run-anka-debug.py -- cargo test --release --lib tc134_ -- --nocapture --test-threads=1
if [[ "${1:-}" == --stage3-only ]]; then
  python3 scripts/run-anka-debug.py -- cargo test --release --lib anka64::userspace_rebuild::strings_tests::tc134_strings_stage3_guest -- --exact --ignored --nocapture --test-threads=1
  echo 'TC134 Stage-3 rerun passed. ABI-2 and later regression acceptance are separate evidence.'
  exit 0
fi
python3 scripts/run-anka-debug.py -- cargo test --release --lib tc134_ -- --ignored --nocapture --test-threads=1
if [[ "${1:-}" == --guest-only ]]; then
  echo 'TC134 guest rerun passed. Full formal/native/regression acceptance remains --rust.'
  exit 0
fi
fi
cargo build --release --bin anka
# Preserve earlier text-profile witnesses and the self-hosting lineage.
cargo test --release --lib tc122_registry_configuration -- --nocapture --test-threads=1
cargo test --release --lib tc122_selected_laptop_profiles_are_valid -- --nocapture --test-threads=1
cargo test --release --lib p108_producer_entry_ -- --nocapture --test-threads=1
cargo test --release --lib c25_producer_publication_fixture_accounts_metadata_and_pool -- --nocapture --test-threads=1
cargo test --release --lib anka64::bootstrap_tests -- --nocapture --test-threads=1
cargo test --release --lib p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address -- --nocapture --test-threads=1
cargo test --release --lib c5_service_real_concurrent_rebuild -- --ignored --nocapture --test-threads=1
cargo test --release --lib tc133_division_remainder_real_service -- --ignored --nocapture --test-threads=1
cargo test --release --lib tc126_storage_profile_real_service -- --ignored --nocapture --test-threads=1
echo 'TC134 compiler regression checks passed. Both string guest suites and the full release library suite are required before merge.'
