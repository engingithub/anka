#!/usr/bin/env bash
# FS129 specifications only; no Rust, runtime, identity or live service operations.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ $# -ne 0 ]]; then
  echo 'Usage: bash scripts/check-anka110-file-snapshots.sh (formal only)' >&2
  exit 2
fi
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/check-anka109-gates.py \
  --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
  --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
  --only-file-snapshots --timeout 900
echo 'FS129 formal checks passed. FS129-R1 runtime uses the separate runtime gate; guest C binding remains unimplemented.'
