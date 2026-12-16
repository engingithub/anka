# TC140: six regression failures and acceptance runtime

**Runner follow-up:** the macOS empty-array failure is corrected in
[the Bash compatibility patch](STATIC_STORAGE_RUNNER_BASH_FIX.md). Apply it after
this packet. The Rust checks had not started when that runner failure occurred.
**Subsequent laptop acceptance:** [all eight exact Rust tests pass](STATIC_STORAGE_REGRESSION_ACCEPTANCE.md),
closing all six previous failures. The unrun status below describes the original
patch delivery; the acceptance record supersedes it.

Checkpoint: 2026-12-15. This correction is based on the supplied
`Archive(20261216-051612).zip` and complete
`test-output-anka110-static-storage-linker-memory-fix.txt.zip`.
[Source identities and measured results](STATIC_STORAGE_REGRESSION_FIX.json)
identify both inputs. No repository commit ID is inferred from an archive.

## What passed, and why the run was long

The ABI-2 service test **passed in 3,547.45 seconds (59 minutes 7 seconds)**.
It established the exact CC2 fixed point, then exercised the 21 contract cases
and four access controls. The source constructs a fresh `RebuildService` inside
each case. Each construction recompiles and links the entire protected producer:
25 builds of the same 157,396-byte source, producing the same 1,922,536-byte AOM.

The 25 producer compilation phases alone sum to **2,360.804 seconds**. Across
the ABI-2 selection, logged linking phases sum to **899.755 seconds**, including
fixed-point and application links. These phase totals are diagnostic, not an
exclusive wall-time accounting: nested phases and framework overhead prevent
summing them into a precise decomposition. Case labels and completed phases show
forward progress; this was repeated construction, not a stuck application.

The following ordinary library sweep took **2,339.93 seconds (39 minutes)**:
**2,453 passed, six failed, 40 ignored**. Including the build and focused checks,
the eight watchdog commands total 5,949.192 seconds, about 99 minutes; native
preflight time is additional. The seven memory, two storage, 85 consumer,
13 loader and 23 publication checks all passed separately. Counts overlap the
ordinary suite and must not be added as unique tests. The latest log does not
contain a separate `tc140_static_storage_stage3_guest` acceptance summary.

## Corrections

All Rust edits are inside existing `#[cfg(test)]` modules. Compiler sources,
linker execution, validators, resource policy, ISA and the accepted ABI-2 test
are unchanged by this patch.

| Failing test | Cause and correction |
|---|---|
| `publication_binds_exact_source_profile_and_fresh_read_only_object` | `tiny_aom()` used compact four-byte instructions and no function symbol. Current protected admission requires instruction/NOP slots and a symbol for each frame. Build the valid module with the existing helper and validate it before use. Derive the expected length from the artifact. |
| `failed_attempts_preserve_prior_artifact_and_receipt` | Same invalid admitted control. Repair it and derive hostile mutation offsets from its actual header. Retain malformed geometry, partial-grant, wrong-version and corrupted-padding rejection plus exact prior-receipt preservation. |
| `publication_allocation_failure_and_epoch_exhaustion_are_atomic` | The invalid fixture failed metadata validation before reaching deliberate placement exhaustion. The valid fixture now reaches the intended failure boundary; placement and epoch failure assertions remain. |
| `p108_module_publication_keeps_admission_roles_separate` | Same fixture, plus a later obsolete assumption that a closed module must have invalid relocatable syntax. Explicit publication roles distinguish admission. Test that a closed receipt cannot be frozen, explicit relocatable publication can, a mixed-role set cannot, and module publication cannot claim `LinkedImage`. |
| `p108_module_publication_runner_rejects_modified_request_controls` | Offset 128 is the current mutable remaining-work word, not an immutable descriptor. Admit an ordinary status-17 reply with a valid counter, then independently mutate actual request/policy/reserved/descriptor/name words and require `LinkerStateChanged`. |
| `extended_ccb_capacity_rejection_never_patches_unemitted_slots` | The old assertion treated control address 0x20000 as a code-size ceiling. Code now maps after that page. Check the selected `bootstrap_output_bytes` allowance, exact returned extent and absence of literals. Preserve the deliberate old-arena compiler rejection. |

The shared fixture still uses the supported AOM v1/manifest v2 subset for a
scalar function without static data. It is not a compatibility fallback.
No production check is relaxed and no resource limit is increased.

## Focused continuation

Apply only these changed files over the supplied current source, preserving the
existing Cargo build cache:

```sh
unzip -o "$HOME/Downloads/anka110-static-storage-regression-fix.zip" \
  -d /Users/enginatik/git/cee/anka &&
cd /Users/enginatik/git/cee/anka &&
touch src/lib.rs &&
bash scripts/check-anka110-static-storage-runtime.sh --regression-fixes-only
```

This tests the continuation, checks the watchdog, performs an incremental Rust
build, and runs eight exact tests: the six failures and the two other consumers
of `tiny_aom()`. Independent failures are collected before returning a nonzero
status. A zero exit with zero tests, wrong test name, ignored test or missing log
cannot count as a pass. Logs are under
`target/static-storage-acceptance/regression-fixes/`.

To run those eight checks followed by the ordinary library suite in one command,
select `--resume-regressions` instead. The long sweep starts only if the focused
checks pass. Both selectors skip unchanged native compiler preflight and the
already-passed ABI-2 test. The full suite still has its existing cost; this patch
does not claim a runtime speedup. `--rust` now runs these focused checks before
its expensive guest suites. Preserve `CARGO_TARGET_DIR` if a different cache is
already selected. ZIP member timestamps are current; `touch` also avoids stale
crate fingerprints without discarding dependencies.

## Verification and next improvement

Executed here: **seven Python continuation tests and 14 existing watchdog tests
passed**, plus shell/Python syntax checks. The continuation tests exercise exact
selection, all-case failure collection, stale-log refusal, skipping the long
prefix, and preventing a full sweep after a failed focused check. They use test
doubles for Cargo and do not represent Rust execution. Rust builds/tests remain
on the laptop. The eight corrected Rust checks and a clean ordinary-suite run
are still pending. The unchanged Kleis packet was not rerun for test-only edits.

Future harness work should examine the existing producer-construction APIs for
reuse of one immutable producer artifact, bound to exact compiler source, tools,
configuration and fixed-point lineage. Each case must retain a fresh realm,
independent accounting, publication/authority checks, instance isolation and
cleanup. Cache source/configuration changes must invalidate reuse. This patch
introduces no caching path and does not invalidate the successful ABI-2 evidence.
The immediate lesson is to run current-format shared fixtures and focused
regressions before asking for another expensive acceptance prefix.
