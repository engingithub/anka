#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
export PYTHONDONTWRITEBYTECODE=1
mode="${1:---python-only}"
[ "$#" -le 1 ] || exit 2
case "$mode" in
  --python-only)
    python3 scripts/setup/test_setup.py
    python3 scripts/setup/test_login.py
    python3 scripts/setup/test_enrollment.py
    ;;
  --rust)
    setup_list="$(mktemp "${TMPDIR:-/tmp}/anka-setup-list.XXXXXX")"
    trap 'rm -f -- "$setup_list"' EXIT
    cargo test --release --locked --lib anka64::setup::hosted::tests:: -- --list > "$setup_list"
    python3 - "$setup_list" <<'PY'
from pathlib import Path
import sys
names=[s[:-6] for s in Path(sys.argv[1]).read_text().splitlines() if s.endswith(': test')]
assert len(names)==11 and len(set(names))==11
assert all(s.startswith('anka64::setup::hosted::tests::su11') for s in names)
PY
    cargo test --release --locked --lib anka64::setup::hosted::tests:: -- --nocapture --test-threads=1
    cargo build --release --locked --bin anka
    python3 scripts/setup/test_command.py --binary target/release/anka
    ;;
  *) echo "Usage: $0 [--python-only | --rust]" >&2; exit 2 ;;
esac
