#!/usr/bin/env bash
# TC154 formal gate only. No Rust compilation, native C build or guest execution.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 0 ]]; then echo 'Usage: bash scripts/check-anka110-uchar.sh' >&2; exit 2; fi
python3 scripts/generate-anka110-uchar.py --check
python3 scripts/test_anka110_uchar.py
args=(--kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" --only-uchar --timeout "${KLEIS_TIMEOUT_SECS:-900}")
if [[ -n "${KLEIS_ROOT:-}" ]]; then args+=(--kleis-root "$KLEIS_ROOT")
elif [[ -f "$HOME/git/cee/kleis/stdlib/prelude.kleis" ]]; then args+=(--kleis-root "$HOME/git/cee/kleis"); fi
python3 scripts/check-anka109-gates.py "${args[@]}"
echo 'TC154 formal checks passed; target header, compiler linkage, actual protected conversions and pinned dependency acceptance are separate.'
