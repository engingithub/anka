#!/usr/bin/env bash
# TC120: no enrollment, migration, permission grant or hosted boot.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
case "${1:-}" in
  '') [[ $# -eq 0 ]] || exit 2 ;;
  --rust) [[ $# -eq 1 ]] || exit 2 ;;
  *) echo 'Usage: bash scripts/check-anka110-compiler-comments.sh [--rust]' >&2; exit 2 ;;
esac
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/test_anka110_compiler_comments.py
python3 scripts/check-anka109-gates.py \
  --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
  --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
  --only-compiler-comments --timeout 180
if [[ "${1:-}" != --rust ]]; then
  echo 'TC120 contract/native checks passed. Guest acceptance remains pending; run with --rust on the laptop.'
  exit 0
fi
# Always use this separate directory, even if the shell has another target set.
# Do not overwrite any executable bound into the accepted hosted installation.
export CARGO_TARGET_DIR="$PWD/target/compiler-comments-build"
export ANKA_PRODUCER_TIMEOUT_SECS="${ANKA_PRODUCER_TIMEOUT_SECS:-900}"
cargo test --release --lib tc120_ -- --nocapture --test-threads=1
cargo test --release --lib p105_ -- --nocapture --test-threads=1
cargo test --release --lib g110_stage3_else_arms_fit_bootstrap_grammar -- --test-threads=1
cargo test --release --lib c3_workspace_retry_producer_fits_bootstrap_function_directory -- --test-threads=1
# Rebuilds the actual CC2 fixed point, then exercises the protected producer,
# direct comment rejection and concurrent retry/publication using real guests.
cargo test --release --lib p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address -- --nocapture --test-threads=1
cargo test --release --lib c2_preprocess_storage_real_include_growth -- --ignored --nocapture --test-threads=1
cargo test --release --lib c5_service_real_concurrent_rebuild -- --ignored --nocapture --test-threads=1
echo 'TC120 focused guest checks passed. Run the full release library suite before merge; installed runtime is unchanged.'
