#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
mode="${1:---python-only}"
[ "$#" -le 1 ] || exit 2
case "$mode" in
  --python-only)
    bash scripts/check-anka110-setup.sh --python-only
    PYTHONDONTWRITEBYTECODE=1 python3 scripts/test-anka110-setup-enrollment-gate.py
    ;;
  --rust) bash scripts/check-anka110-setup.sh --rust ;;
  *) echo "Usage: $0 [--python-only | --rust]" >&2; exit 2 ;;
esac
