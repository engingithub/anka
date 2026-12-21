# TC144 implementation and acceptance

2026-12-21. Main base: `1251412f5cb0dda221c3d966429eeabf4d9d75f7`.
This package implements protected function pointers, counted fixed arguments and
typed variadics in both C producers, guest linker, Rust admission/core and service
policy/publication paths. The separate arguments branch was used only as reference.
**Functional acceptance complete; ready for commit/PR.** Nano remains the current priority.

The [final acceptance record](CALLS_ACCEPTANCE.md) combines all 47 focused
prerequisites, P107, four frame-loader checks, the ordinary full regression and
the separately selected TC144 guest witness. The full suite reports **2,525 passed,
zero failed and 46 ignored in 2,916.32s**. The dedicated guest test reports
**1 passed, zero failed in 584.28s**, with the exact fixed point, Stage-3=42,
ABI-2=42 and fresh launches. Its final storage checkpoint reports zero transient
usage while retained producer/service storage remains charged.

The 47-check/P107 evidence was inspected from the uploaded log. The final full,
loader and guest results are developer-reported; retain their complete logs and
source-bound result JSON files locally. The earlier missing guest confirmation is
closed. The ordinary suite's ignored count does not omit the separate recorded
TC144 guest acceptance.

The [frame-loader correction](CALLS_FRAME_LOADER_FIX.md) delegates metadata
version checks to the canonical v7 parser and retains its existing restrictions.
The four dedicated tests pass and also execute in default test builds. This
closing update changes documentation only. Merge has not yet been reported.

## Evidence supplied

- Refined Kleis gate: 236 positive / 236 explicitly disproved hostile witnesses.
- Native C and Python acceptance: all selected checks pass, including extended-call,
  compact-emission, output bounds, subscript, static storage and union regressions.
- 34 multi-module source cases run through both actual C producers and native guest
  linker adapters. Successful fixtures also link in reversed module order. These
  include compile/link refusals and cases expected to fault only under protection.
- 52 protected-execution cases (54 exact AOM files) generated from the current
  compilers; deterministic regeneration check passes. They are committed test
  inputs, not third-party binaries or substitutes for guest compiler tests.
- Complete Stage-3, ABI-2, preprocessor and linker sources pass native preflight.
- **Rust checks run on the developer machine:** 47 focused prerequisites and P107
  are supported by the uploaded log; four optional-loader checks and the green full
  regression are developer-reported. No Rust execution was performed here. The
  separately selected TC144 guest test now also has a developer-reported pass.

[Verification manifest](CALLS_IMPLEMENTATION_VERIFICATION.json),
[native audit](CALLS_NATIVE_CURRENT.json), [native transcript](CALLS_NATIVE.log),
[resource measurements](CALLS_PREFLIGHT.json) retain scope and source identities.
December 18 audit/proof logs remain historical evidence for that input revision.

## Run on the developer machine

From the repository after applying the package:

```bash
bash scripts/check-anka110-calls-runtime.sh --rust
```

This runs native checks, fixture verification and preflight, then `cargo test
--release --lib --no-run`, 47 exact focused Rust checks, and the explicitly ignored
TC144 guest acceptance. It uses `target/calls-build` unless CARGO_TARGET_DIR is
already selected, avoiding stale Cargo outputs from older extracted packages.
The runner refreshes future-dated build inputs and the compilation root once
without changing content. This avoids stale overlay builds and repeated Cargo
compilation caused by ZIP timezone ambiguity; no manual touch is needed.

The focused checks include real Rust admission and all native-emitted cases in
fresh protected instances before the expensive compiler fixed point. Shared linker
construction occurs once for the focused execution test; individual fixture
failures are collected. The guest test preserves the existing complete-byte fixed
point, compiles/links the multi-module probe through Stage-3 and ABI-2, reuses one
validated producer with fresh jobs, runs two fresh instances per path, and checks
storage cleanup. Only then run the ordinary full regression:

```bash
bash scripts/check-anka110-calls-runtime.sh --full-regression
```

All required selections have passed. The commands in this section are retained
for reproduction; do not repeat them for the closing documentation-only overlay.

`--focused-only` runs just the build and focused checks; `--guest-only` includes
those prerequisites before dedicated guest acceptance. `--native` performs no
Rust work. A build failure stops immediately. Focused failures are collected,
then prevent every expensive continuation. Exact named test evidence is required;
zero matching tests with exit code zero cannot pass. Result JSON and logs are under `target/calls-acceptance/` and bind the
selected policies and source hashes. Full regression does not imply the ignored
fixed-point test ran; retain both result files from the same source revision.

The formal gate remains independent:

```bash
bash scripts/check-anka110-calls.sh
```

## Resource ledger

