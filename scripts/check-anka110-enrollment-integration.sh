#!/usr/bin/env bash
# Local Python, laptop Rust, and preprovisioned real-identity gates are explicit.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
export PYTHONDONTWRITEBYTECODE=1
mode="${1:---python-only}"
if [ "$#" -gt 0 ]; then shift; fi
case "$mode" in
  --python-only)
    [ "$#" -eq 0 ] || exit 2
    bash scripts/check-anka110-enrollment-provider.sh
    python3 scripts/enrollment_provider/test_integration.py
    python3 scripts/enrollment_provider/test_acceptance.py
    python3 scripts/enrollment_provider/test_identity_inputs.py
    ;;
  --input-checks)
    [ "$#" -eq 0 ] || exit 2
    python3 scripts/enrollment_provider/test_identity_inputs.py
    ;;
  --rust)
    [ "$#" -eq 0 ] || exit 2
    ep110_tmp="$(mktemp -d "${TMPDIR:-/tmp}/anka110-ep.XXXXXX")"
    trap 'rm -rf -- "$ep110_tmp"' EXIT
    cargo test --release --locked --lib ep110_supervised_ -- --list > "$ep110_tmp/list"
    python3 - "$ep110_tmp/list" <<'PY'
from pathlib import Path
import sys
names=[s[:-6] for s in Path(sys.argv[1]).read_text().splitlines() if s.endswith(': test')]
assert len(names)==8 and len(set(names))==8, f'Expected 8 EP110 supervisor tests, found {len(names)}'
assert all(s.startswith('anka64::installation_enrollment::provider::tests::ep110_supervised_') for s in names)
PY
    cargo test --release --locked --lib ep110_supervised_ -- --nocapture --test-threads=1
    cargo build --release --locked --bin anka
    python3 scripts/enrollment_provider/test_integration_command.py --binary target/release/anka
    ;;
  --real)
    exec python3 scripts/enrollment_provider/acceptance.py "$@"
    ;;
  *)
    echo "Usage: $0 [--python-only | --input-checks | --rust | --real --identity FILE --identity-sha256 PIN --run NEW_DIRECTORY --binary BINARY]" >&2
    exit 2
    ;;
esac
