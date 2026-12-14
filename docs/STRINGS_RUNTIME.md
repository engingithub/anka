# TC134 strings implementation and acceptance

2026-12-12 (America/Chicago). Implementation is supplied for the protected
Stage-3 and ABI-2 compiler paths, the guest library and protected runtime.
The initial native/Python gate passed 115 checks (9 string compiler, 7 string
library, 48 gate-runner, 6 inventory and 45 bootstrap/language/file regressions).
**Focused acceptance is complete across the sixth and seventh laptop runs:
both string guest suites pass, and the registry repair, P107, C5, TC133 and TC126
regressions pass. The eighth run also passes the full release library suite:
2,364 passed, zero failed, 27 ignored, 586.26s. Runtime acceptance is complete;
[PR #80](https://github.com/engingithub/anka/pull/80) was separately confirmed
merged into `main` on 2026-12-12.** Rust is built/run
on the laptop, not in this delivery environment.
The prior formal gate was confirmed on the laptop: 536 positive witnesses and
536 explicit hostile disproofs across twelve pairs, with 48 runner and six
inventory tests. Those contracts are unchanged by this implementation.

## Merge and development lessons

The developer confirmed the merge, and GitHub reports PR #80 merged into `main`
on 2026-12-12 with accepted head `125bd3d15b2671a3fb922e8fb7b6696dc93326b5`.
The feature stayed in one PR. The test records below remain evidence for their
specific runs; merge confirmation does not add a CI result or rerun ignored tests.

The principal recurring problem was inherited resource policy: old reservations
were treated as suitable for a substantially larger compiler without auditing
the full path. Construction output crossed 256 KiB, construction input crossed
64 KiB, and a direct compiler fixture selected an application's 4,096 identities
when a nested expression needed 4,328. A value being configurable was insufficient
when the caller selected the wrong default or another layer retained an old cap.
Fixing only the first visible refusal let each subsequent long run discover the
next assumption.

Several failures had different causes: unsupported bootstrap syntax, a stale
literal-metadata consumer, the wrong C entry convention, growing transaction
history, and defects in new scheduling/watchdog tests. Increasing limits could
not correct those contracts or the retained-history slowdown. Strong formal
semantics did not establish that the bootstrap, loaders, runners and fixtures
were wired together correctly.

For subsequent features:

1. Read the current implementation and trace every producer/consumer and selected
   resource profile before changing code. Classify architectural/protection bounds
   separately from configurable policy and incidental fixture sizes.
2. Measure complete self-source, artifacts, metadata, retained storage and peak
   simultaneously live frames/identities. Select explicit, generous reservations
   with accounting and validated overrides; do not shrink the workload to fit
   historical defaults. Audit adjacent stages after the first capacity failure.
3. Check format, entry/return, allocation failure and cleanup contracts with cheap
   probes before full bootstrap/guest suites. Test new test infrastructure first.
4. Include phase and actual progress counters from the first long run. Separate
   forward progress from repeated PCs and diagnostic heartbeats. Correct growing
   retention instead of compensating with longer deadlines.
5. Honor laptop-only Rust execution while providing native diagnostics honestly
   and focused continuation commands. Preserve passed evidence when unchanged,
   and distinguish newly executed checks from skipped or supplied ones.

These are internal implementation milestones, not reasons to split a requested
single PR or add approval rounds. Keep the existing userspace modernization
checkpoint; do not rewrite every program after each language feature.

## Eighth laptop run: full release suite accepted

`test-output-strings-runtime-8.txt` records the final release-library command
against the source in `Archive(20261212-061413).zip`, after applying the previous
acceptance documentation. The result is:

```text
test result: ok. 2364 passed; 0 failed; 27 ignored; 0 measured; 0 filtered out; finished in 586.26s
```

The ordinary suite does not execute its 27 ignored tests. The TC134 Stage-3 and
ABI-2 string guest tests were explicitly run and passed in run six; C5 concurrent
rebuild, TC133 division/remainder and TC126 storage-profile service tests were
explicitly run and passed in run seven. No claim is made that all other ignored
tests were rerun for this PR.

The combined evidence now covers the formal strings gate, native diagnostics,
both protected compiler/guest paths, the compiler regression continuation and
the full ordinary release library suite. TC134 runtime acceptance is complete
within its documented byte-string profile. Keep formalization and implementation
in the single `feat/anka110-strings` PR. Broad userspace modernization remains
deferred to the documented capability checkpoint. This record establishes no
Git commit, PR review, CI result or merge.

This delivery changes documentation only and records the supplied laptop evidence;
it does not run Rust again or modify the tested implementation.

## Seventh laptop run: compiler regressions accepted

`test-output-strings-runtime-7.txt` records a successful `--regressions-only`
continuation. The supplied `Archive(20261212-055928).zip` contains the exact
previous registry repair. Every test command completed successfully, and the
wrapper reached its final success message.

| Check | Laptop result |
| --- | --- |
| Native live-frame and repeated-compilation diagnostics | 2 passed; 0.611s |
| New registry nesting/retirement and reservation checks | 2 passed; 0.02s |
| Existing registry configuration checks | 2 passed |
| Selected direct/compiler-service profiles | 1 passed; 20,480 / 36,864 slots |
| Protected producer entry checks | 2 passed |
| Publication metadata/pool accounting | 1 passed |
| Bootstrap regressions | 297 passed; 33.02s |
| P107 concrete compiler rebuild, protected producer and publication | 1 passed; 221.48s |
| C5 real concurrent compiler service | 1 passed; 318.90s |
| TC133 real-service division/remainder | 1 passed; 192.40s |
| TC126 real-service storage profile and retained language suites | 1 passed; 126.23s |

The previously failing `1||(0&&*p)` compile now completes in **0.26s**, as does
`0&&(1||*p)`. All eight direct fault-selection cases pass, followed by real
retry/publication integration and terminal rejection. The observed registry
failure is resolved on the laptop. Printed exhaustion and protection-fault
messages belong to expected rejection tests; their enclosing tests pass.

The sixth run already passed both complete string guest suites, the formal gate
and native checks. This continuation does not rerun those guest suites. Taken
together, these runs complete the focused acceptance requirements for the current
strings implementation. They do not establish a full-library pass or a merge.

At that checkpoint, the remaining validation was the full release library suite,
reusing the Cargo cache selected in the log. The eighth run above now passes it.
To repeat that check:

```bash
CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/compiler-division-build}" \
  cargo test --release --lib -- --test-threads=1
```

No source, test, configuration or formal-contract changes accompany this
acceptance record; the delivery updates documentation only.

## Sixth laptop run: direct compiler registry reservation

`test-output-strings-runtime-6.txt` reaches the regressions after strings:

| Check | Laptop result |
| --- | --- |
| Formal strings | 536 positive witnesses; 536 hostile assertions explicitly disproved |
| Python/native checks, including watchdog | All passed |
| Small TC134 Rust checks | 23 passed, 0 failed, 2 ignored; 20.94s |
| Complete Stage-3 and ABI-2 string guest tests | Both passed; 863.68s including construction |
| Existing bootstrap tests | 297 passed, 0 failed; 34.06s |
| P107 concrete compiler rebuild | Failed after 114.22s in TC122 direct fault selection |

The failing source is the third direct fault-selection fixture,
`int main(){char b[1];char *p=b+1;return syscall(0,1||(0&&*p),0,0);}`.
It fails while compiling the source, before running that application's deliberately
one-past pointer. The producer has 538,424 code bytes. Its `q7` keyword classifier
starts at `0xc448` and reserves 647 local identities. At entry, 3,651 identities
are already occupied and only 445 of the selected 4,096 remain. The logged
`scopes=4078` is the number of free scope entries; scope capacity was not exhausted.

Native diagnosis compiles the exact ABI-2 producer with the checked-in Stage-3
emitter, reads its protected frame manifest, and instruments actual native parser
calls with those frame weights. It reproduces the same 538,424-byte code size and
`q7` address. Immediately before `q7`, 18 active frames sum to **3,646 locals**;
the five ABI regions explain the remaining five occupied identities in the
laptop log. The complete nested compile peaks at **4,323 locals / 4,328 identities**
and returns successfully to zero live native calls/locals. The flat counterpart
peaks at 3,954 locals. Compiling the complete string probe with its library peaks
at 5,170 locals. Repeated native compilations produce identical output and return
to zero. These measurements explain the observed shortage; they do not replace
Fabric execution or claim that every source's nesting fits a finite profile.

The repair selects a dedicated **single-compiler registry profile** in both the
direct producer and its publication fixtures. Its default reserves **20,480
slots**: the existing 16,384-local compiler-service allowance plus 4,096 identities
for heap/shared use. The ordinary application profile remains 4,096 slots, and
the two-job compiler service remains 36,864. This is reserved and charged before
execution; there is no automatic growth or retry after a protection fault.

| Direct compiler setting | Default | Existing laptop override |
| --- | --- | --- |
| Identity slots | 20,480 | `ANKA_COMPILER_REGISTRY_SLOTS` |
| Scope entries | 4,096 | `ANKA_COMPILER_REGISTRY_SCOPES` |
| Registry/accounting budget | 64 MiB direct fixture; 512 MiB publication fixture | `ANKA_COMPILER_REGISTRY_BYTES` |

All three overrides still use the existing strict configuration validator.
Explicit smaller selections are honored and can fail closed; they are not
silently promoted to the defaults. The selected-profile check refuses a persisted
override below the observed 4,328-identity requirement before the P107 bootstrap.
The publication fixture's larger byte budget
covers its existing larger pool and shadow metadata. No guest payload arena,
owner quota, expression semantics, lifetime rule or CPU instruction changes.

Two new native diagnostics measure live frame demand and repeated-call cleanup;
the existing eleven short-circuit diagnostics also pass here. Two new small Rust
regressions replay the observed nested registry demand, check refusal before
mutation in the old profile, retirement/reuse in the compiler profile, explicit
overrides and charging of retained metadata. Those Rust regressions are supplied
for the laptop; no Rust build/test was run in this delivery environment.
Shell syntax and mocked routing checks also pass: each wrapper mode selects its
intended tests, preserves the existing Cargo cache selection and stops on failure.

To continue the sixth run without repeating its accepted string guest suites:

```bash
bash scripts/check-anka110-strings-runtime.sh --regressions-only
```

This runs the native frame diagnostics, small registry/entry/publication checks,
the release binary build, bootstrap regressions, P107, C5, TC133 and TC126.
It preserves `CARGO_TARGET_DIR` if already selected (the sixth log used
`target/compiler-division-build`) and does not imply that the skipped string
tests ran in this invocation. The final release library suite remains required.
P107 now prints each exact TC122 expression before compiling it. The seventh run
above subsequently accepted this repair and every continuation check.

## Latest laptop acceptance: Stage-3 completed

The supplied `Yapıştırılan markdown(20261212-045711).md` contains the tail of the
previous interrupted run, then application of the bounded-runner correction and
the successful `--stage3-only` rerun. Keep those two runs separate: the earlier
`exit=130` records Ctrl-C; the two corrected test commands both exited 0.

| Check in the corrected laptop run | Result |
| --- | --- |
| Watchdog, including macOS cleanup regressions | 14 Python tests passed, 3.896s |
| Small TC134 Rust checks | 23 passed, 0 failed, 2 ignored, 20.28s |
| Callable C entry and bounded trace-retention regressions | Both passed |
| Stage-3 self-hosting | CC2_0 code 242,952 bytes; CC2_1/CC2_2 both 296,632 bytes, entry 293,448 |
| Full string probe rebuild | 5.726s |
| Full string probe execution 1 / 2 | Both `Exited(0)`, 2.339s / 2.289s |
| All Stage-3 cases | 18 cases, each executed twice; 10 ordinary exits and 26 expected protection faults |
| Ignored Stage-3 test | 1 passed, 0 failed, 118.55s including construction and every case |

The debug policy unit test intentionally prints a `TIMEOUT` for its synthetic
`timeout-regression` phase and passes. It is not a timeout of the corrected guest
suite. All 36 guest outcomes matched their expected results.

The prior run still had not completed the first probe after 140 seconds of
application execution. The corrected probe completes in about 2.3 seconds.
Together with the passed retained-history regression, this confirms the runner
integration repair resolved the observed stall. The string algorithms were not
changed and the 5,000-byte fill / 4,999-byte move were retained. These are observed
functional-run timings, not a controlled benchmark or a completed full-suite result.

The corrected raw logs are under `target/compiler-strings-debug/`:
`20261212T045202.926228Z-88409.log` (small checks) and
`20261212T045243.471063Z-88696.log` (Stage-3). ABI-2 acceptance is retained from
the fifth run; this invocation did not rerun it. The complete `--rust` wrapper
regressions and final release library suite remain required before merge.

## First laptop run and CC_B comparison repair

The supplied `test-output-strings-runtime.txt` confirms all 115 native/Python
checks, all 536 positive and 536 hostile formal witnesses, the Rust release build
and eight TC134 protection/manifest tests passed. Both real-guest suites then
stopped while CC_B was compiling Stage-3, before any new string program ran.
The diagnostic was `CompilerRejected(1)` at source position 30124: the
character-array initializer used `*(rec+8)-1>count`, but CC_B's lexer rejected
standalone `>`. This was a bootstrap language gap, not a quota failure.

The active CC_B now supports all six scalar comparisons: `<`, `<=`, `>`, `>=`,
`==` and `!=`. The repair adds `>`/`>=`, preserves maximal munch for `>>`, and
uses signed `CMP` plus the existing conditional branches to produce exactly
zero or one. Each operand is evaluated once in written order. Its active
precedence chain now follows C: arithmetic, shifts, relations, equality,
bitwise AND, then bitwise OR. Stage-3 keeps its original `>` expression.
The frozen AST/canonical seed is unchanged; the extended compiler's generated
source still uses syntax that seed can compile. This bootstrap extension does
not add pointer ordering or introduce new CPU instructions.

Repair validation: **36 native checks passed** (5 new CC_B checks, 12 existing
comparison checks, 9 string compiler checks and 10 bootstrap table checks).
The new diagnostics cover 486 signed comparison boundary combinations, mixed
precedence, malformed operators, unchanged shifts, and scanning the exact
Stage-3/preprocessor/linker sources. The old lexer reproduces the Stage-3 failure;
the active lexer accepts it. Three `tc134_ccb_comparisons_` Rust tests were added
for actual bootstrap/guest execution, including single evaluation of effectful
operands, and are selected by the existing `tc134_` filter.

No Rust build or test was run here for that repair. The next laptop run passed
the 132 native/Python checks and the new CC_B guest regressions, then exposed
the separate output-bound failure recorded below.

## Second laptop run: output bounds and construction limits

`test-output-strings-runtime-2.txt` confirms the complete 132-check native/Python
gate, all 536 positive/536 hostile formal witnesses, the release build and
**11 TC134 Rust tests** passed. These include all three actual CC_B comparison
tests. CC_B then built Stage-3 successfully (240,288 bytes), along with the
preprocessor and linker. Both strings guest suites stopped at the next edge:
Stage-3 compiling its own exact source.

The native reproduction of the supplied revision needs **306,744 output bytes**
for that self-compile, exceeding the 262,144-byte application arena used by the
construction path. The emitter correctly recorded exhaustion (error 8), but
parser unwinding still patched an un-emitted branch slot at the end of output.
That address was the adjacent read-only source header. Fabric therefore stopped
the attempted write with `WrongPermission obj=ObjectId(2) off=0x0`, rather than
letting the compiler overwrite its input.

Both C compilers now route output patch writes through a checked helper. It
preserves an existing diagnostic and requires an aligned, fully emitted slot
within the live output extent and arena. Raw prologues preflight all four slots
before mutation. Calls, branches, frame records and the ABI-2 type trailer use
the helper; Stage-3 emission also stops immediately after a diagnostic. The same
exhausted self-compile now returns error 8 without changing the adjacent source
or table header and without sealing an output image.

At this historical TC134 checkpoint, construction selected these bounds before
execution. TC137 has since replaced these source/output selections with
[configurable current policy](TYPES_INTEGERS_RUNTIME.md#resource-selection-through-the-complete-path):

| Path | Source admission, including transport header | Output reservation / publication |
|---|---|---|
| Ordinary Stage-3 application | 64 KiB, unchanged | 256 KiB, unchanged |
| CC_B / Stage-3 construction | Existing seed/source bounds | 512 KiB output; compiler images admitted up to 512 KiB |
| ABI-2 producer construction | 128 KiB | Existing 1.5 MiB transient arena; existing 1 MiB published artifact limit |

The ABI-2 source crossed the old 64-KiB admission bound when the checked patch
helper was added. Its larger source admission is selected only by the trusted
producer-construction entry. The application profile, permissions, placement
manager and 256-MiB default owner quota are unchanged. There is no retry that
silently grants a larger arena after exhaustion.

**150 Python/native checks passed for this repair**, including seven new output
bound checks and all eleven short-circuit checks. The complete repaired
self-source fits the 512-KiB reservation; the ABI-2 producer fits its input,
temporary-workspace and published-artifact bounds. The combined string library
and probe still compile under the unchanged 256-KiB application output limit.
Two additional `tc134_` Rust tests cover real exhaustion versus protection fault
and preservation of the application source limit. They are supplied, not run
here. The strings guest suites and subsequent wrapper/full-suite checks still
require the laptop rerun; no new fixed-point or runtime acceptance is claimed.

## Third laptop run: literal capture and configurable execution budgets

`test-output-strings-runtime-3.txt` confirms all **150 native/Python checks**,
536 positive/536 hostile formal witnesses and **13 nonignored TC134 Rust tests**.
Both real-guest suites completed the exact compiler fixed point:
CC2_0 = 242,952 bytes, CC2_1 = CC2_2 = 296,632 bytes, entry 293,448.
The previous construction/output-bound repair is therefore accepted on this
revision. The two remaining failures took 728.89 seconds together, including
both compiler constructions; that number is not time spent in one string call.

ABI-2 compiled the library, then rejected the probe with
`Flow(Capture(Admission))`. The allocation-free capture preflight still required
the frame table to consume all metadata. Valid version-3 modules append a literal
pool. The repair bounds and consumes that pool before the existing full validator
checks sites, instruction bindings, terminators and padding. The same preflight
is used when collecting published modules for linking. Version-2 acceptance and
exact-tail rejection are retained; this does not skip artifact validation.

Stage-3 compiled and linked the probe, then returned `SupervisorDidNotExit`.
`Kernel::run` ends a process turn on each syscall. The former default allowed
10,000 rounds, even though its quantum-times-rounds ceiling was two billion.
The actual guest C algorithms require 5,001 byte-service calls for the 5,000-byte
fill and 9,999 for the overlapping 4,999-byte move: **15,000 calls before the
rest of the probe**. A native regression now verifies those counts and bytes.
The probe retains its size and all its checks.

### Execution policy is configurable

The trusted operator may select `config/application-run.conf` with
`ANKA_APPLICATION_RUN_CONFIG`. All five keys are required; unknown/duplicate keys,
zero limits, invalid decimals, missing files, overflow, or a product exceeding
the selected dispatch limit reject before execution. Selection is read once per
ordinary run and frozen when a rebuild service is created. Guest code cannot
change it. The no-file defaults match the shipped profile.

| Key | Default | Meaning |
|---|---:|---|
| `version` | 1 | Configuration schema |
| `quantum` | 50,000 | Maximum instructions per process turn in the ordinary runner |
| `max_rounds` | 40,000 | Maximum ordinary scheduler rounds |
| `dispatch_limit` | 2,000,000,000 | Upper bound on checked `quantum * max_rounds` |
| `socket_dispatch_limit` | 2,000,000 | Separate network wait/poll dispatch ceiling |

The accounted application runner uses the selected product as its aggregate
one-step scheduler limit; network runs additionally use the socket ceiling.
The new defaults retain the former aggregate ceiling while allowing more
syscall turns. An operator can explicitly increase either budget, including the
aggregate ceiling. Admission no longer treats the old default quantum and round
values as absolute maxima. No automatic retry raises a budget after exhaustion.
Memory/storage quotas remain independently enforced through the existing
configurable storage profiles. This policy does not change pointer rights,
lifetime, bounds, or current literal-format profile checks.

For example, a larger workload can use a copy of this file with
`max_rounds=80000` and `dispatch_limit=4000000000`. Select it before the run:

```bash
ANKA_APPLICATION_RUN_CONFIG=/absolute/path/application-run.conf \
  bash scripts/check-anka110-strings-runtime.sh --guest-only
```

Five small Rust regressions cover v2/v3 capture, malformed tails/full validation,
configuration parsing, configurable publication budgets and 15,000 assembled
syscalls. They run before either C compiler construction. The assembled test
reproduces exhaustion with the explicit old policy and checks completion under
the shipped policy at the same total dispatch ceiling. **These new Rust tests
and repaired guest suites have not been run here.** Seventeen focused native
checks passed here: eight library checks and nine compiler/linker checks.

Resource-policy decision: size the system for useful workloads and expose its
finite budgets to the operator. Do not shrink acceptance programs to fit an
incidental historic constant. A format or protection invariant is a separate
constraint and must be identified as such when it requires coordinated changes.

## Fourth laptop run: correction to the small scheduling witness

`test-output-strings-runtime-4.txt` reports **17 passed, one failed, two ignored**
in 18.22 seconds. The literal-capture regressions, strict configuration parser
and configurable publication-budget admission passed. The wrapper stopped at
the small regressions, before either expensive compiler/guest suite.

The failure was in the newly added assembled scheduling test. Its branch used
`again - here - 1`; Anka's branch semantics use the current instruction PC, so
that displacement targeted word zero and reset the 15,000-iteration counter.
Both finite configurations correctly exhausted on that endless loop. The
correct displacement is `again - here`, targeting the yield instruction.

The existing integer diagnostic interpreter reproduces exhaustion for the old
displacement and exit 42 for the corrected one. That diagnostic substitutes NOP
for the yield trap and verifies loop control only; it does not establish kernel
scheduling or event-return behavior. No Rust build/test was run here. Rerun
`bash scripts/check-anka110-strings-runtime.sh --guest-only` for the corrected
scheduling witness and then both real string guest suites. Production execution
budgets and artifact validation are unchanged by this test-only correction.

## Fifth laptop run: ABI-2 accepted; Stage-3 launcher correction

`test-output-strings-runtime-5.txt` reports **18 nonignored TC134 checks passed**
in 18.46s, followed by **ABI-2 guest acceptance passed**. The service compiled
and linked the separate string module in both module orders, ran the complete
28-function probe in every test realm, and ran all 17 boundary/fault cases twice.
Receipt retention, transient refund and repeated execution assertions passed.
The corrected scheduling witness, literal capture and configurable budgets are
therefore laptop confirmed on this revision.

Stage-3 completed its compiler fixed point and the complete probe's successful
`return 0` path, then faulted at `RET`, PC `0xecd8`, with no return authority.
Native compilation of the exact inline library/header/probe reproduces a
60,640-byte image, `main` at `0x8de8`, and its final `RET` at `0xecd8`.
The two guest test suites together took 2,001.14 seconds; that time includes the
successful ABI-2 work and both compiler constructions.

The Stage-3 test selected `run_registered_artifact_with_config`, the direct
process-entry API. That API intentionally requires an explicit exit syscall.
The probe and its boundary programs use ordinary C returns. Their common test
runner now selects the existing TC123
`run_registered_c_application_with_config`: ordinary CALL creates return
authority, main returns to the launcher, and the launcher exits with its result.
No compiler/library source or protection rule changes. The general direct-entry
API retains its original behavior.

A small assembled regression uses this same test runner before compiler
construction. It checks missing execution authority, continued rejection of RET
under direct entry, and repeated successful C returns with the correct launcher.
This new Rust regression and repaired Stage-3 suite have not been run here.
The supplied log already accepts ABI-2; rerun just the changed path with:

```bash
bash scripts/check-anka110-strings-runtime.sh --stage3-only
```

This runs all small TC134 checks and selects the exact Stage-3 guest test, without
repeating ABI-2. Full wrapper regressions and the final release suite remain
separate acceptance obligations.

## Interrupted Stage-3 rerun: execution diagnostics

The next supplied run completed CC2_0/CC2_1/CC2_2 construction and was manually
stopped after `TC134 Stage-3: complete probe`. That message was emitted **before**
`rebuild_protected_application`: it did not distinguish preprocessing, compilation,
linking, publication or execution. This partial log cannot establish an infinite
loop or locate one. Stage-3 runtime acceptance remains open.

The Stage-3 test now names each of its 18 cases, times the rebuild, and reports
the start and result of each of the two executions. Test-only debug hooks in
the preprocessor, compiler, linker and application runners report elapsed time,
scheduler rounds, process slot/PID/state/PC and protected frame/local counts.
Compiler reports also include source/output cursors, function count and error
word. Scheduler rounds and quantum are work-budget counters, **not** a measured
instruction count. Repeated samples identify where progress stops; a repeated
PC alone does not prove an infinite loop.

At a phase deadline the hooks dump the existing detailed protected-frame
diagnostics and return an explicit error. The application uses its existing
termination, reclamation, scrubbing and Fabric restoration path. Compiler,
preprocessor and linker machines are local to their calls and are dropped on
error. The hooks are compiled only for Rust tests, require no logging crate,
and are enabled by the strings acceptance wrapper.

The wrapper also runs the test command through `scripts/run-anka-debug.py`. It
streams stdout/stderr to the terminal and a timestamped file beneath
`target/compiler-strings-debug/`. Its independent silence watchdog can stop a
host operation that never returns to an emulator polling point. The watchdog
starts its silence timer when Rust prints `running N tests`; Rust compilation
has a separate startup deadline. On timeout it signals only the command's
new process group, escalates after the grace period and exits 124. If signaling
is denied or child exit cannot be confirmed within the reap deadline, it records
that cleanup is unconfirmed and returns without an unbounded wait. The partial
log remains available. An external kill does not run Rust cleanup and is used
only for these isolated test processes.

| Setting | Default in the diagnostic runner | Meaning |
| --- | --- | --- |
| `ANKA_EXECUTION_DEBUG` | `1` | Enable test-only debug hooks; `0` disables them |
| `ANKA_DEBUG_INTERVAL_SECS` | `5` | Positive integer seconds between reports while scheduler calls return |
| `ANKA_DEBUG_TIMEOUT_SECS` | `300` | Integer wall-time deadline per preprocess attempt, compile, link or application call; `0` disables |
| `ANKA_DEBUG_SILENCE_SECS` | `60` | Maximum test-output silence before external termination; `0` disables |
| `ANKA_DEBUG_STARTUP_SECS` | `900` | Time allowed for the command to start the Rust test harness; `0` disables |
| `ANKA_DEBUG_KILL_GRACE_SECS` | `2` | Grace between termination and forced kill |
| `ANKA_DEBUG_REAP_SECS` | `2` | Maximum wait for child exit after escalation; `0` makes this a nonblocking check |

These diagnostic deadlines are separate from the existing configurable guest
dispatch budget in `ANKA_APPLICATION_RUN_CONFIG` and producer policy. They do
not enlarge a guest budget or change string semantics. For a longer observed
compilation, select the phase deadline explicitly, for example:

```bash
ANKA_DEBUG_TIMEOUT_SECS=600 \
  bash scripts/check-anka110-strings-runtime.sh --stage3-only
```

Direct `cargo test` runs leave the hooks off unless `ANKA_EXECUTION_DEBUG=1` is
set. To disable both test diagnostics and the external silence deadline in the
wrapper, set `ANKA_EXECUTION_DEBUG=0 ANKA_DEBUG_SILENCE_SECS=0`.

Validation for this diagnostic packet: eight Python watchdog tests passed,
covering saved output and exit codes, quiet startup, a stalled test, heartbeat
progress, invalid configuration, descendants retaining the output pipe, and a
child ignoring termination. Rust policy/deadline regressions are supplied and
selected by `tc134_`; Rust builds/tests remain for the laptop. No string suite
coverage was removed and no acceptance is claimed for the interrupted run.

### macOS watchdog cleanup correction

The next laptop run failed **three of eight Python watchdog checks**, before
Cargo ran. All three reached their intended timeout. Cleanup then raised
`PermissionError: [Errno 1] Operation not permitted` at
`os.killpg(child.pid, 0)`. The generic exception handler attempted cleanup a
second time, which also raised `PermissionError`. The runner returned 1 instead
of the expected timeout status 124. This was a defect in the diagnostic wrapper,
not new evidence about guest strings or the compiler.

The confirmed error is the unhandled group-probe exception. The supplied log
does not establish the exact kernel state of every group member. In particular,
`EPERM` must not be treated as proof that all descendants are gone.

The correction removes signal-zero probing, polls/reaps the direct child during
the grace period, and still attempts group escalation after the leader exits.
Group signal errors are recorded; a live direct child gets a separate signal
attempt. Cleanup runs at most once and its final wait is bounded by
`ANKA_DEBUG_REAP_SECS`. Timeout status 124 and the saved log survive cleanup
errors; unconfirmed termination is reported explicitly. No Rust, compiler,
string-library, authority, dispatch-limit or acceptance coverage change is made.

Validation: **14 Python tests passed on Linux**, including an end-to-end injected
macOS-style `EPERM` regression, absent groups, group permission denial with a
live direct child, leader exit before descendants, and a timed-out final wait.
The injected regression fails against the previous runner and passes with this
correction. The subsequent laptop run confirmed all 14 on macOS and completed
Stage-3; see the [latest acceptance](#latest-laptop-acceptance-stage-3-completed).

### Debugging and evidence recording

Each iteration must update this runtime record with the exact failing phase,
the observed error or PC, the cause established by evidence, the code change,
and the validation performed on its named platform. Keep an unresolved cause
explicitly unresolved. A passing host diagnostic test is not guest acceptance.

For a long run, use the phase/case labels and saved log to distinguish compiler
construction, preprocessing, compilation, linking, publication and execution.
Inspect cursor/PC/frame samples before changing a budget. Preserve the original
failure as a regression where possible, including platform-specific errors via
fault injection. Prefer the focused `--stage3-only` rerun while the accepted
ABI-2 result remains unchanged; complete the wider acceptance before merge.

The old `complete probe` label could not locate the stall. The later diagnostic
run below locates it in application execution and exposes a runner integration
defect. The [latest laptop run](#latest-laptop-acceptance-stage-3-completed)
confirms completion after the correction.

### Repeated byte-write PC and retained transaction history

The next laptop log reached **complete probe, execution 1/2**. Its rebuild took
5.559 seconds: preprocessing 1.075s, compilation 2.215s, linking 2.267s. The child
then repeatedly appeared at PC `0x83c`, with three frames and 289 locals.
Scheduler-round counts increased from 1,415 at 5.011s to 4,917 at 125.539s.
These are observations from the supplied diagnostic run, not a benchmark.

Native compilation of the current inline library, headers and probe reproduces
the 60,640-byte Stage-3 image and the following addresses:

| Observation | Mapping in that image |
| --- | --- |
| `0x730` | Entry of `anka_swrite` |
| `0x838` | Byte-write service trap, syscall 30 |
| `0x83c` | NOP immediately after that trap; the resumed PC after a byte write |
| Three frames / 289 locals | `main` (270), `memset` (13), `anka_swrite` (6) |
| `0x2cd8 -> 0x2b58` | `memset` loop backedge returns to its condition, after counter initialization |

The emitted loop increments/stores its counter before the backedge; it does
not branch back to the zero initializer. The native diagnostic AOM SHA-256 is
`9649cd354fd944863213c944f36d3e0ad15b44228a8ec0e74849ff31abfe5f12`.
This checks generated code and address mapping, not actual Fabric execution.

The scheduler returns after a handled syscall. A progressing byte loop therefore
can show the same post-trap PC on successive sampled rounds. This log contains
no pointer offsets, so repeated PC alone cannot prove whether the same byte was
being retried. Debug reports now include the captured R2 pointer identity/offset,
retained transaction count and next transaction ID. Captured metadata is observed
without issuing authority or performing a heap-validation scan. At a write trap,
changing offsets distinguish successive bytes; a reused pointer identity must
also be considered when comparing samples.

**Confirmed code-path defect:** the Stage-3 test selected the general development
C runner with `bounded=false`. It retained every completed Fabric transaction.
`checked_live_heap` invokes `heap_pool_is_private`, which scans that accumulated
history on each protected heap access. The 5,000-byte fill and 4,999-byte move in
the probe consequently incur growing historical scans. With a roughly fixed
amount of work per byte, retaining and rescanning the whole prefix gives quadratic
work. This explains a mechanism for the worsening rate; no measured speedup is
claimed before the corrected guest run completes.

ABI-2 already uses `run_accounted_c_application`, whose existing application
envelope collects terminal trace records between instructions. The Stage-3
helper now selects the same bounded execution path, preserving explicit
execution authority and the C CALL/return-to-exit launcher. All 18 cases and both
executions remain. No string algorithm, guest dispatch budget, diagnostic timeout,
heap privacy check or in-flight transaction rule is weakened. The generic runner
continues retaining its diagnostic history; it is not the acceptance path for
these bounded applications.

A new small Rust regression runs assembled C-entry loops of 128 and 4,096
iterations through the shared Stage-3 helper. It requires exit 42, more issued
transactions for the larger loop, and the same retained tail size. It is selected
by `tc134_` before compiler construction and catches a return to the generic
history-retaining path without a wall-clock assertion. Existing authority and
direct-entry rejection checks remain. Native address/branch inspection passed;
the new Rust regression and complete Stage-3 acceptance subsequently passed on
the laptop as recorded [above](#latest-laptop-acceptance-stage-3-completed).

## Implemented scope

`userspace/lib/string.c` implements all 28 functions in the
[semantic coverage ledger](STRINGS_SEMANTICS.md#function-coverage-ledger).
`userspace/include/string.h` and `strings.h` declare the current protected
profile: signed 64-bit `int` counts and unsigned-byte `char`. Negative counts
fault. This does not claim `size_t`, qualifiers, full C23 headers, locale-aware
case conversion, Unicode character indexing, wide strings or formatted I/O.
Case-insensitive functions perform the specified ASCII/C/POSIX byte fold.

Ordinary unprefixed C literals now support simple, octal and hexadecimal escapes,
UCNs, valid raw UTF-8, adjacent-token concatenation, embedded zero/high bytes,
character constants representable as one byte, `sizeof`, inferred/fixed local
character-array initialization, exact-fit arrays and zero padding. Numeric escape
bytes need not form UTF-8. UCN restrictions and malformed source bytes are checked.
Unsupported prefixes, malformed/overflowing escapes and insufficient array
capacity reject before publication, including in unevaluated expressions.

Literal expressions produce read-only, process-lifetime views narrowed to the
complete literal array, including its final zero. Arrays initialized from a
literal remain independent mutable automatic storage. `sizeof` retains array
extent and emits no operand execution; address-of retains array stride.

The protected Stage-3 output profile and ABI-2 implement this C behavior. The raw
Stage-3 bootstrap output profile diagnoses C string expressions that would need
protected literal construction. Historical Phase 7 text literals retain their
length header and no implicit terminator. This patch does not reinterpret old
artifacts or retrofit the seed grammar with protected pointers.

## Artifact and call transport

Protected manifest version 2 remains valid. Version 3 adds a literal pool after
the complete frame records: a count followed by each literal's code-relative trap
site, byte length, payload and zero padding to eight bytes. A record must have a
unique, aligned site with the expected literal-reference instruction sequence,
a final NUL, canonical padding and exact metadata consumption. The guest linker
rebases sites while combining modules; the trusted validator independently checks
the resulting sites and bytes against the input modules.

Admission pins those exact bytes and offsets to the sealed executable image and
its generation. The runtime issues narrowed read-only views in one process scope
before automatic frames. Returning from a helper does not retire its literals;
process exit or fault retires them, including when frames are suspended in an
event. A literal reference is bound to its admitted trap site and exact owned
syscall image; an arbitrary `syscall(29,...)` cannot mint a reference.

Ordinary protected calls now use R0–R7, retaining at most four logical parameters,
even alignment for two-word pointer arguments, and the existing scalar/pointer
return conventions. Existing calls using R0–R3 keep their layout. This admits
three-pointer `strtok_r`, pointer/pointer/count copies, and four-pointer test
calls without truncating pointer kinds. R8 remains emitter scratch. Both
producers and the guest/trusted module validators enforce the same limit.

## Byte services and lifetime

Algorithms run in guest C. Three compiler intrinsics provide the protection
facts and operations that a byte library cannot safely infer from pointer bits:

| Intrinsic | Runtime behavior |
|---|---|
| `anka_byte_check(p,n,mode)` / syscall 30 | Modes 0/1 admit a complete read/write span; mode 2 checks and reads one byte; mode 3 checks and writes one byte; mode 4 admits the caller's sixteen-byte typed tokenizer state slot. |
| `anka_byte_pair(dst,src,dn,sn)` / syscall 31 | Authenticates both full spans, excludes protected cells, compares backing identity and checked offsets, then reports disjoint/forward-overlap/backward-overlap. |
| `anka_string_state(p,op)` / syscall 32 | Reads/replaces one context-owned typed tokenizer cursor; null clears it. Saved pointer bits alone cannot recreate authority. |

The compiler preserves pointer kinds in the syscall argument pairs. The kernel
uses the exact saved application image, not supervisor scratch registers. Each
nonempty byte access revalidates rights, bounds, liveness and metadata while
holding the same exclusive Fabric borrow through the access. The current scalar
implementation uses byte-service traps; it is a correctness baseline, not a
string-throughput optimization. No CPU string instruction was added. The prior
[Apple/CPU review](STRINGS_CPU_REVIEW.md) remains the design input.

Full required spans are admitted before mutation. Protected pointer cells,
including partial overlap and stale tags, cannot be read, cleared or duplicated
by these byte functions. Empty spans authenticate a current in-bounds or one-past
view but require no byte permission and inspect no byte/tag payload. Null,
forged and expired pointers remain invalid even for zero counts.

`memmove` copies existing payload bytes in the safe direction. It allocates no
temporary object, relocates no object and transfers no authority. A later access
fault preserves the already completed forward prefix or backward suffix; there
is no whole-call rollback guarantee. Concurrent mutation still requires existing
custody/synchronization. `memset_explicit` performs observable ordered stores.

Search/token results retain the input's bounds, read-only status and lifetime.
`memccpy` may return one-past the copied range. `strtok_r` uses caller-owned typed
state; `strtok` uses a per-context cursor. A new input replaces stale old state;
resuming a stale cursor faults. Exhausted state returns null without touching the
old source or delimiters. `strdup`/`strndup` use the existing protected allocator
and return independent mutable ownership or null on allocation failure.

## Bounded resources and bootstrap

The existing 1,024-element local-array policy remains. Literal extent, including
the final zero, is bounded at 65,535 bytes; a manifest admits at most 4,096 literal
sites, subject also to image size and pointer-registry capacity. These are explicit
compiler/format limits, not unbounded host collections. Heap span admission scans
existing shadow metadata in bounded chunks and is not limited by the 4,096-byte
file-I/O transfer window. The acceptance probe includes a 5,000-byte heap move.

Stage-3 self-compilation uses an explicit 512-KiB construction output arena.
The ABI-2 producer source has a separate 128-KiB admission limit and needs a
1.5-MiB temporary emission workspace because
backward-growing frame records and final metadata coexist. Its published
producer artifact limit remains 1 MiB; application output policies and the
256-MiB default owner quota are unchanged. Native test adapters likewise keep
output, tables and source in disjoint regions. The Stage-3 source preserves the
CC_B numeric/syntax profile, now including all six comparisons. Native checks
exercise the actual CC_B lexer and comparison emitter; source guards and
self-source/frame checks cover the remaining bootstrap dependencies. Actual
CC_A-to-CC_B-to-Stage-3 execution remains a separate Rust acceptance gate.

ABI-2 acceptance uses predetermined four-case test realms, retaining every live
receipt until its realm completes. It does not retry quota failures, discard
live receipts or increase the default storage profile.

## Run acceptance

Stage-3 and ABI-2 focused guest acceptance have now both passed in the named
runs above. `--stage3-only` remains available for a focused reproduction; it
runs the small checks first and reuses the same configurable execution profile
and Cargo target directory. The sixth run repeated both suites successfully;
the seventh accepted the repaired P107 and all remaining wrapper regressions.
The eighth run also passes the full release library suite, completing runtime
acceptance. `--regressions-only` remains available to repeat the compiler
regression portion independently.

To rerun just the repaired TC134 Rust/guest paths after the already-passed formal
and native checks:

```bash
bash scripts/check-anka110-strings-runtime.sh --guest-only
```

This runs the small regressions first, then both actual compiler/guest suites.
It selects the shipped execution profile unless `ANKA_APPLICATION_RUN_CONFIG`
already names a file, and reuses the existing Cargo target directory. It does
not establish later regression or full-suite acceptance by itself. To repeat
the complete focused gate from scratch, then run the final suite:

```bash
bash scripts/check-anka110-strings-runtime.sh --rust
CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target/compiler-strings-build}" \
  cargo test --release --lib -- --test-threads=1
```

With no option, the wrapper runs formal and native diagnostics only. The `--rust`
path adds independent Fabric/manifest/context tests, Stage-3 and ABI-2 guest
execution (each program twice), separate-module linking in both orders, old
Phase 7 tests, fixed-point and service/storage regressions. The full suite is the
separate final merge check. These commands do not change installed boot images,
enrollment selections or existing provider/issuer identities.

`userspace/bin/string_probe.c` exercises all 28 APIs, escapes/UTF-8, arrays,
`sizeof`, four pointer arguments, heap ownership and repeated context cleanup.
Seventeen additional guest cases cover faults and boundary behavior. Native
checks compile the same probe and fault sources with both producers, inspect
literal payloads/relocations and execute the actual library algorithms with a
bounded diagnostic service. Native addresses do not prove Fabric protection.

Broad userspace modernization is deferred to the
[documented capability checkpoint](STRINGS.md#userspace-modernization-checkpoint),
with targeted adoption in new or already-changing programs. TC134 formalization,
implementation and acceptance were completed in the one strings PR, #80.
