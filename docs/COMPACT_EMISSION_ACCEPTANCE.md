# TC143 compact emission: laptop functional acceptance

Recorded **2026-12-18, America/Chicago**. Functional acceptance is complete across
the supplied laptop runs. Commit/push/merge are not asserted by this record.
The original three benchmark workloads still require a controlled rerun.

## Evidence by run

| Scope | Result | Evidence |
| --- | --- | --- |
| Formal gate | 92 gate tests, four case checks, 190 positive witnesses and 190 hostile disproofs | Existing compact verification and Kleis log |
| Initial native implementation | 165 tests across 16 suites, resource preflight and three fixture consistency checks | Existing implementation verification and native log |
| Earlier guest selection | Exact fixed point and combined Stage-3/ABI-2 suite passed; guest test 2,917.36 s | Laptop evidence retained in the regression-fix record |
| Corrected focused continuation | Build, all 33 exact short tests and P107 passed; P107 397.05 s | Supplied regression-fix laptop output, inspected directly |
| Corrected full ordinary regression | **2,503 passed, zero failed, 45 ignored, 1,726.00 s**; watchdog exit 0 | Developer-supplied terminal summary and successful full-regression selector |

The inspected focused log again shows CC2_1 and CC2_2 with code/backing
**417,824 bytes**, entry **249,856**, and successful exact fixed-point acceptance.
The comparator remains unchanged. The 15 earlier full-suite failures were covered
by the corrected focused continuation and are closed by the passing full suite.

The final full-regression evidence supplied here is the terminal summary, not the
complete `regressions.log` or `result-full-regression.json`. Their reported paths
are retained below; this record does not claim to have parsed those local files
or established a per-test timing breakdown. The earlier guest suite was not rerun
solely for test-fixture corrections. Ignored tests are not counted as executed.

## Source binding and retained evidence

The project file set and every project file's bytes in
`Archive(20261218-234733).zip` match `Archive(20261218-221610).zip` exactly, excluding
macOS archive metadata. The archive containers themselves have separate hashes.
The latest archive is the basis of this documentation overlay. Its production
files also match the unchanged-production hashes in the regression-fix record,
including the compiler emitters, linker, admission code and exact comparator.

Retain these laptop files with the tested source revision:

- `target/compact-acceptance/result-regression-fixes-only.json` and focused logs.
- `target/compact-acceptance/p107.log`.
- `target/compact-acceptance/result-full-regression.json` and `regressions.log`.
- The earlier successful guest selection's result JSON and log.

[Acceptance details](COMPACT_EMISSION_ACCEPTANCE.json) record input hashes,
source comparison, observed results and evidence limitations.
[Selected output](COMPACT_EMISSION_ACCEPTANCE.log) retains the short result
excerpts without copying the complete debug trace or the unrelated git status.
Historical verification records remain unchanged; their pending/failure statements
describe the earlier runs and are superseded by this acceptance record.

## Remaining work

Repeat the original compile-main, compile-transform and link benchmarks to measure
executed instructions, NOPs, fabric traffic and wall time with comparable settings.
The passing suite duration is **28 minutes 46 seconds**; it is not a controlled
speedup measurement against TC142 or the earlier failed run. Hardware cycles and
FPGA timing remain separate measurements.

Nano and its upstream dependency builds remain open. Resume the measured
stdio/signal, generated-configuration and C/call blockers from the
[nano roadmap](NANO_MILESTONE_ROADMAP.md). Broader compiler self-hosting has
[two documented bootstrap options](SELF_HOSTING_OPTIONS.md); neither is selected
or implemented by TC143.
