# TH141 full regression: where the time went

Recorded 2026-12-17 from the supplied laptop log. **2,468 passed, zero failed,
42 ignored; 2,714.86 seconds (45 minutes 14.86 seconds).** Watchdog exit 0 at
2,714.907 seconds. All 1,499 comparable files in `Archive(20261217-062916).zip`
matched the workspace before this documentation update. This delivery changes
no Rust, C, configuration, formal contracts or test selection.

[Transcript](TARGET_HEADERS_REGRESSION.log), [machine-readable attribution](TARGET_HEADERS_REGRESSION_TIMING.json)
and [acceptance record](TARGET_HEADERS_ACCEPTANCE.md) retain the identities and
separate this ordinary sweep from the earlier explicitly selected TH141 guests.
Trailing whitespace on 14 transcript lines is removed for the Git whitespace
check; line numbers, test results and timing tokens are unchanged. The JSON
records both original-upload and normalized-transcript SHA-256 identities.

## Recorded phase time

| Phase | Completed scopes | Seconds | Share of suite elapsed |
|---|---:|---:|---:|
| `preprocess` | 336 | 1,398.445 | 51.51% |
| `compile` | 631 | 896.813 | 33.03% |
| `link` | 428 | 260.142 | 9.58% |
| `application` | 324 | 19.180 | 0.71% |
| Other real debug scopes | 9 | 0.121 | 0.00% |
| Outside these scopes / rounding | — | 140.159 | 5.16% |

The 1,728 matched debug scopes contribute 2,574.701 seconds. The single-threaded
log contains no nested or overlapping begin/end pairs; each pair stays inside
its named Rust test. All 2,510 unique test starts and terminal results reconcile
with 2,468 passes and 42 ignores. The `timeout-regression` diagnostic is excluded:
its test deliberately sets `started` two seconds in the past
([source](../src/anka64/execution_debug.rs)); that is a successful timeout control,
not two seconds of runtime. Heartbeats repeat cumulative elapsed time and are
never summed. The producer's inclusive build timer is not added again.

These are approximate wall times rounded to milliseconds, not CPU samples.
The remaining 140.159 seconds includes untimed operations and rounding. It cannot
be labeled entirely as host overhead. The log does not contain exact start/end
timestamps for every complete test, so the following per-test totals include
only the observed debug scopes.

## Six full fixed-point constructions

Six tests independently rebuild the same current compiler lineage. Between
their bootstrap marker and CC2_2 link marker, recorded phases total
**2,061.322 seconds (34 minutes 21.322 seconds), or 75.93% of the suite**.
All six finish with CC2_1 and CC2_2 at 764936 code/backing bytes, entry 445832.
The equality assertion remains part of the passing test path; equal log sizes
alone would not establish byte equality.

| Test | Recorded fixed-point phase seconds |
|---|---:|
| `anka64::cc2_fixed_point::tests::p106_concrete_cc2_generation_chain_closes_fixed_point` | 345.856 |
| `anka64::directories_demo::tests::dr132_real_guest_tree_then_existing_cat_wc_on_resolved_file` | 343.530 |
| `anka64::file_tools::tests::ft131_real_guest_tools_binary_eof_limits_and_revocation` | 338.774 |
| `anka64::guest_files_demo::file_tools_tests::ft131_real_guest_tools_binary_eof_authority_output_and_cleanup` | 345.150 |
| `anka64::guest_files_demo::tests::gf130_real_guest_lifecycle_reopen_and_negative_boundaries` | 345.270 |
| `anka64::userspace_rebuild::tests::p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address` | 342.742 |

Within those six constructions, preprocessing contributes 1,299.013 seconds,
compilation 601.011 seconds and linking 161.298 seconds. The full suite has
only **one** protected ABI-2 producer build, reported at 126.716205 seconds.
Its compile/link time is already included in the phase table.

## Largest test phase totals

| Test | Recorded phase seconds, not complete test duration |
|---|---:|
| `anka64::userspace_rebuild::tests::p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address` | 544.313 |
| `anka64::guest_files_demo::file_tools_tests::ft131_real_guest_tools_binary_eof_authority_output_and_cleanup` | 368.379 |
| `anka64::directories_demo::tests::dr132_real_guest_tree_then_existing_cat_wc_on_resolved_file` | 362.679 |
| `anka64::guest_files_demo::tests::gf130_real_guest_lifecycle_reopen_and_negative_boundaries` | 355.213 |
| `anka64::file_tools::tests::ft131_real_guest_tools_binary_eof_limits_and_revocation` | 351.755 |
| `anka64::cc2_fixed_point::tests::p106_concrete_cc2_generation_chain_closes_fixed_point` | 345.856 |
| `anka64::dev_compiler::virtual_layout_tests::tc134_bootstrap_exhaustion_is_rejection_and_construction_capacity_fits` | 49.240 |
| `anka64::ankald_tests::tc140_linker_memory_real_producer_exceeds_former_physical_and_virtual_limits` | 31.476 |

The first six sum to 2,328.195 seconds (85.76% of suite elapsed), including their
fixed-point setup. The small guest applications are not themselves taking that
entire time. For example, the four file/directory tests each call the shared
`guest_files_demo::producer` helper, which currently constructs a new lineage
on every invocation ([helper](../src/anka64/guest_files_demo.rs)).

## Next performance work

1. Preserve this green source and full log. Investigate sharing an immutable,
   validated compiler tool set among the four file/directory cases, while each
   case still creates fresh applications, filesystem state, authority, storage
   accounts and cleanup. Keep the dedicated P106 cold fixed-point proof.
2. Preserve P107's mutation controls. It deliberately changes publication keys,
   entry geometry and compiler bytes ([source](../src/anka64/userspace_rebuild.rs)).
   Such tests need an isolated witness; mutating a globally shared witness would
   contaminate other tests. Do not remove these assertions to enable reuse.
3. Extend the existing [producer reuse design](PRODUCER_REUSE.md) only where its
   contract applies. `PreparedProducer` currently borrows one exact live lineage
   and checks its identity and effective construction policy on use. It does not
   already provide cross-test fixed-point caching. A broader reuse boundary
   needs explicit invalidation, source/tool/policy binding, bounded retention,
   fresh admission and Kleis coverage before implementation acceptance.
4. Profile the repeated PP136 preprocessing and compiler construction paths on
   the current build. These phase timers locate work but do not identify the
   Rust functions consuming it. Measure any reuse change with the same workload,
   configured limits and isolation controls before claiming a speedup.

This is an analysis and future-work record. No cache, JIT, test removal, timeout
increase or optimized guest compiler is introduced. The existing
[host acceleration plan](HOST_EXECUTION_ACCELERATION.md) still applies. Host
wall time does not predict FPGA cycles, and native compiler optimization remains
subject to the [post-nano fixed-point requirements](NATIVE_COMPILER_OPTIMIZATION.md).
