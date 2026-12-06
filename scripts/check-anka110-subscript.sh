#!/usr/bin/env bash
# TC124 compiler development only; no installed selection or hosted boot mutation.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
case "${1:-}" in
  '') [[ $# -eq 0 ]] || exit 2 ;;
  --rust) [[ $# -eq 1 ]] || exit 2 ;;
  *) echo 'Usage: bash scripts/check-anka110-subscript.sh [--rust]' >&2; exit 2 ;;
esac
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/test_anka110_compiler_comments.py
python3 scripts/test_anka110_bootstrap_tables.py
python3 scripts/test_anka110_short_circuit.py
python3 scripts/test_anka110_main_entry.py
python3 scripts/test_anka110_subscript.py
python3 scripts/check-anka109-gates.py \
  --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
  --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
  --only-subscript --timeout 180
python3 scripts/check-anka109-gates.py \
  --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
  --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
  --only-compiler-trace --timeout 180
if [[ "${1:-}" != --rust ]]; then
  echo 'TC124 native/formal checks passed. Rust/real guest acceptance remains for the laptop.'
  exit 0
fi
export CARGO_TARGET_DIR="$PWD/target/compiler-subscript-build"
export ANKA_PRODUCER_TIMEOUT_SECS="${ANKA_PRODUCER_TIMEOUT_SECS:-900}"
# Both include the new TC124 fixtures; Stage-3 protected output and ABI-2
# execution are separate compiler paths. Share each expensive fixed point.
cargo test --release --lib tc124_compiler_trace -- --test-threads=1
cargo test --release --lib p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address -- --nocapture --test-threads=1
cargo test --release --lib c5_service_real_concurrent_rebuild -- --ignored --nocapture --test-threads=1
cargo test --release --lib tc123_ -- --test-threads=1
cargo test --release --lib ankald_tests -- --test-threads=1
cargo test --release --lib application_entry -- --test-threads=1
cargo test --release --lib sr110_live_kernel -- --test-threads=1
cargo test --release --lib rr110_boot -- --test-threads=1
echo 'TC124 focused guest checks passed. Run the full release library suite before merge.'
