#!/usr/bin/env bash
# BT121 compiler construction tests, not a system-boot operation.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
case "${1:-}" in
  '') [[ $# -eq 0 ]] || exit 2 ;;
  --rust) [[ $# -eq 1 ]] || exit 2 ;;
  *) echo 'Usage: bash scripts/check-anka110-bootstrap-tables.sh [--rust]' >&2; exit 2 ;;
esac
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/test_anka110_compiler_comments.py
python3 scripts/test_anka110_bootstrap_tables.py
python3 scripts/check-anka109-gates.py \
  --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
  --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
  --only-bootstrap-tables --timeout 180
if [[ "${1:-}" != --rust ]]; then
  echo 'BT121 native/contract checks passed; real compiler build-chain acceptance is pending on the laptop.'
  exit 0
fi
export CARGO_TARGET_DIR="$PWD/target/compiler-capacity-build"
export ANKA_PRODUCER_TIMEOUT_SECS="${ANKA_PRODUCER_TIMEOUT_SECS:-900}"
cargo test --release --lib bt121_ -- --nocapture --test-threads=1
cargo test --release --lib extended_call_fixup_tests:: -- --nocapture --test-threads=1
cargo test --release --lib source_bundle_tests:: -- --nocapture --test-threads=1
cargo test --release --lib c3_workspace_retry_producer_fits_bootstrap_function_directory -- --test-threads=1
cargo test --release --lib p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address -- --nocapture --test-threads=1
cargo test --release --lib c31_real_workspace_compiler -- --ignored --nocapture --test-threads=1
cargo test --release --lib c3_workspace_retry_real_compiler -- --ignored --nocapture --test-threads=1
cargo test --release --lib c5_service_real_concurrent_rebuild -- --ignored --nocapture --test-threads=1
echo 'BT121 focused compiler checks passed; run the full release library suite before merge. No installed executable was replaced.'
