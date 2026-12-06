#!/usr/bin/env bash
# TC127 development acceptance. No installed binary or identity state is changed.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
case "${1:-}" in
  '') [[ $# -eq 0 ]] || exit 2 ;;
  --rust) [[ $# -eq 1 ]] || exit 2 ;;
  *) echo 'Usage: bash scripts/check-anka110-comparisons.sh [--rust]' >&2; exit 2 ;;
esac
# Includes prior native regressions, self-source/frame checks and formal gates.
bash scripts/check-anka110-unary-minus.sh
python3 scripts/test_anka110_comparisons.py
python3 scripts/check-anka109-gates.py \
  --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
  --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
  --only-comparisons --timeout 180
if [[ "${1:-}" != --rust ]]; then
  echo 'TC127 native/formal checks passed. Rust and real guest acceptance remain for the laptop.'
  exit 0
fi
export CARGO_TARGET_DIR="$PWD/target/compiler-comparison-build"
export ANKA_PRODUCER_TIMEOUT_SECS="${ANKA_PRODUCER_TIMEOUT_SECS:-900}"
cargo build --release --bin anka
cargo test --release --lib p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address -- --nocapture --test-threads=1
cargo test --release --lib tc127_comparisons_real_service -- --ignored --nocapture --test-threads=1
cargo test --release --lib c5_service_real_concurrent_rebuild -- --ignored --nocapture --test-threads=1
cargo test --release --lib tc126_storage_profile_real_service -- --ignored --nocapture --test-threads=1
echo 'TC127 focused guest checks passed. Run the full release library suite before merge.'
