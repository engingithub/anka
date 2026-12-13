#!/usr/bin/env bash
# PP136 semantic contracts only: no Rust build, compiler lowering or guest claim.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 0 ]]; then
    echo 'Usage: bash scripts/check-anka110-preprocessing.sh' >&2
    exit 2
fi
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/check-anka109-gates.py \
    --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
    --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
    --only-preprocessing --timeout "${KLEIS_TIMEOUT_SECS:-120}"
echo 'PP136 preprocessing formal checks passed. Guest implementation and nano build acceptance remain separate.'
