#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if (( $# > 1 )) || [[ -n ${1-} && $1 != --with-predecessors ]]; then
    echo "Usage: bash scripts/check-anka110-const-strings.sh [--with-predecessors]" >&2
    exit 2
fi
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
unset PYTHONOPTIMIZE
bin=${KLEIS_BIN:-}
if [[ -z $bin ]]; then
    if [[ -x $HOME/.cargo/bin/kleis ]]; then bin="$HOME/.cargo/bin/kleis"; else bin=kleis; fi
fi
args=(--kleis "$bin" --timeout "${KLEIS_TIMEOUT_SECS-900}")
if [[ -n ${KLEIS_ROOT:-} ]]; then
    args+=(--kleis-root "$KLEIS_ROOT")
elif [[ -f $HOME/git/cee/kleis/stdlib/prelude.kleis ]]; then
    args+=(--kleis-root "$HOME/git/cee/kleis")
fi
python3 scripts/generate-anka110-const-strings.py --check
python3 scripts/test_anka110_const_strings.py
command -v "$bin" >/dev/null || { echo "Set KLEIS_BIN to your installed Kleis executable." >&2; exit 1; }
echo "Running Kleis with ${args[*]}"
python3 scripts/check-anka109-gates.py "${args[@]}" --only-const-strings
if [[ ${1-} == --with-predecessors ]]; then
    for family in strings types calls byte-access inline-functions bool; do
        echo "Replaying $family"
        python3 scripts/check-anka109-gates.py "${args[@]}" "--only-$family"
    done
fi
echo "TC159 revision 3 formal checks passed."
