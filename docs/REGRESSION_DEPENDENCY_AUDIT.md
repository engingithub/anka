# TC163 regression dependency and redundant execution audit

Scope is [Anka PR 110 at f33864018260](https://github.com/engingithub/anka/tree/f33864018260fbe0217f51cf6e1cc03893f607a7), the three nested laptop runners, their expensive Rust dependencies and five archived laptop runs. This is a source and log review. No new acceptance run, runner change or emulator change is part of the audit.

**TC163 `--remaining` passed on December 27, 2026.** The archive contains all 38 expected direct gate logs, exit status 0 and successful TC159, TC162 and TC163 completion markers. The ordinary library run passed 2,620 tests with zero failures and 67 ignored in 3,108.02 s. The previously failing A231 fixed-storage accounting test passed. The separate C32 guest passed all 19 cases on both paths.

| Laptop measurement | Duration |
|---|---:|
| Remaining run, approximate wall time | 3h 05m 02s |
| C32 guest-only run including preflight, approximate wall time | 1h 32m 38s |
| Both successful runs, excluding the gap between runs | 4h 37m 40s |
| Rust summaries within those runs | 4h 36m 06s |

The guest-only and remaining manifests agree on HEAD `a484f54cd09105265e8560aa534f637babbff2b3`, the applied package digest and all 40 recorded paths (seven overlay files and 33 unchanged files). The two manifests differ only in mode and install history. The reviewed PR snapshot is a later commit. Recorded inputs do not establish a complete tree or environment match.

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

[Evidence for each of the 51 gates](regression-audit/gate-evidence.csv) identifies 41 direct passes with matching manifests and ten earlier passes. The ordinary run also passed the five TC144 contracts, retired-token, displaced-cell and TC163 storage tests. Those ordinary invocations used predecessor settings. No single post-fix TC163 `--full-regression` result is claimed. If same-revision evidence is required for those ten gates, `--native`, `--gnu` and `--focused-only` cover them plus two small storage preflights. None of these modes schedules the C32 guest or the predecessor regression.

## Confirmed overlap

| Work | Evidence | Disposition |
|---|---|---|
| P107 concrete CC2 rebuild | TC159 runs it by exact name, then the final unfiltered library run reports the same name passing. Standalone took **761.86 s**. | Highest confidence removal candidate. In full mode let the ordinary run own the test and require its exact passing line. Keep the standalone option for focused diagnosis. |
| Other focused library tests | In the successful remaining run, 52 focused executions including P107 map to 49 distinct names. All 49 appear in the ordinary run. Three TC144 checks occur in the contract group, as exact tests and again in ordinary. | Small tests reported hundredths of a second combined beyond P107. Keep early failure checks where useful. Preserve required case counts, especially the eight TC162 kernel cases. |
| Calls diagnostic and static preflight | Each occurs twice in remaining and three times in full. Object-casts diagnostic occurs once in remaining and twice in full. | Both predecessor preflight JSON files were byte-identical. Compare configuration, working tree, generated inputs, environment and output requirements before consolidating. Retain each suite's required preflight evidence. |
| Ignored guests | Seven predecessor guests use explicit selection with `--ignored`. The final ordinary run leaves them ignored. | Keep all seven. The ordinary suite cannot replace them. |
| Output copies | The child gate is echoed into parent and sometimes top-level logs. TC162 extracts a separate cases log. | Count each original leaf once. Never sum parent and child times. |

[Name-by-name overlap](regression-audit/focused-overlap.csv) covers the successful remaining run. The exact P107 invocation uses `--nocapture` and a fresh process. The ordinary suite captures successful output and runs serially in a shared process. Before consolidation, preserve failure diagnostics and verify independence from process state. P107 mutates compiler identity, entry and bytes in negative tests. Keep its witness private. The quoted 761.86 s includes its own setup. No separate setup saving is added for it.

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

The following figures come from `20261227-145202-As8prl.zip`. Each guest passed its exact test. The logged case counts distinguish the two compiler paths from independent test names.

| Predecessor guest | Cases per path | Rust seconds | CC2 scope seconds | Producer seconds |
|---|---:|---:|---:|---:|
| TC162 | 16 | 679.83 | 420.324 | 218.033 |
| TC160 | 8 | 591.08 | 400.285 | 165.735 |
| TC135 | 2 | 599.83 | 372.598 | 215.340 |
| TC159 | 19 | 2,722.99 | 387.103 | 210.915 |
| BA155 | 8 | 1,248.42 | 396.085 | 182.647 |
| TC158 | 17 | 662.35 | 415.664 | 192.046 |
| TC144 | 42 | 653.29 | 406.001 | 208.505 |
| **Total** | **112** | **7,157.79** | **2,798.060** | **1,393.221** |

The seven guests spent **4,191.28 s (1h 09m 51s, 58.6%)** on compiler and producer setup. CC2 alone used 1,445.999 s preprocessing, 876.270 s compiling and 475.791 s linking. All seven report CC2_2 code and backing of 573112 bytes and entry 339864. Matching geometry alone cannot prove byte equality or policy compatibility across suites.

If all seven could share the first setup, the other six represent **3,552.92 s (59m 13s)** of work to investigate. This is an upper bound for that particular change before validation overhead. The P107 mutation controls remain outside that group.

The 19 remaining Rust summaries total **11,027.69 s**. In addition to the seven guests, ordinary tests took 3,108.02 s, standalone P107 took 761.86 s and other focused checks took 0.02 s. The difference from approximate wall time is 74.31 s. Diagnostic gates and Cargo startup are outside Rust summaries. BA155 has a 1,277 s start-to-next-start interval and a 1,248.42 s Rust summary. The cause of the 28.58 s difference is unknown. The large historical TC158 discrepancy did not recur. Its current interval is 663 s for 662.35 s of tests.

The older TC162 pair had 9,937.53 s of Rust summaries including the A231 failure. It serves as historical context only. Changes to source, profiles and machine conditions prevent attributing a speed difference to one code change.

### Where module work repeats

* **TC159** compiled the same `#include "string.c"` provider in 11 of 19 cases, 11 times on each path among 34 module submissions per path. Stage-3 preprocessing and compile used 49.155 and 33.853 s. ABI-2 preprocessing and service polling used 51.958 and 1,606.008 s. Together these provider scopes used 1,740.974 s. After retaining the first occurrence on each path, **1,540.887 s (25m 41s)** are repeat candidates. Consumers, link order, admission and runtime assertions still differ.
* **TC163** passed 19 cases in 5,538.50 s. Fixed point and producer took 538.587 s combined. Its 55 ABI-2 service scopes took **4,280.933 s (77.3%)**. In the last 26-module case, the 16 distinct Unicode sources alone took **2,942.354 s** in those scopes. The slowest were toupper (436.373 s), graph (397.654 s), tolower (361.896 s) and print (332.691 s). Equal sizes do not make two tables interchangeable.
* **TC163 repeat candidates** are c32_apply and c32_name (four uses each), multibyte, locale and errno (two each). Nine repeats per compiler beyond the first uses account for **318.779 s** across preprocessing and compiler work. The 57 final application scopes together took **0.291 s**. Profiling should begin inside ABI-2 service work before optimizing the C32 application's execution.

ABI-2 service time includes polling and guest execution. The logs do not apportion it between CPU emulation, compiler work, service bookkeeping and storage. Provider costs sit inside guest times. Do not add them to those totals or treat candidates as achieved savings.

## Recommended sequence and safeguards

1. **Measure and resume by gate.** Save the effective command, checkout and overlay digests, inputs, tool versions, target, policy values, start/end timestamps, exit status, test names, counts and mandatory witness markers. Publish a completion record only after the runner's final assertions. Resume only matching successful records in a development run. Failures, stale records and incomplete logs never satisfy a dependency. A changed compiler, header closure, linker, execution profile, geometry, authority policy or relevant test invalidates downstream evidence. Preserve the independent clean release run.
2. **Remove the second P107 scheduling in full mode.** Keep the final ordinary run unfiltered. Require the full P107 name with a passing result exactly once and preserve a separate diagnostic entry point. Compare the complete ordinary name set and ignored guest list before and after. Leave cheap focused checks intact until the effect on early diagnosis is understood.
3. **Prototype compatible guest suites in one process.** Build on [TC140 producer reuse](PRODUCER_REUSE.md). The [prepared producer](https://github.com/engingithub/anka/blob/f33864018260fbe0217f51cf6e1cc03893f607a7/src/anka64/compiler_adapter/producer/prepared.rs#L42-L78) binds the same live witness by pointer identity and checks policy. Separate Cargo invocations cannot pass that reference. Group compatible cases under a single owned witness and borrowed producer in a development-only harness. Preserve independent cold P106, mutation cases, fresh service, store, kernel, job, authority, budgets, cleanup and publication state. Keep every suite's explicit completion and negative evidence. Compare all results against cold runs on the same laptop revision.
4. **Study provider reuse only after proving admission equivalence.** Begin with TC159 string.c. Key on compiler path and complete lineage, effective source and header graph, bindings, ABI, policies and limits. Keep Stage-3 and ABI-2 separate. Re-admit artifacts into fresh state with new receipts. Require exact bytes, relocations, type metadata, protected call and link checks, denial without mutation and cleanup. Keep independent preprocessing, reversed links, duplicate-epoch rejection, fresh launches and negative cases where they are the behavior under test. If any obligation cannot be reproduced, compile that case cold.
5. **Profile the remaining ABI-2 work.** Capture per-module dispatches, guest instruction counts, polling, allocation, cleanup, publication and host elapsed time under configurable limits. Compare warm and cold paths with the same execution profile and resource budgets. Parallelism requires an explicit aggregate memory budget and isolated outputs. Avoid increasing global limits to hide admission failures.

The C32 runner scopes storage and service geometry to its own tests and uses separate GNU replay overrides. TC162 normally selects the large storage profile and passes it down to TC159. Preserve user overrides. The historical TC162 pair shows AOM 855896, linked image 571952, entry 339280. TC163 shows 857056, 573112 and 339864 respectively. Cross-revision replay would be invalid even before comparing complete bytes.

These findings apply to the current hosted acceptance path. Keep [execution profiles](CPU_EXECUTION_PROFILES.md) and the [acceptance portability audit](ACCEPTANCE_PORTABILITY_AUDIT.md) separate. Standalone QEMU and MCPUR2 remain delivery targets. Each needs its own guest-observable evidence, including the applicable TRAP and ERET semantics. This review supplies no measured QEMU speedup or evidence of platform equivalence.

## Evidence and reproduction

| Archive suffix | Laptop scope | Use |
|---|---|---|
| 9aJVg0 | TC162 all, exit 0 | Historical comparison only |
| fnqRIy | TC162 remaining, exit 101 | Historical comparison only. A231 failed |
| fQH1bs | TC163 all, exit 101 | Earlier gate progression and transient storage failure only. Excluded from duration totals |
| ynSR1T | TC163 guest only, exit 0 | Successful C32 timings and batch preflight |
| As8prl | TC163 remaining, exit 0 | All 38 predecessor gates, overlap, current TC159 modules and ordinary results |

* [Archive digests and HEADs](regression-audit/sources.csv) identify the supplied evidence. A HEAD alone does not include uncommitted changes.
* [Leaf timings](regression-audit/leaf-times.csv) use one Rust summary per original test log. [Phase timings](regression-audit/phase-times.csv) aggregate completed debug scopes. Count CC2 scopes from bootstrap through CC2_2 linked. Count producer completion once, excluding its nested compile and link scopes from the producer total. No heartbeat durations enter a sum. Zero visible CC2 completions in a captured log means no observable marker.
* [Module timings](regression-audit/module-times.csv) pair completed preprocessing and compile or service scopes by case, path and fixture order. Line numbers refer to the original leaf logs. There are 34 modules per path for TC159 and 55 per path for TC163. The generic inline C label covers different sources. Only named repeat candidates were grouped.
* [Focused names](regression-audit/focused-overlap.csv) match full Rust names against actual ordinary execution, excluding ignored entries. [Gate inventory](regression-audit/gates.csv) gives paths relative to the TC163 output directory.
* [Gate evidence](regression-audit/gate-evidence.csv) records remaining gate starts from run.log in laptop local time. The interval ends at the next direct gate start or the ZIP modification time of exit-status.txt for the final gate. ZIP timestamps have two-second resolution. Zero deltas can represent subsecond work. Approximate wall times use the first gate and exit-status.txt in each archive. Rust summaries provide the preferred per-test times.
* The timing and overlap inventories use the two successful TC163 archives. The earlier `--all` archive contributes only the ten earlier gate records. The two TC162 archives provide historical context.

The optional read-only helper from the first audit can inspect a results directory on the laptop.

```bash
bash ~/Downloads/read-anka64-regression.sh
```

It defaults to the latest TC163 predecessor log under `~/git/cee/anka/target/c32-runtime-acceptance`. An explicit TC163 results directory takes priority over `TC163_OUTPUT_DIR` and automatic selection. The helper only reads logs, reports missing or unfinished gates, and sums completed Rust summaries. It cannot certify current checkout identity or shell assertions. Use the actual runner exit and final markers for acceptance.
