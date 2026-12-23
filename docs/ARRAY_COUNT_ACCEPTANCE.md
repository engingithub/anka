# TC151 — completed compiler/runtime acceptance

2026-12-23. The developer supplied the full selected `--guest-only`
console log and the corresponding source archive after restoring the TC151
formal packet. The source archive contains all eleven exact predecessor
pins; all 1,912 source hashes recorded by the earlier native verification
match byte-for-byte. This is a source-archive comparison, not an assertion
about a Git commit or a hash of the running laptop binary.

| Evidence | Result |
| --- | --- |
| Selected native preflight on laptop | Passed |
| Rust release library compile (developer laptop) | Passed, 19.12 s |
| Exact storage preflight | 1 passed, 0 failed, 0.03 s |
| Exact compiler fixed point | AOM 777,896 bytes; linked compiler image 506,448 bytes; complete byte equality asserted across successive generations |
| Protected ABI-2 producer | Linked image 3,622,936 bytes |
| Three protected probe cases, each compiled and linked by Stage-3 and ABI-2 | Passed |
| Two fresh launches per case and path | 12 returns of 42; no byte output (asserted by the test) |
| ABI-2 storage checkpoints | Zero transient retention after each case |
| Exact guest witness | 1 passed, 0 failed, 575.61 s; host watchdog exit 0 |
| Ordinary Rust regression (separate selection) | 2,590 passed, 0 failed, 52 ignored, 3,167.82 s; host watchdog exit 0 |
| Corrected-Kleis revalidation | Seven gates, 2,067 positive / 2,067 explicitly disproved hostile assertions; no regressions reported |
| Fresh pinned GNU dependency audit | [Separate post-merge native audit](POST_TC151_DEPENDENCY_AUDIT.md): regex advances to stdint.h |

The three cases are fixed array counts and unevaluated operands, null
protected row not evaluated, and an unused external reference. The guest
test's assertions establish complete AOM and linked image equality, not
merely equal byte counts. It also asserts the result of every launch and
the absence of byte output. The attached log shows one invocation of each
selected test; repeated tail output from the runner is not counted twice.
The earlier [native verification](ARRAY_COUNT_NATIVE_VERIFICATION.json)
and [formal evidence](ARRAY_COUNT_VERIFICATION.json) retain their original
scopes. No compiler source, theory, policy or test was changed for this
acceptance update, and no remote Rust build/test was run.

See [laptop console log](ARRAY_COUNT_LAPTOP_GUEST.log) and
[evidence summary](ARRAY_COUNT_LAPTOP_GUEST_VERIFICATION.json).
The raw runner result JSON was not supplied, so this summary is derived
from the supplied console log and source archive, not a copy of that JSON.

## Corrected Kleis integer evaluation (PR #95)

The developer reported that Kleis previously rounded adjacent integer
constants above binary64 precision. PR #95 preserves exact integer
comparisons/arithmetic and integer equality while retaining existing mixed
and decimal behavior. Both the original precision reproducer and TC137
nested-match regression controls produced the expected verdicts with the
corrected CLI.

The developer reported revalidation of the following **seven gates**, with
no Anka source/theory changes and no regressions. TC151 was evaluated
against the uncommitted working tree.

| Gate | Positive assertions | False claims explicitly disproved |
| --- | ---: | ---: |
| TC137 — Integer types and conversions | 338 | 338 |
| TC139 — Array geometry and bounds | 260 | 260 |
| TC146 — Checked integer arithmetic | 342 | 342 |
| NE147 — Native event resources | 251 | 251 |
| SM149 — Session authority and generations | 373 | 373 |
| FM150 — File identities and metadata | 315 | 315 |
| TC151 — Array counts and limits | 188 | 188 |
| **Total** | **2,067** | **2,067** |

All 98 theory files matched their prior witness counts; all 228 supporting
test executions passed. The developer reported that the installed Kleis CLI
matched the rebuilt release containing PR #95. The supplied corrected
Linux x86-64 CLI has SHA-256
`ef5b71a1bf1f4263e668dedd155d9349c6b640ae747aea3ba8f480e92375187c`.
This is the hash of the supplied Linux binary, not a measurement of the
laptop executable used for revalidation. The separate exact laptop binary
digest and raw seven-gate logs were not supplied. These are reported
revalidation results, not a new solver run in the remote workspace.

## Full ordinary Rust regression

The developer reported the following separate `--full-regression`
selection on 2026-12-23:

```text
test result: ok. 2590 passed; 0 failed; 52 ignored; 0 measured; 0 filtered out; finished in 3167.82s
[host watchdog] exit=0 elapsed=3167.866s
Selected TC151 checks passed: --full-regression
```

The full regression log and raw runner result JSON were not supplied; the
above is the reported summary. The 52 ignored tests are not claimed as
executed. The separately selected exact guest witness passed earlier.
The [final acceptance record](ARRAY_COUNT_ACCEPTANCE_VERIFICATION.json)
combines the reported results without replacing the original formal,
native or guest-run evidence.

**TC151 compiler and runtime acceptance is complete.** There is no new
runtime policy or resource-limit change. No remote Rust build or test was
run. The [subsequent native dependency audit](POST_TC151_DEPENDENCY_AUDIT.md)
identifies stdint.h as the next blocker. The full upstream dependency builds and interactive nano
acceptance are not yet established.
