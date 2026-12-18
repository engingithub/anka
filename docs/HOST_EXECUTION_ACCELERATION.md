# Host execution acceleration: Rust JIT, QEMU and RTL

Discussion recorded **2026-12-16**, America/Chicago, after the developer confirmed
TC140 merged into `main`. **Status: evaluation and future implementation plan.**
This document records the approach and evidence required before a translated
execution path becomes accepted. The first implementation step now has
[passing laptop acceptance](PRODUCER_REUSE_ACCEPTANCE.md): validated per-invocation
producer reuse, Kleis refinement checks and preserved fresh-realm admission.
TC140 completes in 441.46 seconds against the historical 3,547.45 seconds, with
one producer build and every original workload case. No JIT, QEMU target,
persistent artifact cache is implemented by that producer-reuse work.
TC143 compact guest emission is accepted separately below.

## Compact emission functional acceptance, 2026-12-18

The developer confirmed TC142 merged. Its ordinary suite passes 2,490 tests,
zero failed, 45 ignored in 3,365.09 seconds. The subsequent benchmark identifies
48.59% executed padding NOPs. [TC143](COMPACT_EMISSION.md) changes the guest program
independently of host translation. [Functional acceptance](COMPACT_EMISSION_ACCEPTANCE.md)
now includes exact self-build, both guest paths, corrected focused checks and the
reported full suite: 2,503 passed, zero failed, 45 ignored in 1,726.00 seconds.
The original three benchmark workloads still need a controlled rerun; this suite
duration is not a measured speedup against the historical suite.
The exact fixed-point gate remains unchanged; this is no JIT/QEMU implementation.

## Earlier regression evidence, 2026-12-17

