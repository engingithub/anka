#!/usr/bin/env bash
# OF128-R1: explicit laptop Rust build/test and separate-process host witness.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ $# -ne 1 || "$1" != --rust ]]; then
  echo 'Usage: bash scripts/check-anka110-ordinary-files-runtime.sh --rust' >&2
  echo 'Formal-only checks: bash scripts/check-anka110-ordinary-files.sh' >&2
  exit 2
fi
bash scripts/check-anka110-ordinary-files.sh
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/ordinary-files-build}"
cargo test --release --lib of128_ -- --test-threads=1
cargo test --release --lib authority_persistence::file_backend -- --test-threads=1
cargo build --release --bin anka
python3 scripts/test_anka110_ordinary_files_runtime.py --binary "$CARGO_TARGET_DIR/release/anka"
echo 'OF128-R1 host-side runtime acceptance passed. Guest C binding remains a follow-up.'
