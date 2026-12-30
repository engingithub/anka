#!/usr/bin/env bash
# TC189. Native runs never invoke Cargo. Guest acceptance runs on the laptop.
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
root=${TC189_RESULTS_ROOT:-"$PWD/target/exit-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
export TC189_INPUTS="$out/inputs"
echo "TC189 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
nano_policy=${ANKA_COMPILER_RUN_CONFIG-$PWD/docs/pp136-workspace/nano-curses-compiler-run.conf}
shasum -a 256 "$ANKA_APPLICATION_RUN_CONFIG" "$nano_policy" \
  "${ANKA_COMPILER_RUN_CONFIG-config/compiler-run.conf}" "${ANKA_STRUCTURES_CONFIG-config/structures.conf}" \
  "${ANKA_LINKER_MEMORY_CONFIG-config/linker-memory-large.conf}" \
  config/{nano-target.json,stdio.conf,directories.conf,ordinary-file-snapshots.conf} \
  third_party/{dependencies.lock.json,gnu-regex/build.json} \
  userspace/include/{fcntl,unistd,stdio,errno,sys/stat,stdlib,anka/fd,anka/stdio_internal}.h \
  userspace/lib/{stdio,errno,format,dirent,locale,fd,exit}.c userspace/bin/exit_probe.c \
  scripts/fixtures/exit/{trap.c,nano.json} scripts/anka_stdio_native.py scripts/stdio-native-{prefix,suffix}.c \
  scripts/{anka_nano_target,anka_nano_curses,anka_nano_exit,test_anka110_exit,test_anka110_exit_host}.py \
  scripts/check-anka110-exit*.sh theories/anka110_exit{,_core}.kleis \
  src/anka64/{userspace_rebuild,userspace_rebuild/exit_tests,userspace_rebuild/nano_adapters_tests,os/guest_directories}.rs \
  src/anka64/authority_persistence/ordinary_file/{directories,snapshots,snapshots/codec,snapshots/tests}.rs \
  userspace/system/compiler/{ankapp,ankacc2_stage3,ankacc2_abi2,ankald}.c > "$out/sources.sha256"
if [[ $mode == --formal || $mode == --all ]]; then
    TC189_LOG_DIR="$out/formal" bash scripts/check-anka110-exit.sh
fi
if [[ $mode == --gnu || $mode == --all ]]; then
    python3 scripts/anka_nano_exit.py "$out/inventory.json"
    mkdir "$out/nano"
    ANKA_COMPILER_RUN_CONFIG="$nano_policy" python3 scripts/anka_nano_curses.py "$out/nano"
    python3 - "$out/nano/nano.json" <<'PYTHON'
import json,sys
rows = json.load(open(sys.argv[1]))['rows']
nano = next(row for row in rows if row['file']=='src/nano.c')
if nano['preprocessing']['status'] or '@anka/stdlib.h' not in nano['member_sha256']:
    raise SystemExit('nano.c must reach both compilers with target stdlib.h')
for key in ('stage3','abi2'):
    result = nano['compiler'][key]
    origin = result.get('origin') or {}
    if result['status'] and (origin.get('member')!='src/nano.c' or origin.get('physical_line',0)<=263):
        raise SystemExit('review nano.c exit site '+key)
    print(key, result['status'], origin.get('physical_site'))
print('TC189 full source preprocessing passed',sum(not r['preprocessing']['status'] for r in rows),'of',len(rows))
PYTHON
fi
if [[ $mode == --native || $mode == --probe || $mode == --all ]]; then
    python3 scripts/test_anka110_nano_target.py
    python3 scripts/test_anka110_exit_host.py
    python3 scripts/test_anka110_stdio_runtime.py
    python3 scripts/test_anka110_exit.py "$TC189_INPUTS"
    (cd "$TC189_INPUTS" && shasum -a 256 -c inputs.sha256)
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
    rust_case userspace_rebuild::exit_tests::tc189_protected_exit
    grep -Fq 'TC189 protected exit passed' "$out/tc189_protected_exit.log"
    (cd "$TC189_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
shasum -a 256 -c "$out/sources.sha256" >/dev/null
echo "TC189 $mode passed"
