# Native compiler optimization and compact emission

**Updated 2026-12-18:** [TC143 compact emission](COMPACT_EMISSION.md) is now the
current pre-nano task, after the developer measured 48.59% padding NOPs in three
compiler/linker workloads. Its formal contracts preserve relocations, protected
metadata and the exact full-byte/geometry compiler fixed point. No general
optimizer is delivered. The [compact implementation](COMPACT_EMISSION_RUNTIME.md)
passes native conformance and preflight; [laptop functional acceptance](COMPACT_EMISSION_ACCEPTANCE.md)
now covers the exact fixed point, both guest paths and the full regression.
The original three benchmark workloads still require a controlled rerun.
Byte-helper rewrites are separate measured work.

Original general-optimizer decision: 2026-12-14, America/Chicago. First complete the [upstream nano milestone](NANO_MILESTONE_ROADMAP.md):
guest build and interactive protected open/edit/save/close/reopen. Then improve
the native compiler in measured performance cycles. This work can proceed
independently of [LLVM](LLVM_FUTURE_WORK.md); it does not require an LLVM backend.

## Host acceleration is a separate activity

The [host execution evaluation](HOST_EXECUTION_ACCELERATION.md), recorded
2026-12-16, may precede nano. Reusing an exactly identified producer artifact or
executing Anka64 through a verified ARM64 translator changes test setup or host
execution. It must preserve guest code, authority, accounting and fixed-point
artifacts. This is distinct from changing what AnkaCC emits. TC143 compact emission is the
approved pre-nano exception; general peepholes and register allocation remain
post-nano work under this document's per-mode acceptance rules.

## Placement in the compiler

The current Stage-3 and ABI-2 compilers emit encoded instructions directly.
[AOM](../src/anka64/aom.rs) is an object representation containing machine code,
symbols, relocations and protected metadata, not an existing optimization IR.
Introduce a small per-function structured instruction representation before
final AOM serialization. Retain symbolic labels, value kinds, frame ownership,
runtime effects and metadata references until layout is complete.

The intended pipeline is:

1. Lower expressions/statements into structured instructions and symbolic
   temporaries. Perform local peephole and copy elimination where justified.
2. Compute liveness and allocate registers. Respect the calling convention,
   reserved registers, call clobbers, scalar widths and protected register pairs.
   Spill through operations that preserve the value's required kind and lifetime.
3. Clean up allocation-generated moves, choose deterministic final layout, resolve
   branches/relocations, regenerate address-dependent frame/literal metadata,
   validate the complete result, and serialize AOM before sealing/publication.

Pre-AOM placement makes consistent updates possible; it does not make them
automatic. Require one explicit final layout/mapping step and validation of every
affected entry, exit, frame range, literal site and relocation. Do not patch an
already sealed or published artifact. Keep required bootstrap syntax and stage
dependencies intact when adding the representation to the self-hosted compiler.

## Initial transformations and proof boundary

Begin with measured, local scalar redundancies. For example, this schematic
temporary-stack sequence may be replaced by a scalar move only when the
equivalence conditions hold; it is not a new ISA encoding or a universal rule:

```text
subi sp, #8; st r4, [sp]; ld r1, [sp]; addi sp, #8
    -> mov r1, r4
```

| Obligation | Required evidence |
| --- | --- |
| Stack arithmetic and access | Correct width, signedness, alignment and arithmetic; valid backing, bounds, rights, initialization and lifetime for the removed accesses. Preserve every required fault and fault ordering. |
| Temporary storage | The removed store has no observable alias or later read. Account for permitted interrupts, saved events and other interference; do not infer deadness merely from restoring SP. |
| Register kinds | Preserve scalar values and all affected pair metadata. The current core associates authenticated pointer state with register pairs; writing either scalar lane clears that pair's kind. Protected pointers require capability-preserving moves/spills and compatible pair allocation. |
| Flags and control flow | Preserve live flags and all reachable successors. Restrict the rewrite to a region where intervening control flow/effects cannot invalidate its assumptions. |
| Authority and observable events | Preserve externally required authority effects, memory results, faults and audit events. Classify diagnostic transaction history separately; do not silently declare security events unobservable. |

