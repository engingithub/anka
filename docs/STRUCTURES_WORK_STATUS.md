# TC135 checkpoint — integration and current-request acceptance passed

Updated 2026-12-12 against `Archive(20261212-230730).zip` and
`test-output-anka110-current-request-type-fix.txt`. The TC135 baseline is already
merged. The developer also confirmed the integration/current-request follow-up
merged into `main`; the inspected revision is
`1c8bb092216e6f264cb2b8ad358ba21728242d33`. The next work follows the
[nano milestone roadmap](NANO_MILESTONE_ROADMAP.md).

## Final laptop acceptance

The laptop ran `bash scripts/check-anka110-structures-closure.sh --resume-rust`.
All **15 watchdog-wrapped Rust commands exited zero**, and the runner reached:

```text
TC135 Rust continuation passed: request checks, complete release library, and explicit guests. Native/watchdog checks were not rerun.
```

| Check | Result | Test duration |
|---|---|---:|
| Request-profile validation | 3 passed, zero failed | 0.00s |
| Loader | 13 passed, zero failed | 0.01s |
| Source ingress | 14 passed, zero failed | 0.01s |
| Retry/publication flow | 7 passed, zero failed | 0.01s |
| Retry jobs | 12 passed, zero failed | 0.01s |
| Publication | 106 passed, zero failed | 6.09s |
| Complete release library | **2,400 passed, zero failed, 29 ignored** | **590.78s** |
| TC135 explicit ABI-2 and Stage-3 guests | **2 passed, zero failed**; 13 cases per path, each executed twice | **286.26s** |
| TC134 explicit string guests | **2 passed, zero failed** | **705.81s** |
| C3.1 current request, workspace growth and capacity independence | 1 passed, zero failed | 115.21s |
| C3.2 source/include growth beyond 64 KiB | 1 passed, zero failed | 120.84s |
| Real compiler workspace-capacity retry | 1 passed, zero failed | 99.59s |
| C3.3 recursive structure declarations | 1 passed, zero failed | 102.81s |
| C3.4 17 recursive tags and capacity independence | 1 passed, zero failed | 105.80s |
| C3.5 typed modules, heap list, stale aliases and incompatible layouts | 1 passed, zero failed | 106.53s |

The six focused groups overlap the full library and are not added to its count.
The eight explicit-guest commands execute ten of the library's 29 ignored tests;
19 ignored tests remain outside this selected acceptance scope. Expected hostile
faults, caught panics and the deliberate timeout regression are not test failures.

The preceding current-request run passed **157 native checks in 14 suites**,
**14 watchdog checks**, **53 gate-runner checks**, and all **73 positive / 73
explicitly disproved hostile integration witnesses** before reaching six Rust
test argument type errors. The six `usize`/`u64` conversions repaired those calls.
`--resume-rust` reused that successful non-Rust prefix and completed every remaining
Rust/guest command from `--full`; it did not rerun the prefix. The original six
structures theory pairs retain their earlier developer-confirmed 167/167 result.

## New Kleis build verification

### Latest supplied build: both regressions resolved

The subsequent `kleis-linux-x86_64(7)` build reports `kleis 1.0.0`, SHA-256
`fe1aebfd8b905cdfe9578a3f06006673ffe4589c5acf7040ad32a7642a481039`.
All nine unchanged structures theory pairs pass: **240 positive witnesses** and
**240 explicitly disproved hostile witnesses**, including the three transport
assertions that returned Unknown in the preceding build. The 53 gate-runner
checks also pass.

The unchanged two-byte example-let, six-byte example-let (including `s4`) and
six-byte quantified-let controls pass. Both deliberately false arithmetic/UTF-8
controls are explicitly disproved. This verifies these regressions and the
structures suite; it is not a proof of all Kleis behavior. No Anka model, assertion,
runtime code or budget changed. No Rust build/test was run for this tool check.
[Captured results](KLEIS_STRUCTURES_VERIFICATION_2026-12-12.log).

### Previous supplied build: retained regression record

The supplied `kleis-linux-x86_64(6)` build reports `kleis 1.0.0`, SHA-256
`8fe670e15344b4cb9560b45a2d9ac658b69e631dab24e973a3d22e07834e95ed`.
It passes the unchanged two-byte and six-byte example-level let controls and the
six-byte quantified-let control. Deliberately false arithmetic and invalid UTF-8
assertions are explicitly disproved. The integration rerun exposes a separate
regression: three positive transport equality assertions return Unknown, leaving
70/73 positive witnesses passing; all 73 hostile witnesses are explicitly
disproved. Bootstrap and accounting pairs pass completely. The new build therefore
does not pass the integration gate and is not accepted for this proof workflow.

