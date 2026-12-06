#!/usr/bin/env bash
# TC124 trace repair: no installed image, identity or hosted-service mutation.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
case "${1:-}" in
  '') [[ $# -eq 0 ]] || exit 2 ;;
  --rust) [[ $# -eq 1 ]] || exit 2 ;;
  *) echo 'Usage: bash scripts/check-anka110-compiler-trace.sh [--rust]' >&2; exit 2 ;;
esac
python3 scripts/test_anka110_compiler_foundations.py
python3 scripts/check-anka109-gates.py \
  --kleis "${KLEIS_BIN:-$HOME/.cargo/bin/kleis}" \
  --kleis-root "${KLEIS_ROOT:-$HOME/git/cee/kleis}" \
  --only-compiler-trace --timeout 180
[[ "${1:-}" == --rust ]] || exit 0
export CARGO_TARGET_DIR="$PWD/target/compiler-subscript-build"
# Default 4096 must pass; a larger test profile is an explicit optional selection.
cargo test --release --lib tc124_compiler_trace -- --test-threads=1
cargo test --release --lib c2_admission -- --test-threads=1
cargo test --release --lib c25_publication -- --test-threads=1
cargo test --release --lib c5_service_real_concurrent_rebuild -- --ignored --nocapture --test-threads=1
