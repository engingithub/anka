# TC163 regression dependency and redundant execution audit

Scope is [Anka PR 110 at f33864018260](https://github.com/engingithub/anka/tree/f33864018260fbe0217f51cf6e1cc03893f607a7), the three nested laptop runners, their expensive Rust dependencies and four archived laptop runs. This is a source and log review. No new acceptance run, runner change or emulator change is part of the audit.

**Keep the active `--remaining` run.** It does not repeat the 19-case C32 guest. It does start the entire TC162 full regression, which in turn starts the entire TC159 full regression. It has no checkpoint lookup. A second invocation starts those dependencies again.

The first change worth making is to execute the ordinary P107 rebuild test once in a full run and require its exact result. The larger opportunity is a single, validated compiler setup for compatible predecessor suites. The largest cost within C32 is separate work on distinct Unicode sources.

## Execution graph

Numbers count successful-path direct gate invocations. They exclude shell wrappers, status checks, log copies and subprocesses internal to a gate. See [all invocations, modes, log paths and pinned line links](regression-audit/gates.csv).

```text
TC163 --full-regression                                     51
├── TC163 --all                                             13
│   ├── --native    Kleis, native, calls, casts, uchar, bootstrap
│   ├── --gnu       pinned dependency replay
│   ├── preflight   storage and ignored batch storage
│   ├── focused     TC144 contracts, retired tokens, displaced cells
│   └── guest       TC163 both compilers, 19 cases
└── TC163 --remaining → TC162 --full-regression              38
    ├── TC162 --all                                         10
    │   ├── Kleis, native, calls, casts, bootstrap
    │   ├── heap, cleanup, contracts, storage
    │   └── guest TC162, 16 cases
    ├── TC160 casts and TC135 partial store                   2
    └── TC159 --full-regression                              26
        ├── 13 diagnostics and one Cargo --no-run
        ├── seven focused tests including P107
        ├── TC159, BA155, TC158 and TC144 guests
        └── ordinary release library tests, serial
```

| TC163 selection | Direct gates | Cargo invocations | CC2 chains, minimum | ABI-2 producer builds, minimum |
|---|---:|---:|---:|---:|
| Guest only | 3 | 3 | 1 | 1 |
| All | 13 | 6 | 1 | 1 |
| Remaining | 38 | 20 | 14 | 9 |
| Full regression | 51 | 26 | 15 | 10 |

Cargo counts include one build-only invocation in the predecessor chain. The shared Cargo target can reuse Rust build products. Each test process starts with fresh runtime state. Counting every Cargo command as a cold Rust compilation would overstate the cost.

**Coverage of split runs.** With unchanged inputs, `--all` and `--remaining` give the full list. `--guest-only` and `--remaining` schedule 41 of 51 gates. The ten missing TC163 invocations are Kleis, native, calls, casts, uchar, bootstrap, GNU, contracts, retired and cells. Some test names also occur under other profiles. Their presence alone does not establish the TC163 invocation.

The earlier TC163 `--all` archive reached the guest after these ten gates and storage succeeded. It then failed on transient owner storage at 3,419.28 s. The later `--guest-only` passed storage, batch and guest. Across their two manifests, 33 of 37 common paths have equal recorded digests. The runtime notes, runner, C32 tests and shared case harness differ. Only the retry manifest records the two TC163 configuration files and the service storage checks file. Only the earlier manifest records the C32 specification document. The retry runner, C32 tests and case harness match the PR snapshot by SHA-256.

This supplies historical evidence for all ten. It does not certify a single unchanged full run. If fresh evidence is needed after checking input drift, the existing `--native`, `--gnu` and `--focused-only` modes cover these ten and repeat only the two small storage preflights. No C32 guest or predecessor rerun is needed solely to fill those ten slots. Check for newer evidence first.

## Confirmed overlap

| Work | Evidence | Disposition |
|---|---|---|
| P107 concrete CC2 rebuild | TC159 runs it by exact name, then the final unfiltered library run reports the same name passing. Standalone took **709.51 s**. | Highest confidence removal candidate. In full mode let the ordinary run own the test and require its exact passing line. Keep the standalone option for focused diagnosis. |
| Other focused library tests | In the historical TC162 pair, 52 focused executions including P107 map to 49 distinct names. All 49 appear in the ordinary run. Three TC144 checks occur in the contract group, as exact tests and again in ordinary. | Small tests reported hundredths of a second combined beyond P107. Keep early failure checks where useful. Preserve required case counts, especially the eight TC162 kernel cases. |
| Calls diagnostic and static preflight | Each occurs twice in remaining and three times in full. Object-casts diagnostic occurs once in remaining and twice in full. | Compare configuration, working tree, generated inputs, environment and output requirements before consolidating. Retain each suite's required preflight evidence. |
| Ignored guests | Seven predecessor guests use explicit selection with `--ignored`. The final ordinary run leaves them ignored. | Keep all seven. The ordinary suite cannot replace them. |
| Output copies | The child gate is echoed into parent and sometimes top-level logs. TC162 extracts a separate cases log. | Count each original leaf once. Never sum parent and child times. |

[Name-by-name overlap](regression-audit/focused-overlap.csv) covers the historical TC162 pair. The exact P107 invocation uses `--nocapture` and a fresh process. The ordinary suite captures successful output and runs serially in a shared process. Before consolidation, preserve failure diagnostics and verify independence from process state. P107 mutates compiler identity, entry and bytes in negative tests. Keep its witness private. The quoted 709.51 s includes its own setup. No separate setup saving is added for it.

## Why setup repeats

Seven explicitly selected guests each construct a compiler witness and producer. Five use [compiler_cases.rs lines 56–109](https://github.com/engingithub/anka/blob/f33864018260fbe0217f51cf6e1cc03893f607a7/src/anka64/userspace_rebuild/compiler_cases.rs#L56-L109). BA155 and TC144 have their own paths in `byte_access_tests.rs` and `calls_tests.rs`. The standalone P107 adds one of each. Six ordinary tests independently reach the cold compiler chain. One of these, P107, also builds a producer.

| Ordinary cold path | Source under src/anka64 | Purpose to retain |
|---|---|---|
| P106 concrete generation chain | cc2_fixed_point.rs, lines 196–208 | Independent cold fixed point |
| P107 concrete CC2 rebuild | userspace_rebuild.rs, lines 318–328 and 481–489 | Rebuild, producer and corruption controls |
| DR132 guest tree | directories_demo/tests.rs, line 9 | Resolution and guest tools |
| FT131 guest tools | file_tools/tests.rs, line 46 | EOF, limits and revocation |
| FT131 file demo | guest_files_demo/file_tools_tests.rs, line 44 | Authority, output and cleanup |
| GF130 guest lifecycle | guest_files_demo/tests.rs, line 13 | Reopen and negative boundaries |

The four file paths use the compiler setup in `guest_files_demo.rs`. All six names passed in the archived ordinary run. The lower bounds are derived from those call paths and the runner graph. Passing ordinary tests suppress debug markers. The separate P106 missing-authority control exits before bootstrap.

Each [CC2 chain](https://github.com/engingithub/anka/blob/f33864018260fbe0217f51cf6e1cc03893f607a7/src/anka64/cc2_fixed_point.rs#L66-L153) preprocesses the compiler source twice, with six compile scopes including bootstrap and two link scopes. This implies at least **28 compiler-source preprocessings in remaining** and **30 in full**. Both generations are required within every exact witness. Preserve exact effective source, complete AOM and linked bytes, entry, literal start, code size and distinct sealed publications. A producer build separately compiles and links the ABI-2 producer.

## Measured cost from the laptop

The two historical TC162 runs split the predecessor work differently from TC163. Their base HEAD and all 29 recorded changed-file digests match one another. The following combines their leaf timings to estimate the work mix. The original ordinary run had an A231 failure and predates its correction. These durations do not describe the live PR run.

| Selected predecessor guest | Rust test seconds | CC2 scope seconds | Producer seconds |
|---|---:|---:|---:|
| TC162 | 573.03 | 364.451 | 168.358 |
| TC160 | 563.92 | 344.044 | 194.654 |
| TC135 | 528.97 | 352.057 | 165.362 |
| TC159 | 2,444.17 | 335.398 | 156.939 |
| BA155 | 1,237.20 | 410.803 | 166.266 |
| TC158 | 583.21 | 375.552 | 159.492 |
| TC144 | 499.84 | 324.471 | 154.184 |
| **Total** | **6,430.34** | **2,506.776** | **1,165.255** |

These seven guests spent **3,672.03 s (61m 12s, 57.1%)** on measured setup. CC2 alone used 1,339.018 s preprocessing, 748.024 s compiling and 419.734 s linking. If all seven could use the first setup, the other six account for **3,139.22 s (52m 19s)**. This is the gross time to investigate. Policy differences, independent cold obligations and validation overhead reduce the realizable saving.

The two TC162 archives total **9,937.53 s** of Rust summaries, including 2,797.66 s for ordinary, 709.51 s for standalone P107 and 0.02 s for other focused checks. Cargo startup, compilation, native diagnostics, pauses and shell overhead are outside this sum. TC158 started at 01:33:36 CST and the next gate at 02:08:04. The 2,068 s interval exceeds the Rust summary by **1,484.79 s**. The logs do not establish the cause. Record monotonic and wall start/end times around every gate before attributing this gap to CPU execution or sleep.

### Where module work repeats

* **TC159** compiled the same `#include "string.c"` provider in 11 of 19 cases, 11 times on each path among 34 module submissions per path. Stage-3 preprocessing and compile used 43.518 and 27.934 s. ABI-2 preprocessing and service polling used 44.223 and 1,499.660 s. Together these provider scopes used 1,615.335 s. After retaining the first occurrence on each path, **1,477.274 s (24m 37s)** are repeat candidates. Consumers, link order, admission and runtime assertions still differ.
* **TC163** passed 19 cases in 5,538.50 s. Fixed point and producer took 538.587 s combined. Its 55 ABI-2 service scopes took **4,280.933 s (77.3%)**. In the last 26-module case, the 16 distinct Unicode sources alone took **2,942.354 s** in those scopes. The slowest were toupper (436.373 s), graph (397.654 s), tolower (361.896 s) and print (332.691 s). Equal sizes do not make two tables interchangeable.
* **TC163 repeat candidates** are c32_apply and c32_name (four uses each), multibyte, locale and errno (two each). Nine repeats per compiler beyond the first uses account for **318.779 s** across preprocessing and compiler work. The 57 final application scopes together took **0.291 s**. Profiling should begin inside ABI-2 service work before optimizing the C32 application's execution.

ABI-2 service time includes polling and guest execution. The logs do not apportion it between CPU emulation, compiler work, service bookkeeping and storage. Provider costs sit inside guest times. Do not add them to those totals or treat candidates as achieved savings.

## Recommended sequence and safeguards

1. **Measure and resume by gate.** Save the effective command, checkout and overlay digests, inputs, tool versions, target, policy values, start/end timestamps, exit status, test names, counts and mandatory witness markers. Publish a completion record only after the runner's final assertions. Resume only matching successful records in a development run. Failures, stale records and incomplete logs never satisfy a dependency. A changed compiler, header closure, linker, execution profile, geometry, authority policy or relevant test invalidates downstream evidence. Preserve the independent clean release run.
2. **Remove the second P107 scheduling in full mode.** Keep the final ordinary run unfiltered. Require the full P107 name with a passing result exactly once and preserve a separate diagnostic entry point. Compare the complete ordinary name set and ignored guest list before and after. Leave cheap focused checks intact until the effect on early diagnosis is understood.
3. **Prototype compatible guest suites in one process.** Build on [TC140 producer reuse](PRODUCER_REUSE.md). The [prepared producer](https://github.com/engingithub/anka/blob/f33864018260fbe0217f51cf6e1cc03893f607a7/src/anka64/compiler_adapter/producer/prepared.rs#L42-L78) binds the same live witness by pointer identity and checks policy. Separate Cargo invocations cannot pass that reference. Group compatible cases under a single owned witness and borrowed producer in a development-only harness. Preserve independent cold P106, mutation cases, fresh service, store, kernel, job, authority, budgets, cleanup and publication state. Keep every suite's explicit completion and negative evidence. Compare all results against cold runs on the same laptop revision.
4. **Study provider reuse only after proving admission equivalence.** Begin with TC159 string.c. Key on compiler path and complete lineage, effective source and header graph, bindings, ABI, policies and limits. Keep Stage-3 and ABI-2 separate. Re-admit artifacts into fresh state with new receipts. Require exact bytes, relocations, type metadata, protected call and link checks, denial without mutation and cleanup. Keep independent preprocessing, reversed links, duplicate-epoch rejection, fresh launches and negative cases where they are the behavior under test. If any obligation cannot be reproduced, compile that case cold.
5. **Profile the remaining ABI-2 work.** Capture per-module dispatches, guest instruction counts, polling, allocation, cleanup, publication and host elapsed time under configurable limits. Compare warm and cold paths with the same execution profile and resource budgets. Parallelism requires an explicit aggregate memory budget and isolated outputs. Avoid increasing global limits to hide admission failures.

The C32 runner scopes storage and service geometry to its own tests and uses separate GNU replay overrides. TC162 normally selects the large storage profile and passes it down to TC159. Preserve user overrides. Earlier predecessor evidence shows AOM 855896, linked image 571952, entry 339280. TC163 shows 857056, 573112 and 339864 respectively. Cross-revision replay would be invalid even before comparing complete bytes.

These findings apply to the current hosted acceptance path. Keep [execution profiles](CPU_EXECUTION_PROFILES.md) and the [acceptance portability audit](ACCEPTANCE_PORTABILITY_AUDIT.md) separate. Standalone QEMU and MCPUR2 remain delivery targets. Each needs its own guest-observable evidence, including the applicable TRAP and ERET semantics. This review supplies no measured QEMU speedup or evidence of platform equivalence.

## Evidence and reproduction

| Archive suffix | Laptop scope | Use |
|---|---|---|
| 9aJVg0 | TC162 all, exit 0 | TC162 setup, guest and focused groups |
| fnqRIy | TC162 remaining, exit 101 | Other six guests, P107, ordinary timing and membership. A231 failed with 2,616 passed, one failed and 65 ignored |
| fQH1bs | TC163 all, exit 101 | Earlier gate progression and transient storage failure only. Excluded from duration totals |
| ynSR1T | TC163 guest only, exit 0 | Successful C32 timings and batch preflight |

* [Archive digests and HEADs](regression-audit/sources.csv) identify the supplied evidence. A HEAD alone does not include uncommitted changes.
* [Leaf timings](regression-audit/leaf-times.csv) use one Rust summary per original test log. [Phase timings](regression-audit/phase-times.csv) aggregate completed debug scopes. Count CC2 scopes from bootstrap through CC2_2 linked. Count producer completion once, excluding its nested compile and link scopes from the producer total. No heartbeat durations enter a sum. Zero visible CC2 completions in a captured log means no observable marker.
* [Module timings](regression-audit/module-times.csv) pair completed preprocessing and compile or service scopes by case, path and fixture order. Line numbers refer to the original leaf logs. There are 34 modules per path for TC159 and 55 per path for TC163. The generic inline C label covers different sources. Only named repeat candidates were grouped.
* [Focused names](regression-audit/focused-overlap.csv) match full Rust names against actual ordinary execution, excluding ignored entries. [Gate inventory](regression-audit/gates.csv) gives paths relative to the TC163 output directory. Historical TC162 runs start one directory level lower.

To inspect the current laptop run from another terminal, use the accompanying read-only helper.

```bash
bash ~/Downloads/read-anka64-regression.sh
```

It defaults to the latest TC163 predecessor log under `~/git/cee/anka/target/c32-runtime-acceptance`. An explicit TC163 results directory takes priority over `TC163_OUTPUT_DIR` and automatic selection. The helper only reads logs, reports missing or unfinished gates, and sums completed Rust summaries. It cannot certify current checkout identity or shell assertions. Use the actual runner exit and final markers for acceptance.
