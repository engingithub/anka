# TC154 laptop partial acceptance and retained-publication correction

2026-12-24. The developer's attached test transcript and source archive
contain the original TC154 runtime packet exactly. All 2,047 source
identities in the previous native verification match the uploaded archive.
[Partial verification](UCHAR_LAPTOP_PARTIAL_VERIFICATION.json) binds the
[laptop log](UCHAR_LAPTOP_PARTIAL.log) (trailing shell whitespace normalized, original digest recorded), source archive identity,
prior native receipt, precise outcomes and the test-only corrections.

## First failed boundary

The actual CC2 complete-byte fixed point passed (780,504-byte AOM,
509,056-byte linked image). TH141 storage preflight passed. The
Stage-3 positive conversion probe exited 42 and all eleven Stage-3
fault fixtures produced ProtectionFault. ABI-2 similarly exited 42
on its positive probe and passed seven fault fixtures. The remaining
four cases did not execute.

The failure occurred during ABI-2 link of readonly-state after its
module had successfully compiled. The custodian's retained storage
was 401,035,264 bytes and the next 2,097,152-byte image reservation
was correctly refused: only 1,617,920 retained bytes remained under
the selected 402,653,184-byte retained allowance. The overall owner
and global allowances still had headroom; this is not transient
exhaustion, timeout, a C32 conversion failure or a compiler defect.

The original test harness reused four library publications, retained
each new app module for provenance and also kept every completed linked
image plus its retained parser/input custody. The latter were no longer
needed for subsequent independent cases. Keeping them was allowed but
unnecessary. It consumed roughly 9–11.4 MB per completed linked result.

## Correction

The test harness now records current charged owner, retained,
transient and global usage after each app module is admitted; runs the
separately linked real application; explicitly authorizes
discard_linked_compiler_publication; and advances the existing heap
cleanup worker within the already configurable service_cleanup_rounds
budget. Exact before-link and after-scrub charged counts must match.
The test checks that the old linked receipt is no longer readable,
the publication epoch did not roll back and every input module is
still current. The positive control also checks exact accounting and
epoch preservation on the deliberately refused missing-provider link.
No receipt, raw storage token, or capability bypass is introduced.

This is a test-lifecycle correction using the existing tested
publication-discard operation and worker, not a production allocator,
kernel, instruction, linker, compiler or Unicode runtime change.
All policy profile bytes and defaults are unchanged. The test-only
storage diagnostic exposes only four numerical counters, not an
account token or refund operation.

The full gate still selects all 12 cases through each producer.
Historical measured charges supply a bounded planning estimate:

| Item | Bytes |
| --- | ---: |
| Retained after four library modules | 219,353,088 |
| Largest observed incremental app-module charge | 11,485,184 |
| Largest observed retained linked-result charge | 11,378,688 |
| Projected full 12-case peak with exact link reclamation | 368,553,984 |
| Selected retained allowance | 402,653,184 |
| Projected retained headroom | 34,099,200 |
| Largest observed preflight transient reservation | 146,988,157 |
| Conservative projected combined charge | 515,542,141 |
| Selected owner allowance | 536,870,912 |

These are observations and a planning estimate, not hard-coded limits,
new resource reservations or guarantees for arbitrary overrides; the
actual gate checks current accounting and must refuse on a genuine
selected-policy shortage. The original C4 operation already has an
independent exact release/current-receipt/stale-token unit test. No
production Rust or compiler source is edited.

The corrected native selection passed all 68 checks (65 prior checks plus
three repair evidence/selection checks). See the [native log](UCHAR_STORAGE_REPAIR_NATIVE.log)
and [native verification](UCHAR_STORAGE_REPAIR_NATIVE_VERIFICATION.json).
This does not establish the corrected Rust test execution.

## Focused laptop continuation

    bash scripts/check-anka110-uchar-runtime.sh --abi2-continuation

The continuation performs the exact compiler fixed point again because
the original test did not persist a reusable authorized producer.
It compiles the four actual separate library modules in a fresh
ABI-2 service, reruns the admitted positive control, and executes
the four outstanding fault cases: readonly-state, one-past-input,
overlap-encode, short-state. All five completed links must be reclaimed
with exact quota restoration and preserved input authority. It does
not rerun the previously passed Stage-3 cases or the seven earlier
ABI-2 fault cases. The runner checks the earlier supplied log and
the production/witness source identities before selecting this
continuation, records the five results and reclamations independently,
and does not mark full runtime readiness from a partial selection.

The original aggregate failure remains recorded. The developer's
corrected laptop continuation passed on 2026-12-24 with all five
expected outcomes and exact storage restoration (47,312,896 retained
bytes reclaimed cumulatively). See the [continuation receipt](UCHAR_LAPTOP_CONTINUATION_VERIFICATION.json)
and [combined acceptance](UCHAR_ACCEPTANCE.md). No Rust compile or tests
were run remotely. No full regression was rerun for this isolated
test-harness correction under the change-impact methodology.
