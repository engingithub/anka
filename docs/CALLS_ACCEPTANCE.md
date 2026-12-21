# TC144 protected calls acceptance

2026-12-21. **Implementation and required runtime acceptance are complete.**
TC144 is ready for its commit/PR and merge review; merge has not yet been reported.
Nano remains the immediate milestone. This closing overlay changes documentation only.

## Accepted scope

Protected function pointers, indirect calls, extended fixed arguments and typed
variadics are implemented across both C producers, guest linker, Rust metadata
admission/core execution, request/service policies and publication. Limits remain
selected through the existing configuration files. The separate arguments branch
was reference material only; it is not a merge dependency.

| Evidence | Result |
| --- | --- |
| Refined Kleis contracts | 236 positive and 236 explicitly disproved hostile witnesses, recorded in the implementation evidence |
| Focused Rust prerequisites | 47 passed in the inspected producer-output correction log |
| P107 | Passed in 694.46s; includes exact compiler fixed point and protected producer integration |
| Optional frame-loader tests | Developer reports 4 passed, 0 failed; also included in ordinary test builds |
| Full ordinary regression | Developer reports 2,525 passed, 0 failed, 46 ignored in 2,916.32s; watchdog exit 0 |
| Dedicated TC144 guest witness | Developer reports 1 passed, 0 failed in 584.28s; watchdog exit 0 |

These selections overlap; their test counts must not be added together. The
ordinary suite deliberately ignores the dedicated guest witness, which has now
passed through `--guest-only` separately. The earlier missing-evidence condition
is closed.

The dedicated witness preserves the existing exact-byte compiler fixed-point
comparison, compiles and links the multi-module calls probe through Stage-3 and
ABI-2, executes fresh instances through both paths with exit 42, and checks service
cleanup. The test source executes two fresh launches per path. The final reported
storage checkpoint is:

| Account | Selected limit | Used |
| --- | ---: | ---: |
| Owner | 536,870,912 | 189,796,352 |
| Retained | 402,653,184 | 189,796,352 |
| Transient | 268,435,456 | 0 |
| Global | 1,073,741,824 | 317,646,048 |

Zero transient usage confirms release of transient job charges at this checkpoint.
Retained producer/service storage remains charged; this is not a claim that every
live allocation or global charge has been released.

## Evidence provenance

The uploaded 47-check/P107 log was inspected and matched its uploaded source
archive. The optional-loader, full-regression and final guest results are
**developer-reported terminal output**. The [excerpts](CALLS_ACCEPTANCE.log)
preserve those results, and the [manifest](CALLS_ACCEPTANCE.json) records their
scope and the expected local implementation hashes. The complete latest logs and
result JSON files remain on the developer machine; no hashes for those unsupplied
files are invented. No Rust execution was performed in this workspace.

Retain these files with the accepted implementation revision:

- `target/calls-acceptance/result-regression-fixes-only.json` and its focused/P107 logs.
- `target/calls-acceptance/frame-loader.log`.
- `target/calls-acceptance/result-full-regression.json` and `regressions.log`.
- `target/calls-acceptance/result-guest-only.json` and `guest.log`.

## Closure and remaining nano work

The format-fixture, publication-displacement, producer-memory/stack, incidental
output-capacity and frame-loader-version corrections are covered by the accepted
runs. Compiler/linker source and exact fixed-point comparison are unchanged by
this closing documentation overlay. No test rerun is needed for these document
changes.

TC144 closes the protected call-transport portion of G07. Formatting libraries,
aggregate-by-value calls and floating-point variadics remain outside this accepted
profile. It does not establish an upstream nano or dependency-library build. After
merge, refresh the pinned dependency/nano audits to select the next concrete
blocker. Continue the documented pointer/runtime, file/stdio, configuration and
interactive-terminal work according to that evidence.
