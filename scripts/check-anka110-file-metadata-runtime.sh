#!/usr/bin/env bash
# Default/native invokes only PP136 and native C diagnostics. Other modes laptop only.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
exec python3 scripts/anka_file_metadata_runtime.py "$@"
