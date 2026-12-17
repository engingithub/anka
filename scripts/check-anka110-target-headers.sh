#!/usr/bin/env bash
# Formal-only gate: no Rust build, guest bootstrap or network fetch.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 0 ]]; then
    echo 'Usage: bash scripts/check-anka110-target-headers.sh' >&2
    exit 2
fi
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/test_anka110_target_headers.py
args=(--kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" --only-target-headers --timeout "${KLEIS_TIMEOUT_SECS:-120}")
if [[ -n "${KLEIS_ROOT:-}" ]]; then
    args+=(--kleis-root "$KLEIS_ROOT")
elif [[ -f "$HOME/git/cee/kleis/stdlib/prelude.kleis" ]]; then
    args+=(--kleis-root "$HOME/git/cee/kleis")
fi
python3 scripts/check-anka109-gates.py "${args[@]}"
echo 'TH141 target-header/configuration/line-control formal checks passed. Implementation and guest/library acceptance remain separate.'
