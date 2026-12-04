#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
export PYTHONDONTWRITEBYTECODE=1
mode="${1:---python-only}"
case "$mode" in
  --python-only)
    [ "$#" -le 1 ] || exit 2
    bash scripts/check-anka110-setup.sh --python-only
    python3 scripts/test-anka110-setup-enrollment-gate.py
    python3 scripts/setup/test_acceptance.py
    python3 scripts/setup/test_provider_lab.py
    ;;
  --rust)
    [ "$#" -eq 1 ] || exit 2
    bash scripts/check-anka110-setup.sh --rust
    ;;
  --preflight)
    shift
    exec python3 scripts/setup/acceptance.py check "$@"
    ;;
  --real)
    shift
    exec python3 scripts/setup/acceptance.py run "$@"
    ;;
  *) echo "Usage: $0 [--python-only | --rust | --preflight OPTIONS | --real OPTIONS]" >&2; exit 2 ;;
esac
