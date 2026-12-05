#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
export PYTHONDONTWRITEBYTECODE=1
mode="${1:---python-only}"
[ "$#" -le 1 ] || exit 2
case "$mode" in
  --python-only)
    bash scripts/check-anka110-local-enrollment-permit.sh --python-only
    python3 scripts/enrollment_provider/test_provider.py
    python3 scripts/enrollment_provider/test_checkpoint.py
    python3 scripts/enrollment_provider/test_full_width.py
    python3 scripts/setup/test_checkpoint.py
    python3 scripts/test-anka110-provider-checkpoint-gate.py
    python3 scripts/enrollment_provider/test_integration.py
    ;;
  --rust)
    test_list="$(mktemp "${TMPDIR:-/tmp}/anka-checkpoint-list.XXXXXX")"
    trap 'rm -f -- "$test_list"' EXIT
    cargo test --release --locked --lib su115_checkpoint_ -- --list > "$test_list"
    python3 - "$test_list" <<'PY'
from pathlib import Path
import sys
names=[s[:-6] for s in Path(sys.argv[1]).read_text().splitlines() if s.endswith(': test')]
assert len(names)==7 and len(set(names))==7
assert all(s.rsplit('::',1)[-1].startswith('su115_checkpoint_') for s in names)
PY
    cargo test --release --locked --lib su115_checkpoint_ -- --nocapture --test-threads=1
    bash scripts/check-anka110-local-enrollment-permit.sh --rust
    cargo test --release --locked --lib ep110_supervised_ -- --list > "$test_list"
    python3 - "$test_list" <<'PY_CHECK'
from pathlib import Path
import sys
names=[s[:-6] for s in Path(sys.argv[1]).read_text().splitlines() if s.endswith(': test')]
assert len(names)==8 and len(set(names))==8
assert all(s.rsplit('::',1)[-1].startswith('ep110_supervised_') for s in names)
PY_CHECK
    cargo test --release --locked --lib ep110_supervised_ -- --nocapture --test-threads=1
    python3 scripts/enrollment_provider/test_integration_command.py --binary target/release/anka
    ;;
  *) echo "Usage: $0 [--python-only | --rust]" >&2; exit 2 ;;
esac
