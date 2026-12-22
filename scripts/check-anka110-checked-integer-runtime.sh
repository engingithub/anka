#!/usr/bin/env bash
# Default is native only; --rust/--guest-only/--full-regression are laptop selections.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
exec python3 scripts/anka_checked_integer_runtime.py "$@"
