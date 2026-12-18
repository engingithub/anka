# Anka64 laptop performance baseline

## Compact emission decision, 2026-12-18

The developer's compile-main/compile-transform/link benchmark reports 1,220,983
executed instructions, including 593,313 padding NOPs (48.59%). Removing those
executions alone would leave 627,670 instructions; the count ratio is 1.9453,
not a measured wall-time gain. [TC143](docs/COMPACT_EMISSION.md) advances compact
four-byte emission before nano, with coordinated relocation/protected metadata
migration and the existing exact compiler fixed-point gate. The implementation's
[native preflight](docs/COMPACT_EMISSION_PREFLIGHT.json) observes zero NOPs in the
complete emitted preprocessor, linker, Stage-3 compiler and protected ABI-2 compiler.
These are static instruction counts, not an execution profile. The supplied laptop
log now passes exact compact self-build and the combined Stage-3/ABI-2 guest test
in 2,917.36 seconds. The corrected 33-test focused continuation and P107
(397.05 seconds) now pass. The developer reports the full ordinary suite passed:
2,503 passed, zero failed, 45 ignored in 1,726.00 seconds (28m46s).
[Functional acceptance](docs/COMPACT_EMISSION_ACCEPTANCE.md) is complete across
these runs. Suite durations are not a controlled speedup measurement.
The original three benchmark workloads still need rerunning. See
[runtime checks](docs/COMPACT_EMISSION_RUNTIME.md).
The `q0`/`rb`/`wb` byte-helper rewrites remain separate follow-up work. General
peepholes/register allocation still follow nano.

## TC142 complete ABI-2 timing, 2026-12-18

The [latest laptop run](docs/UNIONS_LOCALE_PUBLICATION_FIX.json) passes all 22
ABI-2 modules and two fresh linked runs in **3,098.55 seconds**. Summed module
compile/publication time is **2,350.763 seconds** and preprocessing/submit time is
**286.821 seconds**; fixed-point construction, producer construction, linking and
other setup account for the rest. `tolower.c` terminates after 325.093 seconds;
`toupper.c`, compiled first, takes 208.143 seconds. Wall-time variation must not be
confused with guest instruction counts or RTL performance.

The formerly questioned preprocessing finishes in 146.754 seconds, producing
106,433 bytes during a file-tools regression's compiler fixed-point construction.
The earlier full regression finished in 2,828.53 seconds with 2,486 passes and
three fixture quota failures. After the [correction](docs/UNIONS_LOCALE_PUBLICATION_FIX.md),
the [accepted ordinary regression](docs/UNIONS_LOCALE_ACCEPTANCE.md) passes
**2,490 tests, zero failed, 45 ignored in 3,365.09 seconds** (56 minutes 5.09 seconds).
The watchdog reports 3,382.778 seconds and exit 0. The correction changes test
profile selection and makes six boundary checks precede long runs; it does not
alter interpreter or guest performance. These are different test outcomes, not
a controlled performance comparison. The supplied final excerpt provides totals;
per-test cost attribution for this accepted run requires its complete retained log.


## TC142 Unicode guest build timing, 2026-12-17

The supplied combined guest run stopped after **3,232.19 seconds** at the
300-second ABI-2 `toupper.c` phase deadline. Before it stopped, the exact fixed
point and all Stage-3 libraries passed; ABI-2 published 17 modules. Those 17
compile/publication phases total **1,800.731 seconds**, excluding preprocessing.
`tolower.c` consumed 291.805 seconds, `print.c` 281.663 and `graph.c` 267.352.
[Per-module measurements and input hashes](docs/UNIONS_LOCALE_RUNTIME_TIMEOUT.json)
separate this observed interpreter cost from instruction counts and future RTL.

The [continuation](docs/UNIONS_LOCALE_RUNTIME_TIMEOUT.md) selects an explicit
TC142 guest wall budget and exposes source/output/work progress, with the failing
module first and original link order preserved. It does not implement host
acceleration or alter guest compiler optimization. This is the historical failed
run; the completed ABI-2 and full-suite results are recorded above.


## Host acceleration evaluation before nano, 2026-12-16

The [host execution plan](docs/HOST_EXECUTION_ACCELERATION.md) separates test
setup reuse, a possible Anka64-to-ARM64 JIT, a QEMU target, native compiler
optimization and RTL measurements. The [producer reuse implementation](docs/PRODUCER_REUSE.md)
now builds one immutable producer for the TC140 ABI-2 workload while preserving
fresh instance authority and accounting. The [accepted laptop run](docs/PRODUCER_REUSE_ACCEPTANCE.md)
completed in **441.46 seconds**, versus the historical 3,547.45 seconds: **8.04×**
with all 25 cases and two additional isolation realms. This is measured harness
reuse, not a translator benchmark.

A small translator integrated with the existing Rust machine is the provisional
preference for faster acceptance runs; QEMU remains an alternative for a portable
emulator. Keep Rust as the reference, formalize equivalence before trusted
lowering, and retain exact compiler artifacts/fixed points. This evaluation can
precede nano without moving guest-code optimization or LLVM ahead of their
recorded milestones. No JIT or artifact cache is implemented here.

## TH141 full regression timing, 2026-12-17

The ordinary release suite passes **2,468 tests with zero failures and 42 ignored**
in **2,714.86 seconds**. [Raw-log analysis](docs/TARGET_HEADERS_REGRESSION_TIMING.md)
matches 1,728 nonoverlapping debug scopes to 2,574.701 seconds. Preprocessing
accounts for 1,398.445 seconds, compilation 896.813 and linking 260.142. These
are logged wall-time scopes, not sampled CPU attribution or complete per-test timers.

Six independent fixed-point constructions contribute 2,061.322 seconds (75.93%
of suite elapsed); there is one protected ABI-2 producer build. Investigate reuse
of validated immutable tools among file/directory tests while retaining dedicated
cold construction and P107's isolated witness-mutation controls. Existing
`PreparedProducer` reuse is scoped to one live lineage and does not already
provide cross-test caching. Extend contracts and isolation checks before accepting
broader reuse, then measure the same workload. Profile current preprocessing
before choosing an emulator change. No optimization or speedup is delivered here.

## Future native compiler optimization after nano

