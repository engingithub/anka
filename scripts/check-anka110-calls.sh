#!/usr/bin/env bash
# Formal only: no Rust build, guest execution or compiler implementation.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 0 ]]; then
    echo 'Usage: bash scripts/check-anka110-calls.sh' >&2
    exit 2
fi
python3 scripts/generate-anka110-calls.py --check
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/test_anka110_calls.py
args=(--kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" --only-calls --timeout "${KLEIS_TIMEOUT_SECS:-120}")
if [[ -n "${KLEIS_ROOT:-}" ]]; then
    args+=(--kleis-root "$KLEIS_ROOT")
elif [[ -f "$HOME/git/cee/kleis/stdlib/prelude.kleis" ]]; then
    args+=(--kleis-root "$HOME/git/cee/kleis")
fi
python3 scripts/check-anka109-gates.py "${args[@]}"
echo 'TC144 calls formal checks passed. Compiler implementation, exact fixed point and guest acceptance remain separate.'
