#!/usr/bin/env bash
# TC194. Native runs never invoke Cargo. Guest acceptance runs on the laptop.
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
root=${TC194_RESULTS_ROOT:-"$PWD/target/callable-conditional-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
export TC194_INPUTS="$out/inputs"
echo "TC194 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
nano_policy=${ANKA_COMPILER_RUN_CONFIG-$PWD/docs/pp136-workspace/nano-curses-compiler-run.conf}
shasum -a 256 "$ANKA_APPLICATION_RUN_CONFIG" "$nano_policy" \
  "${ANKA_COMPILER_RUN_CONFIG-config/compiler-run.conf}" "${ANKA_STRUCTURES_CONFIG-config/structures.conf}" \
  "${ANKA_LINKER_MEMORY_CONFIG-config/linker-memory-large.conf}" \
  "$ANKA_COMPILER_STORAGE_CONFIG" "$ANKA_COMPILER_SERVICE_MEMORY_CONFIG" \
  config/{nano-target.json,nano-signals.conf} third_party/{dependencies.lock.json,gnu-regex/build.json} \
  userspace/include/{stddef,stdio,stdarg,signal,fcntl,anka/nano_signals}.h \
  scripts/fixtures/{callable-conditional/{probe.c,nano.json},signals/nano.json} \
  scripts/{anka_nano_conditional,anka_nano_curses,anka_nano_signal_port,test_anka110_callable_conditional,test_anka110_callback_storage,test_anka110_function_parameters,test_anka110_bootstrap_source}.py \
  scripts/check-anka110-callable-conditional*.sh theories/anka110_callable_conditional{,_core}.kleis \
  src/anka64/{userspace_rebuild,userspace_rebuild/callable_conditional_tests,userspace_rebuild/c32_tests,userspace_rebuild/compiler_cases}.rs \
  userspace/system/compiler/{ankapp,ankacc2_stage3,ankacc2_abi2,ankald}.c > "$out/sources.sha256"
if [[ $mode == --formal || $mode == --all ]]; then
    TC194_LOG_DIR="$out/formal" bash scripts/check-anka110-callable-conditional.sh
fi
if [[ $mode == --gnu || $mode == --all ]]; then
    python3 scripts/anka_nano_conditional.py "$out/inventory.json"
    ANKA_COMPILER_RUN_CONFIG="$nano_policy" python3 scripts/anka_nano_signal_port.py "$out/port.json"
    python3 - "$out/port.json" <<'PYTHON'
import json,sys
for key,result in json.load(open(sys.argv[1]))['compiler'].items():
    origin=result.get('origin') or {}
    if result['status'] and (origin.get('member')!='src/nano.c' or origin.get('physical_line',0)<=1607):
        raise SystemExit('review nano.c callable conditional '+key)
PYTHON
    mkdir "$out/nano"
    ANKA_COMPILER_RUN_CONFIG="$nano_policy" python3 scripts/anka_nano_curses.py "$out/nano"
fi
if [[ $mode == --native || $mode == --probe || $mode == --all ]]; then
    python3 scripts/test_anka110_callable_conditional.py "$TC194_INPUTS"
    (cd "$TC194_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
if [[ $mode == --native || $mode == --all ]]; then
    python3 scripts/test_anka110_bootstrap_source.py
    python3 scripts/test_anka110_callback_storage.py
    python3 scripts/test_anka110_function_parameters.py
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
    rust_case userspace_rebuild::callable_conditional_tests::tc194_protected_conditional
    grep -Fq 'TC194 protected conditional passed' "$out/tc194_protected_conditional.log"
    if [[ $mode == --all ]]; then
        name=tc194_guest_fixed_point_and_both_compilers
        rust_case "userspace_rebuild::callable_conditional_tests::$name"
        grep -Fq 'TC194 exact fixed point AOM=' "$out/$name.log"
        grep -Fq 'TC194 both paths complete cases=16 ' "$out/$name.log"
    fi
    (cd "$TC194_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
shasum -a 256 -c "$out/sources.sha256" >/dev/null
echo "TC194 $mode passed"
