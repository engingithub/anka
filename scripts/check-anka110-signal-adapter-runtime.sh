#!/usr/bin/env bash
# Default runs only native C diagnostics; --guest and --guest-only are laptop-only.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
exec python3 scripts/anka_signal_adapter_runtime.py "$@"