[TH141's full ordinary suite](TARGET_HEADERS_REGRESSION_TIMING.md) passes in
2,714.86 seconds: 2,468 passed, zero failed, 42 ignored. Six complete fixed-point
constructions contain 2,061.322 seconds of recorded phase work (75.93% of elapsed).
The suite builds the protected ABI-2 producer once. The next measured opportunity
is repeated lineage setup and preprocessing. Existing producer reuse remains
scoped to an exact live witness; wider reuse needs its own contract and must keep
fresh realms, cold-construction tests and isolated P107 mutation checks.
No JIT, cache or performance change was made for this log analysis.

## Direction and sequencing

Growing compiler and regression workloads justify investigating faster host
execution before the [nano milestone](NANO_MILESTONE_ROADMAP.md). First remove
measured redundant test setup and refresh the profile. If instruction execution
remains a significant cost, evaluate a small translator integrated with the
existing Rust machine. Preserve the Rust interpreter as the reference and retain
QEMU as an alternative for a portable, long-lived emulator.

The provisional preference for an integrated translator follows our existing
investment in tested Rust core, fabric, scheduler and acceptance paths. It is
not a measured speed advantage over QEMU or a commitment to a handwritten ARM64
emitter. Select an emitter/code-generation library and versions only after the
prototype requirements are established. No implementation deadline or speedup is
accepted from the supplied proposal.

The [post-nano compiler optimization decision](NATIVE_COMPILER_OPTIMIZATION.md)
still applies to general peepholes and register allocation. TC143 compact
emission is now the explicit exception for emitted-code layout. It does not require postponing useful test-harness or host-emulator
improvements. The [LLVM backend project](LLVM_FUTURE_WORK.md) remains after nano.
Profiling and source inspection need no new semantic contract; new execution or
artifact-reuse behavior requires the applicable Kleis contracts before acceptance.

## Different projects and their evidence

| Work | What changes | Evidence it can provide |
|---|---|---|
| Rust interpreter | Existing executable architectural model | Reference outcomes, precise faults, authority and lifecycle behavior |
| Anka64-to-ARM64 host translator | How an existing Anka64 program executes on Apple silicon | Faster functional execution if measured; equivalent architectural behavior if verified |
| Anka64 target in QEMU TCG | A second implementation using QEMU translation infrastructure | Functional execution and broader emulator infrastructure after Anka-specific integration |
| Native AnkaCC optimization | Anka64 instructions and metadata emitted by the guest compiler | Guest code-size/work reductions; separate fixed-point acceptance for each optimization mode |
| Native RTL and FPGA | A clocked implementation of the Anka64 core and fabric | Modeled cycles and stalls; synthesis/place-and-route and board evidence for hardware cost and timing |

AnkaCC continues to emit Anka64 instructions. A host translator executes those
instructions as ARM64 sequences; the future FPGA executes the original Anka64
image. This is ordinary dynamic binary translation, not a new Anka ISA or an
LLVM frontend/backend project. All selected target C libraries still compile
through AnkaCC. Calling host Clang to compile nano or substituting host libraries
would be a different build route and would not meet the guest-build milestone.

Neither the current interpreter's wall time nor a JIT's wall time predicts FPGA
performance. Counts of guest instructions or fabric requests are also not cycle
counts. QEMU documents the same distinction between instruction counting and
cycle-accurate simulation [3]. Keep host duration, guest accounting, modeled RTL
cycles and physical implementation measurements separately labeled.

## Measured reason to start with the harness

The [TC140 cost record](STATIC_STORAGE_REGRESSION_FIX.md) reports a successful
ABI-2 service test taking **3,547.45 seconds**. Its 21 source cases and four access
controls construct 25 fresh `RebuildService` instances, recompiling and linking
the same protected producer each time. Each producer has 157,396 source bytes
and emits a 1,922,536-byte AOM. The fixed-point witness itself runs once.

Those 25 producer compilation phases total 2,360.804 seconds. Logged linking
phases total 899.755 seconds across the selection. These are diagnostic phase
totals, not an exclusive decomposition that can be summed into exact wall time.
The [final acceptance](STATIC_STORAGE_ACCEPTANCE.md) records the separate guest
and regression runs. Their durations are not OS boot or nano editing latency.

Investigate reuse through the existing artifact-construction and admission
boundaries. A reusable producer must be immutable and bound to exact source,
tools, ABI/format, selected configuration, artifact identity and fixed-point
lineage. Content identity alone does not grant authority in a new realm.

Each case must still receive fresh instance state, authority, placement,
accounting, publication checks and cleanup. Do not reuse mutable compiler state,
charged ownership or a receipt from a different authorization context. Retain
dedicated cold-construction, rejection, exhaustion and isolation tests; clearly
label which runs reuse a producer and which reconstruct it. Measure the result
before claiming a saving. The [producer reuse implementation](PRODUCER_REUSE.md)
now provides this scoped path, and [accepted measurements](PRODUCER_REUSE_ACCEPTANCE.md)
show an 8.04× historical runtime ratio with all 25 cases preserved. The new run
also passes two simultaneous isolation controls. Its fixed-point lineage takes
283.812353 seconds and one producer build 127.911869 seconds; refresh profiling
around those remaining costs before choosing further acceleration.

The older [host profile](../PERFORMANCE.md#reviewed-first-baseline-and-selected-sc110-task)
also attributes substantial time to fabric access, allocation and retained trace
handling. Its overlapping samples must not be added, and its historical workload
is not a current TC140 benchmark. Refresh profiling before assuming that removing
decode/dispatch will dominate end-to-end runtime.

## Integrated JIT versus QEMU

QEMU already performs dynamic translation; it is not an interpreter-only
alternative to the proposed JIT. Its TCG machinery handles host code generation,
translated blocks, helper calls and exception-state support [1, 2]. The choice
is how much infrastructure to build and where to integrate Anka's semantics.

| Concern | Translator within the Rust machine | Anka64 target within QEMU |
|---|---|---|
| Existing Anka state and tests | Reuse current core/fabric and acceptance paths directly | Integrate with QEMU CPU/machine state and execution boundaries |
| Host code generation | Implement or adopt emission, register handling and host-call conventions | Use TCG infrastructure |
| Protected operations | Initially call existing Rust handlers | Target helpers could bridge to Rust through an explicit C ABI |
| Code cache and precise exits | Our responsibility, including safe code-buffer lifetime | Existing infrastructure, with Anka-specific identity and authority rules |
| Portability and devices | Additional backends and integrations are separate work | Established emulator ecosystem, still requiring an Anka machine integration |
| Primary attraction | Small integration surface with our existing implementation | Broader foundation for a long-lived portable emulator |

QEMU does not intrinsically conflict with capabilities. An Anka target must route
instruction fetch, protected accesses, calls and traps through equivalent
enforcement. Generic RAM/soft-MMU fast paths do not automatically supply object
authority, generation, scoped views or precommit validation. Reusing Rust helpers
through an ABI is possible in principle, but ownership, errors and execution-state
recovery need an explicit design; it is not a completed integration.

TCG helper effect declarations must reflect real reads, writes and faults.
A helper performing authority checks cannot be marked removable merely because
its numeric return is unused. TCG division/remainder operations also require
explicit guards where Anka defines faults [2]. A framework supplies machinery,
not Anka's semantic specification. Extracting TCG as a standalone Rust library
is not assumed to be a trivial third option.

## Corrections to the supplied M5 skeleton

The supplied `anka64_to_m5_jit(1).txt` is a discussion sketch, not accepted Anka
code. The current [core](../src/anka64/core.rs),
[instruction description](../src/anka64/desc.rs) and
[fabric](../src/anka64/fabric.rs) remain authoritative.

| Sketch assumption | Required correction |
|---|---|
| Registers plus `tags[16]` describe the machine | The core also holds protected pair descriptors, frames, return/event authority, flags and context. Preserve these existing abstractions instead of inventing a parallel tag-only model. |
| A scalar write clears one tag byte | `write_register` invalidates the whole protected pair descriptor when either lane is overwritten. Clearing only `tags[3]` does not model a write to `r3`. |
| The illustrated `add` is equivalent after storing its result | Anka `add` updates arithmetic flags. The sample neither models those flags nor establishes the full PC/commit behavior. |
| Calls and returns map directly to host calls | Anka CALL mints protected return authority; RET validates before consuming it. Host helper calls and guest control transfers are distinct mechanisms. |
| A bounds check and a trace append implement a fabric access | Preserve existing authorization, translation, precommit revalidation, payload/metadata consistency and failure effects. A generic transactional write-set or trace ring is not a substitute for the actual fabric. |
| `jit_fabric_load64` implements protected loading | It is a placeholder that returns success without loading. Ordinary `ld/st` are also rejected in the protected-frame profile; use each profile's actual access operations. |
| All guest values can remain in host registers without spilling | Host helper calls impose clobber/preservation rules. The sample pins only the VM context, while its arithmetic example loads/stores register values through memory. Apple reserves `x18` and has platform ABI requirements [4]. |
| `HashMap<guest_pc, offset>` identifies translated code | The same PC can denote different code across instances or mappings. Bind translations to appropriate image/context identity and guard current execution authority. |
| Setting `len_words = 0` invalidates execution safely | Lookup entries, chained branches and outstanding code pointers must be invalidated. Do not overwrite or free code while any execution can still enter or return into it. |
| MAP_JIT mechanics establish a correct JIT | Select supported write-protection APIs for the actual SDK/entitlements, invalidate the instruction cache, validate emitter operands/offsets and define executable-buffer ownership [5]. |

The example's dynamically generated instructions at `0x5000` are not assumed to
describe a current accepted Anka path. Follow actual image construction,
publication, sealing and admission rules. Any supported code changes must
invalidate affected translations; revocation or retirement can invalidate
execution authority even when code bytes never change.

The suggested 5–15x dispatch speedup, a reduction from hundreds of seconds to a
few seconds, and the short implementation schedule are unmeasured proposals.
They are not adopted targets or delivery promises.

## Architectural equivalence before trusted lowering

Start with the existing Kleis contracts and specify the relation between a
translated block and the original sequence of guest transitions. Write positive
and hostile witnesses before accepting a new lowering. Encoding ARM64 arithmetic
correctly is only one part of that relation.

Required observations include:

- Guest PC, registers, flags, protected pair/frame state, return and event
  authority, and success/fault/halt outcomes at the appropriate boundaries.
- Object bytes and protected metadata, required transaction/audit effects,
  initialization, revocation, retirement, publication and cleanup behavior.
- Precise failure: the same guest instruction fails, with the required fault
  and with no prohibited partial architectural updates.
- Guest work charges and scheduling/event delivery under the same supplied
  initial state and ordered external events. Count guest work according to its
  contract, not the number of ARM64 instructions emitted or elapsed host time.

The current core authorizes each instruction fetch through the fabric. Cached
decoding must not silently remove required fetch checks, faults, charges or
observations. Looking ahead to translate a block must not deliver a fault for
an instruction on an untaken path. Any coalescing of checks needs a separate
equivalence argument under the actual revocation and scheduling model.

Begin with small blocks and conservative exits for protected operations, traps,
events and budget boundaries. Initially reuse the existing handlers. Inline
fast paths only after their complete semantics and invalidation conditions have
been specified and tested. Do not treat a block boundary as permission to delay
an architecturally required fault or event.

Differential tests compare matching guest observations under matched input/event
schedules. Mismatches retain guest image/configuration, the first diverging PC,
state and relevant transaction effects. Agreement with the interpreter is useful
evidence, not an independent proof of the interpreter or the hardware.

## Translation identity, capacities and safe reuse

Specify which state is part of a cache key and which is checked on entry. Relevant
dependencies include code-object/image identity and generation, mapping, execution
profile, ISA/semantic version and any authority assumption used by the block.
A code hash or PC alone cannot authorize execution. Sharing an immutable
translation across instances is permitted only with instance-dependent state
and authority correctly supplied and checked.

Retirement, revocation, mapping changes, supported code replacement and semantic
changes must prevent stale entry. Define a safe point or ownership protocol for
eviction and executable-buffer reuse, including helper returns and direct block
chains. Host instruction-cache invalidation does not replace guest-authority
invalidation.

Make operational limits explicit and configurable: code-cache bytes, block and
metadata counts, translation work, lookup/history retention, diagnostic volume
and progress deadlines. Validate arithmetic and capacities before allocation or
encoding. Host caches have their own resource accounting; keep guest owner/work
charges unchanged. Preserve deliberate small-limit failures. A valid fallback to
the interpreter must preserve guest outcomes and report its use; it must not
silently enlarge a budget or authorize an otherwise denied operation.

ISA/ARM64 encoding widths and hardware representation bounds remain invariants,
not settings that an operator can increase. Audit the full allocation, execution,
invalidation and reclamation path before claiming that a cache limit is effective.

## Fixed point and hardware measurements

Host acceleration must preserve the existing self-hosting witness. For pinned
deterministic source, tools, inputs and configuration, require the same Anka
compiler artifacts under interpreter and accelerated execution, and retain exact
CC2_1/CC2_2 equality. Host-generated ARM64 blocks are execution cache contents;
they do not enter guest AOMs, manifests or fixed-point identity.

For future RTL, use the same guest binaries and architectural test cases, with
the Rust reference retained. Compare committed architectural outcomes, including
faults and authority effects, rather than equating one host operation or Rust
step with one clock tick. Exercise fabric transaction stages and delayed external
events when checking revocation, backpressure and contention interleavings.

Measure cycle latency/stalls in a specified RTL model. Establish timing closure
and resource use from synthesis/place-and-route for the selected FPGA, and board
behavior from actual hardware. JIT traces may help select workloads, but do not
prove cycle timing, timing-channel confidentiality, area or power. The existing
[RTL plan](RTL_FUTURE_WORK.md) retains those separate obligations.

## Proposed order and exit evidence

1. **Measure the current workload.** Separate duplicate construction, compilation,
   linking, fabric work and dispatch. Record exact inputs, policies and outputs;
   keep cold and reused-artifact runs distinct.
2. **Remove redundant setup safely.** Audit existing producer reuse boundaries,
   specify identity/authority and isolation requirements, and retain construction
   and exhaustion tests. Measure the result before choosing a translation project.
3. **Specify an acceleration experiment.** Compare an integrated translator with
   QEMU against the remaining measured cost. Pin selected tools and establish
   Kleis equivalence, precise exits, cache lifecycle and configurable resources.
4. **Build and compare a narrow prototype.** Use the actual core/fabric handlers
   and a representative compiler workload, not only arithmetic microbenchmarks.
   Include faults, revocation, pair invalidation, context switches and exhaustion.
5. **Expand only on evidence.** Run compiler fixed-point and both relevant guest
   paths, then broader regressions. Retain the interpreter and preserve the
   distinction between functional acceptance and RTL timing evidence.

Rust builds and guest tests remain developer-run on the laptop in the current
workflow. This documentation introduces no executable changes and requires no
new Rust test run.

## References

External technical references were consulted on 2026-12-16. Recheck and pin
tool/SDK versions before implementation; the rolling documentation is not a
selected build dependency.

1. [QEMU Translator Internals](https://www.qemu.org/docs/master/devel/tcg.html)
2. [QEMU TCG Intermediate Representation](https://www.qemu.org/docs/master/devel/tcg-ops.html)
3. [QEMU TCG Instruction Counting](https://www.qemu.org/docs/master/devel/tcg-icount.html)
4. [Apple: Writing ARM64 code for Apple platforms](https://developer.apple.com/documentation/xcode/writing-arm64-code-for-apple-platforms)
5. [Apple: Porting just-in-time compilers to Apple silicon](https://developer.apple.com/documentation/apple-silicon/porting-just-in-time-compilers-to-apple-silicon)
