#!/usr/bin/env bash
# TC185. Keep native C diagnostics separate from real guest acceptance.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---native}
if (( $# > 1 )); then exit 2; fi
case "$mode" in
  --formal|--native|--gnu|--probe|--all) ;;
  *) echo "Unknown TC185 mode $mode" >&2; exit 2 ;;
esac
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG-$PWD/config/compiler-storage-tc163.conf}"
export ANKA_COMPILER_SERVICE_MEMORY_CONFIG="${ANKA_COMPILER_SERVICE_MEMORY_CONFIG-$PWD/config/compiler-service-memory-tc163.conf}"
export ANKA_APPLICATION_RUN_CONFIG="${ANKA_APPLICATION_RUN_CONFIG-$PWD/docs/pp136-workspace/regex-application-run.conf}"
# Keep the larger registry local to regex generation and execution.
structures=${ANKA_STRUCTURES_CONFIG-$PWD/docs/pp136-workspace/regex-structures.conf}
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/integer-header-build}"
root=${TC185_RESULTS_ROOT:-"$PWD/target/regex-execution"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
export TC185_INPUTS="$out/inputs"
echo "TC185 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
shasum -a 256 "$structures" src/anka64/{core,os,structures,fabric/local_frames,fabric/heap/application}.rs config/{application-run,compiler-run,linker-memory,linker-memory-large}.conf \
  "$ANKA_APPLICATION_RUN_CONFIG" "$ANKA_COMPILER_STORAGE_CONFIG" "$ANKA_COMPILER_SERVICE_MEMORY_CONFIG" \
  "${ANKA_LINKER_MEMORY_CONFIG-config/linker-memory-large.conf}" "${ANKA_COMPILER_RUN_CONFIG-config/compiler-run.conf}" \
  docs/pp136-workspace/regex-providers-compiler-run.conf third_party/dependencies.lock.json \
  third_party/gnu-regex/{build,case-folding-port,index-port,token-port}.json \
  userspace/system/compiler/{ankacc2_stage3,ankacc2_abi2,ankapp,ankald}.c \
  scripts/{anka_regex_index,anka_regex_token,anka_linker_memory,test_anka110_linker_memory,test_anka110_regex_execution,test_anka110_regex_providers}.py \
  scripts/check-anka110-regex-execution*.sh scripts/fixtures/regex-execution/consumer.c \
  theories/anka110_regex_execution{,_core}.kleis \
  src/anka64/{calls,compiler_adapter/interfaces,ankald,ankald/memory,ankald/storage,dev_runner,dev_runner/run_config,userspace_rebuild,userspace_rebuild/regex_execution_tests,scoped_pointers}.rs \
  src/anka64/os/compiler_retry/publication/{consumer,consumer_tests}.rs >"$out/inputs.sha256"
if [[ $mode == --formal || $mode == --all ]]; then
    TC185_LOG_DIR="$out/formal" bash scripts/check-anka110-regex-execution.sh
fi
if [[ $mode == --native || $mode == --all ]]; then
    python3 scripts/test_anka110_linker_memory.py
    python3 scripts/preflight-anka110-static-storage.py --output "$out/storage.json"
    python3 scripts/test_anka110_main_entry.py
    python3 scripts/test_anka110_calls_runtime.py
fi
if [[ $mode == --gnu || $mode == --probe || $mode == --all ]]; then
    # Only native generation of the full GNU translation unit requires the
    # TC182 parser and preprocessing workspace. Keep guest settings separate.
    (
      export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG-$PWD/docs/pp136-workspace/regex-providers-compiler-run.conf}"
      export ANKA_PP_WORKSPACE_BYTES="${ANKA_PP_WORKSPACE_BYTES-67108864}"
      export ANKA_PP_LOCATION_RECORDS="${ANKA_PP_LOCATION_RECORDS-393216}"
      export ANKA_REGEX_AUDIT_COMPILER_SOURCE_BYTES="${ANKA_REGEX_AUDIT_COMPILER_SOURCE_BYTES-2097152}"
      export ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES="${ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES-12582912}"
      ANKA_STRUCTURES_CONFIG="$structures" python3 scripts/test_anka110_regex_execution.py "$TC185_INPUTS"
    )
    (cd "$TC185_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
rust_case() {
    local name=$1 log="$out/${1##*::}.log"
    shift
    cargo test --release --locked --lib "anka64::$name" -- --exact --nocapture --test-threads=1 "$@" \
        2>&1 | tee "$log"
    grep -Fq 'test result: ok. 1 passed; 0 failed' "$log"
}
if [[ $mode == --all ]]; then
    rust_case calls::tests::tc144_call_contract_mutations_and_limits_fail_closed
    rust_case compiler_run_config::tests::tc144_call_policy_is_independent_exact_and_never_clamped
    rust_case ankald::storage::tests::c2_linker_storage_geometry_and_profile_are_checked_before_machine
    rust_case ankald::run_config_tests::tc140_linker_memory_refuses_private_heap_overlap
    rust_case dev_runner::run_config::tests::tc135_application_stack_geometry_is_configurable
    rust_case os::compiler_retry::publication::consumer::tests::c4_consumer_actual_guest_links_kernel_publication_with_capacity_parity
fi
if [[ $mode == --probe || $mode == --all ]]; then
    export ANKA_EXECUTION_DEBUG="${ANKA_EXECUTION_DEBUG-1}"
    export ANKA_DEBUG_TIMEOUT_SECS="${ANKA_DEBUG_TIMEOUT_SECS-0}"
    export ANKA_DEBUG_INTERVAL_SECS="${ANKA_DEBUG_INTERVAL_SECS-30}"
    ANKA_STRUCTURES_CONFIG="$structures" ANKA_TC185_TRACE=1 rust_case userspace_rebuild::regex_execution_tests::tc185_protected_regex --ignored
    grep -Fq 'TC185 protected regex passed' "$out/tc185_protected_regex.log"
fi
if [[ $mode == --all ]]; then
    (cd "$TC185_INPUTS" && shasum -a 256 -c inputs.sha256)
    rust_case userspace_rebuild::regex_execution_tests::tc185_consumer_both_paths --ignored
    grep -Fq 'TC185 exact fixed point AOM=' "$out/tc185_consumer_both_paths.log"
    grep -Fq 'TC185 both paths matched consumer' "$out/tc185_consumer_both_paths.log"
fi
echo "TC185 $mode passed"