Formalize the observation relation and each rewrite in Kleis before implementation.
Arithmetic guards can use bit vectors, while aliasing, initialization, authority
and lifetime need the corresponding state models. Proving a conditional rewrite
does not prove that the compiler correctly established its conditions: validate
the analyses/checkers too, including hostile cases and failure atomicity.

Start with local peepholes; add general register allocation after the representation
and effect model are established. Do not assume text substitution over serialized
AOM can safely implement liveness or preserve protected values.

## Fixed point is an acceptance gate

Retain the unoptimized path as a control. `-O0` and `-O1` below name proposed modes,
not options already implemented. For each supported mode, pin canonical source,
effective preprocessing, optimization settings, target/ABI and selected resource
policy. Require successive self-compilations to converge:

```text
CC1 = CC0 compiles the canonical compiler source with the selected mode
CC2 = CC1 compiles that same source with the same selected mode
Require CC1 == CC2
```

Retain the current [fixed-point witness](../src/anka64/cc2_fixed_point.rs): equality
includes exact linked bytes, code size, literal start and entry point. Keep its
exact-source and sealed-publication checks. AOM production must also be
deterministic; do not relax current identity checks or manufacture matching bytes
on the host. Different optimization modes may have different fixed points; the
requirement is repeatability within each mode, not equality between modes.

Specify stable pass order, traversal, register-choice tie breaking, spill placement,
symbol ordering and layout. Do not use host addresses, unordered iteration,
elapsed time or randomness to decide emitted code. Bound work by deterministic
counters. Fail without a usable partial artifact on exhaustion; any future
fallback strategy needs an explicit deterministic contract and separate tests.

**Running nano successfully does not waive a failed optimized fixed point.**
Keep optimization opt-in until its semantic, protected-runtime and self-hosting
acceptance gates pass. As an initial integration checkpoint, the disabled pass
should preserve the accepted compiler's emission before enabling rewrites.

## Resource policy and performance evidence

Configure optimizer workspace, instruction/temporary tables, analysis work and
iteration limits through the selected compiler policy. Carry the mode and policy
through bootstrap, producer, service request, admission and retained provenance.
Audit every caller and consumer for a second hardcoded ceiling. Keep ISA field
widths and encoding ranges as explicit representation contracts; configuration
does not override them. Preserve cumulative accounting and the final partial
execution slice. Include metadata, spill storage and simultaneous analysis
structures when measuring peak usage.

Separate optimizer work limits from generated-program execution costs. Fewer
instructions can allow an optimized program to finish under a budget that stops
the unoptimized build. Do not demand identical instruction counts, scheduling
boundaries, temporary storage or diagnostic trace lengths. Define permitted
observable behavior under the relevant interference/scheduling model and preserve
the enforcement of each selected budget.

Use `-O0`/`-O1` differential execution on the reference machine to compare defined
program outputs, externally visible memory, required faults and authority effects.
This is a regression tool, not a complete correctness oracle. Do not compare raw
PCs, temporary register assignments or dead stack bytes as though allocation and
layout could not change them. Test the compiler itself as well as applications,
including restricted compiler/service dispatch of generated runtime operations.

Measure each cycle using the [existing profiling discipline](../PERFORMANCE.md):
exact source/configuration/artifact identities, repeated comparable workloads,
retired instructions where available, separately labeled charged dispatch slices,
Fabric accesses, retained diagnostic records, code size, peak storage, compiler
self-build time and interactive nano operations. Removing executed loads/stores
reduces those accesses; end-to-end speedups and telemetry savings remain measured
claims, not assumed multiplication factors.

Order acceptance by cost: policy/encoding checks and permitted build checks,
small real-boundary probes, positive/hostile rewrite cases, differential programs,
fixed-point checks for each mode, guest/service regression, then realistic nano
and compiler measurements. Rust builds and guest execution remain laptop-run in
the current workflow. Record unrun gates explicitly and retain unchanged accepted
evidence rather than repeatedly running an unrelated expensive prefix.