The [post-nano optimization plan](docs/NATIVE_COMPILER_OPTIMIZATION.md) introduces
a pre-AOM instruction representation, guarded peepholes, register allocation and
explicit final metadata/layout generation. Each optimization mode must retain the
self-hosting fixed point. Measure actual Fabric traffic, code size, compiler and
nano performance under this document's profiling discipline. The plan is future
work and makes no speedup or completed-optimizer claim.

## TC140 acceptance harness cost, 2026-12-15

The supplied ABI-2 acceptance run passed in 3,547.45 seconds. Its 25 independent
cases each construct a new `RebuildService`, rebuilding the same protected
compiler before their small application inputs. The exact fixed point itself
runs once. The ordinary library suite followed in 2,339.93 seconds with six
failures. These are test costs, not OS boot or nano latency.

[Measured timings and continuation](docs/STATIC_STORAGE_REGRESSION_FIX.md) retain
the successful ABI-2 evidence and run the repaired tests first. The
[producer reuse follow-up](docs/PRODUCER_REUSE.md) retains the exact source, tools,
policy and lineage binding, with fresh realms, placement, authority, cleanup and
isolation checks. The new Rust build, five focused tests and complete TC140
workload passed. One producer build took 127.911869 seconds; fresh fixed-point
construction took 283.812353 seconds; all 25 cases took 29.702033 seconds.
Admission is 0.154051 seconds within the case total. The complete Rust test took
441.46 seconds, an 87.56% elapsed-time reduction versus the historical run.
[Measured evidence](docs/PRODUCER_REUSE_ACCEPTANCE.md) preserves the comparison's
scope. Profile the remaining construction paths before selecting a translator.
No persistent cache or guest optimizer is introduced.
The six failures subsequently passed focused reruns and the dedicated Stage-3
suite passed separately; [final TC140 acceptance](docs/STATIC_STORAGE_ACCEPTANCE.md)
keeps those runs distinct from the earlier ordinary sweep. The developer has
confirmed TC140 merged into `main`.

## TC134 Stage-3 diagnostic finding

The strings execution log identifies repeated byte-service yields at `0x83c`.
Its general development runner retains completed transactions, and protected
heap accesses rescan that growing history. Stage-3 acceptance now uses the same
existing bounded application realm as ABI-2, which collects terminal trace
records between instructions. Privacy/authority checks and execution budgets
remain in place. The next laptop run passed the retained-history regression and
all 18 Stage-3 cases twice. The full probe now completes in 2.339s and 2.289s;
the preceding run was interrupted with its first execution still incomplete
after 140 seconds. These functional-run observations confirm the stall repair;
they are not a controlled benchmark or full release-suite acceptance.

