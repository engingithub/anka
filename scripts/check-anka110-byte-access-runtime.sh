#!/usr/bin/env bash
# Native-only by default; Rust selections are for the developer laptop.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
exec python3 scripts/anka_byte_access_runtime.py "$@"
