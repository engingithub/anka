#!/usr/bin/env bash
# TC145 formal contracts only. No Rust, C build, guest run or dependency fetch.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 0 ]]; then
    echo 'Usage: bash scripts/check-anka110-stdio.sh' >&2
    exit 2
fi
python3 scripts/generate-anka110-stdio.py --check
python3 scripts/test_anka110_stdio.py
args=(--kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" --only-stdio --timeout "${KLEIS_TIMEOUT_SECS:-120}")
if [[ -n "${KLEIS_ROOT:-}" ]]; then
    args+=(--kleis-root "$KLEIS_ROOT")
elif [[ -f "$HOME/git/cee/kleis/stdlib/prelude.kleis" ]]; then
    args+=(--kleis-root "$HOME/git/cee/kleis")
fi
python3 scripts/check-anka109-gates.py "${args[@]}"
echo 'TC145 protected stdio and checked formatting formal checks passed. Runtime implementation, exact compiler fixed point and nano acceptance remain separate.'
