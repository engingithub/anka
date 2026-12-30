#!/usr/bin/env bash
# TC190. Native runs never invoke Cargo. Guest acceptance runs on the laptop.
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
root=${TC190_RESULTS_ROOT:-"$PWD/target/getpid-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
export TC190_INPUTS="$out/inputs"
echo "TC190 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
nano_policy=${ANKA_COMPILER_RUN_CONFIG-$PWD/docs/pp136-workspace/nano-curses-compiler-run.conf}
shasum -a 256 "$ANKA_APPLICATION_RUN_CONFIG" "$nano_policy" \
  "${ANKA_COMPILER_RUN_CONFIG-config/compiler-run.conf}" "${ANKA_STRUCTURES_CONFIG-config/structures.conf}" \
  "${ANKA_LINKER_MEMORY_CONFIG-config/linker-memory-large.conf}" \
  config/{nano-target.json,stdio.conf,directories.conf,ordinary-file-snapshots.conf} \
  third_party/{dependencies.lock.json,gnu-regex/build.json} \
  userspace/include/{fcntl,unistd,stdio,errno,sys/stat,sys/types,stdlib,anka/fd,anka/stdio_internal}.h \
  userspace/lib/{stdio,errno,format,dirent,locale,getpid}.c userspace/bin/getpid_probe.c \
  scripts/fixtures/getpid/nano.json scripts/anka_stdio_native.py scripts/stdio-native-{prefix,suffix}.c \
  scripts/{anka_nano_target,anka_nano_curses,anka_nano_getpid,test_anka110_getpid,test_anka110_fd_host,test_anka110_stdio_runtime,test_anka110_nano_target}.py \
  scripts/check-anka110-getpid*.sh theories/anka110_getpid{,_core}.kleis \
  src/anka64/{userspace_rebuild,userspace_rebuild/getpid_tests,os,os/application_run,core}.rs \
  src/anka64/authority_persistence/ordinary_file/{directories,snapshots,snapshots/codec,snapshots/tests}.rs \
  userspace/system/compiler/{ankapp,ankacc2_stage3,ankacc2_abi2,ankald}.c > "$out/sources.sha256"
if [[ $mode == --formal || $mode == --all ]]; then
    TC190_LOG_DIR="$out/formal" bash scripts/check-anka110-getpid.sh
fi
if [[ $mode == --gnu || $mode == --all ]]; then
    python3 scripts/anka_nano_getpid.py "$out/inventory.json"
    mkdir "$out/nano"
    ANKA_COMPILER_RUN_CONFIG="$nano_policy" python3 scripts/anka_nano_curses.py "$out/nano"
    python3 - "$out/nano/nano.json" <<'PYTHON'
import json,sys
rows = json.load(open(sys.argv[1]))['rows']
nano = next(row for row in rows if row['file']=='src/nano.c')
if nano['preprocessing']['status'] or '@anka/unistd.h' not in nano['member_sha256']:
    raise SystemExit('nano.c must reach both compilers with target unistd.h')
for key in ('stage3','abi2'):
    result = nano['compiler'][key]
    origin = result.get('origin') or {}
    if result['status'] and (origin.get('member')!='src/nano.c' or origin.get('physical_line',0)<=332):
        raise SystemExit('review nano.c getpid site '+key)
    print(key, result['status'], origin.get('physical_site'))
print('TC190 full source preprocessing passed',sum(not r['preprocessing']['status'] for r in rows),'of',len(rows))
PYTHON
fi
if [[ $mode == --native || $mode == --probe || $mode == --all ]]; then
    python3 scripts/test_anka110_nano_target.py
    python3 scripts/test_anka110_fd_host.py
    python3 scripts/test_anka110_stdio_runtime.py
    python3 scripts/test_anka110_getpid.py "$TC190_INPUTS"
    (cd "$TC190_INPUTS" && shasum -a 256 -c inputs.sha256)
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
    cargo test --release --locked --lib 'os::tests::tc190_getpid_' -- --nocapture --test-threads=1 2>&1 | tee "$out/kernel.log"
    grep -Fq 'test result: ok. 2 passed; 0 failed' "$out/kernel.log"
    if [[ $mode == --all ]]; then
        python3 scripts/generate-anka110-stdio-execution.py --check
        cargo test --release --locked --lib stdio_execution_tests::tc145_ -- --nocapture --test-threads=1 2>&1 | tee "$out/stdio.log"
        grep -Fq 'test result: ok. 2 passed; 0 failed' "$out/stdio.log"
    fi
    rust_case userspace_rebuild::getpid_tests::tc190_protected_getpid
    grep -Fq 'TC190 protected getpid passed' "$out/tc190_protected_getpid.log"
    (cd "$TC190_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
shasum -a 256 -c "$out/sources.sha256" >/dev/null
echo "TC190 $mode passed"
