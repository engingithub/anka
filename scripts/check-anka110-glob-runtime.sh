#!/usr/bin/env bash
# TC209. Native runs never invoke Cargo. Guest acceptance runs on the laptop.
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
root=${TC209_RESULTS_ROOT:-"$PWD/target/glob-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
export TC209_INPUTS="$out/inputs"
echo "TC209 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
shasum -a 256 "$ANKA_APPLICATION_RUN_CONFIG" \
  "${ANKA_COMPILER_RUN_CONFIG-config/compiler-run.conf}" "${ANKA_STRUCTURES_CONFIG-config/structures.conf}" \
  config/stdio.conf scripts/anka_stdio_native.py scripts/stdio-native-{prefix,suffix}.c config/nano-target.json third_party/{dependencies.lock.json,gnu-regex/build.json} \
  userspace/include/{glob,anka/glob_internal,errno,stdio,stdlib,unistd,fcntl,dirent,sys/stat,anka/path,anka/fd,sys/types,anka/stdio_internal}.h userspace/lib/{glob,qsort,errno,stdio,format,locale,dirent,fd,stat}.c userspace/bin/glob_probe.c \
  scripts/fixtures/glob/* scripts/fixtures/fd/transport.c scripts/fixtures/access/receipts.c scripts/{anka_nano_glob,anka_nano_command_port,anka_nano_inventory,test_anka110_glob_host,test_anka110_glob,test_anka110_realpath_host,test_anka110_fd_host}.py \
  scripts/check-anka110-glob*.sh theories/anka110_glob{,_core}.kleis \
  src/anka64/authority_persistence/ordinary_file/{directories,directories/tests,snapshots}.rs \
  src/anka64/os/guest_directories{.rs,/adapters.rs,/cwd.rs,/tests.rs,/tests/adapters.rs} src/anka64/fabric/heap/application.rs config/{directories,ordinary-file-snapshots,nano-adapters}.conf \
  src/anka64/{userspace_rebuild,userspace_rebuild/glob_tests,userspace_rebuild/file_metadata_tests}.rs \
  userspace/system/compiler/{ankapp,ankacc2_stage3,ankacc2_abi2,ankald}.c > "$out/sources.sha256"
if [[ $mode == --formal || $mode == --all ]]; then
    TC209_LOG_DIR="$out/formal" bash scripts/check-anka110-glob.sh
fi
if [[ $mode == --gnu || $mode == --all ]]; then
    python3 scripts/anka_nano_glob.py "$out/inventory.json"
    python3 scripts/test_anka110_file_metadata_compiler.py
    python3 scripts/test_anka110_nano_adapters.py
    bash scripts/check-anka110-nano-inventory.sh --all
fi
if [[ $mode == --native || $mode == --probe || $mode == --all ]]; then
    python3 scripts/test_anka110_nano_target.py
    python3 scripts/test_anka110_glob_host.py
    python3 scripts/test_anka110_realpath_host.py
    python3 scripts/test_anka110_fd_host.py
    PYTHONPATH=scripts python3 -c 'from test_anka110_fd_host import run; run(access=True)'
    python3 scripts/test_anka110_glob.py "$TC209_INPUTS"
    (cd "$TC209_INPUTS" && shasum -a 256 -c inputs.sha256)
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
    cargo test --release --locked --lib tc208_cwd_ -- --test-threads=1 2>&1 | tee "$out/cwd.log"
    grep -Fq 'test result: ok. 4 passed; 0 failed' "$out/cwd.log"
    cargo test --release --locked --lib tc207_realpath_crosses_a_heap_window -- --test-threads=1 2>&1 | tee "$out/window.log"
    grep -Fq 'test result: ok. 1 passed; 0 failed' "$out/window.log"
    rust_case userspace_rebuild::glob_tests::tc209_protected_glob
    grep -Fq 'TC209 protected glob passed' "$out/tc209_protected_glob.log"
    (cd "$TC209_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
shasum -a 256 -c "$out/sources.sha256" >/dev/null
echo "TC209 $mode passed"
