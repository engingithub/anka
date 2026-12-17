#!/usr/bin/env bash
# Laptop Rust acceptance: compile all tests before selecting focused execution.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
mode="${1:---focused}"
[[ $# -le 1 ]] || exit 2
case "$mode" in --focused|--full-regression) ;; *)
    echo 'Usage: bash scripts/check-anka110-checked-addressing-runtime.sh [--focused|--full-regression]' >&2
    exit 2;;
esac
# Reuse the existing Cargo build directory, not a guest result or acceptance.
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR-$PWD/target/target-headers-build}"
export ANKA_PREPROCESSING_CONFIG="${ANKA_PREPROCESSING_CONFIG-$PWD/config/preprocessing.conf}"
export ANKA_COMPILER_SERVICE_MEMORY_CONFIG="${ANKA_COMPILER_SERVICE_MEMORY_CONFIG-$PWD/config/compiler-service-memory.conf}"
export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG-$PWD/config/compiler-storage-large.conf}"
export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG-$PWD/config/compiler-run.conf}"
export ANKA_APPLICATION_RUN_CONFIG="${ANKA_APPLICATION_RUN_CONFIG-$PWD/config/application-run.conf}"
mkdir -p target/checked-addressing-acceptance
run() {
    local name="$1"
    shift
    python3 scripts/run-anka-debug.py --log "target/checked-addressing-acceptance/$name.log" -- "$@"
}
run build cargo test --release --lib --no-run
if [[ "$mode" == --focused ]]; then
    run core cargo test --release --lib anka64::core:: -- --nocapture --test-threads=1
    run mappings cargo test --release --lib anka64::os::tests::p84b -- --nocapture --test-threads=1
else
    run regressions cargo test --release --lib -- --nocapture --test-threads=1
fi
echo "Selected checked-addressing checks completed ($mode). Retain logs with this source revision."
