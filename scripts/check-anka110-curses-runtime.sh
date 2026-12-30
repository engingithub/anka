#!/usr/bin/env bash
# TC186. Native runs never invoke Cargo. Guest acceptance runs on the laptop.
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
root=${TC186_RESULTS_ROOT:-"$PWD/target/curses-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
export TC186_INPUTS="$out/inputs"
echo "TC186 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
nano_policy=${ANKA_COMPILER_RUN_CONFIG-$PWD/docs/pp136-workspace/nano-curses-compiler-run.conf}
shasum -a 256 "$ANKA_APPLICATION_RUN_CONFIG" "$nano_policy" \
  "${ANKA_COMPILER_RUN_CONFIG-config/compiler-run.conf}" "${ANKA_STRUCTURES_CONFIG-config/structures.conf}" \
  "${ANKA_LINKER_MEMORY_CONFIG-config/linker-memory-large.conf}" \
  config/{nano-target.json,locale.conf,stdio.conf,native-events.conf,session-authority.conf} \
  third_party/{dependencies.lock.json,gnu-regex/build.json} \
  userspace/include/{curses,anka/screen,anka/screen_terminal}.h userspace/lib/{curses,screen_terminal,terminal}.c \
  userspace/bin/curses_probe.c scripts/fixtures/curses/terminal.c \
  scripts/{anka_nano_target,anka_nano_curses,test_anka110_curses}.py scripts/check-anka110-curses*.sh \
  theories/anka110_curses{,_core}.kleis src/anka64/{userspace_rebuild,userspace_rebuild/curses_tests}.rs \
  userspace/system/compiler/{ankapp,ankacc2_stage3,ankacc2_abi2,ankald}.c > "$out/sources.sha256"
if [[ $mode == --formal || $mode == --all ]]; then
    TC186_LOG_DIR="$out/formal" bash scripts/check-anka110-curses.sh
fi
if [[ $mode == --gnu || $mode == --all ]]; then
    ANKA_COMPILER_RUN_CONFIG="$nano_policy" python3 scripts/anka_nano_curses.py "$out"
fi
if [[ $mode == --native || $mode == --probe || $mode == --all ]]; then
    python3 scripts/test_anka110_nano_target.py
    python3 scripts/test_anka110_curses.py "$TC186_INPUTS"
    (cd "$TC186_INPUTS" && shasum -a 256 -c inputs.sha256)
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
    export ANKA_TERMINAL_NATIVE_FIXTURE="$TC186_INPUTS/terminal.bin"
    rust_case os::native_events::session_authority::terminal::tests::sa148_terminal_native_c_protected_callback
    grep -Fq 'SA148 terminal protected C callback:' "$out/sa148_terminal_native_c_protected_callback.log"
    rust_case userspace_rebuild::curses_tests::tc186_protected_screen
    grep -Fq 'TC186 protected screen passed' "$out/tc186_protected_screen.log"
    (cd "$TC186_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
shasum -a 256 -c "$out/sources.sha256" >/dev/null
echo "TC186 $mode passed"
