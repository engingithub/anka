#!/usr/bin/env bash
# Run on the Anka developer laptop. No target or toolchain changes.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---quick}
case "$mode" in
  --storage-only|--quick|--fixed-point|--full-regression|--profiles|--formal|--reference) ;;
  *) echo 'Use --storage-only, --quick, --reference, --formal, --fixed-point, --full-regression or --profiles' >&2; exit 2;;
esac
[ "$#" -le 1 ] || exit 2
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/integer-header-build}"
export ANKA_AT08_ROUNDS="${ANKA_AT08_ROUNDS:-64}"
mkdir -p target/atomic-runtime-acceptance
out=$(mktemp -d "$PWD/target/atomic-runtime-acceptance/$(date +%Y%m%d-%H%M%S)-XXXXXX")
finish_atomics() {
    status=$?
    trap - EXIT
    printf '%s\n' "$status" > "$out/exit-status.txt"
    (cd "$out" && zip -qr "$out.zip" .)
    printf 'Results %s.zip\n' "$out"
    exit "$status"
}
trap finish_atomics EXIT
echo "PAT1 $mode in $PWD"
echo "Logs $out"
git rev-parse HEAD > "$out/head.txt"
git status --short > "$out/status.txt"
printf '%s\n' "$mode" > "$out/mode.txt"
python3 - "$out" <<'PY'
import os,sys,hashlib,json
from pathlib import Path
out=Path(sys.argv[1])
paths=[Path('scripts/at08-differential.py'),Path('scripts/check-protected-atomics-runtime.sh'),
       Path('theories/anka64_isa_semantics.kleis'),Path('Cargo.lock'),Path('Cargo.toml')]
for pattern in ['src/anka64/**/*.rs','theories/at*.kleis','userspace/system/compiler/*.c']:
    paths.extend(sorted(Path().glob(pattern)))
meta={'sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
      'rounds':os.environ['ANKA_AT08_ROUNDS']}
target=Path(os.environ.get('ANKA_CRANELIFT_DIR','../anka-cranelift'))/'compiler/rs01/anka64-unknown-none.json'
if target.is_file():
    doc=json.loads(target.read_text())
    meta['rust_target']={k:doc.get(k) for k in ('max-atomic-width','atomic-cas')}
    if doc.get('max-atomic-width')!=0 or doc.get('atomic-cas') is not False:
        raise SystemExit("Rust target drift. AT09 is not accepted. No target file was changed.")
else:
    meta['rust_target']='unavailable locally'
    print('Companion target unavailable for inspection. No Rust target changes.')
(out/'inputs.json').write_text(json.dumps(meta,indent=2)+'\n')
PY
run_stage() {
    local name=$1
    shift
    echo "[$(date)] $name" | tee -a "$out/run.log"
    "$@" 2>&1 | tee "$out/$name.log" | tee -a "$out/run.log"
}
rust_stage() {
    local name=$1 filter=$2
    shift 2
    run_stage "$name" cargo test --release --locked --lib "$filter" -- "$@" --nocapture --test-threads=1
    grep -Eq 'test result: ok\. [1-9][0-9]* passed; 0 failed;' "$out/$name.log" ||
        { echo "No passing tests for $filter" >&2; exit 1; }
}
if [[ $mode == --formal ]]; then
    export ATOMICS_LOG_DIR="$out/kleis"
    run_stage formal bash scripts/check-atomics.sh --suite all
    grep -Fq 'passed 500 assertions and disproved 500 negations.' "$out/formal.log"
    echo "R4.1 formal replay passed."
    exit 0
