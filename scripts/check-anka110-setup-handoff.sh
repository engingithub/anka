#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
export PYTHONDONTWRITEBYTECODE=1
mode="${1:---python-only}"
[ "$#" -le 1 ] || exit 2
case "$mode" in
  --python-only)
    bash scripts/check-anka110-setup-enrollment.sh --python-only
    python3 scripts/setup/test_handoff.py
    python3 scripts/setup/test_holder_login.py
    python3 scripts/test-anka110-setup-handoff-gate.py
    ;;
  --rust)
    bash scripts/check-anka110-setup.sh --rust
    ;;
  *) echo "Usage: $0 [--python-only | --rust]" >&2; exit 2 ;;
esac
