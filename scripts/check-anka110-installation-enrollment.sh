#!/usr/bin/env bash
# IE110 hosted acceptance; --python-only never invokes cargo or an Anka binary.
set -euo pipefail
if [ "$#" -gt 1 ] || { [ "$#" -eq 1 ] && [ "$1" != "--python-only" ]; }; then
  echo "Usage: $0 [--python-only]" >&2
  exit 2
fi
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
python3 scripts/boot/test_enrollment.py
python3 scripts/boot/test_readiness.py
python3 scripts/test-anka110-installation-enrollment-gate.py
python3 scripts/test-anka110-boot-readiness-gate.py
if [ "${1:-}" = "--python-only" ]; then exit 0; fi
ie110_tmp="$(mktemp -d "${TMPDIR:-/tmp}/anka110-ie.XXXXXX")"
trap 'rm -rf -- "$ie110_tmp"' EXIT
cargo test --release --locked --lib ie110_ -- --list > "$ie110_tmp/list"
python3 - "$ie110_tmp/list" <<'PY'
from pathlib import Path
import sys
names=[x.removesuffix(': test') for x in Path(sys.argv[1]).read_text().splitlines() if x.endswith(': test')]
assert len(names)==28 and len(set(names))==28, f'Expected 28 IE110 tests, found {len(names)}'
assert all(x.startswith('anka64::installation_enrollment::') and '::ie110_' in x for x in names), names
PY
cargo test --release --locked --lib ie110_ -- --nocapture --test-threads=1
cargo test --release --locked --lib br110_ -- --nocapture --test-threads=1
cargo build --release --locked --bin anka
python3 scripts/boot/test_enrollment_command.py --binary target/release/anka
python3 scripts/boot/test_command.py --binary target/release/anka
