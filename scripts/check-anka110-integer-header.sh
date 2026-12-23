#!/usr/bin/env bash
# TC152 formal-only; no Rust compilation, C compilation, guest test or download.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 0 ]]; then echo 'Usage: bash scripts/check-anka110-integer-header.sh' >&2; exit 2; fi
python3 scripts/generate-anka110-integer-header.py --check
python3 scripts/test_anka110_integer_header.py
args=(--kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" --only-integer-header --timeout "${KLEIS_TIMEOUT_SECS:-900}")
if [[ -n "${KLEIS_ROOT:-}" ]]; then args+=(--kleis-root "$KLEIS_ROOT")
elif [[ -f "$HOME/git/cee/kleis/stdlib/prelude.kleis" ]]; then args+=(--kleis-root "$HOME/git/cee/kleis"); fi
python3 scripts/check-anka109-gates.py "${args[@]}"
echo 'TC152 formal checks passed; target header/compiler implementation, protected port adaptations, exact fixed point and pinned dependency acceptance are separate.'
