#!/usr/bin/env bash
# Explicit laptop Rust opt-in; temporary synthetic-authority stores only.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ $# -ne 1 || "$1" != --rust ]]; then
  echo 'Usage: bash scripts/check-anka110-file-tools-runtime.sh --rust' >&2
  exit 2
fi
python3 scripts/test_anka110_file_tools.py
python3 scripts/test_anka110_guest_files_compiler.py
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/guest-files-build}"
cargo test --release --lib ft131_ -- --test-threads=1
cargo test --release --lib gf130_ -- --test-threads=1
cargo build --release --bin anka
python3 scripts/test_anka110_file_tools_runtime.py --binary "$CARGO_TARGET_DIR/release/anka"
python3 scripts/test_anka110_guest_files_runtime.py --binary "$CARGO_TARGET_DIR/release/anka"
echo 'FT131-R1 guest cat/wc runtime checks passed.'
