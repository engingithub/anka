#!/usr/bin/env bash
# Default --native is structural only. Rust/guest selections are laptop-only.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
exec python3 scripts/anka_session_authority_runtime.py "$@"
