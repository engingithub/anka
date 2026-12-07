#!/usr/bin/env bash
# OF128 specifications only: no Rust build, file service, boot or enrollment.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ $# -ne 0 ]]; then
  echo 'Usage: bash scripts/check-anka110-ordinary-files.sh (formal only)' >&2
  exit 2
fi
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/check-anka109-gates.py \
  --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
  --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
  --only-ordinary-files --timeout 240
echo 'OF128 formal checks passed. This gate does not validate the OF128-R1 host runtime or a guest C API.'
