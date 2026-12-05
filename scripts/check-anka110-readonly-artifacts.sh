#!/usr/bin/env bash
# Laptop-only Rust validation. Never build or replace the enrolled anka binary.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$root"
[[ "$#" -eq 0 ]] || { echo 'Usage: bash scripts/check-anka110-readonly-artifacts.sh' >&2; exit 2; }
export CARGO_TARGET_DIR="$root/target/hosted-readonly-validation"
tests="$(mktemp "${TMPDIR:-/tmp}/anka-readonly-tests.XXXXXX")"
trap 'rm -f -- "$tests"' EXIT

cargo test --release --locked --lib hb117_readonly_artifact_ -- --list > "$tests"
python3 - "$tests" <<'PY'
from pathlib import Path
import sys
names = [line[:-6] for line in Path(sys.argv[1]).read_text().splitlines() if line.endswith(': test')]
expected = {
    'hb117_readonly_artifact_descriptor_and_immutable_read',
    'hb117_readonly_artifact_corruption_is_refused_without_repair',
    'hb117_readonly_artifact_requires_publication_scope_and_limits',
    'hb117_readonly_artifact_mutable_store_keeps_write_access',
}
if len(names) != 4 or {name.rsplit('::', 1)[-1] for name in names} != expected:
    raise SystemExit('Missing or unexpected read-only artifact regression tests.')
PY
cargo test --release --locked --lib hb117_readonly_artifact_ -- --nocapture --test-threads=1
cargo test --release --locked --lib authority_persistence::artifact:: -- --test-threads=1
echo 'Read-only artifact validation passed. The enrolled executable and installation state were not replaced.'
echo 'Do not resume the failed boot or rebuild target/release/anka: reviewed runtime migration is still required.'
