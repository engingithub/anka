#!/usr/bin/env bash
# TC196. Native runs never invoke Cargo. Guest acceptance runs on the laptop.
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
export ANKA_LOCALE_CONFIG="${ANKA_LOCALE_CONFIG-$PWD/config/nano-locale.conf}"
export ANKA_GETTEXT_CONFIG="${ANKA_GETTEXT_CONFIG-$PWD/config/gettext-catalogs.json}"
root=${TC196_RESULTS_ROOT:-"$PWD/target/nano-catalog-acceptance"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
export TC196_INPUTS="$out/inputs"
echo "TC196 logs in $out"
exec > >(tee "$out/run.log") 2>&1
git rev-parse HEAD
nano_policy=${ANKA_COMPILER_RUN_CONFIG-$PWD/docs/pp136-workspace/nano-curses-compiler-run.conf}
shasum -a 256 "$ANKA_APPLICATION_RUN_CONFIG" "$nano_policy" \
  "${ANKA_COMPILER_RUN_CONFIG-config/compiler-run.conf}" "${ANKA_STRUCTURES_CONFIG-config/structures.conf}" \
  "${ANKA_LINKER_MEMORY_CONFIG-config/linker-memory-large.conf}" \
  "$ANKA_COMPILER_STORAGE_CONFIG" "$ANKA_COMPILER_SERVICE_MEMORY_CONFIG" \
  config/nano-target.json "${ANKA_NANO_SIGNALS_CONFIG-config/nano-signals.conf}" third_party/{dependencies.lock.json,gnu-regex/build.json} \
  "$ANKA_LOCALE_CONFIG" "$ANKA_GETTEXT_CONFIG" \
  userspace/include/{stddef,signal,fcntl,locale,langinfo,errno,libintl,anka/messages,anka/locale_types}.h \
  scripts/fixtures/nano-catalog/{host.c,probe.c,nano.json} scripts/fixtures/*/nano.json \
  scripts/{anka_gettext_catalog,anka_nano_target,anka_nano_catalog,anka_nano_curses,anka_nano_signal_port,anka_nano_command_port,test_anka110_nano_catalog,test_anka110_nano_target,test_anka110_gettext,test_anka110_nls_compiler}.py \
  scripts/check-anka110-nano-catalog*.sh theories/anka110_nano_catalog{,_core}.kleis \
  src/anka64/{userspace_rebuild,userspace_rebuild/nano_catalog_tests,userspace_rebuild/gettext_tests,userspace_rebuild/compiler_cases}.rs \
  userspace/lib/{nano_command,locale,gettext,errno}.c scripts/audit-anka110-regex.py \
  userspace/system/compiler/{ankapp,ankacc2_stage3,ankacc2_abi2,ankald}.c > "$out/sources.sha256"
if [[ $mode == --formal || $mode == --all ]]; then
    TC196_LOG_DIR="$out/formal" bash scripts/check-anka110-nano-catalog.sh
fi
if [[ $mode == --gnu || $mode == --all ]]; then
    python3 scripts/anka_nano_catalog.py "$out/inventory.json"
    ANKA_COMPILER_RUN_CONFIG="$nano_policy" python3 scripts/anka_nano_command_port.py "$out/port.json"
    python3 - "$out/port.json" <<'PYTHON'
import json,sys
for key,row in json.load(open(sys.argv[1]))['units']['src/nano.c']['compiler'].items():
    site=row.get('origin') or {}
    if row['status'] and (site.get('member')!='src/nano.c' or site.get('physical_line',0)<=1871):
        raise SystemExit(key+' failed to clear nano catalog setup')
PYTHON
    for tool in exit getopt getpid strerror getenv signals conditional commands; do
        python3 "scripts/anka_nano_$tool.py" "$out/$tool.json"
    done
    mkdir "$out/nano"
    ANKA_COMPILER_RUN_CONFIG="$nano_policy" python3 scripts/anka_nano_curses.py "$out/nano"
fi
if [[ $mode == --native || $mode == --probe || $mode == --all ]]; then
    python3 scripts/test_anka110_nano_catalog.py "$TC196_INPUTS"
    (cd "$TC196_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
if [[ $mode == --native || $mode == --all ]]; then
    python3 scripts/test_anka110_nano_target.py
    python3 scripts/test_anka110_gettext.py
    python3 scripts/test_anka110_nls_compiler.py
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
    rust_case userspace_rebuild::nano_catalog_tests::tc196_protected_nano_catalog
    grep -Fq 'TC196 protected nano_catalog passed' "$out/tc196_protected_nano_catalog.log"
    if [[ $mode == --all ]]; then
        name=tc196_guest_nano_catalog
        # Keep progress reports and finite compiler dispatch limits. The
        # debug watchdog defaults to 300 s, too short for this guest run.
        export ANKA_DEBUG_TIMEOUT_SECS="${ANKA_DEBUG_TIMEOUT_SECS-0}"
        echo "TC196 guest ANKA_DEBUG_TIMEOUT_SECS=$ANKA_DEBUG_TIMEOUT_SECS (0 disables wall-clock cutoff)"
        rust_case "userspace_rebuild::nano_catalog_tests::$name"
        grep -Fq 'TC196 exact fixed point AOM=' "$out/$name.log"
        grep -Fq 'TC196 both paths complete cases=1 ' "$out/$name.log"
    fi
    (cd "$TC196_INPUTS" && shasum -a 256 -c inputs.sha256)
fi
shasum -a 256 -c "$out/sources.sha256" >/dev/null
echo "TC196 $mode passed"
