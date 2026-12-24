#!/usr/bin/env bash
# TC153 Kleis only. No Cargo, Rust, C compilation or guest execution.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 0 ]]; then echo 'Usage: bash scripts/check-anka110-nls.sh' >&2; exit 2; fi
python3 scripts/generate-anka110-nls.py --check
python3 scripts/test_anka110_nls.py
args=(--kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" --only-nls --timeout "${KLEIS_TIMEOUT_SECS:-900}")
if [[ -n "${KLEIS_ROOT:-}" ]]; then args+=(--kleis-root "$KLEIS_ROOT")
elif [[ -f "$HOME/git/cee/kleis/stdlib/prelude.kleis" ]]; then args+=(--kleis-root "$HOME/git/cee/kleis"); fi
python3 scripts/check-anka109-gates.py "${args[@]}"
echo 'TC153 formal checks passed; target header, actual catalog/translation providers and protected dependency builds are separate.'
