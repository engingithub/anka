#!/usr/bin/env bash
# TC157 formal gate only; no Rust build/test, native C build or guest execution.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 0 ]]; then echo 'Usage: bash scripts/check-anka110-inline-functions.sh' >&2; exit 2; fi
python3 scripts/generate-anka110-inline-functions.py --check
python3 scripts/test_anka110_inline_functions.py
args=(--kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" --only-inline-functions --timeout "${KLEIS_TIMEOUT_SECS:-900}")
if [[ -n "${KLEIS_ROOT:-}" ]]; then args+=(--kleis-root "$KLEIS_ROOT")
elif [[ -f "$HOME/git/cee/kleis/stdlib/prelude.kleis" ]]; then args+=(--kleis-root "$HOME/git/cee/kleis"); fi
python3 scripts/check-anka109-gates.py "${args[@]}"
echo 'TC157 formal checks passed; compiler implementation, linker identity, exact fixed point, protected guest execution and pinned dependency acceptance are separate.'
