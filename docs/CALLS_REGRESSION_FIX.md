# TC144 ordinary-regression correction

**Follow-up:** the supplied correction run passed all 46 focused Rust checks.
P107 passed the exact fixed point but stopped at its 65-function output arena.
See [the output-policy correction](CALLS_PRODUCER_OUTPUT_FIX.md) for the current
status and continuation. The measurements below describe the preceding revision.

2026-12-21. Apply this overlay to the uploaded TC144 checkout, in the same PR.
Do not discard the implementation or replace it with the separate arguments branch.

## Observed result

The supplied full-regression log ends with **2,497 passed, 21 failed and 46 ignored
in 2,529.11 seconds**. All 17 selected prerequisites passed before that suite.
The archive matches all 1,629 source hashes recorded by the preceding
compiler-memory handoff. These failures belong to that source revision.

The dedicated TC144 guest test is ignored in the ordinary suite. Preserve its
separate exact fixed-point and Stage-3/ABI-2 evidence; this full-suite log cannot
substitute for it. This correction is not yet Rust-validated or ready to merge.

## Corrections

| Boundary | Reported failures | Change |
| --- | ---: | --- |
| AOM/ATY and literal manifest fixtures | 9 | Emit current AOM v6 and manifest v7. Unknown-next and obsolete formats remain rejection tests. |
| Linked protected metadata | 5 | Expect the linker's mandatory empty 32-byte TC144 call table, including exact linked bytes and lengths. |
| Public call signatures | 2 | Accept register overflow into authenticated stack packets. Encode the full variable signature; a count without its tail still fails. |
| Compiler request profile | 3 | Check profile v5 and the selected call-policy words. Previously reserved zero slots now contain those words. |
| Publication test producer | 1 | Advance byte-store bases within the signed 18-bit displacement range, construct full-width lengths, and keep scratch beyond the serialized prefix. |
| P107 direct producer realm | 1 | Derive disjoint code/trap/stack placement from the complete image and selected policies; use the configured, accounted compiler service realm. |

The publication fixture previously failed at byte offset 131,072, before the
union/locale program could execute. Its fixed scratch offset could also overlap a
larger serialized module. The corrected stub writes every byte, uses bounded ISA
immediates, and preflights scratch against selected application output capacity.
A new protected-transport test crosses this exact immediate boundary and compares
the complete output. This stub is test infrastructure, not a compiler substitute.

P107's accepted compiler image is 3,325,432 bytes. The old stack began at physical
address 0x200000, inside that image. With the current selected 1 MiB stack and
65,536-byte code base, the code/trap reservation is 3,325,952 bytes, the stack
starts at 3,391,488, and the combined physical end is 4,440,064. Placement checks
run before image/stack writes, with checked arithmetic and page rounding.

## Resource path

| Resource | Effective source |
| --- | --- |
| Direct producer RAM and private heap | `ANKA_COMPILER_SERVICE_MEMORY_CONFIG` / `compiler-service-memory.conf`; the existing realm constructor performs accounting. |
| Custodian, compiler owner and global storage | `ANKA_COMPILER_STORAGE_CONFIG`; exact registry/global compatibility remains checked. |
| Code physical base and virtual ceiling | Producer fields in `ANKA_COMPILER_MEMORY_CONFIG`. |
| Direct producer stack | `ANKA_STRUCTURES_CONFIG` / `compiler_stack_bytes`. |
| Local/heap identity registry | Selected compiler/frame policy and existing `ANKA_COMPILER_REGISTRY_*` overrides; insufficient selections refuse. |
| Publication stub output/scratch | Selected `application_output_bytes`. |

No resource setting is silently clamped or retried. The service's retained RAM
charge remains live for the complete fixture realm lifetime. The deliberately
64-slot fixture still uses its small registry and must fail before a frame write.
The new geometry check exercises exact bounds, one-byte-short bounds, a larger
selected stack and address overflow. Immediate widths are ISA representation
constraints; chunking does not introduce a maximum payload count.

## Verification and continuation

All **33 selected Python/native C tests pass**: calls runtime (7), compact runtime
(9), compiler memory policy (8), and acceptance runner (9). See
[the native transcript](CALLS_REGRESSION_FIX_NATIVE.log) and
[verification manifest](CALLS_REGRESSION_FIX.json).

Rust compilation, all corrected Rust checks and P107 execution have **not** been
run in this workspace. The new selector builds once, collects **46** independent
focused results and runs P107 only if all pass. The focused set contains all 20
reported non-P107 failures, existing TC144 admission checks, the two new boundary
tests, and adjacent isolation/source-control checks. A failed or empty selection
cannot authorize the expensive continuation; old log files cannot count as a pass.

```bash
unzip -o "$HOME/Downloads/anka110-tc144-regression-fix.zip" \
  -d /Users/enginatik/git/cee/anka &&
cd /Users/enginatik/git/cee/anka &&
bash scripts/check-anka110-calls-runtime.sh --regression-fixes-only
```

No manual `touch` is needed: the existing runner refreshes the compilation root
and future-dated overlay inputs without changing their bytes. The new selector
preserves all explicit policy selections and records their hashes. It does not
repeat the separate ignored TC144 guest test or the full suite.

After that selector succeeds:

```bash
bash scripts/check-anka110-calls-runtime.sh --full-regression
```

Retain `target/calls-acceptance/result-regression-fixes-only.json`, its focused
logs and `regression-p107.log`, then `result-full-regression.json` and
`regressions.log`. A successful focused continuation is not full-suite acceptance.

All C producer/linker sources, binary fixtures, ISA semantics, Kleis theories and
`src/anka64/cc2_fixed_point.rs` remain byte-identical to the upload. No fixed-point
comparison, authority check, error assertion or ignored test is weakened or
removed. The only non-test Rust change exposes two existing memory-profile fields
within the crate so the direct producer fixture uses the existing configuration.
Nano remains the immediate milestone.
