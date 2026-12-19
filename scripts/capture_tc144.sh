#!/usr/bin/env bash
# Runs the TC144 checks and writes one report file to feed back.
# Usage: scripts/capture_tc144.sh        -> writes tc144_report.txt in the repo root
set -u
cd "$(dirname "$0")/.."
OUT=tc144_report.txt

{
  echo "=== TC144 report $(date -u +%Y-%m-%dT%H:%M:%SZ) ==="
  echo "=== git status (short) ==="
  git status --short
  echo
  echo "=== run_tc144.sh all ==="
  scripts/run_tc144.sh all
  echo "exit code: $?"
  echo
  echo "=== log tails ==="
  for f in docs/tc144_logs/*.log; do
    echo "--- $f"
    tail -n 40 "$f"
    echo
  done
} > "$OUT" 2>&1

echo "Done. Report written to $OUT ($(wc -l < "$OUT") lines)"
