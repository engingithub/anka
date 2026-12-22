#!/usr/bin/env bash
# --native (default) is compiler/linker diagnostic only. Other modes laptop only.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
exec python3 scripts/anka_terminal_runtime.py "$@"
