#!/usr/bin/env bash
# TC187. Native runs never invoke Cargo. Guest acceptance runs on the laptop.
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
root=${TC187_RESULTS_ROOT:-"$PWD/target/fd-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
export TC187_INPUTS="$out/inputs"
echo "TC187 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
nano_policy=${ANKA_COMPILER_RUN_CONFIG-$PWD/docs/pp136-workspace/nano-curses-compiler-run.conf}
shasum -a 256 "$ANKA_APPLICATION_RUN_CONFIG" "$nano_policy" \
  "${ANKA_COMPILER_RUN_CONFIG-config/compiler-run.conf}" "${ANKA_STRUCTURES_CONFIG-config/structures.conf}" \
  "${ANKA_LINKER_MEMORY_CONFIG-config/linker-memory-large.conf}" \
  config/{nano-target.json,stdio.conf,directories.conf,ordinary-file-snapshots.conf} \
  third_party/{dependencies.lock.json,gnu-regex/build.json} \
  userspace/include/{fcntl,unistd,stdio,errno,sys/stat,anka/fd}.h \
  userspace/lib/{stdio,errno,format,dirent,locale,fd}.c userspace/bin/fd_probe.c \
  scripts/fixtures/fd/transport.c scripts/stdio-native-{prefix,suffix}.c \
  scripts/{anka_nano_target,anka_nano_curses,anka_nano_fd,test_anka110_fd,test_anka110_fd_host}.py \
  scripts/check-anka110-fd*.sh theories/anka110_fd{,_core}.kleis \
  src/anka64/{userspace_rebuild,userspace_rebuild/fd_tests,os/guest_directories}.rs \
  src/anka64/authority_persistence/ordinary_file/{directories,snapshots,snapshots/codec,snapshots/tests}.rs \
  userspace/system/compiler/{ankapp,ankacc2_stage3,ankacc2_abi2,ankald}.c > "$out/sources.sha256"
if [[ $mode == --formal || $mode == --all ]]; then
    TC187_LOG_DIR="$out/formal" bash scripts/check-anka110-fd.sh
fi
if [[ $mode == --gnu || $mode == --all ]]; then
    python3 scripts/anka_nano_fd.py "$out/inventory.json"
    mkdir "$out/nano"
    ANKA_COMPILER_RUN_CONFIG="$nano_policy" python3 scripts/anka_nano_curses.py "$out/nano"
    python3 - "$out/nano/nano.json" <<'PYTHON'
import json,sys
rows = json.load(open(sys.argv[1]))['rows']
for row in rows:
    pp = row['preprocessing']
    if pp['status'] and pp['site']['text'].strip() in ('#include <fcntl.h>', '#include <unistd.h>'):
        raise SystemExit(row['file'])
print('TC187 full source preprocessing passed',sum(not r['preprocessing']['status'] for r in rows),'of',len(rows))
PYTHON
fi
if [[ $mode == --native || $mode == --probe || $mode == --all ]]; then
    python3 scripts/test_anka110_nano_target.py
    python3 scripts/test_anka110_fd_host.py
    python3 scripts/test_anka110_fd.py "$TC187_INPUTS"
    (cd "$TC187_INPUTS" && shasum -a 256 -c inputs.sha256)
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
    cargo test --release --locked --lib tc187_truncate_ -- --nocapture --test-threads=1 2>&1 | tee "$out/snapshots.log"
    grep -Fq 'test result: ok. 3 passed; 0 failed' "$out/snapshots.log"
    if [[ $mode == --all ]]; then
        python3 scripts/generate-anka110-stdio-execution.py --check
        cargo test --release --locked --lib stdio_execution_tests::tc145_ -- --nocapture --test-threads=1 2>&1 | tee "$out/stdio.log"
        grep -Fq 'test result: ok. 2 passed; 0 failed' "$out/stdio.log"
    fi
    rust_case userspace_rebuild::fd_tests::tc187_protected_fd
    grep -Fq 'TC187 protected fd passed' "$out/tc187_protected_fd.log"
    (cd "$TC187_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
shasum -a 256 -c "$out/sources.sha256" >/dev/null
echo "TC187 $mode passed"
