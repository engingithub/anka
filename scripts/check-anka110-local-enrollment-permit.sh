#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
export PYTHONDONTWRITEBYTECODE=1
mode="${1:---python-only}"
[ "$#" -le 1 ] || exit 2
case "$mode" in
  --python-only)
    bash scripts/check-anka110-setup-continuation.sh --python-only
    python3 scripts/setup/test_local_permit.py
    ;;
  --rust)
    test_list="$(mktemp "${TMPDIR:-/tmp}/anka-local-permit-list.XXXXXX")"
    trap 'rm -f -- "$test_list"' EXIT
    cargo test --release --locked --lib su114_permit_ -- --list > "$test_list"
    python3 - "$test_list" <<'PY'
from pathlib import Path
import sys
names=[s[:-6] for s in Path(sys.argv[1]).read_text().splitlines() if s.endswith(': test')]
assert len(names)==7 and len(set(names))==7
assert all(s.rsplit('::',1)[-1].startswith('su114_permit_') for s in names)
PY
    cargo test --release --locked --lib su114_permit_ -- --nocapture --test-threads=1
    bash scripts/check-anka110-setup-continuation.sh --rust
    ;;
  *) echo "Usage: $0 [--python-only | --rust]" >&2; exit 2 ;;
esac
