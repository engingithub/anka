#!/usr/bin/env bash
# TC133 compiler/runtime acceptance. Existing installations are not changed.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
case "${1:-}" in
  '') [[ $# -eq 0 ]] || exit 2 ;;
  --rust) [[ $# -eq 1 ]] || exit 2 ;;
  *) echo 'Usage: bash scripts/check-anka110-division-remainder-runtime.sh [--rust]' >&2; exit 2 ;;
esac
# Native compiler regressions include both self-source and recursive-frame bounds.
python3 scripts/test_anka110_compiler_comments.py
python3 scripts/test_anka110_bootstrap_tables.py
python3 scripts/test_anka110_short_circuit.py
python3 scripts/test_anka110_main_entry.py
python3 scripts/test_anka110_subscript.py
python3 scripts/test_anka110_unary_minus.py
python3 scripts/test_anka110_comparisons.py
python3 scripts/test_anka110_guest_files_compiler.py
python3 scripts/test_anka110_directories_compiler.py
python3 scripts/test_anka110_division_remainder.py
bash scripts/check-anka110-division-remainder.sh
python3 scripts/check-anka109-gates.py \
  --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
  --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
  --only-cpu-division --timeout 180
if [[ "${1:-}" != --rust ]]; then
  echo 'TC133 native/formal checks passed. Real guest and Rust acceptance require --rust on the laptop.'
  exit 0
fi
export CARGO_TARGET_DIR="$PWD/target/compiler-division-build"
export ANKA_PRODUCER_TIMEOUT_SECS="${ANKA_PRODUCER_TIMEOUT_SECS:-900}"
cargo build --release --bin anka
cargo test --release --lib anka64::desc::tests -- --nocapture --test-threads=1
cargo test --release --lib anka64::isa::tests -- --nocapture --test-threads=1
cargo test --release --lib tc133_cpu_ -- --nocapture --test-threads=1
# Shared Stage-3 fixed point now includes division/remainder and existing language suites.
cargo test --release --lib p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address -- --nocapture --test-threads=1
cargo test --release --lib tc133_division_remainder_real_service -- --ignored --nocapture --test-threads=1
# Compiler service concurrency, publication and existing protected language regressions.
cargo test --release --lib gf130_bounded_runner_ -- --nocapture --test-threads=1
cargo test --release --lib c5_service_real_concurrent_rebuild -- --ignored --nocapture --test-threads=1
cargo test --release --lib tc126_storage_profile_real_service -- --ignored --nocapture --test-threads=1
echo 'TC133 focused guest checks passed. Run the full release library suite before merge.'
