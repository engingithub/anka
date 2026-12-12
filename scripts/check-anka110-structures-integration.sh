#!/usr/bin/env bash
# TC135 concrete integration contracts; does not run Rust or guest acceptance.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 0 ]]; then
    echo 'Usage: bash scripts/check-anka110-structures-integration.sh' >&2
    exit 2
fi
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/check-anka109-gates.py \
    --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
    --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
    --only-structures-integration --timeout "${KLEIS_TIMEOUT_SECS:-120}"
echo 'TC135 integration formal checks passed. Rust/C conformance and guest acceptance remain separate.'
