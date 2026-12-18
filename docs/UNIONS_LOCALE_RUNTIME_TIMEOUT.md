# TC142 ABI-2 runtime deadline correction

Evidence reviewed: 2026-12-17, America/Chicago. The supplied source archive is
`Archive(20261218-054658).zip`; its name uses a later UTC date. Exact input hashes,
all measured module times and the original compiler-source hashes are recorded in
[the evidence manifest](UNIONS_LOCALE_RUNTIME_TIMEOUT.json).
[The compact log](UNIONS_LOCALE_RUNTIME_TIMEOUT.log) contains verbatim excerpts,
not a replacement for the complete uploaded logs.

## What passed, and where this run stopped

The preceding laptop run passed the active seed bootstrap and all eleven focused
checks, including all **46 protected execution fixtures** (51.90 seconds) and the
TC140 execution regression. The latest run built successfully, established the
exact compiler fixed point (CC2_1 = CC2_2: 823,248 code/backing bytes, entry 492,392),
then compiled all **22 Stage-3 modules**, linked them and ran the program twice
with exit status 42.

ABI-2 published modules 1 through 17. Module 18,
`userspace/lib/unicode/toupper.c`, hit the generic
`ANKA_DEBUG_TIMEOUT_SECS=300` deadline. The combined test failed after
**3,232.19 seconds (53 minutes 52 seconds)**. The chained full regression did not
start. Its acceptance is still pending.

The last completed module, `tolower.c`, took 291.805 seconds in the ABI-2
compile/publication phase. `graph.c` took 267.352 seconds and `print.c` 281.663.
The generic deadline gave those real workloads little headroom. The log's varying
PCs and frame counts do not establish source progress or prove termination; it
contained no source-cursor samples for the timed-out module. This correction
therefore adds useful diagnostics as well as selecting an explicit wall budget.
It does not claim that the revised ABI-2 run has passed.

## Measured ABI-2 compile/publication phases

These are elapsed times from `phase=tc142-abi2`, after preprocessing/submit and
before the next module. They are not CPU instruction timings or estimates of RTL
performance. The first 17 completed phases total **1,800.731 seconds**. All 18
include the same protected compiler path; Stage-3 timings are not interchangeable.

| Original module | Source | Seconds | Outcome |
|---|---|---:|---|
| 1 | `unions_locale_probe.c` | 47.368 | published |
| 2 | `errno.c` | 0.681 | published |
| 3 | `ctype.c` | 32.194 | published |
| 4 | `locale.c` | 25.880 | published |
| 5 | `wctype.c` | 133.143 | published |
| 6 | `multibyte.c` | 87.550 | published |
| 7 | `alnum.c` | 183.320 | published |
| 8 | `alpha.c` | 165.600 | published |
| 9 | `blank.c` | 20.309 | published |
| 10 | `cntrl.c` | 16.579 | published |
| 11 | `digit.c` | 17.995 | published |
| 12 | `graph.c` | 267.352 | published |
| 13 | `lower.c` | 39.987 | published |
| 14 | `print.c` | 281.663 | published |
| 15 | `punct.c` | 165.332 | published |
| 16 | `space.c` | 23.973 | published |
| 17 | `tolower.c` | 291.805 | published |
| 18 | `toupper.c` | 300.000 | phase_timeout |

## Correction and limits

- `config/unions-locale-acceptance.json` selects a finite **1,200-second** guest
  phase deadline. `ANKA_TC142_ACCEPTANCE_CONFIG` selects another policy file.
  This is conservative wall-clock headroom, not a measured completion time.
- An explicit `ANKA_DEBUG_TIMEOUT_SECS` still wins, including the existing zero
  setting that disables the diagnostic deadline. Empty, malformed, overflowing
  or unknown policy fields are refused before Cargo runs. The policy file itself
  requires a positive 64-bit value.
- This default is passed only to the selected TC142 guest test. It applies to
  that test's individual fixed-point, preprocessing, compilation, linking and
  application diagnostic phases. Build, focused checks, full regression and
  other acceptance runners keep their existing defaults. Host silence/startup
  watchdogs are separate and unchanged.
- ABI-2 compiles the previous timeout module first. It still requires all 22
  modules and restores the original module order for linking. No module is
  skipped and no artifact from a failed execution is reused.
- Progress reports name the source and show the current attempt's source cursor,
  source length, output cursor, compiler error, reserved instruction work, polls
  and retry count. Reads use the authenticated workspace with ordinary heap
  ownership/lifetime checks. A retry resolves the new attempt; it never reads a
  cached token from the retired process. No authority is returned to the test.
- Workspace reads occur only when the existing debug interval/deadline requests
  a report. Diagnostics do not reserve instruction work, drive execution, change
  source bytes or publish a candidate. Missing/stale state is reported explicitly.
  Source cursors may rewind between compiler passes; a rewind alone is not a loop.
- Per-module completion records separate preprocessing/submit time from
  compilation/publication time. Existing compiler dispatch, source, output,
  storage, local-frame, retry and trace limits are unchanged. Compiler C sources,
  Unicode tables, emitted fixtures, ISA, Fabric checks and Kleis contracts are
  unchanged by this correction.

The new Rust diagnostic regression checks read-only observation, foreign/disposed
handles and workspace identity across a real retry. A second cheap check verifies
that the compilation order is a complete permutation and restores link order.
Both precede the expensive guest test.

## Validation and continuation

**8 Python runner checks and 14 host-watchdog checks pass here.** They exercise
policy overrides, invalid policy refusal before build, exact selected test
success, failure stopping and preservation of timeout behavior. Their subprocess
runner fixtures are inert; they do not execute Cargo. Rust compilation and the
new Rust checks remain for the developer's laptop. No Rust build/test was run here.

After applying the correction, continue with ABI-2 only:

```sh
cd /Users/enginatik/git/cee/anka &&
touch src/lib.rs &&
python3 scripts/test_anka110_unions_locale_runtime.py &&
bash scripts/check-anka110-unions-locale-runtime.sh --abi2-only &&
bash scripts/check-anka110-unions-locale-runtime.sh --full-regression
```

Touching `src/lib.rs` ensures Cargo notices archive-delivered changes even if ZIP
mtime and a previous build timestamp disagree. The runner builds before execution.
The continuation repeats the exact fixed point and constructs a fresh protected
service, then builds every ABI-2 module. The 17 publications in the failed test
were process-owned and are not a persistent resumable cache. The successful
Stage-3 library run need not be repeated for this harness/diagnostic correction.

If the shell already exports `ANKA_DEBUG_TIMEOUT_SECS=300`, that intentional
override is preserved; change it to the desired value or remove it to use the
selected policy. The runner prints the effective guest deadline and records the
policy hash, effective value and override source in `result-abi2-only.json`.

Do not mark TC142 accepted until the ABI-2 named test and the full ordinary
regression pass. Keep their logs with this source revision.
