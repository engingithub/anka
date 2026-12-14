# Anka64 structures: audit checkpoint

**Historical checkpoint, superseded:** the failures and unverified guest status
below describe the paused December 12 audit. The subsequent correction passed
full laptop acceptance and merged; see
[final results](STRUCTURES_WORK_STATUS.md#final-laptop-acceptance).
TC137 later replaced protected request profile 2 with profile 3/1,152 bytes.
Use the [current documentation audit](STATUS_AUDIT_2026-12-13.md) for present status.

Recorded 2026-12-12. This records a source audit paused at the user's request.
It is not a completed correctness review or runtime acceptance. No Rust or C
changes were made during the audit. The subsequent instruction authorizes Kleis
work on the integration gaps; it does not establish that the runtime works.

## Position at this historical checkpoint

TC135 structures are implemented in source, with native compiler checks and
focused Rust checks passing. Five workspace loader tests failed. A correction
was delivered, but no result from its laptop rerun has been supplied. Both real
structures guest paths remain unverified. The feature is not ready to merge.

The existing implementation extends C3.3–C3.5: local/nested structures, fixed
arrays, member access/addressing, sizeof, positional/designated initialization,
typed shallow assignment and bounded member pointers. Aggregate arguments and
returns by value, unions, bit-fields and global/static aggregates remain deferred
in the current delivery. This scope must not silently grow during debugging.

## Exact baseline and evidence

The audited checkout is the uploaded source plus the delivered request-profile
correction. Its files match that correction archive. The user's application of
the correction and latest local branch state have not been reconfirmed.

| Artifact | SHA-256 |
|---|---|
| Archive(20261212-084325).zip | `8041e725e3c7b4080943b32d22f7da944d8703df23b75eef4cc9b9cafc2dcdfd` |
| test-output-strings-runtime-9.txt.zip | `aee116e4532b11f3c721cc274be73c5dd7f986fe4d01daaf748ac702b955a71a` |
| anka110-structures-request-profile-fix.zip | `7860ceec8d3493240a4db6ffd51cae277775a7380a7805e583123eaf52bc5707` |

The test archive's name mentions strings, but its contents include this
structures run. Observed results: 146 native tests and 14 watchdog tests passed;
Rust compiled; TC135 10 passed/2 ignored, core 86, scoped pointers 103, heap 160,
pointer frames 11 and bootstrap tables 2 passed. These filters overlap and must
not be added as a unique total. Loader: 8 passed, 5 failed. Remaining adapter and
guest suites were not reached. Earlier formal evidence: 167 positive/167 hostile
witnesses and 52 gate-runner tests, confirmed by the user.

The nine focused native structures tests were rerun successfully when packaging
the request correction. No Rust builds/tests were run here; they remain on the
user's laptop. No tests were executed during this read-only audit.

## Path examined

| Stage | Main source and observation |
|---|---|
| Policy | `config/structures.conf`, `src/anka64/structures.rs`: object/frame/array/shape/nesting limits, tracking/scratch budgets and compiler stack selection. |
| Bootstrap | `dev_compiler/bootstrap_tables.rs`, `guest_compiler/canonical_source.rs`, Stage-3 `btinit`/`qsdir`: version-2 tables and configured named-local storage reach extended CC_B and Stage-3. |
| Lowering | Both `ankacc2_stage3.c` and `ankacc2_abi2.c`: `qsgdecl`, `qsginit`, `qsgdesc`, `qsgcopy`, `qsgview`, `qsgscale`, frame and canonical type metadata. |
| Request transport | `os/compiler_retry/loader.rs`, `fabric/heap/initialization/compiler_loader.rs`: profile-2 request, immutable directory, policy extension and protected self-reference. |
| Linking/admission | `compiler_adapter/producer.rs`, `ankald.rs`, `pointer_frames.rs`, compiler admission and publication profiles: existing image, metadata, stack and registry checks still apply. |
| Execution | `os/structures.rs`, `core/structures.rs`, `fabric/structures.rs`, `fabric/heap/structures.rs`: syscall 33 registers roots, derives views, zero-initializes leaves and copies typed values. |
| Lifetime/cleanup | `scoped_pointers.rs`, heap pointer checks, write barriers and `retire_pointer_frame`: bounds stay in protected metadata, writes mark initialization, frame retirement prunes tracked roots. |
| Acceptance | Native structures tests, core structures tests, `structure_probe.c`, Stage-3 cases and ABI-2 service cases; runtime script and supplied log. |

## Confirmed failures and delivered corrections

1. Bootstrap required 33 named slots while an old path allowed 32. The correction
   routes the selected base/count through extended CC_B. The laptop's actual
   CC_B 32/33/64-local check passed.
2. The loader emitted 1,088 bytes while Fabric accepted only 768/1,024. The
   correction shares the new size constant, decodes exactly the 256-byte
   directory, checks the selected five policy words and reserved tail, and
   preserves length checks before publication. Its Rust rerun is pending.

Neither failure is repaired by increasing heap quotas or timeouts.

## Additional audit findings requiring closure

These are source observations, not newly reproduced runtime failures.

- **Configuration has downstream ceilings.** The structures policy does not
  select every operational limit. Bootstrap defaults include 128 functions,
  1,024 fixups and 256/2,048/1,024 structure/field/named-local entries. Per-frame
  metadata admits 4,096 locals; core execution uses a fixed 128-frame/return-depth
  guard and different application/compiler live-local allowances. Classify each
  bound and prove that any supported override reaches all enforcing layers.
- **Constructor budget propagation needs review.** `BootstrapTables::new`
  receives `byte_limit`, but the value is not retained. `with_structures` checks
  the expanded reservation against `TABLE_LIMIT`. Determine whether this is
  intentional budget replacement or an omitted caller-budget constraint.
- **Publication profiles differ.** Stage-3 `compiler_adapter::profile_bytes`
  includes structures geometry and stack/table selection. ABI-2
  `publication_profile` remains `[2,2,0]`. The request contains the selected
  policy, but exact receipt binding of that policy still needs to be traced.
  No authority bypass has been demonstrated by this observation.
- **Scratch accounting needs a complete peak calculation.** Aggregate copy
  accounts for staged payload/tags and a replacement sparse pointer map. The
  descriptor bytes and decoded leaf vector are already allocated by the caller;
  they are not included in that copy formula. The entire sparse map is cloned,
  so cost also depends on unrelated retained pointer cells. Establish the full
  simultaneous reservation and its owner before claiming complete accounting.
- **Host tracking is a separate budget.** Initialization vectors and copy
  scratch are bounded host allocations, not guest heap payload charges. That
  distinction is documented but must match the intended resource contract.
- **Compiler frame allowance and actual application stack differ.** Default
  frame policy is 131,056 bytes; the application child stack defaults to 16 KiB.
  Both may be legitimate independently, but accepted compilation alone cannot
  prove executable stack headroom. Nested live frames need explicit coverage.
- **Acceptance coverage is incomplete.** Larger layouts and counts have native
  coverage; the real guest cases are small. Nested/concurrent resource peaks,
  selected-policy propagation and failure cleanup need targeted checks. ABI-2
  cases use groups of four and rebuild the protected producer for each realm;
  the cost/retention tradeoff should be measured before changing that strategy.
- **Documentation has stale body text.** Updated status notices coexist with
  older statements that Rust compilation has never run. Reconcile the body with
  the exact evidence table when acceptance status changes.

## Proposed next work, not performed by this checkpoint

1. Extend the existing Kleis contracts with concrete request-profile agreement,
   end-to-end selected policy, preserved caller budgets and complete peak
   reservations. Keep existing semantic proofs; use small independent pairs.
2. Map those obligations to each Rust/C consumer, distinguishing an intended
   bound from a defect. Make no quota or timeout changes merely to pass a gate.
3. After authorization for runtime changes, make bounded corrections and test
   the cheap configuration/publication boundaries before self-hosting.
4. Validate the delivered loader fix and remaining adapter checks, then both
   real guest paths. Preserve TC134 and C3.3–C3.5 regressions and the full release
   suite before merge. Do not replace guest evidence with native diagnostics.

The important lesson is to trace the complete contract before patching a local
failure. The user should not have to discover another omitted consumer on every
long laptop run.