For the exact phase timings, native address mapping, new retained-history
regression and confirmed laptop results, see the
[TC134 runtime record](docs/STRINGS_RUNTIME.md#latest-laptop-acceptance-stage-3-completed).
When diagnosing future repeated PCs, record pointer offsets and retained trace
size too: repeated syscall yields are not by themselves proof of an infinite loop.

## Current integration status (2026-12-05)

HB117 laptop functional acceptance passed. Its connected hosted boot remains the next profiling boundary; no new timing measurement is claimed. CC2 image construction is offline and excluded from normal boot timing. Measure provider TLS/SQLite, hashing, guest download and execution separately; do not report regression-suite durations or modeled-peer tests as boot latency.

**Real HB117 hosted boot acceptance passed on the laptop (2026-12-05):**
initial guest exit 42, fresh-process guest exit 42 with a separate consumed attempt,
and denied boot after revocation. The selected runtime is the observation-repair
candidate; explicit migration committed at version 4 while preserving enrollment
and prior attempt history. Its full Rust gate passed 2,202 tests (22 ignored),
the build and seven CLI checks; all Python suites passed. The issuer, Keycloak
administration and compilation are not ordinary boot actions.

Boot permission is deliberately revoked after acceptance. Preserve the three
runtime executables, instance-02 state, earlier failed reports, and
`target/hosted-runtime-04/acceptance`. SU116/HB117, the operator connection and RM118
were previously merged; the observation repair and evidence update are also
merged by developer confirmation (2026-12-06).
See [accepted evidence](docs/ACCEPTANCE.md#hb117-live-accepted) and
[post-acceptance operation](SETUP.md#hosted-boot-accepted).
Binary distribution/service packaging, stronger provider rollback protection,
native/FPGA boot and the full backup restore drill remain separate work.
Earlier slice-specific acceptance and limitations below are historical.

The first laptop baseline and the SC110 comparison are accepted
(2026-11-22, developer local date). Both sessions have six valid unprofiled runs
and reviewed Time Profiler exports. SC110 scalar CPU Read/Fetch payload storage
passed formal and laptop Rust acceptance. Median rebuild time fell **19.8%** and
the complete restart workload fell **17.6%**. See the
[accepted results](#sc110-accepted-results) for evidence and limits. Profiling/SC110
changes are now merged to `main`, as confirmed by the developer.

The developer also confirmed all 14 Python orchestration checks pass on macOS
after the temporary-path alias repair. Keep `target/perf-baseline-01`, its matching
binaries/debug artifacts and original logs/traces. Also preserve the separate
`target/perf-scalar-read-01` comparison session. The accepted comparison uses changed
runtime inputs and a fresh build; do not overwrite either measured session.

## Prepare on the laptop

Use Python 3.9 or newer, the repository's Rust toolchain and full Xcode selected
as the developer directory. Baselines also work on Linux; Instruments requires
macOS. Run from the repository root. These commands are for the developer to run;
the delivery has not run Cargo or any Rust tests.

```bash
# Python orchestration checks only: mocked Cargo/Xcode and tiny Python children.
python3 scripts/check-anka110-profiling.py

# Explicitly builds optimized native CLI + library-test executables.
# The session must not already exist. Keep it for all measurements below.
python3 scripts/profile-anka110.py build --session target/perf-baseline-01

# Each sample starts a fresh process and repeats the complete workload.
python3 scripts/profile-anka110.py baseline \
  --session target/perf-baseline-01 --workload rebuild --repeat 3
python3 scripts/profile-anka110.py baseline \
  --session target/perf-baseline-01 --workload restart --repeat 3
```

The build uses the new `profiling` Cargo profile: release optimization and
release runtime checks with full debug information and no requested stripping.
On macOS the helper requests packed debug information. It selects the native
Rust host target explicitly and discovers executables from Cargo JSON; it does
not guess a hashed test-binary filename. `cargo test --no-run` builds the test
binary; ignored-test discovery lists tests without running them.

Every session owns a separate Cargo target directory. Keep its executables,
object/debug files and any `.dSYM` bundles together with the checkout. Do not
rebuild into that directory while profiling. The helper records Cargo commands,
native target, selected build-environment overrides, source and executable hashes,
git revision/status, Rust versions and platform metadata. Cargo's JSON logs retain
artifact profile information. Local/global Cargo configuration and wrappers may
affect builds; inspect the recorded settings before comparing sessions. This is
not a hermetic build or supply-chain attestation.

The helper refuses incomplete sessions, a different checkout, changed executable
bytes or changed local runtime/build inputs. Input hashes cover `src`, `userspace`,
`.cargo`, the profiling fixtures, Cargo manifests/lockfile, optional `build.rs`
and the runner itself. Build a **new session** after modifying these inputs.
Documentation-only changes outside those paths do not invalidate a session.

## Workloads and success criteria

| Workload | Actual path | Successful baseline |
| --- | --- | --- |
| `rebuild` | CLI `anka rebuild --include shared.h --run main.c helper.c`, using the fixed files in `scripts/profiling/rebuild/`; CC2 provisioning/fixed point, preprocessing, two guest compilations, linking, publication and protected execution | Host CLI exit **42**, two-module link diagnostic and `Rebuild: Exited(42)`, no stdout. Exit 42 is the guest result, not failure. |
| `restart` | Exact ignored `rr110_real_cc2_independent_restart_and_stored_launch` in the library-test executable; real CC2/typed-socket/virtual-NIC/localhost-TCP/file path | Exactly one test passes, none fails or remains ignored, with the RR110 completion diagnostic. The test executable exits **0**. |

The rebuild fixture is deliberately small and fixed: it exercises two-module
composition while compilation/provisioning dominate the whole invocation. It is
not a representative sample of every application. RR110 includes initial pump and
target compilation plus initial launch, service-only restart, guest-only restart,
combined restart and hostile checks. Its total duration is **not isolated restart
or download latency**. Each invocation creates its own test stores; CPU/filesystem
caches may still be warm. No cold-cache or hardware-NIC performance claim follows.

Do not relax production deadlines, quotas, authority checks or correctness
assertions to obtain a trace. A profiler-induced deadline failure is an invalid
workload result and useful evidence of perturbation. Preserve its logs separately.

## Capture samples with Instruments

First inspect the templates actually installed on the Mac:

```bash
xcodebuild -version
xcrun xctrace list templates

python3 scripts/profile-anka110.py record \
  --session target/perf-baseline-01 --workload rebuild --template 'Time Profiler'
python3 scripts/profile-anka110.py record \
  --session target/perf-baseline-01 --workload restart --template 'Time Profiler'
```

Use `CPU Profiler` instead when available and appropriate for the installed
Xcode/macOS/hardware. Supply an installed template name or an absolute custom
template path. Capture allocations separately with an available Allocations
template; use CPU Counters for a specific hotspot after sampling. Instrument
availability and permissions vary. The helper never installs entitlements,
re-signs binaries or invokes `sudo`. If permissions block capture, inspect the
actual diagnostic. For changed signing/build settings create a fresh baseline
and session; do not silently compare different binaries.

`record` launches the native executable directly using `xctrace --launch`; it
does not sample Cargo, a build, a gate script or a Python workload wrapper.
There is no recording time limit by default. An optional `--time-limit 30s` is
for an explicitly partial investigation and may stop/truncate the workload.

**A saved trace is not an accepted run.** `xctrace` may save a trace despite
permission errors, truncation or a target failure. The helper always marks
captures for manual review, records the launcher exit code and keeps logs. A
nonzero launcher result reports a capture issue even if a trace exists; inspect
the target exit independently; do not infer a mapping from launcher status to guest exit. Review target
completion, sampling coverage, symbolization and warnings in Instruments before
using a capture. The logs from `--target-stdout -` may mix target and tool output;
their routing can differ across Xcode versions.

Open the printed `capture.trace` path in Instruments. For GUI launch instead,
use the executable/arguments from `build.json` and `result.json`, with the
repository root as working directory. Keep executable/debug artifacts available
for symbolization. If useful Rust symbols/source lines are absent, resolve that
before interpreting function-level percentages.

## Read and retain the evidence

Each uniquely named run directory has `result.json`, `stdout.log`, `stderr.log`
and, for captures, `capture.trace`. An interrupted run left as `running` is
incomplete. Baselines record wall time and child user/system CPU time; they do
not measure allocation counts or peak memory. Capture elapsed time includes
profiler startup/finalization and is labeled separately, not treated as target
runtime. Read target runtime from the trace timeline when estimating overhead.

Use [the results template](scripts/profiling/RESULTS_TEMPLATE.md) to retain all
three baseline samples, median and spread, CPU attribution and allocation
observations. Record power mode, thermal/background load and instrument settings;
`--note 'plugged in; low power disabled; idle desktop'` adds an observation to a
run. Compare matching workloads/binaries. Keep a fresh unprofiled sample after
captures if system conditions changed. Do not equate summed CPU time with latency.

Start with inclusive and self CPU costs and inspect system-library costs for
copying, allocation and I/O. Use native call stacks to identify provisioning,
compilation, retrieval, validation/admission, execution and cleanup where possible.
No phase timers or signposts have been added: if sampling cannot resolve a phase,
record it as unresolved and propose coarse opt-in markers as a separate change.
Never infer phase duration by subtracting the two unrelated workload totals.

Instruments sees host Rust/native execution. It does not automatically recover
interpreted guest C call stacks. Guest instruction/byte/metadata-operation counts
are not added by this harness; record only existing observed counts or leave them
unavailable. Laptop samples can identify redundant work, while FPGA/native CPU
cycle, bandwidth, arbitration, area and power calculations remain separate.

Keep results under `target/` or outside the repository; do not commit traces,
session binaries or archives. Traces/logs can contain local paths and source
details. For review, send the completed template, `build.json`, run JSON/logs and
relevant exported call trees or traces. Preserve full debug data locally; it need
not be included in the review ZIP.

Completion: both real workloads validate on the laptop, comparable baseline
samples and symbolized traces exist, overhead/limitations are recorded, and the
first proposed optimization is tied to observed evidence. Host-side helper
checks alone do not satisfy that boundary. Observation needs no new Kleis
contract; changes to runtime semantics require the applicable gates and Rust
regressions before acceptance.

## Reviewed first baseline and selected SC110 task

Evidence: `anka-performance-logs.zip`, `anka-time-profiler-traces.zip` and
`anka-time-profiler-exports.zip`, session `target/perf-baseline-01`. The build
manifest records source revision `dfca85e23e131206bdc264f09e0d15e11ab3cb31`
with local profiling changes; its SHA-256 is
`63039c45dc8f02e6ec9a7aa58596d3e0af3baee32ace36d69dae0a0a1a273481`.
All eight run records bind that manifest. Machine: Mac17,8, arm64, 48 GiB RAM,
macOS 27.0.1 (26A434), Xcode 27.2 (27B52), Rust 1.98.1,
`aarch64-apple-darwin` profiling binaries. AC power was reported; thermal and
background-load controls were not established by the supplied data.

| Unprofiled workload | Three wall times (seconds) | Median |
| --- | --- | --- |
| Rebuild | 72.5359, 74.8730, 72.9326 | 72.9326 s |
| RR110 restart witness | 85.0034, 85.0476, 85.3735 | 85.0476 s |

Aggregate child user+system CPU time / wall time is about 99.8% for rebuild and
99.4% for restart. These are whole workloads including compiler provisioning,
not isolated download or restart latencies. They suggest predominantly CPU work
on approximately one core, not a measured maximum throughput or FPGA cost.

| Time Profiler attribution | Rebuild | Restart |
| --- | --- | --- |
| Host allocator library self samples | 28.29% | 24.41% |
| `Fabric::execute_read`, inclusive | 39.33% | 36.58% |
| `Fabric::discard_completed_compiler_trace`, inclusive | 22.81% | 19.56% |
| `Anka64Core::step`, self | 16.74% | 15.00% |
| `ScopedPointers::free_slot`, inclusive | 0.10% | 2.84% |

Method: resolve XML ID/reference links, group by symbol and sum the supplied
sample weights. Self cost uses the leaf frame. Inclusive cost counts a symbol
at most once per stack. Rows overlap and **must not be added**. All 70,850 rebuild
and 85,320 restart samples belong to the intended target and are marked Running;
their weights sum to 70.850 s and 85.320 s. A few samples have empty stacks.
Native Rust symbols were demangled. Sampling weights are statistical attribution,
not exact function durations, allocation counts, or interpreted guest call stacks.

The trace metadata confirms rebuild `exit(42)` and restart `exit(0)`, both ending
because the target exited. Recording durations are 71.698203 s and 86.583462 s;
these are recording windows, not independent stopwatch measurements of each
phase. Rebuild's xctrace launcher returned 54 and the helper correctly retained
`capture_issue`; restart retained `review_required`. Both native bundles contain
`Data stream: Time Mapping` run issues. Their exact impact is unresolved. Retain
these caveats and the original records: the profiles support choosing a hotspot,
not a precise profiler-overhead estimate or an accepted optimization speedup.

The pre-SC110 source explains the selected cost: `Fabric::phase_commit` allocates a read
snapshot with `to_vec()`, `execute_read` clones it, and a scalar CPU fetch drops
the returned Vec while later compiler-trace collection drops the retained Vec.
Four-byte instruction fetches therefore pay for two payload allocations.
The now-accepted SC110 change keeps an inline committed scalar observation and
returns scalar bytes without a second heap payload; general and asynchronous
reads retain their existing behavior. It must not remove the transaction ledger,
consume the retained snapshot, bypass checks, or widen a one-byte physical read.
Inline storage may enlarge each transaction record; account and measure that
tradeoff instead of assuming total memory use decreases.

Formal validation: **146 positive witnesses passed; 146/146 hostile assertions
explicitly disproved**, also confirmed by the developer on macOS. The gate can
be rerun independently of Rust:

```bash
python3 scripts/check-anka109-gates.py \
  --kleis "$HOME/.cargo/bin/kleis" \
  --kleis-root "$HOME/git/cee/kleis" --only-scalar-read
```

See [the SC110 contract and implementation acceptance](DESIGN_NOTES.md#scalar-read-contract).
The laptop has passed differential scalar results/faults, exact commit snapshots,
zero scalar payload allocations with ledger capacity reserved, bulk/asynchronous
fallback and the real CC2/socket/NIC/file gates. The fresh comparison session is
`target/perf-scalar-read-01`. Changes to runtime inputs must never reuse a measured
session as a new build. Rust correctness and measured performance remain separate
acceptance gates; both results are recorded below.
Do not change deadlines, resource limits or authority checks to improve timings.

## SC110 runtime validation and comparison

No Rust compilation or tests were run in the delivery environment. The developer
has completed the following procedure on the Mac; retain it for reproduction:

```bash
bash scripts/check-anka110-scalar-read.sh --real
```

This runs 15 focused SC110 cases, the ordinary full release library suite, and
three separately selected ignored real paths (guest download, stored launch and
independent restart). Review the allocation checks and printed Transaction size,
not just functional completion. Private heap-pointer access still uses its
existing heap path; SC110 targets ordinary Fabric scalar payload allocations.

For a future comparison, first pass correctness, then use a new session name.
These are the commands used for the accepted SC110 session; do not rerun its build
over the existing directory. Keep both sessions and matching binaries untouched:

```bash
python3 scripts/profile-anka110.py build --session target/perf-scalar-read-01
python3 scripts/profile-anka110.py baseline \
  --session target/perf-scalar-read-01 --workload rebuild --repeat 3
python3 scripts/profile-anka110.py baseline \
  --session target/perf-scalar-read-01 --workload restart --repeat 3
python3 scripts/profile-anka110.py record \
  --session target/perf-scalar-read-01 --workload rebuild --template 'Time Profiler'
python3 scripts/profile-anka110.py record \
  --session target/perf-scalar-read-01 --workload restart --template 'Time Profiler'
```

Compare with the original medians (72.9326 s rebuild, 85.0476 s restart), retaining
all samples and source/input hashes. Also inspect allocator and trace-cleanup
sample weights and record-size cost. Use the same machine/toolchain/power setup
and record changed thermal/background conditions. Capture status still requires
manual review, particularly the rebuild target's expected exit 42. Do not treat
a saved trace, helper success, or a modeled equivalence proof as measured speedup.

<a id="sc110-accepted-results"></a>

## SC110 accepted results — 2026-11-22

This closes the bounded scalar-payload task on the developer Mac. Evidence:
`test-output-performance-2.txt.zip`, `anka-scalar-read-results.zip`, and
`anka-scalar-read-profiles.zip`, compared with the original evidence above.
The updated repository snapshot is `Archive(20261123-034616).zip`. UTC filenames
cross into November 23; the developer-local review date is November 22.

### Correctness and memory footprint

| Gate | Result |
| --- | --- |
| Kleis scalar-read pair | 146 positive witnesses; 146/146 hostile assertions explicitly disproved, confirmed by the developer |
| Focused SC110 Rust cases | 15 passed, 0 failed |
| Full release library suite | 1,964 passed, 0 failed, 20 ignored, 0 measured, 0 filtered out; 267.06 s |
| Explicit real GD110 guest-download witness | 1 passed; 70.30 s |
| Explicit real SR110 stored-live-launch witness | 1 passed; 69.50 s |
| Explicit real RR110 independent-restart witness | 1 passed; 69.53 s |

The focused cases overlap the full suite. The three real witnesses were selected
separately; the ordinary suite does not establish that all 20 ignored tests ran.
Formal models, Rust correctness, whole-workload timing and sampled attribution
are distinct evidence. No Rust compilation/tests were run while preparing this
documentation update.

The target layout check reports **240 bytes per Transaction**: 16,384 retained
records occupy **3,932,160 bytes (3.75 MiB)** before other structures. The existing
conservative record-plus-payload bound remains below 8 MiB of the 16 MiB nonheap
application allowance. Reserved-capacity scalar-payload allocation checks pass;
this does not establish an allocation-free Kernel step or lower total RSS.

### Comparable unprofiled runs

All six SC110 run records validate expected completion and bind build manifest
SHA-256 `aab88c414df28541aa0036d79d19f2a98923560d2c448a7ec5b3d89c12e5444c`.
Both capture records bind that same manifest. The original manifest hash is
recorded above. Both manifests report base revision
`dfca85e23e131206bdc264f09e0d15e11ab3cb31` with local changes; the commit ID alone
does not identify the measured source.

The comparison matches machine, native target, toolchain, profile, power source,
workload inputs and arguments apart from the executable's session path. The six
changed source-input hashes are `src/anka64/core.rs`, `src/anka64/fabric.rs`,
`src/anka64/fabric/scalar_read_tests.rs`, `src/anka64/nic.rs`, `src/anka64/state.rs`
and `src/anka64/state/read_payload.rs`; they match the delivered SC110 implementation.

| Workload | Original three wall times (s) | SC110 three wall times (s) | Median before → after | Median reduction |
| --- | --- | --- | --- | --- |
| Rebuild | 72.5359, 74.8730, 72.9326 | 58.4865, 58.3227, 58.8204 | 72.9326 → 58.4865 s | 19.8% (14.4461 s; 1.247× speedup) |
| Whole RR110 restart witness | 85.0034, 85.0476, 85.3735 | 70.4077, 70.1119, 69.5963 | 85.0476 → 70.1119 s | 17.6% (14.9357 s; 1.213× speedup) |

Median child user+system CPU time also fell: 72.8336 → 58.3208 s for rebuild,
84.5513 → 69.6141 s for restart. Aggregate child CPU/wall ratios remain about
99.8%/99.3%. These three-run comparisons on one laptop support reduced emulator
work, not a confidence interval, maximum throughput claim or hardware cost estimate.
Thermal and background-load controls were not established. Both workloads include
compiler provisioning/setup; the restart total is not isolated restart latency.

### Profile completion and attribution

The comparison exports resolve their intended targets and completion evidence:

| Capture | Target result and evidence | Recording window | Preserved helper/recorder status |
| --- | --- | --- | --- |
| `rebuild-record-20261123T033753Z-b41f6c53` | Metadata `exit(42)` and log `Rebuild: Exited(42)`, linked receipt epoch 3 with two modules | 58.355691 s; target exited | `capture_issue`; xctrace launcher 54 |
| `restart-record-20261123T033855Z-377a685c` | Metadata `exit(0)`, exactly one test passed in 70.66 s, RR110 service-only/guest-only/both-side completion marker | 71.308964 s; target exited | `review_required`; xctrace launcher 0 |

Both logs say recording completed and both stderr logs are empty. Target completion
is established independently of launcher status. The reason for launcher code 54
is not established; do not rewrite the saved result to automatic success. The new
ZIP contains XML exports and logs, not native bundles, so it does not establish
whether native run issues remain. The original `Data stream: Time Mapping` caveat
still applies to the before-profile comparison. Use unprofiled runs for the
reported speedup; recording and launcher elapsed times are separate measurements.

Applying the same reference-resolving, demangling and sample-weight method gives
57.510 s total weight for rebuild and 70.154 s for restart after SC110. Empty-stack
weights are 0.002 s and 0.001 s respectively.

| Sample attribution | Rebuild before → after | Restart before → after |
| --- | --- | --- |
| Allocator library, leaf/self | 20.043 → 1.769 s (28.29% → 3.08%) | 20.828 → 1.849 s (24.41% → 2.64%) |
| Compiler-trace cleanup, inclusive | 16.159 → 6.352 s (22.81% → 11.05%) | 16.685 → 6.468 s (19.56% → 9.22%) |

Allocator self sample weight fell about **91%** in both workloads, consistent with
removing scalar read payload allocations and their later frees. Cleanup includes
allocator work; these rows overlap and must not be added. Weights are statistical
attribution, not exact function durations or allocation counts. Original reads
appear under `execute_read`; optimized scalar reads appear under `execute_cpu_read`,
so comparing only the old symbol would misleadingly report the read work as gone.

`Anka64Core::step` now has the largest self attribution (31.05% rebuild, 25.23%
restart). Its absolute self weight also rose (11.859 → 17.857 s / 12.799 → 17.701 s);
this warrants investigation of changed code generation/inlining and attribution
before inferring an instruction-dispatch regression. Inclusive step weight fell.
Cleanup remains 9–11% of sampled work. These are candidates for later investigation,
not a basis to remove authority checks or immediately launch another optimization.

### Integration and next task

The user has confirmed the profiling/SC110 checkpoint merged to `main`. Preserve
the raw evidence and matching binaries outside source control. Do not stage
`Archive.zip` or `target/` captures. The later KC110 CLI adds a binary entry point
in `src/main.rs` and a host helper. Preserve the historical SC110 measurements as
accepted; any new comparison must build a fresh profiling session for the new
checkout. Do not reuse a session whose source-input hashes have changed.

KC110 preflight is now accepted and merged by developer confirmation: 201/201
formal witnesses, 40 Python checks, the Rust binary build and all 14 real Keycloak
acceptance cases passed. No new full Rust suite is claimed for this milestone.
The [SA110 coordinator contract](DESIGN_NOTES.md#serialized-current-authority)
and AC110 administrative lab harness are accepted and merged. SA110 passed 185/185
formal and 33/33 focused Rust; AC110 passed 56/56 formal, 21 new Python checks plus
40 regressions, 15/15 focused Rust and the real Podman probe. That checkpoint full suite
passed 2012 tests, with 0 failures and 20 ignored (272.04s). No new live authority
or performance acceptance is inferred. These runtime changes require a fresh
profiling session for new comparisons. No SA110/AC110 speedup is claimed; preserve
the historical SC110 evidence. This documentation update adds no measurements.

The [LG110 formal contract](DESIGN_NOTES.md#local-grant-contract) separates
bounded external identity evidence from locally serialized grants and revocation.
Anka64 cannot control Keycloak and requires no runtime administrator credentials
or internal policy inspection. Future runtime measurements should separate token
verification, remote observation and local grant checks. AC110's administrative
mutations are test-fixture work, not ordinary runtime cost. Enrollment, external
boot-attempt consumption, guest CRUD, threads/SMP and native/FPGA bootstrap remain
planned work. Further optimization is not a prerequisite for the next contract.

## References

- [Cargo profiles](https://doc.rust-lang.org/cargo/reference/profiles.html) and
  [Cargo JSON artifact discovery](https://doc.rust-lang.org/cargo/reference/external-tools.html).
- [Apple: Optimize CPU performance with Instruments](https://developer.apple.com/videos/play/wwdc2025/308/).
- [Apple command-line tool reference](https://developer.apple.com/documentation/xcode/xcode-command-line-tool-reference);
  use the installed `man xctrace` for version-specific syntax.
- [Apple developer discussion of non-Xcode Processor Trace permissions](https://developer.apple.com/forums/thread/791270).
- [Design plan](DESIGN_NOTES.md#xcode-performance-probing).


## LG110 runtime follow-up

The [LG110 formal contract](DESIGN_NOTES.md#local-grant-contract) is accepted and
merged: developer-confirmed 264 positive / 264 hostile disproofs. The bounded Rust
owner and trusted evidence interface passed 38/38 focused tests and 33/33 SA110
regressions on the developer laptop, followed by the full suite: 2050 passed,
0 failed, 20 ignored in 267.41s. Runtime merge was confirmed by the developer on 2026-11-27. This is correctness
evidence, not a new performance comparison; no speedup is claimed. Historical
SC110 results remain unchanged.

After correctness acceptance, use a fresh profiling build/session for changed
inputs. Measure remote IO and token/signature verification separately from staged
completion, holder verification, local grant locking/checks, contention, and actual
Kernel/file work. The owner guard contains bounded local lookups and synchronous
submissions, not remote HTTP. AC110 administrative mutations remain lab setup work.
Future boot measurements should separately account for the
[trusted boot dependencies](DESIGN_NOTES.md#boot-dependency-readiness), including
platform startup, network/TLS, credential access, identity verification and the
separate boot-attempt service. Native/FPGA cost must be measured for its actual
providers; hosted Rust/Python timings do not establish hardware cost.

## LA110 measurement boundary

LG110 is accepted and merged; its checkpoint full suite passed 2050/0/20 (267.41s).
LA110's hosted verifier/holder codec is accepted and merged by user confirmation. No new speedup or workload timing is claimed. After
correctness and real-path acceptance, build a fresh profiling session.

Separate process startup, JWKS/TLS/introspection, token signature verification,
holder signature verification, staging and local guarded submission. The first
profile deliberately uses a fixed maximum 30-second adapter worker lifetime,
1–5 second evidence age and exact proposal tick equality. Tick-crossing denials
and explicit retries must be counted rather than hidden in successful-run timing.
No remote HTTP or expensive crypto runs inside the local grant guard. The trusted
transport/provider integration and native suppliers remain separate obligations.


## LT110 hosted bridge measurement boundary

Hosted localhost is the first transport target; remote TLS storage is a separate
planned task. LT110 splits proof verification from guarded use and adds separate
holder signing. Measure signer startup/signature work, verifier startup/verification,
local owner checks, actual socket fragments and file/content scanning separately.
Signing and verification share the original finite worker allowance; neither may
refresh deadlines or hide tick-crossing failures. File scans retain the cooperative
host filesystem assumption, so measure guard hold time separately from socket IO.

The 59 Python checks are correctness evidence, not a performance result. At initial delivery, Rust and
the ignored CC2/typed-socket/NIC/file witness had not been run; the accepted laptop
checkpoint below supersedes that initial status.
The latter uses private authority fixtures and must not be reported as real Keycloak
latency. Capture new baselines only after laptop correctness acceptance. No speedup,
new full-suite count or hardware/FPGA performance claim is made.


### LT110 laptop correctness checkpoint (2026-11-28)

The laptop passed 59 Python checks, 11 focused LT110 tests and 19/38/33
LA110/LG110/SA110 regressions. The real CC2/typed-socket/NIC/TCP/file mechanics
witness passed separately in 103.82s. That is a correctness-run duration using
private authority fixtures, not real Keycloak latency or a speedup measurement.
After the N110 fixture repair, its exact focused rerun passed (1/1, 0.01s), and
the final full suite passed **2080 tests, 0 failures, 21 ignored in 409.66s**. No
fresh profiling baseline or live-admission acceptance is claimed.


### LK110 combined acceptance measurement boundary (2026-11-28)

LK110 passed all ten real laptop correctness cases; no profiling baseline for this
credential chain has been collected. Its ignored
witness includes real Keycloak observation, private Python worker startup, RSA
holder signing/verification, LG110 guarded effects, E11 callbacks and the CC2/NIC/
file path. The disposable lab's administrative fault/restart time and CC2 compilation
must be separated from read latency. Earlier LT110 fixture timings are not a real
credential-chain baseline.

The acceptance embedding deliberately pays for fresh holder verification on E11
checks. It retains the five-second observation-age limit and original 30-second
worker deadline. Up to three pre-submission tick-crossing preparations are charged;
measure those discarded attempts separately. No deadline relaxation, work refill,
speedup, native/FPGA cost or new full-suite result is claimed. For performance work,
create a fresh profiling session; see [LK110 runbook](docs/ACCEPTANCE.md#lk110).


### Current priority and evidence boundary (2026-11-28)

LK110 passed all ten real Keycloak/CC2/E11/file cases and is merged to `main` by
user confirmation. At the LK110 checkpoint the full library suite was 2080/0/22 in
412.20s; its subsequent focused real gate did not rerun it. BR110 later supplied
the historical 2100/0/22 checkpoint recorded below. IE110 later passed 2128/0/22;
its separate correctness evidence is recorded at the end of this document. Release compilation
in that run took 22.64s, which is not credential-chain latency. See the
[acceptance record](docs/ACCEPTANCE.md#lk110-laptop-acceptance).

The agreed priority is [boot completion, then guest compiler enrichment](DESIGN_NOTES.md#boot-then-compiler-plan).
Keep the accepted SC110 results and profiling procedure. Future probes should
separate bootstrap dependencies, network/TLS/identity costs, one-use attempt
consumption, workload retrieval/admission and guest execution. Compiler work should
measure generated code on useful guest workloads as well as compiler time. Use
fresh sessions for changed binaries/inputs; this update supplies no new measurements.


### BR110 readiness model and future measurements (2026-11-29)

BR110's 239 positive / 239 hostile disproofs and nine gate-runner checks are formal/
tooling evidence, not timing measurements; these formal checks now also passed on
the laptop through Podman. The hosted readiness adapter is implemented and has
passed laptop Rust/CLI acceptance. Its probes retain the original deadline and earliest
observation expiry while charging finite work. Separate dependency scan,
helper startup, crypto, remote availability, local revalidation and final diagnostic
check time. Actual boot-attempt consumption and workload admission are later costs.
No SC110 result, Rust suite count or profiling baseline changes in this delivery.
See [the readiness contract](DESIGN_NOTES.md#boot-readiness-contract).


BR110's hosted implementation deliberately performs complete selected-file
remeasurement before/after probes and uses fresh supervised Python workers. Measure
file hashing, worker startup, OpenSSL, mTLS discovery and identity observation
separately before considering caching. At most 26 workers and explicit file/byte/
deadline bounds apply; a slow scan denies rather than refreshing early evidence.
Twenty Python fixture checks and nine gate checks passed in delivery; no Rust was
run here. Subsequent laptop acceptance passed twenty focused Rust tests in 0.90s,
five compiled CLI checks and the full library suite (2100/0/22 in 411.82s).
The focused rerun passed twenty Python checks in 1.782s and nine gate checks in
0.166s; release binary compilation finished in 7.38s. These are correctness/build
durations, not a profiling baseline, boot latency or speedup measurement. See the [hosted runbook](scripts/boot/README.md).


### IE110 formal enrollment slice (2026-11-30)

BR110 is merged by developer confirmation. The following
[IE110 formal contract](INSTALLATION_ENROLLMENT.md) covers enrollment,
trust/credential rotation and recovery, bounded publication and uncertain-outcome
reconciliation. Its formal verification is correctness evidence only; the formal
slice added no Rust run, real Keycloak deployment run, boot latency or speedup.
Its then-current library result was BR110's 2100/0/22 in 411.82s; subsequent hosted
runtime acceptance is recorded below.

For hosted implementation measurement, separate authenticated configuration and
candidate file measurement, identity/local entitlement validation, replacement-key
possession/custody checks, durable intent persistence, independent current-record
CAS and reconciliation. Keep crypto/network/storage work outside the serialized
owner lane, then measure that lane separately. A slow provider must spend bounded
work and reach the original deadline; retries cannot reset the measurement scope
or silently extend authorization. Do not infer hardware/FPGA costs from hosted
verification duration. Boot completion still precedes broad compiler enrichment.


### IE110 hosted acceptance; profiling still pending (2026-11-30)

The enrollment formal contract passed on the laptop and is merged in PR #48. The
hosted owner/inspection adapter is now implemented. It deliberately remeasures
complete candidate/inventory files and creates at most two supervised embedded
Python workers. The second worker performs actual key/certificate/CA checks,
deny-only policy checks and ordinary-client identity validation under a five-second
maximum observation cap. It cannot publish an installation record.

Laptop correctness acceptance passed 55 Python checks, 28 IE110 and 20 BR110 Rust
tests, six IE110 and five BR110 compiled CLI cases. The latest full release library
suite passed **2128/0/22 in 270.84s**; see [the evidence](INSTALLATION_ENROLLMENT.md#accepted-laptop-evidence-2026-11-30).
This duration is test-run metadata, not a comparable profiling baseline or evidence
of improvement over BR110's 411.82s run. There is no new deployed Podman Keycloak
witness, enrollment/boot latency result or performance claim. Hosted changes are now merged by user confirmation. Future performance work must separate input hashing,
worker startup, crypto/TLS, local entitlement verification and independent durable
CAS/reconciliation costs. The latter production providers remain absent.


### EP110 provider contract (2026-12-02)

The [provider refinement](ENROLLMENT_PROVIDER.md) adds formal correctness work,
not a running service or measurement. Future measurements must separate external
identity/crypto, transport, durable reservation, current-authority/CAS transaction,
flush/acknowledgement and outcome query. Do not remove durability barriers or move
current authority outside the transaction to improve timing. Local fixture speed
cannot predict an independently deployed service. At this historical checkpoint the latest full Rust suite was IE110's 2128/0/22
correctness run; the current result is in the acceptance index. Neither establishes
a speedup or boot latency.

### EP110 hosted reference implementation (2026-12-02)

The formal contract is laptop-accepted (125/125) and merged. The hosted service,
durable SQLite transaction, mTLS client and supervised identity adapter now exist;
[implementation and limits](scripts/enrollment_provider/README.md). Delivery
verification passed 104 Python correctness checks. No profiling, boot latency,
new Rust suite or speedup is claimed. Local test duration cannot predict a service
outside the installation's storage/administrative failure domain.

When measuring, distinguish private intent sync, supervised worker startup,
file/key/identity reobservation, TLS setup, serialized authority/CAS decisions,
SQLite flush and post-commit reply/reconciliation. A durable write can complete
after the client deadline; preserve unknown-outcome recovery rather than weakening
flush or authority checks. Deployment acceptance and Rust supplier integration
precede production registration. Guest compiler enrichment still follows boot completion.

### EP110 supervised integration correctness checkpoint

The hosted provider is laptop-accepted and merged (104 Python checks). The new
[supervised integration](ENROLLMENT_PROVIDER.md#supervised-integration) passes 116 Python checks in
delivery, including full four-operation mechanics against a local identity fixture.
The laptop subsequently passed eight Rust and four compiled CLI checks; the separate EP110 three-holder
existing-Keycloak acceptance remains pending. No profiling or speedup claim is made.

The worker now supervises the embedded source closure and nested observations in
one process group, with a retained owner deadline. Measure source/interpreter
startup, hashing, external introspection, durable journal/record flush and read-only
recovery separately after correctness acceptance. Keycloak realm creation or admin
work is never part of Anka boot cost: provisioning is an external prerequisite,
and the new runner does not perform it.

## EP110 correctness checkpoint, no new performance result

The laptop passed eight EP110 Rust tests and four compiled CLI checks. The
[input workflow](ENROLLMENT_PROVIDER.md#identity-inputs) adds 20 local tests
(136 Python checks total) for private bundle preparation and optional ordinary-client
verification. It never provisions Keycloak or supplies enrollment/boot authority.
The separate EP110 three-holder Keycloak acceptance and independent provider
deployment remain pending; the normal SU116/HB117 live workflow passed.

## Subsequent integrated setup stage

[SU110 setup](SETUP.md) adds local machine identity preparation and read-only status.
The laptop accepted its 20 Python, six Rust and three compiled CLI checks.
[SU111](KEYCLOAK_DEPLOYMENT.md) adds root-installed deployment selection and browser
PKCE sign-in. The laptop passed 40 total Python, eight Rust and four compiled
CLI checks, then the positive real Podman Keycloak browser login. Login discards tokens and supplies no enrollment or boot authority.
Neither stage reruns earlier deployed acceptance or establishes performance results.
Developer identity fixtures are not ordinary-user installation prerequisites.

## SU112 setup contract and reference runtime: no new performance evidence

[SU112](SETUP.md#setup-enrollment-contract) adds a bounded authorization/issuance and
reconciliation model, now followed by a hosted reference issuer and setup
continuation. The laptop accepted the formal pair, 91 Python checks, nine focused
Rust tests, the release build and six compiled CLI checks; the implementation is merged.
The subsequent 125 Python checks and all nine real existing-Keycloak/issuer cases
passed. These are correctness/integration results, not new performance measurements.
See the [acceptance record](docs/ACCEPTANCE.md#su112-real-acceptance). Future measurements
should distinguish interactive login delay, private evidence validation, local
permission evaluation, issuer signing/durable outcome, candidate revalidation and
EP110 publication/reconciliation. Solver time and correctness-suite duration are
not boot latency. Preserve authority rechecks, durability and original deadlines.

## SU113 validation and performance scope

The complete native gate passed 124 positive/124 hostile checks; long solver time
is verification cost, not boot latency. SU113's 183 Python checks, ten focused Rust
tests, release build and six compiled CLI checks were accepted on the laptop and
merged. The [ordinary-client refinement](SETUP.md#hosted-holder-acquisition) adds
code acquisition before certificate issuance and mTLS redemption afterward. One
interactive login is used; the additional SSO authorization is noninteractive.
Measure browser/session routing, HTTPS/JWKS/introspection and durable issuer work
separately. Do not relax original deadlines or repeat logins as a latency workaround.
No new Xcode capture or speedup is claimed. Later SU113 Rust/Keycloak acceptance
and SU116/HB117 enrollment/public boot acceptance passed, as recorded below and
in [the central index](docs/ACCEPTANCE.md#hb117-live-accepted). Those correctness
results do not establish a boot-latency or performance measurement.


## Private setup continuation scope

The SU113 private Rust owner exchange adds bounded supervision and correlation,
not a measured performance optimization. Its Linux Python regression evidence
and subsequent laptop acceptance (229 Python, 53 Rust, seven CLI checks) are tracked in
[the acceptance index](docs/ACCEPTANCE.md#su113-rust-continuation). No new Xcode
trace, latency comparison, full Rust suite or hardware cost result is claimed.
Hosted Linux and macOS are both required; native FPGA supplier costs must be
measured separately against [the platform plan](SETUP.md#hosted-and-native-platforms).


SU114 local-permit crypto/supervision adds no measured speedup. Its Python
checks (253 across the laptop acceptance runs), 60 focused Rust tests and seven
compiled CLI checks are correctness evidence, not benchmarks. The slice is merged;
real enrollment/boot acceptance is distinct in the [central index](docs/ACCEPTANCE.md#su115-local-permit).

## Current hosted boot integration

SU115–HB117 and the operator workflow are merged; the latest laptop correctness
and existing Kleis gates passed. See
[the evidence index](docs/ACCEPTANCE.md#hb117-live-accepted). Real public hosted boot,
restart and revocation acceptance passed on the laptop. No new boot latency, Xcode
trace, speedup or hardware cost result is claimed. The full-suite duration is not
a boot benchmark. Future profiling should measure provider TLS/SQLite,
content hashing, guest download and execution separately. Keep offline CC2 image
construction and interactive installation outside normal boot timing. Use
[post-acceptance operation](SETUP.md#hosted-boot-accepted); the accepted run left
boot permission revoked. Profiling requires separately reviewed current authority.
