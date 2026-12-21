# TC144 ordinary regression acceptance

2026-12-21. Nano remains the immediate milestone. This record changes documentation only.

## Accepted evidence

| Check | Result | Evidence |
| --- | --- | --- |
| Focused Rust prerequisites | 47 passed | Uploaded producer-output correction log; exact selected names recorded in `CALLS_FRAME_LOADER_FIX.json` |
| P107 | Passed in 694.46s | Same uploaded log; includes complete-byte compiler fixed point and protected producer integration |
| Optional frame-loader checks | 4 passed, 0 failed | Developer report after applying the frame-loader correction |
| Ordinary full regression | 2,525 passed, 0 failed, 46 ignored in 2,916.32s | Developer-supplied terminal excerpt; watchdog exit 0, elapsed 2,916.384s |

The 47-check/P107 log was inspected, and its source archive matched the preceding
output-policy overlay. The last two results are developer-reported. The complete
latest `regressions.log`, frame-loader log and `result-full-regression.json` have
not been supplied here; their hashes and source bindings are not invented. The
[reported excerpt](CALLS_REGRESSION_ACCEPTANCE.log) preserves the exact full-suite
summary. [This record](CALLS_REGRESSION_ACCEPTANCE.json) identifies evidence scope
and the expected local source revision.

The stale-format fixtures, publication-immediate boundary, producer realm/stack
placement, 65-function output capacity and frame-loader version mismatch are now
covered by passing regression evidence. The frame-only loader continues to refuse
old versions, malformed metadata, invalid binding and literal/static images. No
compiler/linker or fixed-point-comparison change is part of this documentation
update. The full suite does not need to be repeated for documentation changes.

## Dedicated guest acceptance is separate

The ordinary suite deliberately ignores
`anka64::userspace_rebuild::calls_tests::tc144_guest_fixed_point_and_both_compilers`.
It constructs both Stage-3 and ABI-2 versions of the TC144 multi-module calls probe,
links and executes fresh instances, and verifies cleanup after guest compilation.
P107's exact fixed point and protected producer checks do not replace this specific
function-pointer/extended-argument/typed-variadic guest witness.

The developer subsequently reported the dedicated `--guest-only` witness passing
in **584.28 seconds**: exact fixed point, Stage-3=42, ABI-2=42, fresh launches and
zero transient storage usage at completion. This closes the earlier missing-result
condition. [Final TC144 acceptance](CALLS_ACCEPTANCE.md) combines the separate
ordinary and guest evidence. No further run is needed for the closing docs.