The unchanged integration models passed all 73/73 pairs with the previous build,
SHA-256 `b5d6047fda3b86870418e061146137ebf934f846e418010c8214b9b02ffd3d0c`,
as well as in the earlier laptop run. Anka's runtime acceptance above remains
valid. No Anka assertion was weakened or rewritten to accommodate the new Kleis
regression. At that checkpoint the tool needed correction and a rerun; the
subsequent build above now passes both regressions and the full structures gate.

## Runtime and output observations

The 15 watchdog elapsed times total **2,364.34 seconds (39m 24s)**, including
build/startup overhead. The transcript contains **54,211 lines / 2,377,643 bytes**,
including **37,077 assembly-listing lines** and **5,623 guest-debug lines**.
`--nocapture` exposes those diagnostics even for passing tests. Full-library
output accounts for most of the transcript. The TC134 guests, full library and
TC135 guests account for the largest measured test durations. The run completed;
its size and duration are not evidence of a hang.

Retain the diagnostic logs for failures and performance work. Routine commit
preparation does not require rerunning this unchanged implementation. This
acceptance update changes documentation only; it does not alter runtime limits,
test workloads or logging behavior.

Transcript SHA-256:
`4417c403786d66881e06cefa2d7aee69665d7e0e9158f4020a7dc4be51d05b18`.

## Earlier current-request correction checkpoints

The earlier integration run reported 2,399 passed, one failed and 29 ignored.
Publication correctly refused a fixture carrying obsolete, unbound policy
evidence. The [current-request correction](COMPILER_REQUEST_CURRENT.md) removed
obsolete request formats throughout producer, Fabric, loader and publication,
and migrated positive fixtures. The next run passed the formal/native/watchdog
prefix but stopped at six loader-test type errors. Both failures are superseded
by the final passing run above; the retained sections below are historical.

## Earlier laptop evidence: full-suite correction rerun

The supplied archive matches all ten files in
`anka110-structures-full-suite-fix.zip` byte for byte. The executed command was
`bash scripts/check-anka110-structures-runtime.sh --regressions-only`.

| Check | Result |
|---|---|
| Native complete bootstrap source | 4 passed |
| Native linker, including canonical interface regression | 11 passed |
| Host-watchdog regressions | 14 passed |
| AOM guest emission suite | **11 passed, 0 failed**, 6.18s |
| Producer entry, output capture and trace collection | **6 passed, 0 failed**, 0.01s |
| Two-process increasing-work trace regression | **1 passed, 0 failed**, 0.01s |
| Complete P107 integration test | **1 passed, 0 failed**, 124.61s |

All four watchdog-wrapped Rust invocations exited zero. The script reached its
success message. These are 19 selected Rust tests, not a full-library result.
The test binary reports 2,417 tests in total; most were filtered out of each
invocation. Expected rejected-source and protection-fault output belongs to
asserted negative cases, not additional test failures.

The new trace regression completed 21 and 641 scheduler rounds for its two
workloads, with the same peak of 64 retained transactions per round. It verifies
zero retained history at phase end and increasing monotonic transaction IDs.
The real concurrent malloc fixture reached every boundary: A/B in 137 rounds
(0.001s), C allocation in one round, and B/C completion in 1,701 rounds (0.085s).
B/C's peak per-round trace was 1,160 records; cleanup and all backing-reuse,
zero-fill, independent-owner and released-storage assertions passed.

This establishes that the corrected execution path completes. The earlier
silent log did not identify the exact interrupted round, and its 60-second
silence window is not a measured runtime for comparison with one new phase.
The whole P107 test's 124.61 seconds includes compiler construction and the
other retained integration workloads.

The three former failures are now covered by passing AOM and producer-entry
regressions. No new Rust/C correction is included in this acceptance update.
Committing this implementation checkpoint is appropriate; merging still requires
the full suite and remaining checks below.

## Previous full-suite interruption and scoped correction

The full release library command announced 2,416 tests. It recorded the three
failures below, then the host watchdog stopped the P107 integration test after
60.1 seconds without output (exit 124, total elapsed 642.466 seconds). There is
no full-suite summary and no inferred pass count for the interrupted run.
Expected negative-test panics elsewhere in the log are not additional failures.

