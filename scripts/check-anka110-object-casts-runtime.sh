#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if (( $# > 1 )) || [[ -n ${1-} && $1 != --guest ]]; then
    echo "Usage: bash scripts/check-anka110-object-casts-runtime.sh [--guest]" >&2
    exit 2
fi
export PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
python3 scripts/test_anka110_object_casts_runtime.py
python3 scripts/test_anka110_static_storage.py
if [[ ${1-} == --guest ]]; then
    export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG:-$PWD/config/compiler-storage-large.conf}"
    export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/integer-header-build}"
    suite=anka64::userspace_rebuild::object_casts_tests
    cargo test --release --locked --lib "${suite}::tc160_storage_preflight" -- --exact
    cargo test --release --locked --lib "${suite}::tc160_guest_fixed_point_and_both_compilers" -- --exact --ignored --nocapture --test-threads=1
fi
