#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 0 ]]; then
    echo 'Usage: bash scripts/check-anka110-control-flow.sh' >&2
    exit 2
fi
python3 scripts/test_anka110_compiler_foundations.py
args=(--kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" --only-control-flow --timeout "${KLEIS_TIMEOUT_SECS:-120}")
# Explicit root wins; otherwise use the normal laptop checkout if present.
# Self-contained Kleis distributions may run without a separate stdlib root.
if [[ -n "${KLEIS_ROOT:-}" ]]; then
    args+=(--kleis-root "$KLEIS_ROOT")
elif [[ -f "$HOME/git/cee/kleis/stdlib/prelude.kleis" ]]; then
    args+=(--kleis-root "$HOME/git/cee/kleis")
fi
python3 scripts/check-anka109-gates.py "${args[@]}"
echo 'TC138 control-flow, expressions and resource-policy formal checks passed. Compiler lowering and guest acceptance remain separate.'
