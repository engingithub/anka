# TH141: select the service storage profile before bootstrap

**Follow-up:** [laptop acceptance](TARGET_HEADERS_ACCEPTANCE.md) passes the corrected
build, 37 focused tests and ABI-2 continuation. Full ordinary regression also
passes on 2026-12-17: 2,468 passed, zero failed, 42 ignored. The correction history
below describes the earlier failure.

Correction originally prepared 2026-12-16 before its laptop verification. Rust tests run
on the developer's laptop; no Rust build or test was run in delivery.

The next laptop build exposed four errors in the added checks. Apply the
[storage-check build correction](TARGET_HEADERS_STORAGE_BUILD_FIX.md) before
retrying the continuation. The storage-profile selection described here is
retained; the correction keeps account access inside the OS service.

## What the supplied laptop run establishes

The source archive matches the previous build correction. The Rust build now
succeeds. Focused TH141 checks pass 3 tests; preprocessing-storage checks pass 9;
service checks pass 6. Three separately ignored guest tests are not included in
those 18 passes.

The combined guest test reaches all of the following before its failure:

- Exact fixed point: CC2_1 and CC2_2 have 764936 code/backing bytes, entry 445832.
- Three positive and three hostile `#line` cases, with retained source maps.
- Stage-3 compilation/linking of the exact three modules, followed by two
  independent launches returning 42 (including fresh errno storage).
- Prepared ABI-2 producer construction: 1770464 image bytes, 1193216 code bytes,
  entry 0, in 126.271101 seconds.

The first ABI-2 submission then fails **before preprocessing starts**. Overall
Rust elapsed time is 469.27 seconds. This is a storage-admission refusal, not a
compiler loop, protection fault or failed fixed point.

| Quantity at refusal | Bytes | MiB |
|---|---:|---:|
| Custodian total ceiling | 268435456 | 256 |
| Live retained custody | 127348736 | 121.44921875 |
| Requested transient reservation | 145546551 | 138.80400753 |
| Page-rounded transient reservation | 145547264 | 138.8046875 |
| Combined rounded owner usage | 272896000 | 260.25390625 |
| Shortfall | 4460544 | 4.25390625 |

The transient class still has 268435456 bytes available and the global ledger
has 298449696 bytes available. The shared owner total is the rejecting bound.
Temporary storage is refunded after the operation. This is simultaneous charged
capacity, not cumulative allocation traffic or host RSS.

## Correction

`RebuildService::new` and `new_with_prepared_producer` now use one selection
routine before allocating the realm or building a producer. It reads
`ANKA_COMPILER_STORAGE_CONFIG`, derives the registry global ceiling from that
profile and validates consistency. The runner explicitly selects the existing
`config/compiler-storage-large.conf`:

| Policy | Selected ceiling |
|---|---:|
| Compiler owner | 256 MiB |
| Custodian owner total | 512 MiB |
| Custodian retained class | 384 MiB |
| Custodian transient class | 256 MiB |
| Global ledger | 1 GiB |

The quota implementation, accounting formulas, source-map budgets, physical
memory profile and checked-in storage-profile values are unchanged. The large
profile already existed; the reuse constructor had selected the default.
The extra capacity is accounted allowance, not an eager allocation of 1 GiB.

Without an environment selection, the original default remains. Explicit
`new_with_storage` profiles still take precedence. Explicit registry/resource
constructors retain their typed selection semantics. The CLI's
`--storage-profile FILE` also takes precedence over the environment. Bad/empty
paths, malformed files, and a conflicting `ANKA_SERVICE_REGISTRY_BYTES` override
fail rather than falling back or silently enlarging a live account. Existing
instances retain their selected profile; cleanup checks compare against that
pinned profile, not a newly read environment value.

The adjacent TC126 tiny-owner test now expects TH141's earlier, descriptive
RAM/provenance admission rejection. It still requires rejection. The separate
real-ledger tests retain exact owner/class/global denial coverage. The older
TC127/TC133 positive service fixtures also honor the selected profile; their
cases and fresh-realm partitions are unchanged. Explicit default/tiny quota
denial controls remain intact.

## Early checks and remaining path

New Rust checks cover the observed 256 MiB refusal, exact page-rounded boundary,
one-page-too-small refusal, explicitly larger profile, unchanged state on denial,
refunds and duplicate-refund rejection. Selection tests cover the default,
explicit file, bad path/file and actual realm owner/class/global limits.

Before the expensive guest lineage, the continuation creates a normal empty
service realm under current policies and reserves the recorded extra resident
custody (53948416 bytes beyond the original 73400320-byte boot charge). It quotes
all three current source bundles through the real preprocessing accounting
function, using the architectural 1 MiB maximum preprocessor image size until
that image exists. Each temporary reservation is released and counters checked.

That measured resident component is a **historical regression floor**, not a new
resource limit or a proof of all future peaks. Current selected RAM and
preprocessing geometry are used. Runtime admission remains authoritative for
actual tools, publications, jobs and concurrent usage. The integration prints
live ledger usage before each module so growth is visible.

The later stages were also inspected: preprocessing ingress briefly overlaps
its temporary reservation with charged source/map custody; publication retains
exact snapshots; capture, linking and application execution have their own
charged reservations/refunds. These checks were not removed. The existing large
profile provides substantial headroom above the observed failure, but their
complete current ABI-2 execution remains for the laptop run. The denied-header
case now requires `Preprocess(PreprocessorRejected(2))`, so a quota failure cannot
masquerade as the intended authorization rejection.

## Verification and continuation

Executed in delivery: **19 native header/line checks and 4 runner checks pass**;
compiler-job integration anchors pass; Bash syntax, Python 3.9 syntax and diff
whitespace checks pass. Runner checks verify all mode selections, explicit/empty
storage-path propagation, and that a failed fast check prevents guest execution.
No complete native, Rust or guest suite is claimed for this correction.

After extracting this correction over the matching source:

```sh
cd /Users/enginatik/git/cee/anka &&
touch src/lib.rs &&
python3 scripts/test_anka110_target_headers_runner.py &&
bash scripts/check-anka110-target-headers-runtime.sh --abi2-only
```

This compiles all Rust tests first, then runs `th141_`, `c2_preprocess_storage_`,
`c5_service_` and non-ignored `tc126_` checks before the exact ignored ABI-2
continuation. It skips the already-passed line-control/Stage-3 probes and the
native sweep. It must recreate the validated fixed-point witness in the new
process; no prior log or unvalidated on-disk artifact is treated as that witness.
The continuation label explicitly says Stage-3 was not rerun.

Logs are in `target/target-headers-acceptance/`, with the new guest result in
`abi2-continuation.log`. If it passes, run the separately selected full regression:

```sh
bash scripts/check-anka110-target-headers-runtime.sh --full-regression
```

`--rust` still runs complete native, focused and combined guest acceptance.
`--guest-only` runs the combined guest test. To choose another storage file:

```sh
ANKA_COMPILER_STORAGE_CONFIG=/absolute/path/storage.conf \
  bash scripts/check-anka110-target-headers-runtime.sh --abi2-only
```

[Supplied failure log](TARGET_HEADERS_STORAGE_FAILURE.log) and
[source/check identities](TARGET_HEADERS_STORAGE_FIX.json) accompany this patch.
