#!/usr/bin/env bash
# TC193. Native runs never invoke Cargo. Guest acceptance runs on the laptop.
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
root=${TC193_RESULTS_ROOT:-"$PWD/target/nano_signals-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
export TC193_INPUTS="$out/inputs"
echo "TC193 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
nano_policy=${ANKA_COMPILER_RUN_CONFIG-$PWD/docs/pp136-workspace/nano-curses-compiler-run.conf}
shasum -a 256 "$ANKA_APPLICATION_RUN_CONFIG" "$nano_policy" \
  "${ANKA_COMPILER_RUN_CONFIG-config/compiler-run.conf}" "${ANKA_STRUCTURES_CONFIG-config/structures.conf}" \
  "${ANKA_LINKER_MEMORY_CONFIG-config/linker-memory-large.conf}" \
  config/nano-target.json "${ANKA_NANO_SIGNALS_CONFIG-$PWD/config/nano-signals.conf}" \
  third_party/{dependencies.lock.json,gnu-regex/build.json} \
  userspace/include/{fcntl,signal,errno,stdlib,anka/signal_adapter,anka/signal_internal,anka/native_event,anka/terminal,anka/nano_signals}.h \
  userspace/lib/{signal,signal_native,terminal,errno,nano_signals,nano_terminal}.c userspace/bin/{nano_signals,nano_terminal,signal_adapter,terminal_adapter}_probe.c \
  scripts/fixtures/signals/{nano.json,host.c} scripts/audit-anka110-regex.py \
  scripts/{anka_nano_target,anka_nano_curses,anka_nano_signals,anka_nano_signal_port,test_anka110_nano_signals,test_anka110_nano_signals_host,test_anka110_signal_adapter_runtime,test_anka110_terminal_native,test_anka110_nano_target}.py \
  scripts/check-anka110-nano-signals*.sh theories/anka110_nano_signals{,_core}.kleis \
  src/anka64/{userspace_rebuild,userspace_rebuild/nano_signals_tests,os/native_events/session_authority/terminal/tests}.rs \
  userspace/system/compiler/{ankapp,ankacc2_stage3,ankacc2_abi2,ankald}.c > "$out/sources.sha256"
if [[ $mode == --formal || $mode == --all ]]; then
    TC193_LOG_DIR="$out/formal" bash scripts/check-anka110-nano-signals.sh
fi
if [[ $mode == --gnu || $mode == --all ]]; then
    python3 scripts/anka_nano_signals.py "$out/inventory.json"
    mkdir "$out/nano"
    ANKA_COMPILER_RUN_CONFIG="$nano_policy" python3 scripts/anka_nano_curses.py "$out/nano"
    python3 - "$out/nano/nano.json" <<'PYTHON'
import json,sys
rows = json.load(open(sys.argv[1]))['rows']
nano = next(row for row in rows if row['file']=='src/nano.c')
if nano['preprocessing']['status'] or '@anka/signal.h' not in nano['member_sha256']:
    raise SystemExit('nano.c must reach both compilers with target signal.h')
for key in ('stage3','abi2'):
    result = nano['compiler'][key]
    origin = result.get('origin') or {}
    if result['status'] and (origin.get('member')!='src/nano.c' or origin.get('physical_line')!=944):
        raise SystemExit('review stock nano.c signal site '+key)
    print(key, result['status'], origin.get('physical_site'))
print('TC193 full source preprocessing passed',sum(not r['preprocessing']['status'] for r in rows),'of',len(rows))
PYTHON
    ANKA_COMPILER_RUN_CONFIG="$nano_policy" python3 scripts/anka_nano_signal_port.py "$out/port.json"
fi
if [[ $mode == --native || $mode == --probe || $mode == --all ]]; then
    python3 scripts/test_anka110_nano_target.py
    python3 scripts/test_anka110_nano_signals_host.py
    python3 scripts/test_anka110_signal_adapter_runtime.py
    unset ANKA_TERMINAL_NATIVE_FIXTURE
    python3 scripts/test_anka110_terminal_native.py
    python3 scripts/test_anka110_nano_signals.py "$TC193_INPUTS"
    (cd "$TC193_INPUTS" && shasum -a 256 -c inputs.sha256)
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
    export ANKA_TERMINAL_NATIVE_FIXTURE="$TC193_INPUTS/terminal.bin"
    rust_case os::native_events::session_authority::terminal::tests::sa148_terminal_native_c_protected_callback
    rust_case userspace_rebuild::nano_signals_tests::tc193_protected_nano_signals
    grep -Fq 'TC193 protected nano_signals passed' "$out/tc193_protected_nano_signals.log"
    (cd "$TC193_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
shasum -a 256 -c "$out/sources.sha256" >/dev/null
echo "TC193 $mode passed"
