#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
export PYTHONDONTWRITEBYTECODE=1
mode="${1:---python-only}"
if [ "$#" -gt 0 ]; then shift; fi
case "$mode" in
  --python-only)
    [ "$#" -eq 0 ] || exit 2
    python3 scripts/enrollment_provider/test_boot_authority.py
    python3 scripts/setup/test_publication.py
    python3 scripts/setup/test_boot.py
    python3 scripts/setup/test_boot_operator.py
    python3 scripts/test-anka110-hosted-boot-gate.py
    ;;
  --rust)
    [ "$#" -eq 0 ] || exit 2
    # Developer laptop only. A zero-match filter must never count as acceptance.
    list="$(mktemp "${TMPDIR:-/tmp}/anka-hosted-list.XXXXXX")"
    trap 'rm -f -- "$list"' EXIT
    for filter in hb110_ hb117_ su116_; do
      cargo test --release --locked --lib "$filter" -- --list > "$list"
      python3 - "$list" "$filter" <<'PY'
from pathlib import Path
import sys
names=[x[:-6] for x in Path(sys.argv[1]).read_text().splitlines() if x.endswith(': test')]
assert names and len(names)==len(set(names)) and all(sys.argv[2] in n for n in names), 'Missing focused tests'
PY
      cargo test --release --locked --lib "$filter" -- --nocapture --test-threads=1
    done
    cargo test --release --locked --lib -- --test-threads=1
    cargo build --release --locked --bin anka
    python3 scripts/setup/test_command.py --binary target/release/anka
    ;;
  --real)
    exec python3 scripts/setup/boot_acceptance.py "$@"
    ;;
  *) echo "Usage: $0 [--python-only | --rust | --real --binary PATH --directory PATH --provider-directory PATH --report-directory NEW_PATH [--exercise-revocation]]" >&2; exit 2 ;;
esac
