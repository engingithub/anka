#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
export PYTHONDONTWRITEBYTECODE=1
mode="${1:---python-only}"
[ "$#" -le 1 ] || exit 2
case "$mode" in
  --python-only)
    bash scripts/check-anka110-setup-handoff.sh --python-only
    python3 scripts/setup/test_enrollment_pipe.py
    ;;
  --rust)
    test_list="$(mktemp "${TMPDIR:-/tmp}/anka-continuation-list.XXXXXX")"
    trap 'rm -f -- "$test_list"' EXIT
    for spec in 'ie110_:28' 'su113_bridge_:8' 'su113_duplex_:6'; do
      filter="${spec%:*}"
      count="${spec#*:}"
      cargo test --release --locked --lib "$filter" -- --list > "$test_list"
      python3 - "$test_list" "$filter" "$count" <<'PY'
from pathlib import Path
import sys
names=[s[:-6] for s in Path(sys.argv[1]).read_text().splitlines() if s.endswith(': test')]
assert len(names)==int(sys.argv[3]) and len(set(names))==len(names)
assert all(s.rsplit('::',1)[-1].startswith(sys.argv[2]) for s in names)
PY
      cargo test --release --locked --lib "$filter" -- --nocapture --test-threads=1
    done
    bash scripts/check-anka110-setup.sh --rust
    ;;
  *) echo "Usage: $0 [--python-only | --rust]" >&2; exit 2 ;;
esac
