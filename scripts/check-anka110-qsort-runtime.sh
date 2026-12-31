#!/usr/bin/env bash
# TC206. Native runs never invoke Cargo. Guest acceptance uses the release Rust harness.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---native}
if (( $# > 1 )); then exit 2; fi
case "$mode" in --native|--formal|--gnu|--probe|--all) ;;
    *) echo "Select --native, --formal, --gnu, --probe or --all" >&2; exit 2 ;;
esac
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/integer-header-build}"
export ANKA_APPLICATION_RUN_CONFIG="${ANKA_APPLICATION_RUN_CONFIG-$PWD/config/application-run.conf}"
root=${TC206_RESULTS_ROOT:-"$PWD/target/qsort-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
export TC206_INPUTS="$out/inputs"
echo "TC206 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
shasum -a 256 "$ANKA_APPLICATION_RUN_CONFIG" \
  "${ANKA_COMPILER_RUN_CONFIG-config/compiler-run.conf}" "${ANKA_STRUCTURES_CONFIG-config/structures.conf}" \
  "${ANKA_LOCALE_CONFIG-config/locale.conf}" \
  config/nano-target.json third_party/{dependencies.lock.json,gnu-regex/build.json} \
  userspace/include/{stddef,stdlib}.h userspace/lib/qsort.c src/anka64/os/strings.rs userspace/bin/qsort_probe.c \
  scripts/{test_anka110_qsort,test_anka110_qsort_host}.py \
  scripts/check-anka110-qsort*.sh theories/anka110_qsort{,_core}.kleis \
  src/anka64/{userspace_rebuild,userspace_rebuild/qsort_tests}.rs \
  userspace/system/compiler/{ankapp,ankacc2_stage3,ankacc2_abi2,ankald}.c > "$out/sources.sha256"
if [[ $mode == --formal || $mode == --all ]]; then
    TC206_LOG_DIR="$out/formal" bash scripts/check-anka110-qsort.sh
fi
if [[ $mode == --gnu || $mode == --all ]]; then
    bash scripts/check-anka110-nano-inventory.sh --all
fi
if [[ $mode == --native || $mode == --probe || $mode == --all ]]; then
    python3 scripts/test_anka110_nano_target.py
    python3 scripts/test_anka110_qsort_host.py
    python3 scripts/test_anka110_qsort.py "$TC206_INPUTS"
    (cd "$TC206_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
rust_case() {
    local name=$1 log="$out/${1##*::}.log"
    cargo test --release --locked --lib "anka64::$name" -- --exact --ignored --nocapture --test-threads=1 \
        2>&1 | tee "$log"
    grep -Fq 'test result: ok. 1 passed; 0 failed' "$log"
}
if [[ $mode == --probe || $mode == --all ]]; then
    export ANKA_EXECUTION_DEBUG="${ANKA_EXECUTION_DEBUG-1}"
    export ANKA_DEBUG_INTERVAL_SECS="${ANKA_DEBUG_INTERVAL_SECS-30}"
    export ANKA_TC185_TRACE=1
    rust_case userspace_rebuild::qsort_tests::tc206_protected_qsort
    grep -Fq 'TC206 protected qsort passed' "$out/tc206_protected_qsort.log"
    (cd "$TC206_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
shasum -a 256 -c "$out/sources.sha256" >/dev/null
echo "TC206 $mode passed"
