#!/usr/bin/env bash
# EP110 hosted reference gate: local real TLS/SQLite/crypto/files, never Cargo.
set -euo pipefail
if [ "$#" -ne 0 ]; then
  echo "Usage: $0 (Python-only; no Rust build or deployed Keycloak)" >&2
  exit 2
fi
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
export PYTHONDONTWRITEBYTECODE=1
python3 scripts/enrollment_provider/test_provider.py
python3 scripts/test-anka110-enrollment-provider-gate.py
bash scripts/check-anka110-installation-enrollment.sh --python-only
