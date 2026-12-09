#!/usr/bin/env bash
# DR132 laptop acceptance. Synthetic stores in temporary directories only.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ $# -ne 1 || "$1" != --rust ]]; then
  echo 'Usage: bash scripts/check-anka110-directories-runtime.sh --rust' >&2
  exit 2
fi
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/test_anka110_directories_compiler.py
python3 scripts/test_anka110_guest_files_compiler.py
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/guest-files-build}"
cargo test --release --lib dr132_ -- --test-threads=1
cargo test --release --lib gf130_ -- --test-threads=1
cargo test --release --lib fs129_ -- --test-threads=1
cargo test --release --lib ft131_ -- --test-threads=1
cargo build --release --bin anka
python3 scripts/test_anka110_directories_runtime.py --binary "$CARGO_TARGET_DIR/release/anka"
echo 'DR132-R1 directory runtime checks passed.'