| Actual failure | Cause and correction |
|---|---|
| `p103_ccb_builds_real_ankacc2_stage3` | The test compared the compiler's 308,544-byte code against the ordinary 256 KiB output arena. Its actual construction helper selected the existing 512 KiB bootstrap arena. The assertion now uses that selected profile. No production capacity changes. |
| `p103_public_signature_rejects_translation_unit_local_struct_identity` | The old test expected all struct-pointer interfaces to fail. TC135 already emits canonical AOM v2/ATY1 evidence. The replacement accepts matching named types despite different local ordinals, rejects different named types with the same layout/ordinal, and rejects corrupt, missing or downgraded evidence. |
| `p108_producer_entry_old_fixture_exhausts_before_any_frame_write` | Setup failed with `Capacity(GlobalBytes)`: the 6 MiB heap pool's per-cell protected shadow outgrew the fixture's 16 MiB host metadata quota. The fixture now selects bytes from the existing configurable compiler registry profile (64 MiB default, `ANKA_COMPILER_REGISTRY_BYTES` override). Its deliberately small 64 identity slots, 59/60 boundary and refusal-without-mutation assertions remain unchanged. |

The log ends just after all three concurrent malloc clients were compiled and
linked. Their source lengths (193, 203 and 173 bytes) identify the direct A/B/C
fixture inside `check_malloc_free`. No per-round output existed there. Static
inspection finds that its `Kernel::run` loops retained every completed fetch;
heap pool exclusion scans this transaction history on subsequent accesses.
This is an actual retention/scaling defect in that harness. The log alone does
not establish which inner round was interrupted or prove an infinite loop.

The fixture now reuses `collect_producer_trace` between bounded rounds. That
existing helper permits only CPU agents, refuses device handles or any live
transaction, and keeps monotonic transaction IDs, fault records, pointer kinds
and heap work. A/B/C source programs, pool sizes, owner quotas, overlap, backing
reuse, zero-fill and release assertions are unchanged. The 32-step interleaving
and 512-step completion slices preserve the intended scheduling observations.
The cleanup loops are bounded and observed too.

`ANKA_APPLICATION_RUN_CONFIG` supplies the total scheduler allowance per phase
(`quantum * max_rounds`, validated against `dispatch_limit`) and cleanup poll
limit (`max_rounds`). The fixture's slice sizes are deliberate scheduling
choices, distinct from the selected total allowance. There is no inherited
2,000/20,000-round ceiling or automatic retry/growth. Diagnostics use the
existing configurable `ANKA_EXECUTION_DEBUG`, `ANKA_DEBUG_INTERVAL_SECS` and
`ANKA_DEBUG_TIMEOUT_SECS`; the host silence deadline is unchanged. Reports show
phase, allowance, peak round trace, retained history, PC/frame state and reserved
bytes. A heartbeat does not establish forward progress.

The now-passing small Rust regression drives the actual two-process scheduler at
128 and 4,096 loop iterations. It checks both exit results, increasing monotonic
transaction IDs, zero retained completed history at phase end and metadata-only
storage after cleanup. It is an assembled harness regression, separate from
the existing real CC2 A/B/C acceptance path.

### Correction validation

Native checks run here: 4 complete-source bootstrap checks, 11 linker checks,
53 gate-runner checks, 14 watchdog checks, 9 structures compiler checks and
8 compiler output-bound checks. These are diagnostics, not guest or Kleis
acceptance. The new native canonical-type test exercises the exact P103 sources
in both Stage-3 profiles and the actual checked-in linker, including hostile
metadata. Rust builds/tests were run by the developer on the laptop; the accepted focused results are recorded above.

The existing TC135 module contracts distinguish canonical type evidence from
translation-unit ordinals and permit pointer transport. Storage remains charged
by the existing actual-capacity accounting. This correction changes test profile
selection and test execution, not ISA, ABI, allocator authority, compiler
lowering or formal contracts. Kleis gates were not rerun. That historical patch did not address the integration obligations; the subsequent
correction is described at the top of this checkpoint.

### Accepted focused continuation

```bash
bash scripts/check-anka110-structures-runtime.sh --regressions-only
```

This mode runs native bootstrap/linker checks and watchdog tests, then the AOM
suite, all producer-entry/trace regressions, the new small concurrent trace test,
and the existing complete P107 integration test. It reuses the selected build
cache, preserves logs, honors explicit policy overrides and stops at the first
failure. It does not rerun the already accepted TC135 guest suites or claim full
library acceptance. It passed in the supplied log. Next run the full release
suite and the separate ignored guest checks listed below.

