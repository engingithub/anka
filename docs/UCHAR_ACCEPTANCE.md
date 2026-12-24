# TC154 — selected C32 runtime acceptance

2026-12-24. TC154's selected native C32 interface is accepted through
both AnkaCC paths, using the developer-reported original guest run and
the focused corrected continuation. The original aggregate failure is
retained as evidence; it is not relabeled as a pass.

## Formal, native and protected guest evidence

| Evidence | Result |
| --- | --- |
| TC154 Kleis | 342 positive and 342 explicitly disproved hostile witnesses; 11 supporting tests |
| Unchanged TC142 Kleis recheck | 311 positive and 311 explicitly disproved hostile witnesses |
| Native diagnostics after test-only correction | 68 checks passed |
| Laptop storage preflight | Passed in both selections |
| Exact compiler fixed point | Passed twice; 780,504-byte AOM / 509,056-byte linked image |
| Stage-3 original run | Positive exit 42; all 11 negative fixtures produced ProtectionFault |
| ABI-2 original run | Positive exit 42; first 7 negative fixtures produced ProtectionFault |
| ABI-2 corrected continuation | Positive exit 42; remaining 4 negative fixtures produced ProtectionFault; all 5 linked publications reclaimed exactly |
| Ordinary full Rust regression | Not rerun for TC154; BA155 remains the previous broad integration checkpoint |

The [original record](UCHAR_LAPTOP_PARTIAL_VERIFICATION.json) and
[log](UCHAR_LAPTOP_PARTIAL.log) show that the first guest selection
stopped on a legitimate retained-publication quota refusal, not a codec
failure. [The correction](UCHAR_STORAGE_REPAIR.md) changes the test
lifecycle only. The developer ran the corrected selection:

    bash scripts/check-anka110-uchar-runtime.sh --abi2-continuation

The [continuation log](UCHAR_LAPTOP_CONTINUATION.log) and
[verification](UCHAR_LAPTOP_CONTINUATION_VERIFICATION.json) record its
successful exit (watchdog 0, 916.016 seconds; test 915.98 seconds).
All 2,048 exact source identities in the corrected native verification
match the supplied source archive. The archive also contains the
unchanged Hardware Interface Completeness documentation agreed separately.

## Exact storage restoration

| ABI-2 case | Result | Retained bytes reclaimed |
| --- | --- | ---: |
| C32 conversion probe | Exited(42) | 11,378,688 |
| readonly-state | ProtectionFault | 8,982,528 |
| one-past-input | ProtectionFault | 8,998,912 |
| overlap-encode | ProtectionFault | 8,974,336 |
| short-state | ProtectionFault | 8,978,432 |
| **Total** | **5/5** | **47,312,896** |

The reported before-link and after-cleanup charged owner, retained,
transient and global counters match exactly in all five cases; the
test also checks stale linked-receipt rejection, preservation of the
publication epoch and all input receipts, and exact accounting of the
refused missing-provider link. The highest observed linked retained
charge in this continuation was 284,323,840 bytes, leaving
118,329,344 bytes under the selected 402,653,184-byte allowance.
These are measured continuation values, not an assertion of the
peak of a full 12-case rerun or new policy limits.

Cumulative acceptance covers both positive paths and all 22 negative
path/case combinations. The corrected cleanup was exercised on five
cases, not on all twelve ABI-2 cases in one run. No production
compiler/ISA/codec/kernel change was made by the correction. Resource
policies and overrides remain configurable. No Rust compile or tests
were run remotely. Under the change-impact methodology, the focused
evidence closes this isolated interface task; no full regression is
required solely for this correction.

## Next nano blocker

The [pinned audit](UCHAR_DEPENDENCY_AUDIT.md) remains the latest
dependency-build diagnostic for the unchanged production sources:
26 units emit matching AOMs, preserving the previous 25. GNU regex
now reaches PP136 workspace refusal (status 14, lib/regcomp.c:1112),
with 33,554,376 of 33,554,432 workspace bytes used at peak. Investigate
workspace use and the configurable policy before selecting any
further diagnostic profile. This does not establish a language
blocker beyond the refusal. GNU replacement semantics, complete
regex/gettext/libiconv/curses builds and interactive nano remain
unaccepted. Native NLS/UTF-8 selection is preserved.
