#!/usr/bin/env bash
# TC146 formal contracts only; no Rust build, guest run or dependency fetch.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 0 ]]; then
    echo 'Usage: bash scripts/check-anka110-checked-integer.sh' >&2
    exit 2
fi
python3 scripts/generate-anka110-checked-integer.py --check
python3 scripts/test_anka110_checked_integer.py
args=(--kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" --only-checked-integer --timeout "${KLEIS_TIMEOUT_SECS:-120}")
if [[ -n "${KLEIS_ROOT:-}" ]]; then
    args+=(--kleis-root "$KLEIS_ROOT")
elif [[ -f "$HOME/git/cee/kleis/stdlib/prelude.kleis" ]]; then
    args+=(--kleis-root "$HOME/git/cee/kleis")
fi
python3 scripts/check-anka109-gates.py "${args[@]}"
echo 'TC146 checked integer formal checks passed; compiler, exact fixed point, guest and pinned dependency acceptance are separate.'
