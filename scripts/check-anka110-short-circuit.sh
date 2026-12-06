#!/usr/bin/env bash
# TC122 compiler development; no installed runtime or authority changes.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
case "${1:-}" in
  '') [[ $# -eq 0 ]] || exit 2 ;;
  --rust) [[ $# -eq 1 ]] || exit 2 ;;
  *) echo 'Usage: bash scripts/check-anka110-short-circuit.sh [--rust]' >&2; exit 2 ;;
esac
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/test_anka110_compiler_comments.py
python3 scripts/test_anka110_bootstrap_tables.py
python3 scripts/test_anka110_short_circuit.py
python3 scripts/check-anka109-gates.py \
  --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
  --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
  --only-short-circuit --timeout 180
if [[ "${1:-}" != --rust ]]; then
  echo 'TC122 native/formal checks passed. Real guest acceptance is pending on the laptop.'
  exit 0
fi
export CARGO_TARGET_DIR="$PWD/target/compiler-logical-build"
export ANKA_PRODUCER_TIMEOUT_SECS="${ANKA_PRODUCER_TIMEOUT_SECS:-900}"
cargo test --release --lib tc122_ -- --nocapture --test-threads=1
cargo test --release --lib bt121_ -- --nocapture --test-threads=1
cargo test --release --lib g110_stage3_else_arms_fit_bootstrap_grammar -- --test-threads=1
cargo test --release --lib c3_workspace_retry_producer_fits_bootstrap_function_directory -- --test-threads=1
cargo test --release --lib p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address -- --nocapture --test-threads=1
cargo test --release --lib c3_workspace_retry_real_compiler -- --ignored --nocapture --test-threads=1
cargo test --release --lib c5_service_real_concurrent_rebuild -- --ignored --nocapture --test-threads=1
echo 'TC122 focused guest checks passed. Run the full release library suite before merge.'
