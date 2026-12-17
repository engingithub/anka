# TC140 validated producer reuse and timing

Focused laptop acceptance: **2026-12-16**. The Rust build, five focused tests and
complete TC140 ABI-2 reuse test passed. Runtime fell from the historical
**3,547.45 seconds to 441.46 seconds**, with one producer build and all 25 fresh
workload realms preserved. [Acceptance and source evidence](PRODUCER_REUSE_ACCEPTANCE.md)
record the measured 8.04× ratio and its scope separately from the earlier TC140
language-feature acceptance.

## Later full regression evidence, 2026-12-17

[TH141's ordinary suite](TARGET_HEADERS_REGRESSION_TIMING.md) passes 2,468 tests
with zero failures and 42 ignored in 2,714.86 seconds. It contains six complete
fixed-point constructions and one protected producer build. This is a separate
workload from the TC140 measurement above. The existing wrapper does not cache
fixed-point construction across tests. Broader reuse is future work, subject to
exact source/policy/lineage binding and preservation of fresh realms, cold paths
and isolated mutation controls.

## What changes

`tc140_static_storage_real_service` constructs its fixed-point witness once and
builds one `PreparedProducer` through the existing guest compiler and guest
linker. All 21 source cases and four access controls then admit those immutable
bytes into independent `RebuildService` instances. No C source, compiler output,
ISA, fabric access semantics or fixed-point generation is optimized or skipped.

The ordinary `RebuildService::new`, registry/resource and storage constructors
still build cold. Existing cold-construction, concurrent service, quota,
publication and negative tests remain. TC140 and the TH141 integration opt into reuse.
The wrapper is local to the test invocation; there is no disk/global cache,
arbitrary image import, or reuse across different fixed-point witnesses.

## Validation and ownership

| Boundary | Implementation |
|---|---|
| Producer construction | Existing `producer::build`: current checked-in ABI-2 source, actual CC2 compiler, protected AOM validation and actual guest linker |
| Lineage | An immutable borrow of the original `Cc2FixedPointWitness`; a different witness reference is refused. `application_tools()` rechecks original publication keys, exact image bytes and geometry and sealed publications |
| Policies | Compare parsed compiler run/source, structures, preprocessing and producer linker-memory values. Check before/after construction, before reuse and against the newly created realm's compiler/structures selections |
| Format/source identity | Private image fields; no serialization or byte-taking constructor. Source, tool and format code are pinned by the running executable and borrowed witness |
| Fresh admission | Existing `configure_compiler_admission_with_trace` independently validates metadata, charges the full reservation, copies/seals code and creates private slots |
| Jobs and publications | Fresh kernel/fabric, custodian/account, input arena, jobs and receipts. Source/tool/profile evidence is sealed again in each realm |
| Cleanup | Existing job retirement and per-case cleanup checks. Completed publications remain charged until that whole realm is dropped |

Changing a selected construction policy requires an explicit new build; a reuse
request does not silently rebuild or enlarge a budget. Configurations must stay
stable during a run, as on the existing environment-selected construction path.
The before/after checks detect changes at those boundaries; they are not a
concurrent filesystem snapshot protocol.

The prepared producer owns one existing-size host artifact for the invocation,
like the already retained CC2 witness. It contains no live compiler process,
guest allocation, grant, publication receipt or storage reservation. Every realm
still pays its original admission charge. There is no growing cache requiring a
new eviction policy. Registry, trace, source/output, stack, dispatch and linker
memory settings retain their existing configuration routes and validation.
TH141 subsequently makes service placement geometry configurable and adds
`ANKA_COMPILER_STORAGE_CONFIG` selection to both cold and reuse constructors.
The existing large profile is selected by the TH141 acceptance runner; profiles
are still pinned per realm and live owners cannot be enlarged. ABI widths and
the immutable producer validation/reuse contract are unchanged.

## Preserved and added checks

The TC140 test retains every original compile rejection, link rejection,
successful application, repeated launch, receipt check and access fault. It also
checks that each workload realm is distinct, starts without a publication or
job, and receives the same fresh admission charge under unchanged policy.

Every submitted module exercises a foreign-realm job handle and verifies that
rejection changes no reserved storage before continuing with the genuine handle.
Two additional simultaneous realms test isolation: destroying one's admitted
compiler makes its admission stale while the peer and immutable prepared image
remain valid. Both go through the existing cleanup helper. A changed compiler
policy is explicitly refused by the reuse guard. The shared cleanup helper now
checks its expected quota against the profile pinned in that realm instead of
copying a 256-MiB literal or re-reading mutable environment selection.

These Rust assertions passed in the supplied laptop run. All five focused tests
also passed: policy equality, independent realm charges, job-table refunds,
admission quota refusal and live-peer authority/capacity isolation. The selection
did not rerun the full library suite or separate Stage-3 guest test.

## Kleis refinement

`anka110_producer_reuse_core.kleis` specifies matching validated lineage/policy,
current authority, full per-realm admission charging with overflow-safe bounds,
foreign-handle rejection, retained charges after revocation and prohibition on
readmitting a revoked realm. It extends the existing admission and TC140
publication/lifetime contracts; it does not replace them or prove Rust code.

The positive and hostile files contain **20 matched witnesses**. The gate accepts
only complete positive success and explicit hostile disproofs. Gate wiring has
four new tests for selection, fail-closed results, witness integrity and invalid
timeouts. Total gate-runner tests: **77 passed**. The timing runner has **10
passing Python tests**; the existing continuation runner has **8 passing tests**.
Mocked timing values in those tests are not runtime measurements.

The real formal run passed 20 positives and 20 explicit hostile disproofs using
the supplied `kleis-linux-x86_64(8)` binary, SHA-256
`6f497a7d08aa0567e0dfa17a70c5b60bd40b09e9df2d31e1a1688bf370b089a3`.
The checked import uses `anka110_compiler_foundations_core.kleis`; the root supplied
to the run was the restored Kleis stdlib. An older restored binary could not
evaluate/verify the nested revocation case; that result was not accepted. The
final case states revocation's job refusal universally, without assuming an
intermediate result. The supplied laptop transcript also passes all 20 positive
and 20 hostile witnesses, plus the 10 measurement and 77 gate-runner tests;
it does not identify the laptop Kleis executable hash.

## Run and retain the measurements

From the Anka checkout:

```bash
bash scripts/check-anka110-producer-reuse.sh --rust
```

This runs the short Python and new formal gate, then a Rust `--no-run` build,
five exact focused tests, and **one complete ignored TC140 ABI-2 test**. The
existing watchdog handles build/startup, silence, phase diagnostics and cleanup.
Each test is selected by full name with `--exact`; an empty test filter is a
failure. Only this crate is marked for recompilation after ZIP extraction; the
existing Cargo dependency cache is preserved.

If the Python/formal prefix already passed unchanged, resume directly:

```bash
python3 scripts/measure-anka110-producer-reuse.py
```

Logs and `result.json` go into a new unique directory beneath
`target/producer-reuse-acceptance/`. An optional `--output-dir` must name a new
directory. Existing results are never silently reused. The JSON records source
hashes, selected configuration contents/overrides, platform, each command and
duration, and the guest's lineage, build, admission and case timing records.
Acceptance requires one producer build, all 25 workload cases/realms, both
isolation realms, consistent admission charges and an exact passing Rust result.
The source and policy fingerprints must be unchanged at the end.

Explicit environment overrides are preserved. Defaults use the same checked-in
compiler/application/structures/preprocessing/linker policies as the existing
TC140 runner. `ANKA_DEBUG_TIMEOUT_SECS` and `ANKA_PRODUCER_TIMEOUT_SECS` default
to the existing 900-second selection; watchdog controls remain configurable.
No quota or execution allowance was increased for this change.

## Timing evidence and limits

| Run | Producer builds | Runtime | Evidence |
|---|---:|---:|---|
| Accepted original TC140 ABI-2 run | 25 | 3,547.45 s | `STATIC_STORAGE_REGRESSION_FIX.json` and final TC140 acceptance |
| Accepted Stage-3 run | Separate unchanged path | 288.34 s | `STATIC_STORAGE_ACCEPTANCE.md` |
| Accepted ABI-2 reuse run | 1 | **441.46 s** | `PRODUCER_REUSE_ACCEPTANCE.md` and retained laptop transcript |

The original 25 producer compilation phases total 2,360.804 seconds. Logged
linking phases total 899.755 seconds across the selection; those diagnostic sums
are not an exclusive wall-time decomposition. The new report distinguishes total
Rust test duration from producer construction and case/admission timings. Cases
include admission, so these fields must not all be added together.

The passing run gives an **8.04× historical ratio**, reducing elapsed time by
87.56% and saving 3,105.99 seconds. It includes two extra isolation realms. This
is a comparison with the historical laptop run, not a same-session controlled
benchmark. The fixed-point lineage took 283.812353 seconds, the producer build
127.911869 seconds and the 25 cases 29.702033 seconds. Fresh admission accounts
for 0.154051 seconds within those case times. Further profiling should focus on
the remaining construction work. This change makes no JIT, QEMU, guest
optimization, FPGA cycle or RTL timing claim.
