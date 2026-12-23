#!/usr/bin/env bash
# FM150 formal-only; no Rust build, C compilation, guest test or download.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $# -ne 0 ]]; then echo 'Usage: bash scripts/check-anka110-file-metadata.sh' >&2; exit 2; fi
python3 scripts/generate-anka110-file-metadata.py --check
python3 scripts/test_anka110_file_metadata.py
args=(--kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" --only-file-metadata --timeout "${KLEIS_TIMEOUT_SECS:-900}")
if [[ -n "${KLEIS_ROOT:-}" ]]; then args+=(--kleis-root "$KLEIS_ROOT")
elif [[ -f "$HOME/git/cee/kleis/stdlib/prelude.kleis" ]]; then args+=(--kleis-root "$HOME/git/cee/kleis"); fi
python3 scripts/check-anka109-gates.py "${args[@]}"
echo 'FM150 formal checks passed; native metadata observation, compatibility header, clock binding and pinned nano acceptance are separate.'
