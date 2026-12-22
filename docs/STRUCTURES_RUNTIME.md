# TC135 structures: compiler and protected runtime

> **TC135 acceptance, 2026-12-12:** the structures baseline is merged. The integration/current-request follow-up passed 157 native checks, 14 watchdog checks, 73 positive and 73 hostile integration witnesses, the full release library (2,400 passed, zero failed, 29 ignored), and all ten explicitly selected guest tests. The developer confirmed this follow-up merged into `main`. [Correction and verification](STRUCTURES_INTEGRATION_IMPLEMENTATION.md).

Implementation delivery, 2026-12-12. The developer confirmed 167 positive
witnesses and 167 explicit hostile disproofs for the original structures gate,
then 73/73 integration witnesses and 53 runner tests. Native compiler/linker
diagnostics pass. The complete Stage-3 guest suite, launcher correction, linker
work correction and ABI-2 service suite passed on the laptop. Exact evidence
and the completed follow-up acceptance are recorded in
[the final status](STRUCTURES_WORK_STATUS.md#final-laptop-acceptance).

## What extends the existing implementation

TC135 keeps C3.3–C3.5's layouts, recursive pointer declarations, workspace
directories, canonical module types and heap-member machinery. It adds local
objects, nested positional/designated initialization, typed assignment and
bounded member views. Stage-3 now uses the existing ABI-2 private type encoding
and canonical type trailer. Struct-pointer interfaces link across both profiles.
No new CPU instruction or aggregate-by-value call ABI is introduced.

Both protected compiler paths admit complete local/nested structures, fixed
arrays of structures or pointers, `.`/`->`, member addresses, structure and array
`sizeof`, shallow compatible assignment, exact self-assignment and initialization
from another compatible object. Initializers support explicit nested braces,
`.member` and literal `[index]` designators, omitted zero/null leaves and character
array literals. Array extents survive unevaluated `sizeof` operands; decay still
occurs for ordinary value expressions. Pointer scaling emits a checked multiply
and quotient consistency check, followed by one `PADD`; code size does not grow
with the structure's byte size.

TC137 subsequently adds lexical declaration scopes, inline tagged/anonymous local
structures, integer types and fixed-array parameter adjustment; see
[current declaration coverage](TYPES_INTEGERS_RUNTIME.md#implemented-behavior).
Remaining aggregate restrictions include brace elision, arbitrary constant-expression designators,
multidimensional declarators, general pointers to arrays, unions, bit-fields,
flexible/anonymous members, global/static aggregate storage or aggregate parameters
and results by value. Existing byte-array address forms retain TC134 support.
This TC135 checkpoint establishes the protected C features described here, not complete ISO C or nano acceptance; later compiler work is tracked in the [C23 roadmap](C_COMPILER_CONVERGENCE.md).

## Runtime behavior

Compiler-generated syscall 33 has four operations: register an automatic root,
derive a member view, initialize semantic leaves to zero/null, and copy typed
leaves. Layout descriptors use the existing immutable literal metadata: magic
135, object size, count, then `(offset, length, kind)` records and a final NUL.
Descriptors describe bytes and pointer cells; they grant no authority.

A member view retains the parent's slot, generation, scope and permissions and
narrows protected bounds. There is no backing allocation or registry slot per
member. The two public pointer payload words are unchanged; bounds reside only
in protected kind metadata and cannot be reconstructed from integers. Bounds are
checked by local and heap arithmetic, access, strings and file-buffer admission.
A first-member view cannot be used to free its containing heap allocation.

The Fabric authenticates the complete source and destination, rejects partial
overlap, validates every semantic leaf and existing tag, stages source bytes and
tags, and reserves bounded scratch before mutation. Commit occurs under its
exclusive borrow. Failed preflight preserves the destination and tags; successful
writes invalidate overlapping alias tags. Padding is left untouched. Exact
self-assignment is permitted after the same checks. This is emulator service
serialization, not a promise of atomic concurrent C assignment or an FPGA design.

Copying a pointer preserves its original bounds and lifetime, including stale
state. It neither clones the pointee nor revives it. Reading a pointer member
that refers to an external object preserves that external lifetime; a pointer to
a local member expires with its containing frame. TC134 byte-copy restrictions
continue to reject protected cells.

Automatic aggregate roots have bounded semantic initialization tracking. Storage
zero-fill alone does not initialize them. Explicit writes mark the affected bytes;
brace initialization first supplies omitted zero/null leaves. Typed assignment
rejects any uninitialized semantic source leaf. Retiring a frame releases its
tracking records. TC135 alone does not introduce general scalar uninitialized-read
checking or persistent initialization state for arbitrary hand-written assembly.
The later [TC138 lexical-lifetime lowering](CONTROL_FLOW_RUNTIME.md) also resets
initialization for compiler-managed block locals, including scalar and pointer
slots. Zeroed backing does not authorize reads of those tracked locals; explicit
initializers or writes establish their readable values. Outer-function scalar and
pointer declarations do not automatically receive this block-activation prologue.
[The accepted scope](CONTROL_FLOW_P107_REJECTION_SCOPE.md) distinguishes that
R1 zero-fill behavior from tracked block and aggregate initialization.

## Resource policy and representation

`ANKA_STRUCTURES_CONFIG` selects a strict `config/structures.conf` file. Invalid
explicit selections fail; there is no silent fallback or automatic budget growth.
The compiler's five geometry values travel in version 2 of BT121's 128-byte
header. The current protected ABI-2 request is TC137 profile 3 (1,152 bytes),
which also binds source/execution policy. Obsolete protected request profiles
are rejected. Bootstrap construction stages and their table-header schemas are
separate from request compatibility. The full selected policy is bound in both
coordinator publication profiles; selected-policy receipts are rechecked through
every consumer. See [TC137 transport](TYPES_INTEGERS_RUNTIME.md) and the
[historical TC135 integration details](STRUCTURES_INTEGRATION_IMPLEMENTATION.md).

| Policy key | Default | Consumer / boundary |
|---|---:|---|
| `object_bytes` | 1,048,576 | Complete compiler layouts and runtime aggregate spans; configurable above 1 MiB. TC142 admits at most `floor(INT64_MAX / (array_elements + 1)) - 15`, keeping the selected count product, prior extent and alignment nonwrapping. Physical allocation remains a separate bound. |
| `frame_bytes` | 131,056 | Complete rounded frame including its 16-byte header; constrained by the current signed instruction immediate. |
| `array_elements` | 65,536 | TC142 canonical array count; 30-bit representation ceiling, separate from selected object/storage budgets. |
| `shape_records` | 2,048 | Compiler and runtime leaf descriptors; maximum 2,729 under the existing 65,535-byte literal format. |
| `nesting` | 64 | Layout depth, initializer recursion and descriptor traversal; maximum 4,096 in the current profile. |
| `tracked_objects` | 4,096 | Simultaneously retained automatic aggregate roots. |
| `tracked_bytes` | 16,777,216 | Initialization-vector capacities plus record-vector storage; retired payload is released, retained record capacity stays charged. |
| `scratch_bytes` | 4,194,304 | Copy staging, typed leaves and conservative replacement-tag-map allowance. |
| `compiler_stack_bytes` | 1,048,576 | Actual compiler stack placement, spawn layout and ABI-2 admission; page aligned, bounded by the bootstrap's 16 MiB virtual window and available layout. |
| `call_depth` | 128 | Exclusive live/saved call and frame depth; scopes reserved from the selection. |
| `application_live_locals` | 4,096 | Simultaneous application locals, including pending entry; application registry follows the selection. |
| `compiler_live_locals` | 16,384 | Corresponding compiler allowance; direct/service registries reserve one/two allowances. |

Tracking and copy scratch are separately bounded host-emulator allocations; they
are not yet charged as guest heap payload. The sparse-map estimate is a policy
allowance, not an exact allocator RSS promise. Existing heap payload and metadata
remain in the existing accounting system. Enlarged `ScopedPointer` metadata is
charged by its existing `size_of`-based heap-shadow accounting.

The shared BT121 initializer also supplies extended CC_B with the selected
named-local base/count; native bootstrap fixtures use the same version-2 profile.
The frozen seed keeps its original symbol-table behavior.

BT121 struct/field/named-local table capacities are independent constructor
arguments to `BootstrapTables::with_structures`; defaults are 256/2,048/1,024.
ABI-2 continues to use the selected `WorkspaceDirectory` counts. They are not
silently inferred from type ordinals. Both paths retain their existing independent
source, output, function, fixup, registry and total owner budgets. The native
preflight compiles the complete Stage-3 self-source and ABI-2 producer, checks
full artifact bounds, and exercises success with larger configured layouts and
failure at exact policy boundaries.

`ANKA_APPLICATION_RUN_CONFIG` additionally accepts optional page-aligned
`virtual_limit`, `supervisor_stack_size` and `child_stack_size`. Omitting them
preserves the accepted defaults (2 MiB / 16 KiB / 16 KiB). Increasing a compiler
frame allowance does not automatically grow an application's actual stack.
Dispatch policy, producer deadlines and debug/watchdog settings remain explicit.

## Compiler and linker execution budgets

`ANKA_COMPILER_RUN_CONFIG` selects `config/compiler-run.conf` for the host
compiler-construction and linker bridges. `quantum` defaults to 100,000,
`compile_dispatches` and `link_dispatches` each default to 4 billion scheduler
allowance units per invocation. These are operational policy, independent of
application execution, artifact sizes and memory quotas. The last partial
quantum is charged exactly; no hidden 10,000-round cap remains in either bridge.
Restricted linker transport retains its existing 256-step slices and spends the
same total budget. Invalid explicit configuration fails before machine creation.
TC138 raised the compiler default from one billion after the larger producer
exhausted it with forward progress; [current evidence](CONTROL_FLOW_EXECUTION_BUDGET.md)
distinguishes selected headroom from measured successful consumption.

PP136 advances this file to version 2 with a required `bootstrap_source_bytes`
key (default 131072, including the eight-byte envelope). It governs the first
CC_A source admission; later compiler request profiles retain their own bounds.
See [the source transport correction](PREPROCESSING_RUNTIME.md#cc_a-bootstrap-source-correction).

`ExecutionBudgetExhausted` reports the selected setting, allowance spent and
final PC(s). Debug output prints the effective profile at phase start and on
its existing heartbeat. Wall-time/watchdog settings remain separate. See the
[measured failure, native comparison and override semantics](STRUCTURES_WORK_STATUS.md).

## Acceptance commands and evidence

```bash
# Native compiler/linker and gate-runner diagnostics; no Rust or real solver.
bash scripts/check-anka110-structures-runtime.sh

# Laptop: diagnostics, focused Rust checks, then both real guest paths.
bash scripts/check-anka110-structures-runtime.sh --rust

# Targeted reruns reuse the build cache and retain watchdog logging.
bash scripts/check-anka110-structures-runtime.sh --guest-only
bash scripts/check-anka110-structures-runtime.sh --stage3-only
bash scripts/check-anka110-structures-runtime.sh --abi2-only

# Formal contract gate (already passed on the laptop).
bash scripts/check-anka110-structures.sh
```

Every selected runtime path first compiles the complete checked-in Stage-3
source with native CC_B parser/emitter bodies. This checks the predecessor's
language, which Stage-3 self-compilation alone cannot validate. The focused Rust
filter also tests that complete source through the actual guest CC_B bootstrap.

The native suite compiles every exact guest case in both profiles and links it;
it also checks descriptor leaves/padding, module permutation, larger table and
object policies, array sizes, bounded pointer-scaling emission, and rejection
without partial publication. Native adapters execute the actual C compiler and
linker sources; they do not emulate Fabric protection.

Small Rust tests cover view bounds, heap free restrictions, malformed descriptors,
stale tokens, initialization, overlap, late-leaf failure atomicity, and policy
validation. The Stage-3 and ordinary ABI-2 service tests rebuild the complete
`userspace/bin/structure_probe.c` and twelve additional cases, including recursive structure retention and escaped nested members. They run each
linked application twice through the bounded guest entry/return path. Progress
labels precede rebuild and execution; the existing debug runner retains logs and
configurable phase/silence deadlines. No timeout increase establishes correctness.

TC135 is merged. The integration/current-request correction passed the complete
release library and all selected guests, including TC134, workspace/source growth,
retry and C3.3–C3.5. Use `bash scripts/check-anka110-structures-closure.sh --full`
for a future complete rerun; the successful prefix plus `--resume-rust` already
establish this acceptance. Full nano compilation remains open. Broad userspace
modernization still waits for the agreed type/aggregate/static-storage checkpoint.
