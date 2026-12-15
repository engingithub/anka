# TC139: output-scratch exhaustion must request a retry

Correction checkpoint: **2026-12-15**. The supplied laptop run passed the TC139
guest suites. Its sole full-library failure was in P107's deliberate small-output
publication test. The correction passed **260 native checks in 19 suites**.
At that checkpoint Rust builds/tests remained to be run on the laptop.
The subsequent supplied continuation passed this stopping point and reached an
[obsolete array-rejection assertion](NANO_ADAPTERS_ARRAY_FIX.md) later in P107.
The output-retry implementation is unchanged by that fixture-only correction;
The final P107 continuation now passes in **510.11 s**, explicitly confirming
three output retries, cleanup, stale-token rejection and publication. See the
[final acceptance record](NANO_ADAPTERS_ACCEPTANCE.md) for source/log identity.

## Evidence from the supplied run

| Laptop check before this correction | Result |
|---|---|
| Rust build | Passed |
| Focused TC139 / interfaces / directories | 10 / 18 / 13 passed |
| Focused linker / loader / publication | 27 / 13 / 23 passed |
| TC139 Stage-3 guest suite | Passed, 279.41 s |
| TC139 real ABI-2 service suite | Passed, 1527.63 s |
| Exact fixed point | CC2_1 = CC2_2, code/backing 670792, entry 440144 |
| Full release library | 2,438 passed, 1 failed, 38 ignored, 1920.32 s |

The failing test was
`anka64::userspace_rebuild::tests::p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address`.
At `producer_publication_tests.rs:170`, the concurrent A/B fixture received
`RepresentationRejected { cursor: 162, diagnostic: 8 }` where A must request
output growth. [Retained laptop excerpts](NANO_ADAPTERS_LAPTOP_ACCEPTANCE.log)
include the exact failure and successful test summaries. The [correction record](NANO_ADAPTERS_OUTPUT_RETRY_FIX.json)
pins the supplied source/log archives and corrected implementation hashes.

## Cause and correction

The native adapter reproduced the same cursor and diagnostic from the exact
506-byte source produced by PP136 from the Rust fixture. At failure, emitted
output occupied 1,896 bytes and the scratch frontier was 1,904 in a 4,096-byte
arena. A 24-byte scratch allocation plus its eight-byte emission gap could not
fit. `qtalloc` used error 8, which the current ABI-2 protocol correctly decodes
as terminal representation rejection. The request was therefore stopped before
the existing retry mechanism could run.

The ABI-2 compiler now uses one checked output-capacity calculation for emission,
local descriptors, general scratch, character temporaries, string literals and
aggregate-copy descriptors:

```
minimum = emitted_bytes + live_tail_bytes + failed_reservation_bytes
live_tail_bytes = selected_capacity - scratch_frontier
```

Every addition and the frontier ordering are checked. A valid shortage returns
`NeedCapacity` for the compiler-output role, with a minimum greater than the
current capacity and zero published bytes. Invalid geometry or overflow remains
a terminal refusal; the first error is preserved. Source errors, type-table
limits and descriptor representation limits retain their distinct diagnostics.
A capacity hint covers the failed reservation; later serialization may require
another authorized retry.

The configuration, quotas, eight-retry policy and intentional 4 KiB initial
test capacity are unchanged. The existing coordinator still authorizes growth,
charges work, releases the old owner, rejects stale tokens and seals publication
evidence. Stage-3 source, Rust code, the ISA/fabric and directory/file operations
are unchanged by this correction. No new Kleis contract is needed for this error
classification repair; the existing retry/protection obligations remain in force.

## Native verification

`scripts/test_anka110_compiler_output_retry.py` reads the real Rust publication
fixtures and runs their actual PP136 preprocessing and ABI-2 compiler source.
The large-source sequence is:

| Selected output bytes | Reply | Minimum bytes |
|---|---|---|
| 4096 | Need output capacity, cursor 162 | 4120 |
| 8192 | Need output capacity, cursor 254 | 8200 |
| 16384 | Need output capacity, cursor 440 | 16392 |
| 32768 | Success, exact 13,968-byte AOM | — |

The result equals both the native Stage-3 reference and the same ABI-2 compilation
with 65,536 bytes. The companion B/D source is byte-identical at 65,536 and
131,072 bytes. The later P107 65-function fixture still fits its selected arena.
Tests also cover each tail allocator at exact fit and one word short, a variable
6,000-byte string reservation, overflow, corrupt geometry, first-error retention,
terminal source/type refusal and untouched bytes beyond the selected output.

The [complete native gate log](NANO_ADAPTERS_OUTPUT_RETRY_NATIVE.log) records
260 passing tests in 19 suites, including both compiler paths, exact producer
construction bounds, the full TC139 fixtures and the earlier compiler regressions.
These native results do not establish guest concurrency, cleanup or execution.
The successful laptop guest results above belong to the supplied revision;
they are not silently relabelled as runs of this correction.

## Reproduce the accepted continuation

```sh
bash scripts/check-anka110-nano-adapters-runtime.sh --p107-only
```

This runs native preflight, the existing watchdog checks, Rust test compilation
and the complete P107 witness, including its exact fixed point and real protected
producer. It retains the same selected policies and writes
`target/nano-adapters-acceptance/p107.log`. The already-passed 26-minute TC139
ABI-2 suite is not repeated by this continuation. To perform a later complete
release-library sweep, use `--regressions-only`; `--rust` selects the full gate.

## Lesson retained

A test saying only “nonzero error and no output” misses the difference between
recoverable exhaustion and a terminal refusal. Resource tests must assert the
specific reply category, role, required size and eventual retry success. Check
all allocators sharing an arena, including scratch, and all remaining scenarios
in the interrupted test before asking for another long guest run. Increasing a
production default cannot repair an intentionally small-capacity retry test.
