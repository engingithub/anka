#!/usr/bin/env bash
# No empty Bash arrays: compatible with the macOS system Bash.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
exec python3 scripts/anka_unions_locale_runtime.py "$@"
