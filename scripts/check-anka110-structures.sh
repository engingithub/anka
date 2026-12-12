#!/usr/bin/env bash
# TC135 formal gate only. Rust/guest implementation acceptance is separate.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 0 ]]; then
    echo "Usage: bash scripts/check-anka110-structures.sh" >&2
    echo "Configure KLEIS_BIN, KLEIS_ROOT and KLEIS_TIMEOUT_SECS in the environment." >&2
    exit 2
fi
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/check-anka109-gates.py \
    --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
    --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
    --only-structures --timeout "${KLEIS_TIMEOUT_SECS:-120}"
echo "TC135 structures formal checks passed. Compiler lowering and guest runtime acceptance remain separate."
