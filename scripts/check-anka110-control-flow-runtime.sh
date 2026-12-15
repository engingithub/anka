#!/usr/bin/env bash
# TC138: deterministic native preflight precedes explicit laptop Rust acceptance.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
case "${1:-}" in
 '') [[ $# -eq 0 ]] || exit 2 ;;
 --rust|--stage3-only|--abi2-only|--p107-only|--regressions-only) [[ $# -eq 1 ]] || exit 2 ;;
 *) echo 'Usage: bash scripts/check-anka110-control-flow-runtime.sh [--rust|--stage3-only|--abi2-only|--p107-only|--regressions-only]' >&2;exit 2 ;;
esac
for check in control_flow bootstrap_source short_circuit types structures_compiler strings_compiler subscript division_remainder unary_minus comparisons main_entry compiler_output_bounds bootstrap_tables compiler_registry; do
    python3 "scripts/test_anka110_${check}.py"
done
if [[ $# -eq 0 ]]; then
    echo 'TC138 native checks passed. Run --rust locally for actual fixed point, protected execution and regressions.'
    exit 0
fi
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/compiler-strings-build}"
export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG-$PWD/config/compiler-run.conf}"
export ANKA_STRUCTURES_CONFIG="${ANKA_STRUCTURES_CONFIG-$PWD/config/structures.conf}"
export ANKA_APPLICATION_RUN_CONFIG="${ANKA_APPLICATION_RUN_CONFIG-$PWD/config/application-run.conf}"
export ANKA_DEBUG_TIMEOUT_SECS="${ANKA_DEBUG_TIMEOUT_SECS:-900}"
export ANKA_PRODUCER_TIMEOUT_SECS="${ANKA_PRODUCER_TIMEOUT_SECS:-900}"
mkdir -p target/control-flow-acceptance
run() {
    local log="$1"; shift
    python3 scripts/run-anka-debug.py --log "target/control-flow-acceptance/$log.log" -- \
      cargo test --release --lib "$@" -- --nocapture --test-threads=1
}
python3 scripts/test_anka110_execution_debug.py
if [[ "$1" == --rust ]]; then
    run contracts tc138_
    run request anka64::fabric::heap::initialization::compiler_loader::
    run loader anka64::os::compiler_retry::loader::tests::
    run publication anka64::os::compiler_retry::publication::tests::
fi
if [[ "$1" == --rust || "$1" == --stage3-only ]]; then
    python3 scripts/run-anka-debug.py --log target/control-flow-acceptance/stage3.log -- \
      cargo test --release --lib tc138_control_flow_stage3_guest -- --ignored --nocapture --test-threads=1
fi
if [[ "$1" == --rust || "$1" == --abi2-only ]]; then
    if [[ "$1" == --abi2-only ]]; then
        run compiler-lifetime tc138_compiler_lifetime_dispatch_
    fi
    python3 scripts/run-anka-debug.py --log target/control-flow-acceptance/abi2.log -- \
      cargo test --release --lib tc138_control_flow_real_service -- --ignored --nocapture --test-threads=1
fi
if [[ "$1" == --p107-only ]]; then
    run local-lifetime tc138_iteration_renewal_invalidates_aliases_and_requires_new_initialization
    run p107 p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address
fi
if [[ "$1" == --rust || "$1" == --regressions-only ]]; then
    run regressions
fi
echo 'Selected TC138 guest acceptance completed. Retain logs with this source revision.'