| Boundary | Selection / representation | Treatment |
| --- | --- | --- |
| Fixed and total call arguments | `call_arguments=1024` | Counted compiler storage, request transport, metadata admission and runtime layout; no separate four/eight-parameter ceiling. |
| Packet bytes | `call_packet_bytes=65536` | Checked 8/16-byte slot alignment and final 16-byte rounding; caller local and stack budgets also apply. |
| Type evidence | `call_signature_bytes=1048576` | Bounded ATY1/call evidence; no unchecked counted-record iteration. |
| Call validation | `call_validation_steps=1000000` | Selected parsing/comparison work; caches retain exact admitted contracts and current authority is rechecked. |
| Retained call state | `structures.conf` tracked_objects/tracked_bytes | Callables, cursors, cached layouts and active snapshots are charged; release and exhaustion checks included. |
| Calls/locals/stack | Selected structure policies | Existing independent call depth, compiler/application live locals, frame and stack checks retained. |
| Source/output/workspace | `compiler-run.conf` | Complete-source envelopes, simultaneous scratch/output and table reservations checked before guest work. |
| Compiler machine | `compiler-memory.conf` / `ANKA_COMPILER_MEMORY_CONFIG` | Independent physical/virtual/placement/supervisor-stack selections. Complete live objects and kernel stacks/traps checked before allocation; producer reuse binds the effective profile. |
| Service concurrency | `service_jobs` | Removed the separate hardcoded eight-slot admission ceiling; checked selected allocation remains. |
| Linker | `linker-memory.conf` | Producer profile 64 MiB physical/virtual, 56 MiB placement; application profile unchanged. |
| Protected local / PARG index | Signed 18-bit encoding | Nonnegative index <=131071; policy cannot enlarge the instruction encoding. |
| Register lanes / cell widths | Eight argument lanes / 16-byte pairs | ABI geometry, not adjustable resource allowances. |
| Bootstrap table counts and packed identities | Existing checked representation | Selected capacities must fit their encodings; no silent clamp. |

Use complete policy files through ANKA_COMPILER_RUN_CONFIG, ANKA_STRUCTURES_CONFIG,
ANKA_LINKER_MEMORY_CONFIG and the existing service/storage selectors. The runner
preserves explicit selections. Selected guest phase deadline is 1200 seconds in
`config/calls-acceptance.json`; ANKA_TC144_ACCEPTANCE_CONFIG selects another file,
and explicit ANKA_DEBUG_TIMEOUT_SECS retains precedence. Deadline, dispatch work,
stack and memory are different limits. No failure retries with a larger allowance.

## Measured preflight

| Quantity | Actual | Selected allowance / headroom |
| --- | ---: | ---: |
| ABI-2 producer source | 182,180 bytes | 262,144 including 8-byte envelope; 79,956 spare |
| ABI-2 producer AOM | 3,604,192 bytes | 8,388,608 output arena |
| Live compiler scratch | 2,589,768 bytes | Shares that output arena |
| Simultaneous output plus scratch | 6,193,960 bytes | 2,194,648 spare |
| Functions | 239 | 256; 17 spare |
| Maximum single-frame local descriptors | 1,382 | 16,384 compiler live locals; nested totals still require guest observation |
| Bootstrap tables | 307,200 bytes | 1,048,576; 741,376 spare |
| Actual producer linker placement | 14,520,320 bytes | 58,720,256 |
| Placement at selected producer ceiling | 35,655,680 bytes | 58,720,256 |

These are native construction measurements, not guest runtime/timing results. The
output arena was raised to 8 MiB because the live total exceeds the previous 4 MiB.
Preflight uses the selected service job count and service provenance geometry;
it does not assume two jobs or a fixed 16 MiB pool. Named compiler-table entries
and protected frame-local descriptors are counted in separate namespaces.
No claim is made that this predicts total guest dispatches, peak nested stack or
whole-service RSS; those are enforced and observed separately during acceptance.

## Integration corrections and remaining work

The implementation uses immutable typed call snapshots so PLOCAL/frame zeroing
cannot clobber the packet/target. Static callable cells are minted only after exact
image/type validation. The startup CALL has an explicit sealed one-use launcher
binding. Cursor/cache accounting includes retained bytes as well as counts. Native
adapters now allocate their selected output/workspace geometry rather than refusing
at an unrelated test-only ceiling; output bounds retain a separate 64-byte guard.

AOM/ATY1 versions advance to 6 and protected manifest to 7. Old fixture formats were
regenerated together. Keep the format migration in this one PR. The complete fixed
point comparator is unchanged and mandatory. The next nano work remains checked
formatting/stdio, remaining pointer operations, dependency builds, file adapters and
interactive terminal acceptance. The anka-qemu linker word-scan proposal is not
included in TC144.
