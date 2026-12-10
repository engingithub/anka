#!/usr/bin/env bash
# TC133 formal-only gate. No Rust, compiler mutation or live installation action.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ $# -ne 0 ]]; then
  echo 'Usage: bash scripts/check-anka110-division-remainder.sh (formal only)' >&2
  exit 2
fi
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/check-anka109-gates.py \
  --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
  --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
  --only-division-remainder --timeout 180
echo 'TC133 division/remainder formal checks passed. Compiler lowering and runtime acceptance are separate.'
