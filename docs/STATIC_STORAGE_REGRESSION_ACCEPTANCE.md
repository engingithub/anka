# TC140 focused regression acceptance — 2026-12-16

The developer's [complete laptop log](STATIC_STORAGE_REGRESSION_ACCEPTANCE.log)
confirms **eight of eight exact Rust tests passed**. This includes every one of
the six failures from the earlier ordinary suite and both adjacent consumers of
the shared module fixture. The Mac runner's eight Python tests and all 14
watchdog tests also passed. [Source and test identities](STATIC_STORAGE_REGRESSION_ACCEPTANCE.json)
bind the output to `Archive(20261216-065809).zip`; no commit ID is inferred.

| Evidence | Result | Elapsed |
|---|---|---:|
| Earlier TC140 ABI-2 service, with exact fixed point | 1 passed | 3,547.45 s |
| Earlier ordinary library sweep | 2,453 passed, 6 failed, 40 ignored | 2,339.93 s |
| Current incremental Rust build | exit 0 | 17.448 s, watchdog |
| Current focused Rust checks | 8 passed, including all previous failures | 7.35 s, sum of Rust timings |
| Current continuation tests | 8 passed | 1.101 s |
| Current watchdog tests | 14 passed | 3.901 s |

The six failures are closed by the focused continuation. These are separate
runs, not a new single-run full-suite pass. The successful ABI-2 test was not
repeated. Comparison against its source archive found only the three intended
Rust test-module changes among runtime/compiler/configuration files; production
code and selected policy are unchanged. The archive also matches the supplied
regression and Bash runner corrections.

The corrected checks retain valid protected module admission, distinct receipt
roles, rejection of request mutation, exact prior-publication preservation,
deliberate placement exhaustion, and the selected compiler output ceiling.
The full error collection and exact-test count checks ran successfully.

No further code change or ABI-2 repeat is required for these six failures.
The later dedicated `tc140_static_storage_stage3_guest` run passes in 288.34
seconds, including the exact fixed point and all 25 cases/controls.
[Final acceptance](STATIC_STORAGE_ACCEPTANCE.md) records that result separately
and closes the last known test blocker. The JSON and log attached to this focused
checkpoint retain their original scope; the final record supplies the later
Stage-3 evidence. No new single-run full-suite pass or Git merge is claimed here.
