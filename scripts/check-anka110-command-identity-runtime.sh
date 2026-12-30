#!/usr/bin/env bash
# TC195. Native runs never invoke Cargo. Guest acceptance runs on the laptop.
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
root=${TC195_RESULTS_ROOT:-"$PWD/target/command-identity-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
export TC195_INPUTS="$out/inputs"
echo "TC195 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
nano_policy=${ANKA_COMPILER_RUN_CONFIG-$PWD/docs/pp136-workspace/nano-curses-compiler-run.conf}
shasum -a 256 "$ANKA_APPLICATION_RUN_CONFIG" "$nano_policy" \
  "${ANKA_COMPILER_RUN_CONFIG-config/compiler-run.conf}" "${ANKA_STRUCTURES_CONFIG-config/structures.conf}" \
  "${ANKA_LINKER_MEMORY_CONFIG-config/linker-memory-large.conf}" \
  "$ANKA_COMPILER_STORAGE_CONFIG" "$ANKA_COMPILER_SERVICE_MEMORY_CONFIG" \
  config/nano-target.json "${ANKA_NANO_SIGNALS_CONFIG-config/nano-signals.conf}" third_party/{dependencies.lock.json,gnu-regex/build.json} \
  userspace/include/{stddef,stdio,stdarg,signal,fcntl,anka/nano_signals}.h \
  scripts/fixtures/{command-identity/{bind.c,probe.c,accidental.c,nano.json},signals/nano.json} \
  scripts/{anka_nano_commands,anka_nano_curses,anka_nano_signal_port,anka_nano_command_port,test_anka110_command_identity,test_anka110_callback_storage,test_anka110_function_parameters,test_anka110_bootstrap_source}.py \
  scripts/check-anka110-command-identity*.sh theories/anka110_command_identity{,_core}.kleis \
  src/anka64/{userspace_rebuild,userspace_rebuild/command_identity_tests,userspace_rebuild/c32_tests,userspace_rebuild/compiler_cases}.rs \
  userspace/lib/nano_command.c scripts/audit-anka110-regex.py \
  userspace/system/compiler/{ankapp,ankacc2_stage3,ankacc2_abi2,ankald}.c > "$out/sources.sha256"
if [[ $mode == --formal || $mode == --all ]]; then
    TC195_LOG_DIR="$out/formal" bash scripts/check-anka110-command-identity.sh
fi
if [[ $mode == --gnu || $mode == --all ]]; then
    python3 scripts/anka_nano_commands.py "$out/inventory.json"
    ANKA_COMPILER_RUN_CONFIG="$nano_policy" python3 scripts/anka_nano_command_port.py "$out/port.json"
    mkdir "$out/nano"
    ANKA_COMPILER_RUN_CONFIG="$nano_policy" python3 scripts/anka_nano_curses.py "$out/nano"
fi
if [[ $mode == --native || $mode == --probe || $mode == --all ]]; then
    python3 scripts/test_anka110_command_identity.py "$TC195_INPUTS"
    (cd "$TC195_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
if [[ $mode == --native || $mode == --all ]]; then
    "${CC:-cc}" -std=c11 -Wall -Wextra -Werror userspace/lib/nano_command.c \
        scripts/fixtures/command-identity/{bind,probe}.c -o "$out/dispatch"
    status=0
    "$out/dispatch" || status=$?
    [[ $status == 42 ]]
    echo "TC195 host dispatch exited $status"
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
    rust_case userspace_rebuild::command_identity_tests::tc195_protected_identity
    grep -Fq 'TC195 protected identity passed' "$out/tc195_protected_identity.log"
    if [[ $mode == --all ]]; then
        name=tc195_guest_fixed_point_and_both_compilers
        rust_case "userspace_rebuild::command_identity_tests::$name"
        grep -Fq 'TC195 exact fixed point AOM=' "$out/$name.log"
        grep -Fq 'TC195 both paths complete cases=12 ' "$out/$name.log"
    fi
    (cd "$TC195_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
shasum -a 256 -c "$out/sources.sha256" >/dev/null
echo "TC195 $mode passed"
