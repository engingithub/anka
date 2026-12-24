#!/usr/bin/env bash
# Native-only by default. Rust selections run only on the developer laptop.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
exec python3 scripts/anka_uchar_runtime.py "$@"
