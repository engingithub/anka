#!/usr/bin/env bash
# TC212. Native runs never invoke Cargo. Guest acceptance runs on the laptop.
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
export ANKA_APPLICATION_RUN_CONFIG="${ANKA_APPLICATION_RUN_CONFIG-$PWD/docs/pp136-workspace/curses-application-run.conf}"
root=${TC212_RESULTS_ROOT:-"$PWD/target/curscr-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
export TC212_INPUTS="$out/inputs"
echo "TC212 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
shasum -a 256 "$ANKA_APPLICATION_RUN_CONFIG" \
  "${ANKA_COMPILER_RUN_CONFIG-config/compiler-run.conf}" "${ANKA_STRUCTURES_CONFIG-config/structures.conf}" \
  "${ANKA_LINKER_MEMORY_CONFIG-config/linker-memory-large.conf}" docs/pp136-workspace/nano-inventory-compiler-run.conf \
  "${ANKA_STDIO_CONFIG-config/stdio.conf}" config/nano-target.json third_party/{dependencies.lock.json,gnu-regex/build.json} \
  userspace/include/{limits,stddef,errno,curses,anka/screen}.h userspace/lib/{curses,screen_output,errno,stdio,format,dirent,locale,multibyte,ctype,wctype,string}.c userspace/lib/unicode/*.c userspace/bin/curscr_probe.c \
  scripts/fixtures/curscr/* scripts/fixtures/nano-inventory/diagnostic.h scripts/{anka_nano_curscr,anka_nano_command_port,anka_nano_inventory,test_anka110_curscr_host,test_anka110_curscr}.py \
  scripts/check-anka110-curscr*.sh theories/anka110_curscr{,_core}.kleis \
  src/anka64/{os,os/application_run,os/screen,os/stdio,dev_runner,dev_runner/linked_dispatch,userspace_rebuild,userspace_rebuild/curscr_tests}.rs \
  userspace/system/compiler/{ankapp,ankacc2_stage3,ankacc2_abi2,ankald}.c > "$out/sources.sha256"
if [[ $mode == --formal || $mode == --all ]]; then
    TC212_LOG_DIR="$out/formal" bash scripts/check-anka110-curscr.sh
fi
if [[ $mode == --gnu || $mode == --all ]]; then
    python3 scripts/anka_nano_curscr.py "$out/inventory.json"
    bash scripts/check-anka110-nano-inventory.sh --all
fi
if [[ $mode == --native || $mode == --probe || $mode == --all ]]; then
    python3 scripts/test_anka110_nano_target.py
    python3 scripts/test_anka110_curscr_host.py
    python3 scripts/test_anka110_curscr.py "$TC212_INPUTS"
    (cd "$TC212_INPUTS" && shasum -a 256 -c inputs.sha256)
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
    cargo test --release --locked --lib tc212_screen_ -- --test-threads=1 2>&1 | tee "$out/screen.log"
    grep -Fq 'test result: ok. 4 passed; 0 failed' "$out/screen.log"
    if [[ $mode == --all ]]; then
        cargo test --release --locked --lib tc211_clock_ -- --test-threads=1 2>&1 | tee "$out/clock.log"
        grep -Fq 'test result: ok. 4 passed; 0 failed' "$out/clock.log"
        cargo check --release --locked --lib --features qemu-kernel
    fi
    rust_case userspace_rebuild::curscr_tests::tc212_protected_curscr
    grep -Fq 'TC212 protected curscr passed' "$out/tc212_protected_curscr.log"
    (cd "$TC212_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
shasum -a 256 -c "$out/sources.sha256" >/dev/null
echo "TC212 $mode passed"
