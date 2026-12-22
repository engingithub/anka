#!/usr/bin/env bash
# Default is structural only. Rust selections are explicitly laptop-only.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
exec python3 scripts/anka_native_events_runtime.py "$@"
