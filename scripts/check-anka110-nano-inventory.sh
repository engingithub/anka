#!/usr/bin/env bash
# TC199 runs the native PP136, AnkaCC and ankald adapters only.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---all}
if (( $# > 1 )) || [[ $mode != --all && $mode != --probe ]]; then echo 'Use --probe or --all' >&2; exit 2; fi
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export ANKA_COMPILER_RUN_CONFIG="${ANKA_COMPILER_RUN_CONFIG-$PWD/docs/pp136-workspace/nano-inventory-compiler-run.conf}"
export ANKA_PP_WORKSPACE_BYTES="${ANKA_PP_WORKSPACE_BYTES-67108864}"
export ANKA_PP_LOCATION_RECORDS="${ANKA_PP_LOCATION_RECORDS-393216}"
if [[ -z ${ANKA_REGEX_AUDIT_CONFIG+x} ]]; then
    export ANKA_REGEX_AUDIT_COMPILER_SOURCE_BYTES="${ANKA_REGEX_AUDIT_COMPILER_SOURCE_BYTES-2097152}"
    export ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES="${ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES-12582912}"
fi
root=${TC199_RESULTS_ROOT:-"$PWD/target/nano-inventory"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
echo "TC199 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
shasum -a 256 "$ANKA_COMPILER_RUN_CONFIG" "${ANKA_NANO_SIGNALS_CONFIG-config/nano-signals.conf}" \
  "${ANKA_REGEX_AUDIT_CONFIG-config/regex-audit.json}" "${ANKA_STRUCTURES_CONFIG-config/structures.conf}" \
  "${ANKA_PREPROCESSING_CONFIG-config/preprocessing.conf}" config/nano-target.json \
  scripts/anka_nano_{editor,inventory,command_port,signal_port,target}.py scripts/anka_arguments.py scripts/check-anka110-nano-inventory.sh \
  userspace/include/{anka/nano_paths,strings,limits,stdlib,stdio}.h userspace/startup/arguments.c \
  third_party/dependencies.lock.json third_party/gnu-regex/*.json \
  userspace/system/compiler/{ankapp,ankacc2_stage3,ankacc2_abi2,ankald}.c > "$out/sources.sha256"
python3 scripts/anka_nano_inventory.py "$out" "$mode"
shasum -a 256 -c "$out/sources.sha256" >/dev/null
(cd "$out" && shasum -a 256 -c results.sha256)
echo "TC199 $mode passed (native inventory only)"
