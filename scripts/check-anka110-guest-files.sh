#!/usr/bin/env bash
# GF130 contracts only. No Rust compilation, guest execution or live operations.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
if [[ $# -ne 0 ]]; then
  echo 'Usage: bash scripts/check-anka110-guest-files.sh (formal only)' >&2
  exit 2
fi
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/check-anka109-gates.py \
  --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
  --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
  --only-guest-files --timeout 900
echo 'GF130 formal checks passed. Run check-anka110-guest-files-runtime.sh --rust for the separate GF130-R1 implementation gate.'
