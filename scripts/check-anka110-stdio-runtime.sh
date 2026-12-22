#!/usr/bin/env bash
# Python owns selections, including empty selections on macOS Bash 3.2.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
exec python3 scripts/anka_stdio_runtime.py "$@"
