#!/usr/bin/env bash
# Formal only. No Rust compilation, guest execution or upstream rebuild.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 0 ]]; then
    echo 'Usage: bash scripts/check-anka110-unions-locale.sh' >&2
    exit 2
fi
python3 scripts/generate-anka110-unions-locale.py --check
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/test_anka110_unions_locale.py
args=(--kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" --only-unions-locale --timeout "${KLEIS_TIMEOUT_SECS:-120}")
if [[ -n "${KLEIS_ROOT:-}" ]]; then
    args+=(--kleis-root "$KLEIS_ROOT")
elif [[ -f "$HOME/git/cee/kleis/stdlib/prelude.kleis" ]]; then
    args+=(--kleis-root "$HOME/git/cee/kleis")
fi
python3 scripts/check-anka109-gates.py "${args[@]}"
echo 'TC142 union and character/locale formal checks passed. Compiler, library and guest acceptance remain separate.'
