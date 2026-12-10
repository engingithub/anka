#!/usr/bin/env bash
# TC134 first task: formal foundations only. No Rust build or runtime mutation.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ $# -ne 0 ]]; then
  echo 'Usage: bash scripts/check-anka110-string-foundations.sh (formal only)' >&2
  exit 2
fi
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/test_anka110_strings_inventory.py
python3 scripts/check-anka109-gates.py \
  --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
  --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
  --only-string-foundations --timeout 180
echo 'TC134 string foundations passed. Literal lowering, string libraries and guest runtime acceptance remain in the same strings PR.'
