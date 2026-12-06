#!/usr/bin/env bash
# TC125 development gate; does not touch installed runtime or identity state.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
case "${1:-}" in
  '') [[ $# -eq 0 ]] || exit 2 ;;
  --rust) [[ $# -eq 1 ]] || exit 2 ;;
  *) echo 'Usage: bash scripts/check-anka110-unary-minus.sh [--rust]' >&2; exit 2 ;;
esac
# This also checks the native bootstrap/self-source frame budget and TC124 regressions.
bash scripts/check-anka110-subscript.sh
python3 scripts/test_anka110_unary_minus.py
python3 scripts/check-anka109-gates.py \
  --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
  --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
  --only-unary-minus --timeout 180
if [[ "${1:-}" != --rust ]]; then
  echo 'TC125 native/formal checks passed. Real guest and full Rust acceptance remain for the laptop.'
  exit 0
fi
export CARGO_TARGET_DIR="$PWD/target/compiler-unary-build"
export ANKA_PRODUCER_TIMEOUT_SECS="${ANKA_PRODUCER_TIMEOUT_SECS:-900}"
# Shared tests include TC125 Stage-3 raw/protected output and actual ABI-2 fixtures.
cargo test --release --lib p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address -- --nocapture --test-threads=1
cargo test --release --lib c5_service_real_concurrent_rebuild -- --ignored --nocapture --test-threads=1
echo 'TC125 focused guest checks passed. Run the full release library suite before merge.'
