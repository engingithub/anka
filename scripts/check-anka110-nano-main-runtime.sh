#!/usr/bin/env bash
# TC198. The probe admits the relocatable object. No editor executable is linked.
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
export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG-$PWD/docs/pp136-workspace/nano-main-compiler-run.conf}"
export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG-$PWD/config/compiler-storage-tc163.conf}"
export ANKA_COMPILER_SERVICE_MEMORY_CONFIG="${ANKA_COMPILER_SERVICE_MEMORY_CONFIG-$PWD/config/compiler-service-memory-tc163.conf}"
if [[ -z ${ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES+x} && -z ${ANKA_REGEX_AUDIT_CONFIG+x} ]]; then
    ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES=$(PYTHONPATH=scripts python3 -c 'from anka_regex_audit import selected_policy; print(selected_policy("ANKA_COMPILER_RUN_CONFIG","compiler-run.conf")["application_output_bytes"])')
    export ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES
fi
root=${TC198_RESULTS_ROOT:-"$PWD/target/nano-main-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
export TC198_INPUTS="$out/inputs"
echo "TC198 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
shasum -a 256 "$ANKA_COMPILER_RUN_CONFIG" "$ANKA_COMPILER_STORAGE_CONFIG" "$ANKA_COMPILER_SERVICE_MEMORY_CONFIG" \
  "${ANKA_STRUCTURES_CONFIG-config/structures.conf}" "${ANKA_NANO_SIGNALS_CONFIG-config/nano-signals.conf}" \
  "${ANKA_REGEX_AUDIT_CONFIG-config/regex-audit.json}" config/nano-target.json \
  third_party/{dependencies.lock.json,gnu-regex/build.json} userspace/lib/nano_command.c \
  scripts/fixtures/*/nano.json scripts/anka_nano_*.py scripts/{anka_regex_audit,anka_preprocessing_native}.py \
  scripts/test_anka110_{nano_main,compiler_workspace_retry,nano_target,loop_termination,goto_runtime,c32_runtime}.py \
  scripts/check-anka110-{nano-main-runtime,loop-termination}.sh theories/anka110_loop_termination{,_core}.kleis \
  src/anka64/{userspace_rebuild,userspace_rebuild/nano_main_tests,compiler_adapter/resources/growth/workspace}.rs \
  userspace/system/compiler/{ankapp,ankacc2_stage3,ankacc2_abi2,ankald}.c > "$out/sources.sha256"
if [[ $mode == --formal || $mode == --all ]]; then
    TC177_LOG_DIR="$out/formal" bash scripts/check-anka110-loop-termination.sh
fi
if [[ $mode == --gnu || $mode == --all ]]; then
    python3 scripts/anka_nano_command_port.py "$out/port.json"
    for tool in exit getopt getpid strerror getenv signals conditional commands catalog bounds; do
        python3 "scripts/anka_nano_$tool.py" "$out/$tool.json"
    done
fi
if [[ $mode != --formal ]]; then
    python3 scripts/test_anka110_nano_main.py "$TC198_INPUTS"
    (cd "$TC198_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
if [[ $mode == --native || $mode == --all ]]; then
    python3 scripts/test_anka110_nano_target.py
    python3 scripts/test_anka110_loop_termination.py
fi
rust_case() {
    local name=$1 log="$out/$1.log"
    cargo test --release --locked --lib "anka64::userspace_rebuild::nano_main_tests::$name" \
        -- --exact --ignored --nocapture --test-threads=1 2>&1 | tee "$log"
    grep -Fq 'test result: ok. 1 passed; 0 failed' "$log"
}
if [[ $mode == --probe || $mode == --all ]]; then
    rust_case tc198_nano_admission
    grep -Fq 'TC198 protected module admitted' "$out/tc198_nano_admission.log"
    if [[ $mode == --all ]]; then
        export ANKA_EXECUTION_DEBUG="${ANKA_EXECUTION_DEBUG-1}"
        export ANKA_DEBUG_INTERVAL_SECS="${ANKA_DEBUG_INTERVAL_SECS-30}"
        export ANKA_DEBUG_TIMEOUT_SECS="${ANKA_DEBUG_TIMEOUT_SECS-0}"
        rust_case tc198_nano_both_paths
        grep -Fq 'TC198 exact fixed point AOM=' "$out/tc198_nano_both_paths.log"
        grep -Fq 'TC198 both paths matched nano.c bytes=' "$out/tc198_nano_both_paths.log"
    fi
    (cd "$TC198_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
shasum -a 256 -c "$out/sources.sha256" >/dev/null
echo "TC198 $mode passed"
