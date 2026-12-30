#!/usr/bin/env bash
# TC188. Native runs never invoke Cargo. Guest acceptance runs on the laptop.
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
export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG-$PWD/config/compiler-storage-tc163.conf}"
export ANKA_COMPILER_SERVICE_MEMORY_CONFIG="${ANKA_COMPILER_SERVICE_MEMORY_CONFIG-$PWD/config/compiler-service-memory-tc163.conf}"
root=${TC188_RESULTS_ROOT:-"$PWD/target/getopt-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
export TC188_INPUTS="$out/inputs"
echo "TC188 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
nano_policy=${ANKA_COMPILER_RUN_CONFIG-$PWD/docs/pp136-workspace/nano-curses-compiler-run.conf}
shasum -a 256 "$ANKA_APPLICATION_RUN_CONFIG" "$nano_policy" \
  "${ANKA_COMPILER_RUN_CONFIG-config/compiler-run.conf}" "${ANKA_STRUCTURES_CONFIG-config/structures.conf}" \
  "${ANKA_LINKER_MEMORY_CONFIG-config/linker-memory-large.conf}" \
  "$ANKA_COMPILER_STORAGE_CONFIG" "$ANKA_COMPILER_SERVICE_MEMORY_CONFIG" config/nano-target.json third_party/{dependencies.lock.json,gnu-regex/build.json} \
  userspace/include/{getopt,anka/argv,stddef}.h userspace/lib/getopt.c userspace/bin/getopt_probe.c \
  scripts/fixtures/getopt/{driver.c,host.c,rebuild.c,nano.json} \
  scripts/{anka_nano_target,anka_nano_curses,anka_nano_getopt,test_anka110_getopt,test_anka110_getopt_host}.py \
  scripts/check-anka110-getopt*.sh theories/anka110_getopt{,_core}.kleis \
  src/anka64/{userspace_rebuild,userspace_rebuild/getopt_tests}.rs \
  userspace/system/compiler/{ankapp,ankacc2_stage3,ankacc2_abi2,ankald}.c > "$out/sources.sha256"
if [[ $mode == --formal || $mode == --all ]]; then
    TC188_LOG_DIR="$out/formal" bash scripts/check-anka110-getopt.sh
fi
if [[ $mode == --gnu || $mode == --all ]]; then
    python3 scripts/anka_nano_getopt.py "$out/inventory.json"
    mkdir "$out/nano"
    ANKA_COMPILER_RUN_CONFIG="$nano_policy" python3 scripts/anka_nano_curses.py "$out/nano"
    python3 - "$out/nano/nano.json" <<'PYTHON'
import json,sys
rows = json.load(open(sys.argv[1]))['rows']
nano=next(row for row in rows if row['file']=='src/nano.c')
if nano['preprocessing']['status'] or '@anka/getopt.h' not in nano['member_sha256']:
    raise SystemExit('nano.c must reach both compilers with target getopt.h')
print('TC188 full source preprocessing passed',sum(not r['preprocessing']['status'] for r in rows),'of',len(rows))
PYTHON
fi
if [[ $mode == --native || $mode == --probe || $mode == --all ]]; then
    python3 scripts/test_anka110_nano_target.py
    python3 scripts/test_anka110_getopt_host.py
    python3 scripts/test_anka110_getopt.py "$TC188_INPUTS"
    (cd "$TC188_INPUTS" && shasum -a 256 -c inputs.sha256)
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
    rust_case userspace_rebuild::getopt_tests::tc188_protected_getopt
    grep -Fq 'TC188 protected getopt passed' "$out/tc188_protected_getopt.log"
    if [[ $mode == --all ]]; then
        python3 scripts/test_anka110_struct_values.py
        rust_case userspace_rebuild::getopt_tests::tc188_guest_getopt
        grep -Fq 'TC188 both paths complete cases=1' "$out/tc188_guest_getopt.log"
    fi
    (cd "$TC188_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
shasum -a 256 -c "$out/sources.sha256" >/dev/null
echo "TC188 $mode passed"
