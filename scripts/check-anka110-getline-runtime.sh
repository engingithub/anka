#!/usr/bin/env bash
# TC202. Native runs never invoke Cargo. Guest acceptance runs on the laptop.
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
root=${TC202_RESULTS_ROOT:-"$PWD/target/getline-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
export TC202_INPUTS="$out/inputs"
echo "TC202 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
shasum -a 256 "$ANKA_APPLICATION_RUN_CONFIG" \
  "${ANKA_COMPILER_RUN_CONFIG-config/compiler-run.conf}" "${ANKA_STRUCTURES_CONFIG-config/structures.conf}" \
  config/stdio.conf scripts/anka_stdio_native.py scripts/stdio-native-{prefix,suffix}.c config/nano-target.json third_party/{dependencies.lock.json,gnu-regex/build.json} \
  userspace/include/{errno,stdio,stdlib,sys/types,anka/stdio_internal}.h userspace/lib/{errno,stdio,format,locale,dirent,fd}.c userspace/bin/getline_probe.c \
  scripts/fixtures/getline/nano.json scripts/{anka_nano_getline,test_anka110_getline,test_anka110_getline_host,test_anka110_fd_host}.py \
  scripts/check-anka110-getline*.sh theories/anka110_getline{,_core}.kleis \
  src/anka64/{userspace_rebuild,userspace_rebuild/getline_tests}.rs \
  userspace/system/compiler/{ankapp,ankacc2_stage3,ankacc2_abi2,ankald}.c > "$out/sources.sha256"
if [[ $mode == --formal || $mode == --all ]]; then
    TC202_LOG_DIR="$out/formal" bash scripts/check-anka110-getline.sh
fi
if [[ $mode == --gnu || $mode == --all ]]; then
    python3 scripts/anka_nano_getline.py "$out/inventory.json"
fi
if [[ $mode == --native || $mode == --probe || $mode == --all ]]; then
    python3 scripts/test_anka110_nano_target.py
    python3 scripts/test_anka110_fd_host.py
    python3 scripts/test_anka110_getline_host.py
    python3 scripts/test_anka110_getline.py "$TC202_INPUTS"
    (cd "$TC202_INPUTS" && shasum -a 256 -c inputs.sha256)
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
    if [[ $mode == --all ]]; then
        python3 scripts/generate-anka110-stdio-execution.py --check
        cargo test --release --locked --lib stdio_execution_tests::tc145_ -- --nocapture --test-threads=1 2>&1 | tee "$out/stdio.log"
        grep -Fq 'test result: ok. 2 passed; 0 failed' "$out/stdio.log"
    fi
    rust_case userspace_rebuild::getline_tests::tc202_protected_getline
    grep -Fq 'TC202 protected getline passed' "$out/tc202_protected_getline.log"
    (cd "$TC202_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
shasum -a 256 -c "$out/sources.sha256" >/dev/null
echo "TC202 $mode passed"
