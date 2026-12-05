#!/usr/bin/env bash
# RM118 checks and a separate candidate build. Never replaces enrolled anka.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
export PYTHONDONTWRITEBYTECODE=1
mode="${1:---python-only}"
[[ "$#" -le 1 ]] || exit 2
case "$mode" in
  --python-only)
    python3 scripts/enrollment_provider/test_runtime_migration.py
    python3 scripts/setup/test_runtime_migration.py
    bash scripts/check-anka110-hosted-boot.sh --python-only
    bash scripts/check-anka110-hosted-live.sh
    ;;
  --rust)
    export CARGO_TARGET_DIR="$root/target/hosted-runtime-build"
    listed="$(mktemp "${TMPDIR:-/tmp}/anka-migration-tests.XXXXXX")"
    trap 'rm -f -- "$listed"' EXIT
    for filter in hb110_ hb117_ su116_; do
      cargo test --release --locked --lib "$filter" -- --list > "$listed"
      python3 - "$listed" "$filter" <<'PY'
from pathlib import Path
import sys
names=[line[:-6] for line in Path(sys.argv[1]).read_text().splitlines() if line.endswith(': test')]
if not names or len(names)!=len(set(names)) or not all(sys.argv[2] in n for n in names):
    raise SystemExit('Focused Rust test selection is missing or invalid.')
PY
      cargo test --release --locked --lib "$filter" -- --nocapture --test-threads=1
    done
    cargo test --release --locked --lib -- --test-threads=1
    cargo build --release --locked --bin anka
    python3 scripts/setup/test_command.py --binary "$CARGO_TARGET_DIR/release/anka"
    echo "Candidate built at $CARGO_TARGET_DIR/release/anka. Nothing installed or granted."
    echo 'Preserve target/release/anka and all existing enrollment state.'
    ;;
  *) echo 'Usage: bash scripts/check-anka110-runtime-migration.sh [--python-only | --rust]' >&2; exit 2 ;;
esac
