# BA155 — laptop acceptance

2026-12-23. The developer-supplied **`--guest-only` selection passed**.
The [console transcript](BYTE_ACCESS_LAPTOP_GUEST.log) and
[verification summary](BYTE_ACCESS_LAPTOP_GUEST_VERIFICATION.json)
are derived from the supplied laptop output. The supplied source archive
matches all 2,003 native source hashes. The summary is not a replacement
for the laptop's own `target/byte-access-acceptance/result-guest-only.json`.

## Acceptance gates

| Gate | Result |
| --- | --- |
| BA155 Kleis | 243 positive, 243 explicitly disproved hostile |
| TC134 predecessor formal recheck | 536 positive, 536 explicitly disproved hostile |
| Native diagnostics | 63 passed |
| Selected bootstrap geometry | Passed |
| Laptop build and seven focused tests | Passed |
| Exact guest compiler AOM | 780,504 bytes, byte-equal |
| Exact linked guest compiler image | 509,056 bytes, byte-equal |
| Stage-3 guest cases | 8/8 passed |
| ABI-2 guest cases | 8/8 passed |
| ABI-2 transient-storage checkpoints | Zero at all eight completions |
| Guest test elapsed | 954.01 seconds; watchdog exit 0 |
| Broad integration regression | 2,595 passed, 0 failed, 55 ignored (2026-12-24) |
| Comparative byte-access performance benchmark | Pending |

## Actual guest cases

Both producers executed the same eight cases. Negative cases terminated
with the expected protection fault.

| Case | Expected/result (both paths) | Stage-3 transactions |
| --- | --- | ---: |
| Positive scan/copy, single evaluation | Exited(42) | 7,177 |
| Complete TC134 witness | Exited(0) | 1,757,172 |
| Protected pointer-cell read | ProtectionFault | 57 |
| Protected pointer-cell write | ProtectionFault | 57 |
| Literal write | ProtectionFault | 59 |
| One-past access | ProtectionFault | 85 |
| Stale heap | ProtectionFault | 54 |
| Invalid runtime byte | ProtectionFault | 104 |

All Stage-3 cases retained one transaction record at teardown with
16,384 configured slots. The complete TC134 application phase finished
in 1.718s via Stage-3 and 1.688s via ABI-2. This resolves the earlier
unbounded-trace harness failure; these are observed application-run times,
not a controlled before/after benchmark of PREAD/PWRITE speedup.

The scalar-address fixture and the existing TC134 bounded trace-retention
regression also passed. No production policy, trace capacity, timeout,
Kleis theory, or compiler fixed-point comparison was relaxed. No remote
Rust compile or tests were run.

## Broad integration regression (2026-12-24)

The developer reported a successful laptop run of:

```sh
bash scripts/check-anka110-byte-access-runtime.sh --full-regression
```

**2,595 passed, 0 failed, 55 ignored, 0 measured, 0 filtered out**
in 3,127.62s; host watchdog exit 0, elapsed 3,127.673s.
The runner reported selected BA155 checks passed. The supplied source
archive matches all 2,003 native source hashes. See the
[developer-reported regression summary](BYTE_ACCESS_LAPTOP_FULL_REGRESSION.json);
the original laptop log and runner JSON remain under
`target/byte-access-acceptance/`. The report is not a copy of those
unprovided original files.

The CPU and protected executable-site validation impact warranted this
one broad regression before merging. BA155's selected formal, native,
guest and broad integration acceptance is now complete. No repeat full
regression is needed for this documentation-only update. The combined
working tree includes TC153's accepted NLS interface, not a production
translation-catalog provider. The next pinned GNU dependency blocker
remains `uchar.h` (TC154); measured performance comparison, actual
translation runtime and nano acceptance are separate.