## Earlier focused laptop evidence

| Check | Result |
|---|---|
| Native complete bootstrap source | 4 passed |
| Native linker and full producer | 10 passed |
| Host-watchdog regressions | 14 passed |
| Focused `tc135_` Rust filter | **23 passed, 0 failed, 2 ignored**, 6.24s |
| Explicit ABI-2 service test | **1 passed, 0 failed**, 187.24s |
| ABI-2 workload inside that test | **All 11 cases passed**, each executed twice |

The six newly added execution-policy regressions all passed. Both the ordinary
and restricted linker transports honor the selected allowance; the compiler
bridge also refuses or completes under the tested small/adequate allowances.
The supplied archive matches all 24 files in the delivered linker-work patch
byte for byte.

The fixed point remains CC2_0 code 308,544 bytes and identical CC2_1/CC2_2 code
379,168 bytes, entry 375,768. The complete 74,043-byte ABI-2 source compiles and
its 914,752-byte module links successfully. The three producer links in the
service test completed in **15.683s, 15.980s and 15.968s**. The previous failed
link exhausted its old work budget at 63.331s; that was not a completed baseline
runtime, so it must not be reported as a measured whole-link speedup ratio.

The ABI-2 test rebuilds its producer for each group of up to four cases, using
three separate service realms. Its 187.24s total includes those builds and the
initial compiler fixed point. Fault messages for member escape, stale pointers
and scaled-index overflow are expected negative-test results; their assertions
passed. They are not failures hidden by the final summary.

The preceding laptop run passed all 11 Stage-3 cases, each executed twice,
in 56.66s. The latest `--abi2-only` command skipped that guest suite. The two
ignored entries in the focused filter are the expensive guest tests; ABI-2
was then executed explicitly, while Stage-3 evidence comes from the earlier run.

Earlier evidence includes 13 loader and 6 compiler-adapter tests passing and
154 native checks across 14 suites. The developer confirmed 167/167 original
structures witnesses and 73/73 integration witnesses. Filtered suites overlap;
do not add their counts into a full-library acceptance total.

## Previous failure and correction

Compiling the actual `ankald.c` with the existing native CC_B parser/emitter
maps the PCs in the previous failing log as follows:

| Observed PCs in the supplied log | Actual linker function |
|---|---|
| `0xd1e8` through `0xd2bc` | `pframe`, walking variable-sized frame records |
| `0x198` through `0x398` | `wb`, writing output bytes |

That failing log reaches `wb` after roughly 55 seconds. It therefore shows phase
progress; repeated samples in `pframe` were not sufficient evidence of an
infinite loop. The configured finite work was exhausted before termination.

`pvalid` checked each direct-call target by repeatedly calling `pframe(m,i)`.
Each call started walking at frame zero. With F frames and C direct calls this
adds O(C*F^2) frame traversal. The pairwise overlap check similarly introduced
an O(F^3) traversal. Both loops now advance a local cursor through already
validated records, retaining the same comparisons and exact-match count.
Their costs become O(C*F) and O(F^2). There is no new index allocation, metadata
format, trusted input or relaxed validation rule.

The complete current ABI-2 source was compiled and linked through the native
harness using the checked-in Stage-3 and linker bodies:

| Measurement | Result |
|---|---:|
| AOM bytes | 914,752 |
| Code bytes | 608,304 |
| Pointer metadata bytes | 290,496 |
| Frames | 99 |
| Linked image bytes | 898,800 |
| Native diagnostic memory accesses before correction | 13,832,720 |
| Native diagnostic memory accesses after correction | 2,654,300 |

Before and after linked bytes are identical, SHA-256
`19c8ad65c8ad7f731d2469f5fddbf8fef03da3837435f3314c28d107ff96b07b`.
The memory-access count measures the native adaptation's bounded-memory helper;
it is neither an Anka instruction count nor a promise of laptop runtime.
The linked image remains below the existing 1 MiB producer admission bound.

## Configurable execution policy

`ANKA_COMPILER_RUN_CONFIG` selects a complete `config/compiler-run.conf` file.
Both compiler and linker runners read and validate it before constructing their
machine. The default values are:

