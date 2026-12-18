# LLVM support as one future self-hosting option

Decision recorded: 2026-12-12; clarified 2026-12-18.
Status: **candidate route; implementation deferred behind nano**.

The [self-hosting options decision](SELF_HOSTING_OPTIONS.md) retains two routes:
an AnkaCC-rooted GCC bootstrap and a host-built LLVM/Clang cross-compiler followed
by a native compiler port. Neither is selected or implemented. This document
records the LLVM candidate's integration questions, not an exclusive choice.
Planning and source-based feasibility audits may proceed now; nano remains the
immediate implementation priority. FPGA execution requires compatible Anka64
binaries and protection semantics, not a particular compiler ancestry.

## Agreed sequence

Continue developing the native Anka C compiler and its libraries, with the ISA
and memory fabric evolving alongside the language. First make the supplied
GNU nano 9.3 work on Anka64. Schedule the selected additional toolchain
implementation after that milestone; retain both bootstrap routes for evaluation.

Nano provides an external workload against which to establish the language,
protected ABI and runtime requirements. Designing an LLVM target while those
interfaces are still changing would multiply integration work. The native C
compiler remains the self-hosting baseline; future LLVM support would extend
language access without requiring a new native frontend for every language.

This sequence does not require complete C23 conformance or a permanently frozen
ISA before LLVM. It requires the concrete nano acceptance milestone and a
documented, tested compiler/runtime boundary. Native C, ISA and fabric development
can continue after that milestone.

The separate [native compiler optimization plan](NATIVE_COMPILER_OPTIMIZATION.md)
also begins after nano. It covers a pre-AOM instruction representation, guarded
peepholes, register allocation and deterministic fixed-point acceptance. It does
not depend on LLVM and does not select an LLVM target design.

## Host JIT/QEMU evaluation is separate

The [host execution plan](HOST_EXECUTION_ACCELERATION.md), recorded 2026-12-16,
considers faster execution of existing Anka64 binaries and removal of repeated
test setup. It can be evaluated before nano without starting an LLVM target or
moving guest-code optimization forward. A host code-generation dependency, if
selected, would not itself implement the deferred Anka LLVM backend. Keep the
native guest compiler, exact artifacts and architectural checks in the path.

## What working nano means

Use the [nano milestone sequence and exit criteria](NANO_MILESTONE_ROADMAP.md)
and [source target/compatibility rules](NANO_COMPILER_TARGET.md).
The milestone includes:

1. Pin the supplied nano 9.3 source and build configuration. Record each upstream
   adaptation and its demonstrated protection or runtime-interface requirement.
   Unsupported ordinary C remains a compiler gap.
2. Preprocess, compile, link, load and execute nano through the Anka guest
   toolchain. Keep evidence for each stage and the applicable compiler profiles.
3. Demonstrate a useful interactive session: open a file through delegated
   directory/file authority, edit it, save, close and reopen with the exact saved
   contents. Follow the existing browser/HTTP-terminal direction and supply the
   required terminal/library adapters.
4. Retain protection, resource-accounting and regression acceptance. Report
   remaining compatibility exceptions explicitly.

A compile-only result, a host-assisted diagnostic run or a substitute toy editor
does not complete this milestone. Monitor modes or GPU rendering are not new
prerequisites. See the [C roadmap](C_COMPILER_CONVERGENCE.md) for language work and
the [file/directory roadmap](ORDINARY_FILES_ROADMAP.md) for storage integration.

## Design questions retained for the later LLVM project

These are questions and acceptance requirements for current feasibility planning
and later verification against the nano-capable Anka implementation. No LLVM ABI
or implementation plan is selected.

| Boundary | Work to establish before accepting LLVM-generated programs |
|---|---|
| Protected pointers | Preserve authenticity, kind, bounds, lifetime and custody through arithmetic, spills/reloads, arguments and results. A two-register payload alone is insufficient. LLVM documents pointers with external state, including capability tags; evaluate that model against Anka's actual semantics. |
| Memory fabric | Separate observable guest behavior from internal authorization, translation, revalidation and commit stages. Existing protected reads/writes already invoke the fabric. Determine which operations require ordinary memory lowering, intrinsics or runtime calls; do not assume every internal stage needs an IR instruction. |
| Required faults and optimization | Preserve Anka-defined checks before optimization. LLVM division by zero is undefined behavior; an unused plain `sdiv` can disappear. Selecting checked Anka `DIV` later cannot restore a deleted operation. Establish which checks must remain observable. |
| Member bounds and typed copies | Carry narrowed member views and protected pointer metadata through optimization. LLVM memory-copy intrinsics must preserve external pointer state where applicable; Anka's TC134 byte operations reject protected cells. Establish compatible typed-copy lowering using TC135 semantics. |
| Aliasing and ordering | Specify address-space relationships and actual memory effects. Different address-space numbers do not by themselves establish disjointness; side-effect attributes are not universal ordering barriers. |
| ABI and artifacts | Match the then-current C data model, calling convention, protected frames, type evidence and AOM/linker/loader admission. Test mixed native-C/LLVM modules. Register-pair assignments alone do not establish compatibility. |
| Resources and diagnostics | Carry explicit configurable compiler/runtime policy, checked capacity growth and useful phase diagnostics into the new path. Preserve accounting, refusal and retirement behavior. |
| Language runtimes | Validate each frontend and its runtime separately. An Anka backend alone does not establish safe Rust, C++, Zig or Julia support. |

LLVM already has mechanisms for non-integral pointers and external pointer
state. The task is to establish their compatibility with Anka, not to assume
that LLVM can only represent flat integer addresses. Likewise, GlobalISel is an
instruction-selection framework; its use alone cannot preserve semantics lost
by earlier optimization.

Revisit the target triple, address-space assignments, data-layout syntax,
intrinsic effects and GlobalISel versus SelectionDAG after choosing and pinning
an LLVM version. The exploratory `p200:128:128:128:64` / `ni:200` proposal is
not an adopted Anka ABI. Read the current ISA description instead of relying on
an instruction count from an earlier discussion.

## Candidate sequence if the LLVM route is selected after nano acceptance

1. Audit the accepted Anka ABI, ISA and fabric behavior; formalize the LLVM
   boundary in Kleis, including allowed optimizations and hostile cases.
2. Build a host-running cross-compiler experiment with small IR probes. Check
   protected pointers, required faults, typed copies and lifetime under
   optimization as well as without it.
3. Integrate a C frontend and the Anka artifact path, then compare applicable
   behavior against the native compiler and run mixed-module acceptance.
4. Select additional languages and port their runtime dependencies individually.
   Running LLVM itself natively inside Anka is a separate later port, not a
   prerequisite for a host-running cross-compiler.

No dates or language-port order are committed. The current priority remains
native C and the ISA/fabric/runtime improvements required to make nano work.

## References for resuming the investigation

- [LLVM Language Reference](https://llvm.org/docs/LangRef.html), particularly
  non-integral pointers, external state, division, memory effects and data layout.
- [LLVM GlobalISel documentation](https://llvm.org/docs/GlobalISel/index.html).
- [Anka architecture](../ARCHITECTURE.md), [ISA descriptors](../src/anka64/desc.rs)
  and [memory fabric](../src/anka64/fabric.rs).
- [Checked division](DIVISION_REMAINDER_RUNTIME.md),
  [byte-library runtime](STRINGS_RUNTIME.md) and
  [protected structures](STRUCTURES_RUNTIME.md).

The LLVM references are upstream documentation, not a pinned dependency.
Recheck them against the selected release when this project begins.
