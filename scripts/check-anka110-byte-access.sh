#!/usr/bin/env bash
# BA155 Kleis only. No Cargo, Rust, C compilation or guest execution.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 0 ]]; then echo 'Usage: bash scripts/check-anka110-byte-access.sh' >&2; exit 2; fi
python3 scripts/generate-anka110-byte-access.py --check
python3 scripts/test_anka110_byte_access.py
args=(--kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" --only-byte-access --timeout "${KLEIS_TIMEOUT_SECS:-900}")
if [[ -n "${KLEIS_ROOT:-}" ]]; then args+=(--kleis-root "$KLEIS_ROOT")
elif [[ -f "$HOME/git/cee/kleis/stdlib/prelude.kleis" ]]; then args+=(--kleis-root "$HOME/git/cee/kleis"); fi
python3 scripts/check-anka109-gates.py "${args[@]}"
echo 'BA155 formal checks passed; native compiler diagnostics, exact guest fixed point and runtime acceptance are separate.'
