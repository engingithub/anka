#!/usr/bin/env bash
# Explicit laptop opt-in only; does not run enrollment or installed boot actions.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ $# -ne 1 || "$1" != --rust ]]; then
  echo 'Usage: bash scripts/check-anka110-file-snapshots-runtime.sh --rust' >&2
  exit 2
fi
bash scripts/check-anka110-file-snapshots.sh
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/file-snapshots-build}"
cargo test --release --lib fs129_ -- --test-threads=1
cargo test --release --lib of128_ -- --test-threads=1
cargo test --release --lib authority_persistence::file_backend -- --test-threads=1
cargo build --release --bin anka
python3 scripts/test_anka110_file_snapshots_runtime.py --binary "$CARGO_TARGET_DIR/release/anka"
echo 'FS129-R1 local snapshot service acceptance passed. Guest C binding and production authority integration remain separate.'
