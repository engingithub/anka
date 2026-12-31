#!/usr/bin/env bash
# TC207. Native runs never invoke Cargo. Guest acceptance runs on the laptop.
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
root=${TC207_RESULTS_ROOT:-"$PWD/target/realpath-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
export TC207_INPUTS="$out/inputs"
echo "TC207 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
shasum -a 256 "$ANKA_APPLICATION_RUN_CONFIG" \
  "${ANKA_COMPILER_RUN_CONFIG-config/compiler-run.conf}" "${ANKA_STRUCTURES_CONFIG-config/structures.conf}" \
  config/stdio.conf scripts/anka_stdio_native.py scripts/stdio-native-{prefix,suffix}.c config/nano-target.json third_party/{dependencies.lock.json,gnu-regex/build.json} \
  userspace/include/{errno,stdio,stdlib,unistd,fcntl,anka/fd,sys/types,anka/stdio_internal}.h userspace/lib/{errno,stdio,format,locale,dirent,fd}.c userspace/bin/realpath_probe.c \
  scripts/fixtures/realpath/* scripts/fixtures/fd/transport.c scripts/fixtures/access/receipts.c scripts/{anka_nano_realpath,test_anka110_realpath,test_anka110_realpath_host,test_anka110_fd_host}.py \
  scripts/check-anka110-realpath*.sh theories/anka110_realpath{,_core}.kleis \
  src/anka64/authority_persistence/ordinary_file/{directories,directories/tests,snapshots}.rs \
  src/anka64/os/guest_directories{.rs,/adapters.rs,/tests/adapters.rs} src/anka64/fabric/heap/application.rs config/{directories,ordinary-file-snapshots,nano-adapters}.conf \
  src/anka64/{userspace_rebuild,userspace_rebuild/realpath_tests}.rs \
  userspace/system/compiler/{ankapp,ankacc2_stage3,ankacc2_abi2,ankald}.c > "$out/sources.sha256"
if [[ $mode == --formal || $mode == --all ]]; then
    TC207_LOG_DIR="$out/formal" bash scripts/check-anka110-realpath.sh
fi
if [[ $mode == --gnu || $mode == --all ]]; then
    python3 scripts/anka_nano_realpath.py "$out/inventory.json"
    bash scripts/check-anka110-nano-inventory.sh --all
fi
if [[ $mode == --native || $mode == --probe || $mode == --all ]]; then
    python3 scripts/test_anka110_nano_target.py
    python3 scripts/test_anka110_realpath_host.py
    python3 scripts/test_anka110_fd_host.py
    PYTHONPATH=scripts python3 -c 'from test_anka110_fd_host import run; run(access=True)'
    python3 scripts/test_anka110_realpath.py "$TC207_INPUTS"
    (cd "$TC207_INPUTS" && shasum -a 256 -c inputs.sha256)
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
        cargo test --release --locked --lib tc203_access_ -- --test-threads=1 2>&1 | tee "$out/authority.log"
        grep -Fq 'test result: ok. 2 passed; 0 failed' "$out/authority.log"
    fi
    cargo test --release --locked --lib tc207_realpath_crosses_a_heap_window -- --test-threads=1 2>&1 | tee "$out/window.log"
    grep -Fq 'test result: ok. 1 passed; 0 failed' "$out/window.log"
    rust_case userspace_rebuild::realpath_tests::tc207_protected_realpath
    grep -Fq 'TC207 protected realpath passed' "$out/tc207_protected_realpath.log"
    (cd "$TC207_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
shasum -a 256 -c "$out/sources.sha256" >/dev/null
echo "TC207 $mode passed"
