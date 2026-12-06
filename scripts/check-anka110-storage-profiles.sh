#!/usr/bin/env bash
# TC126 development-only acceptance. No installed state or live provider operations.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
case "${1:-}" in
  '') [[ $# -eq 0 ]] || exit 2 ;;
  --rust) [[ $# -eq 1 ]] || exit 2 ;;
  *) echo 'Usage: bash scripts/check-anka110-storage-profiles.sh [--rust]' >&2; exit 2 ;;
esac
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/check-anka109-gates.py \
  --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
  --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
  --only-storage-profiles --timeout 180
if [[ "${1:-}" != --rust ]]; then
  echo 'TC126 runner/formal checks passed. Rust and real-service acceptance remain for the laptop.'
  exit 0
fi
export CARGO_TARGET_DIR="$PWD/target/compiler-storage-build"
export ANKA_PRODUCER_TIMEOUT_SECS="${ANKA_PRODUCER_TIMEOUT_SECS:-900}"
cargo build --release --bin anka
"$CARGO_TARGET_DIR/release/anka" rebuild --help
cargo test --release --lib tc126_ -- --test-threads=1
cargo test --release --lib c27_host_storage -- --test-threads=1
cargo test --release --lib c2_run_ -- --test-threads=1
cargo test --release --lib c4_execution_ -- --test-threads=1
cargo test --release --lib sr110_live_kernel -- --test-threads=1
cargo test --release --lib rr110_boot -- --test-threads=1
cargo test --release --lib c5_service_real_concurrent_rebuild -- --ignored --nocapture --test-threads=1
cargo test --release --lib tc126_storage_profile_real_service -- --ignored --nocapture --test-threads=1
echo 'TC126 focused checks passed. Run the full release library suite before merge.'
