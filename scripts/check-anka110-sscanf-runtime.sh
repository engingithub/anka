#!/usr/bin/env bash
# TC210. Native runs never invoke Cargo. Guest acceptance runs on the laptop.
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
root=${TC210_RESULTS_ROOT:-"$PWD/target/sscanf-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
export TC210_INPUTS="$out/inputs"
echo "TC210 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
shasum -a 256 "$ANKA_APPLICATION_RUN_CONFIG" \
  "${ANKA_COMPILER_RUN_CONFIG-config/compiler-run.conf}" "${ANKA_STRUCTURES_CONFIG-config/structures.conf}" \
  "${ANKA_STDIO_CONFIG-config/stdio.conf}" scripts/anka_stdio_native.py scripts/stdio-native-{prefix,suffix}.c config/nano-target.json third_party/{dependencies.lock.json,gnu-regex/build.json} \
  userspace/include/{limits,stdarg,stddef,errno,stdio,stdlib,dirent,anka/path,anka/stdio_internal}.h userspace/lib/{sscanf,errno,stdio,format,locale,dirent}.c userspace/bin/sscanf_probe.c \
  scripts/fixtures/sscanf/* scripts/fixtures/nano-inventory/diagnostic.h scripts/{anka_nano_sscanf,anka_nano_command_port,anka_nano_inventory,test_anka110_sscanf_host,test_anka110_sscanf}.py \
  scripts/check-anka110-sscanf*.sh theories/anka110_sscanf{,_core}.kleis \
  src/anka64/{os/stdio,core/stdio,userspace_rebuild,userspace_rebuild/sscanf_tests,userspace_rebuild/file_metadata_tests}.rs \
  userspace/system/compiler/{ankapp,ankacc2_stage3,ankacc2_abi2,ankald}.c > "$out/sources.sha256"
if [[ $mode == --formal || $mode == --all ]]; then
    TC210_LOG_DIR="$out/formal" bash scripts/check-anka110-sscanf.sh
fi
if [[ $mode == --gnu || $mode == --all ]]; then
    python3 scripts/anka_nano_sscanf.py "$out/inventory.json"
    bash scripts/check-anka110-nano-inventory.sh --all
fi
if [[ $mode == --native || $mode == --probe || $mode == --all ]]; then
    python3 scripts/test_anka110_nano_target.py
    python3 scripts/test_anka110_sscanf_host.py
    python3 scripts/test_anka110_sscanf.py "$TC210_INPUTS"
    (cd "$TC210_INPUTS" && shasum -a 256 -c inputs.sha256)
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
    rust_case userspace_rebuild::sscanf_tests::tc210_protected_sscanf
    grep -Fq 'TC210 protected sscanf passed' "$out/tc210_protected_sscanf.log"
    (cd "$TC210_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
shasum -a 256 -c "$out/sources.sha256" >/dev/null
echo "TC210 $mode passed"
