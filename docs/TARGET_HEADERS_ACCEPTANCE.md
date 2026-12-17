# TH141 laptop acceptance

## Full ordinary regression accepted, 2026-12-17

**2,468 passed, zero failed, 42 ignored in 2,714.86 seconds.** The watchdog
exits 0 at 2,714.907 seconds. The supplied `Archive(20261217-062916).zip` matches
all 1,499 comparable workspace files before this documentation-only update.
Every runtime source hash retained from the preceding acceptance still matches.

Command: `cargo test --release --lib -- --nocapture --test-threads=1`, selected
through `bash scripts/check-anka110-target-headers-runtime.sh --full-regression`.
[Full transcript](TARGET_HEADERS_REGRESSION.log),
[source/check identities](TARGET_HEADERS_ACCEPTANCE.json) and
[timing analysis](TARGET_HEADERS_REGRESSION_TIMING.md) retain the evidence.
The [transcript provenance manifest](TARGET_HEADERS_TRANSCRIPT_PROVENANCE.json)
records original and repository hashes. Only trailing spaces/tabs were removed
from the four retained laptop transcripts so the commit passes its whitespace check.

The ordinary regression is complete. Its 42 ignored tests are not counted as
passes; TH141's explicitly selected ABI-2 continuation and earlier Stage-3/line
results are recorded separately below. No new Rust build or test was run while
preparing this documentation, and no source code or resource policy changed.

Six full compiler fixed-point constructions account for 2,061.322 seconds of
recorded phases (75.93% of this suite). Broader validated setup reuse and current
preprocessing profiling are identified as future work; no speedup is claimed.

## Focused build and ABI-2 run, recorded 2026-12-16

The preceding laptop transcript and matching `Archive(20261217-031843).zip`
matched all 1,496 comparable files before that documentation update.
[Focused transcript](TARGET_HEADERS_ACCEPTANCE.log) preserves this separate run.

| Step | Result | Rust elapsed |
|---|---|---:|
| Compile all library tests | Passed | 16.83 s |
| `th141_` | 8 passed, 0 failed, 2 ignored | 0.03 s |
| `c2_preprocess_storage_` | 9 passed, 0 failed, 1 ignored | 0.04 s |
| `c5_service_` | 6 passed, 0 failed, 1 ignored | 0.03 s |
| Non-ignored `tc126_` | 14 passed, 0 failed, 1 ignored | 3.08 s |
| Exact ABI-2 continuation | 1 passed, 0 failed | 478.52 s |

That preceding run has **37 focused Rust passes plus the guest continuation**.
The new full-suite result is recorded above. The guest continuation's watchdog
exits 0 at 478.553 seconds. The two
ignored TH141 entries in the focused sweep were not counted as passes; the ABI-2
one was then explicitly executed by its exact name.

The exact compiler fixed point remains CC2_1 = CC2_2 at **764936** code/backing
bytes, entry **445832**. CC2_0 has 525248 code/backing bytes. One immutable ABI-2
producer is built in 126.344936 seconds, with a 1770464-byte image and
1193216-byte code section, then admitted into a fresh service realm.

The real service preprocesses and compiles all three modules. Their AOM sizes
are 9568, 1944 and 1848 bytes. Guest linking succeeds and both independent
application launches return **42**, covering the header types, cross-module errno
accessor and fresh static errno storage. Removing header bindings produces the
required preprocessing authorization refusal, **status 2**, with no successful
output. A generic failure cannot satisfy that assertion.

## Accounting evidence

The service selects the existing large profile: 512 MiB custodian total,
384 MiB retained class, 256 MiB transient class, 256 MiB compiler owner and
1 GiB global ceiling. The early real-ledger preflight accepts all three source
bundles before bootstrap. Its largest conservative request is 146378039 bytes,
using the maximum admitted preprocessor image size until the real image exists.

| Checkpoint | Retained bytes | Transient bytes |
|---|---:|---:|
| Before module 0 | 127348736 | 0 |
| Before module 1 | 135024640 | 0 |
| Before module 2 | 142651392 | 0 |
| After linking, two launches and denied-header control | 152977408 | 0 |

Final global usage is 264049888 bytes. Retained receipts/provenance intentionally
remain charged until the realm is destroyed. Zero transient usage confirms the
checked operation reservations were refunded; it is not a claim about host RSS
or all possible future workloads. Small-owner rejection, exact page boundaries,
refunds and immutable selected limits pass in the focused tests.

The earlier quota-selection failure and the private-method/mutability build
errors are resolved in this run. The private account method remains inside the
OS module; diagnostics expose counters without exporting account handles.

## Evidence retained from the preceding run

The [earlier log](TARGET_HEADERS_STORAGE_FAILURE.log) passed three positive and
three hostile line-control cases, source-map checks, three Stage-3 module builds
and two launches returning 42 before failing at ABI-2 admission. The continuation
explicitly did **not** rerun those Stage-3 probes. Guest evidence is therefore
recorded by run; there is no claim that the combined guest test passed in one
new invocation.

Earlier formal acceptance remains 210 positive witnesses and 210 explicit
hostile disproofs. The original 101 native checks and subsequent focused native
checks are separate records. No formal, native or Rust execution was repeated
while preparing this documentation.

## Commit status

TH141 is ready for a feature-branch commit and PR with the above evidence.
Commit/push/merge have not been claimed. Keep `Archive.zip` out of the commit.
This documentation update does not require rerunning the 45-minute suite or
the already accepted ABI-2 continuation.

The nano/regex milestone is still blocked by remaining target headers, complete
package configuration and C/runtime dependencies. This acceptance does not claim
that regex/gettext/libiconv or nano now build or execute completely.
