# TC140 producer reuse: accepted laptop results

Accepted from the supplied source and complete laptop transcript on **2026-12-16**.
The Rust build, five exact focused tests and complete TC140 ABI-2 reuse test all
passed. This update changes documentation only.

| Measurement | Original accepted run | Producer reuse run |
|---|---:|---:|
| TC140 ABI-2 Rust test duration | 3,547.45 s | **441.46 s** |
| Protected producer builds | 25 | **1** |
| Workload cases in fresh realms | 25 | **25** |
| Additional simultaneous isolation realms | — | **2** |

The observed ratio is **8.04×**, an **87.56% reduction in elapsed time** and a
saving of **3,105.99 seconds (51 minutes 46 seconds)**. This compares two recorded
laptop runs, not a same-session controlled benchmark. The new run adds isolation
checks; it does not trim the original workload or substitute host compilation.

## What passed

- Python measurement tests: 10; gate-runner tests: 77.
- Kleis: 20 positive witnesses and 20 explicit hostile disproofs.
- Rust `--no-run` build: exit 0; watchdog 17.803 seconds.
- Five exact focused Rust tests: one pass each. These cover effective policy
  equality, fresh realm accounting, job-table refunds, admission quota refusal,
  and capacity/authority failure without touching a live peer.
- `tc140_static_storage_real_service`: one pass, zero failures, 441.46 seconds;
  watchdog exit 0. All 21 source cases and four access controls completed.
- Every workload case received a distinct realm, an empty initial job/publication
  state and the same **238,384,352-byte total reserved charge** after admission.
  That number includes the realm's retained storage; it is not producer image
  size, cumulative usage or an RSS measurement.
- Foreign job handles were rejected without changing reserved storage. Destroying
  one of the two isolation realms' compiler admissions left its peer valid.
  Existing repeated-launch, expected-fault, receipt and cleanup assertions passed.

The ordinary constructors and cold-construction tests remain present. The full
library suite and separate Stage-3 guest suite were not rerun by this selection.
This record does not relabel older full-suite results as a new run.

## Where the remaining time went

| Timed scope | Seconds |
|---|---:|
| Fresh fixed-point lineage | 283.812353 |
| Single protected producer build | 127.911869 |
| All 25 cases, including admission and cleanup | 29.702033 |
| Admission portion within those case timings | 0.154051 |
| Whole instrumented test | 441.458514 |

Admission time is already included in case time. Logging, policy checks and the
two isolation realms also contribute to the total; do not add overlapping rows.
The seven Rust/build watchdog durations sum to 459.669 seconds, excluding the
Python/Kleis prefix and time between commands.

The fresh fixed-point lineage now accounts for about **64%** of the test, and
the single producer build about **29%**. The original source cases total about
30 seconds. Further performance work should profile those remaining construction
paths, while retaining fresh fixed-point evidence. These numbers do not justify
skipping self-host generations, weakening admission or claiming a JIT speedup.

The fixed point remains CC2_0 code/backing 525,248 bytes; CC2_1 and CC2_2 each
have 764,936 code/backing bytes and entry 445,832. The single protected producer
has 1,770,464 image bytes, code/literal boundary 1,193,216 and entry zero.

## Evidence and source identity

[The retained transcript](PRODUCER_REUSE_ACCEPTANCE.log) and
[machine-readable results](PRODUCER_REUSE_ACCEPTANCE.json) record the exact named
commands, measurements, source hashes and original upload hashes. All 20 files
from the delivered implementation packet match the supplied source ZIP. The
four compiler/preprocessor/linker sources, TC140 fixtures and selected checked-in
configuration files also match the source used for that delivery.

The transcript reports that the runner wrote a passing `result.json` beneath:

```text
target/producer-reuse-acceptance/20261216T213404Z-6i9zxnyt/
```

Keep that directory. The receipt JSON itself was not included in the upload;
the runner's success message reports its source/policy stability checks. The
measurements here were independently parsed from the transcript, and source
identity was independently checked against the attached archive. The stored log
only normalizes trailing whitespace and line endings for repository checks;
both raw and stored checksums are recorded.

This acceptance supersedes the pending-runtime checkpoint in
`PRODUCER_REUSE_VERIFICATION.json`. No new Rust run is needed for this
documentation-only update, and no merge is inferred from test success.
