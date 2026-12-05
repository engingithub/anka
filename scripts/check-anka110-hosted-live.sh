#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
export PYTHONDONTWRITEBYTECODE=1
# Operator-only changes. Never compile Rust or overwrite the pinned executable.
[ "$#" -eq 0 ] || { echo 'Usage: bash scripts/check-anka110-hosted-live.sh' >&2; exit 2; }
python3 scripts/setup/test_hosted_connection.py
python3 scripts/setup/test_boot_operator.py
