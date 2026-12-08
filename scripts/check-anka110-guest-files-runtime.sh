#!/usr/bin/env bash
# Laptop-only Rust opt-in. Temporary lab stores; no enrollment or installed boot.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ $# -ne 1 || "$1" != --rust ]]; then
  echo 'Usage: bash scripts/check-anka110-guest-files-runtime.sh --rust' >&2
  exit 2
fi
bash scripts/check-anka110-guest-files.sh
python3 scripts/test_anka110_guest_files_compiler.py
python3 scripts/test_anka110_compiler_comments.py
python3 scripts/test_anka110_bootstrap_tables.py
python3 scripts/test_anka110_short_circuit.py
python3 scripts/test_anka110_subscript.py
python3 scripts/test_anka110_comparisons.py
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/guest-files-build}"
cargo test --release --lib gf130_ -- --test-threads=1
cargo test --release --lib fs129_ -- --test-threads=1
cargo test --release --lib c5_service_real_concurrent_rebuild -- --test-threads=1
cargo build --release --bin anka
python3 scripts/test_anka110_guest_files_runtime.py --binary "$CARGO_TARGET_DIR/release/anka"
echo 'GF130-R1 protected guest file lifecycle acceptance passed; production authority and general directories remain separate.'
