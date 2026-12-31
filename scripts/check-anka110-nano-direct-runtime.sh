#!/usr/bin/env bash
# TC214 is a native build gate. No launch or Cargo invocation.
set -euo pipefail
cd "$(dirname "$0")/.."
mode=${1:---native}
if (( $# > 1 )); then exit 2; fi
case "$mode" in --probe|--native|--formal|--all) ;;
  *) echo 'Select --probe, --native, --formal or --all' >&2; exit 2 ;;
esac
unset PYTHONOPTIMIZE
export PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
root=${TC214_RESULTS_ROOT:-"$PWD/target/nano-direct"}
mkdir -p "$root"
out=$(mktemp -d "$root/run-XXXXXX")
out=$(cd "$out" && pwd)
echo "TC214 logs in $out"
exec > >(tee "$out/run.log") 2>&1
if [[ $mode != --formal ]]; then
    python3 scripts/test_anka110_nano_direct.py
    selection=--all
    if [[ $mode == --probe ]]; then selection=--probe; fi
    TC199_RESULTS_ROOT="$out/inventory" bash scripts/check-anka110-nano-inventory.sh "$selection"
fi
if [[ $mode == --all || $mode == --formal ]]; then
    TC214_LOG_DIR="$out/formal" bash scripts/check-anka110-nano-direct.sh
fi
echo "TC214 $mode passed"