fi
# Match the FM150, TC145 and TC159 acceptance policy. Keep the selection
# local to this runner and never silently replace an explicit override.
case "$mode" in
    --storage-only|--quick|--full-regression)
        export ANKA_COMPILER_STORAGE_CONFIG="${ANKA_COMPILER_STORAGE_CONFIG-$PWD/config/compiler-storage-large.conf}"
        printf 'Compiler storage %s\n' "$ANKA_COMPILER_STORAGE_CONFIG" | tee -a "$out/run.log"
        if [[ ! -f "$ANKA_COMPILER_STORAGE_CONFIG" || ! -r "$ANKA_COMPILER_STORAGE_CONFIG" ]]; then
            echo "Unreadable ANKA_COMPILER_STORAGE_CONFIG. Set a readable file or unset the override." | tee -a "$out/run.log" >&2
            exit 2
        fi
        cp "$ANKA_COMPILER_STORAGE_CONFIG" "$out/compiler-storage.conf"
        for key in ANKA_COMPILER_STORAGE_CONFIG ANKA_COMPILER_SERVICE_MEMORY_CONFIG ANKA_COMPILER_RUN_CONFIG ANKA_PREPROCESSING_CONFIG; do
            printf '%s=%s\n' "$key" "$(printenv "$key" || printf '<unset>')"
        done > "$out/profile-paths.txt"
        ;;
esac
run_stage toolchain rustc -Vv
case "$mode" in
    --storage-only|--quick|--full-regression)
        fm=anka64::userspace_rebuild::file_metadata_tests::fm150_storage_preflight
        stdio=anka64::userspace_rebuild::stdio_tests::tc145_stdio_storage_and_current_module_preflight
        # One test binary invocation runs both, even if the first panics.
        run_stage storage cargo test --release --locked --lib -- --exact "$fm" "$stdio" --nocapture --test-threads=1 --format pretty
        for item in "$fm" "$stdio"; do
            grep -Fq "test $item ..." "$out/storage.log" || { echo "Missing test $item" >&2; exit 1; }
        done
        grep -Fq 'test result: ok. 2 passed; 0 failed; 0 ignored;' "$out/storage.log" ||
            { echo "Expected both exact storage tests to pass." >&2; exit 1; }
        echo "FM150 and TC145 storage preflights passed." | tee -a "$out/run.log"
        if [[ $mode == --storage-only ]]; then exit 0; fi
        ;;
esac
if [[ $mode == --fixed-point ]]; then
    rust_stage fixed-point anka64::cc2_fixed_point::tests::p106_concrete_cc2_generation_chain_closes_fixed_point --exact
    echo "Exact P106 compiler fixed point passed."
    exit 0
fi
if [[ $mode == --quick ]]; then
    rust_stage description anka64::desc::tests::
    rust_stage encoding anka64::isa::tests::
    for stage in 01 02 03 04 06 08; do
        rust_stage "at$stage" "anka64::core::tests::protected_atomics::pat$stage"
    done
    rust_stage private pat_private_accounting_expiry_and_no_public_path
    rust_stage contracts anka64::calls::tests::tc144_
    rust_stage retired anka64::core::calls::tc163_pcall_refuses_retired_and_unregistered_tokens_before_dispatch --exact
    rust_stage heap-accounting a231_fixed_storage_charges_actual_rows_shadow_and_scratch_once
    rust_stage pointer-frames anka64::core::tests::p107_
    rust_stage fixed-geometry anka64::cc2_fixed_point::tests::p106_fixed_point_requires_
fi
export AT08_VECTORS="$out/vectors.tsv" AT08_TRACE="$out/mcpur.tsv"
run_stage prepare python3 scripts/at08-differential.py prepare "$out"
rust_stage export anka64::core::tests::protected_atomics::pat08_export --ignored --exact
run_stage reference python3 scripts/at08-differential.py reference "$out"
if [[ $mode == --profiles ]]; then
    run_stage profiles python3 scripts/at08-differential.py profiles "$out"
    echo "Three instruction traces matched. Progress verification is separate."
else
    echo "MCPUR reference differential passed. MCPUR2 and standalone QEMU remain pending."
fi
if [[ $mode == --full-regression ]]; then
    run_stage library cargo test --release --locked --lib -- --test-threads=1
    grep -Eq 'test result: ok\. [1-9][0-9]* passed; 0 failed;' "$out/library.log"
    grep -Fq 'anka64::cc2_fixed_point::tests::p106_concrete_cc2_generation_chain_closes_fixed_point ... ok' "$out/library.log"
fi
echo "PAT1 $mode passed. AT09 remains disabled."