| Key | Value | Meaning |
|---|---:|---|
| `version` | 2 | Current policy format (PP136 source transport correction) |
| `quantum` | 100,000 | Maximum scheduler allowance per round |
| `compile_dispatches` | 1,000,000,000 | Sum of compile-round allowances per invocation |
| `link_dispatches` | 4,000,000,000 | Sum of link-round allowances per invocation |
| `bootstrap_source_bytes` | 131,072 | CC_A source ceiling including its eight-byte envelope |

All five keys are required. The PP136 seed-source correction uses the selected
source ceiling and reserves mapped backing from actual input length; it does
not enlarge downstream compiler profiles. Custom policy files must use the
current version and include the source key.

The linker default supplies headroom above the failed 1-billion allowance;
acceptance also checks the corrected scan. It is an explicit default, not an
automatic retry. Larger or smaller positive values can be selected without
changing Rust. A last partial quantum spends only the remaining allowance.
There is no second fixed round limit. Both ordinary and restricted linker
transports consume the same selected budget; splitting a quantum into the
existing 256-step restricted slices never replenishes it.

The counters describe scheduler allowances, not elapsed time, payload quota or
cumulative work across prior invocations. The compiler wrapper can schedule
both supervisor and child within a round, so its counter is not an aggregate
hardware instruction counter. The linker runs exactly one guest process.
Unknown, missing, duplicate, zero, nondecimal and overflowing settings fail;
an invalid explicit path never falls back. Defaults are compiled from the
checked-in file, and the test wrapper explicitly selects the file at runtime.

Debug output includes the selected allowance and amount spent from the start.
Exhaustion returns `ExecutionBudgetExhausted` with the selected setting, quantum,
round count and final PC(s), instead of the ambiguous `LinkerDidNotExit`.
The independent `ANKA_DEBUG_TIMEOUT_SECS` and host-watchdog deadlines still apply.

This correction changes compiler/linker execution policy only. It does not
change memory quotas, pointer authority, module/image limits or instruction
encoding. Application runs retain `ANKA_APPLICATION_RUN_CONFIG`; structures
retain `ANKA_STRUCTURES_CONFIG`. Preprocessing growth and service-job work retain
their existing policies and ceilings; they are not made unlimited by this file.

## Formal contract and verification

The existing `anka108_protected_modules.kleis` predicates require exact direct
call targets, complete frame validation and refusal before publication. The
`anka108_linker_storage.kleis` work predicate requires positive bounded slices
consuming one decreasing budget. This correction preserves those contracts;
no new ABI, authority rule or Kleis axiom is introduced. The checked-in formal
gates were reviewed but not rerun for this correction.

**154 native checks across 14 suites pass**, including full producer linking,
increasing frame/call counts, malformed call targets, overlapping/duplicate
frame records and compiling the changed linker with the actual CC_B parser.
The runtime wrapper runs these cheap linker checks even in `--abi2-only` mode.

The six new focused Rust tests passed on the laptop: selected-policy preflight,
strict policy parsing, finite/nonwrapping budget consumption, exact exhaustion in both linker
transports, larger selected allowance reaching the guest reply, and compiler
refusal/success before publication under different allowances. They ran under
the existing `tc135_` filter. **No Rust build or test was run here.**

## Remaining acceptance

The integration review produced the correction described in
[STRUCTURES_INTEGRATION_IMPLEMENTATION.md](STRUCTURES_INTEGRATION_IMPLEMENTATION.md).
Its direct Rust checks, complete library suite and retained guests subsequently
passed on the laptop; see [final acceptance](#final-laptop-acceptance). The closure script reuses the existing build cache, selected policy
files and watchdog logs, and stops at the first failure.

```bash
# Focused correction tests only:
bash scripts/check-anka110-structures-closure.sh --focused

# Repeat complete acceptance, including the integration cases:
bash scripts/check-anka110-structures-closure.sh --full
```

Merge is confirmed by the developer. No full-library or additional guest pass
is inferred from that merge. Nano 9.3 has not been compiled.

## Earlier corrections retained

TC135's loader accepted the 1,088-byte profile-2 request at that checkpoint.
TC137 now accepts only profile 3/1,152 bytes; its configurable source/output
policies also supersede the earlier one-MiB producer bound recorded above.
Configured named-local storage still reaches CC_B. Stage-3 source uses bootstrap-compatible
blocks and identifiers. The launcher uses the existing signed 22-bit CALL
range rather than an erroneous 2 MiB ceiling. All these changes are retained.
