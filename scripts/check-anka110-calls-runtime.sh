#!/usr/bin/env bash
# Python owns selections; no empty-array expansion under macOS Bash 3.2.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
exec python3 scripts/anka_calls_runtime.py "$@"
