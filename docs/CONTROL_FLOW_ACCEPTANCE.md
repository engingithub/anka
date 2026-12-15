# TC138 control flow: final acceptance record

Recorded 2026-12-14, America/Chicago. The developer reports that the corrected
P107 test and the selected TC138 acceptance wrapper completed successfully.
This closes the sole failure reported by the earlier library sweep. TC138 is
ready for commit and PR; no commit or merge is asserted by this record.

## Evidence by run

| Evidence | Reported result | Scope |
| --- | --- | --- |
| Kleis and gate runner | 65 runner tests; 261 positive witnesses and 261 explicit hostile disproofs | Eight control-flow contract pairs. [Formal transcript](CONTROL_FLOW_LAPTOP_ACCEPTANCE.log). |
| Stage-3 guest acceptance | All 14 cases passed; 237.96 s | CC2_1 and CC2_2 match exactly: code/backing 637,312 bytes, entry 438,288. |
| ABI-2 service acceptance | All 14 cases passed; 677.49 s | Actual protected compiler service, including its lifetime dispatch. |
| Compiler lifetime dispatcher | Three tests passed; 0.02 s | Admitted compiler activation/retirement and refusal checks. |
| Focused Rust components | 11 TC138 passes (two ignored), three request, 13 loader and 23 publication passes | Reported before the dedicated guest continuations. |
| Earlier full release-library sweep | 2,428 passed, one failed, 36 ignored; 1,822.59 s | The sole failure was P107. Preserve this count as the result of that run. |
| Final focused P107 | One passed, zero failed, 2,464 filtered out; 456.64 s; watchdog exit 0 | Corrected initialization, byte-access assertions and explicit-block rejection fixtures, followed by the remaining P107 checks. |
| Final selected wrapper | `Selected TC138 guest acceptance completed` | The `--p107-only` wrapper also requires native checks, watchdog checks and the short Fabric lifetime test to pass before P107. No separate duration for that Fabric test was supplied in the final excerpt. |

These are a full sweep followed by focused corrections and a successful rerun,
**not a new single-run full-suite pass**. The native diagnostic evidence is
separate: the expanded delivery harness recorded 142 checks in 14 suites, and
the final scoped-fixture correction recorded 23 relevant checks in two suites.
See [runtime evidence](CONTROL_FLOW_RUNTIME.md), the
[expanded native log](CONTROL_FLOW_LOCAL_INITIALIZATION_NATIVE.log) and the
[scoped-fixture native log](CONTROL_FLOW_P107_SCOPE_NATIVE.log).
No Cargo build or Rust test was run in the delivery environment.

## Final developer-supplied excerpt

```text
development compiler rejected source: error=9 source_bytes=46 out_pos=224 lit_pos=1048432 free_gap=1048208 functions=1 output_limit=1048576
[DEBUG guest] phase=compile scope-ended elapsed=0.017s timed_out=false
ok

test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 2464 filtered out; finished in 456.64s

[host watchdog] exit=0 elapsed=456.695s log=/Users/enginatik/git/cee/anka/target/control-flow-acceptance/p107.log

Selected TC138 guest acceptance completed. Retain logs with this source revision.
```

The error-9 message belongs to an expected negative compiler case. The test and
wrapper both succeeded. Retain the complete local logs under
`target/control-flow-acceptance/` with the eventual commit.

The accepted source was delivered from `Archive(20261215-022520).zip` with
`anka110-control-flow-rejection-scope-fix.zip` applied. The correction ZIP has
SHA-256 `0a8a3870b9da5ad1a3eb55cfa7bee133636fd755c9d576fcd544957b90928df9`.
This final documentation update changes no compiler, runtime, test or policy.

## Boundaries and next work

The [scope correction](CONTROL_FLOW_P107_REJECTION_SCOPE.md) preserves the actual
initialization boundary: explicitly activated block locals and registered
aggregates are tracked; outer-function scalar/pointer declarations do not acquire
block activation merely by being declared. R1 frame scrubbing is not a claim of
universal C uninitialized-read detection. The nine rejection cases still require
their specified failures; collecting outcomes does not waive any failure.

Nano's last measured audit remains 26/45 paired probes, with all 16 complete
translation units blocked at missing `dirent.h`. Refresh that audit after landing
TC138, then use the measured gaps to guide target headers, remaining declarators,
protected global/static storage, calls and runtime integration. No nano build,
optimizer, LLVM backend or RTL implementation is claimed by this acceptance.
