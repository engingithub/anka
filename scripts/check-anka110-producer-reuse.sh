#!/usr/bin/env bash
# Focused gate; the full TC140 guest workload runs once only with --rust.
set -euo pipefail
cd "$(dirname "$0")/.."
case "${1:-}" in
  '') [[ $# -eq 0 ]] || exit 2 ;;
  --rust) [[ $# -eq 1 ]] || exit 2 ;;
  *) echo 'Usage: bash scripts/check-anka110-producer-reuse.sh [--rust]' >&2; exit 2 ;;
esac
python3 scripts/test_anka110_producer_reuse.py
python3 scripts/test_anka110_compiler_foundations.py
args=(--kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" --only-producer-reuse --timeout "${KLEIS_TIMEOUT_SECS:-120}")
if [[ -n "${KLEIS_ROOT:-}" ]]; then
  args+=(--kleis-root "$KLEIS_ROOT")
elif [[ -f "$HOME/git/cee/kleis/stdlib/prelude.kleis" ]]; then
  args+=(--kleis-root "$HOME/git/cee/kleis")
fi
python3 scripts/check-anka109-gates.py "${args[@]}"
if [[ "${1:-}" == --rust ]]; then
  python3 scripts/measure-anka110-producer-reuse.py
else
  echo 'Producer reuse formal/runner checks passed. Run --rust locally for the measured TC140 workload.'
fi
