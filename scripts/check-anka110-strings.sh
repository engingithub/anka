#!/usr/bin/env bash
# TC134 complete named byte-string formal scope; implementation stays in this PR.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ $# -ne 0 ]]; then
  echo 'Usage: bash scripts/check-anka110-strings.sh (formal only)' >&2
  exit 2
fi
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/test_anka110_strings_inventory.py
python3 scripts/check-anka109-gates.py \
  --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
  --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
  --only-strings --timeout 180
echo 'TC134 string formal checks passed. Compiler/library implementation and guest acceptance remain in the same strings PR.'
