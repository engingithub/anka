#!/usr/bin/env bash
# SA148 formal-only gate: no compiler build, Rust test, guest or download.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 0 ]]; then echo 'Usage: bash scripts/check-anka110-signal-adapter.sh' >&2; exit 2; fi
python3 scripts/generate-anka110-signal-adapter.py --check
python3 scripts/test_anka110_signal_adapter.py
args=(--kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" --only-signal-adapter --timeout "${KLEIS_TIMEOUT_SECS:-120}")
if [[ -n "${KLEIS_ROOT:-}" ]]; then args+=(--kleis-root "$KLEIS_ROOT")
elif [[ -f "$HOME/git/cee/kleis/stdlib/prelude.kleis" ]]; then args+=(--kleis-root "$HOME/git/cee/kleis"); fi
python3 scripts/check-anka109-gates.py "${args[@]}"
echo 'SA148 formal checks passed; user-space implementation, safe-point integration, and pinned nano acceptance are separate.'
