#!/usr/bin/env bash
# BR110 host fixtures; --python-only never invokes cargo or an Anka binary.
set -euo pipefail
if [ "$#" -gt 1 ] || { [ "$#" -eq 1 ] && [ "$1" != "--python-only" ]; }; then
  echo "Usage: $0 [--python-only]" >&2
  exit 2
fi
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
python3 scripts/boot/test_readiness.py
python3 scripts/test-anka110-boot-readiness-gate.py
if [ "${1:-}" = "--python-only" ]; then exit 0; fi
br110_tmp="$(mktemp -d "${TMPDIR:-/tmp}/anka110-br.XXXXXX")"
trap 'rm -rf -- "$br110_tmp"' EXIT
cargo test --release --locked --lib br110_ -- --list > "$br110_tmp/list"
python3 - "$br110_tmp/list" <<'PY'
from pathlib import Path
import sys
lines = [line.removesuffix(': test') for line in Path(sys.argv[1]).read_text().splitlines() if line.endswith(': test')]
assert len(lines) == 20 and len(set(lines)) == 20, f'Expected exactly 20 BR110 Rust tests; found {len(lines)}'
assert all(line.startswith('anka64::boot_readiness::') and '::br110_' in line for line in lines), lines
PY
cargo test --release --locked --lib br110_ -- --nocapture --test-threads=1
cargo build --release --locked --bin anka
python3 scripts/boot/test_command.py --binary target/release/anka
