# Anka64 self-hosting: two bootstrap options

Decision recorded: **2026-12-18, America/Chicago**. Status: future planning;
neither route is selected or implemented.

## Decision and immediate priority

Retain two options for bringing a native C/C++ toolchain to Anka64:

1. An **AnkaCC-rooted GCC bootstrap**, starting with a GCC release whose compiler
   sources can be built with C, then advancing to a suitable newer toolchain.
2. A **host-built LLVM/Clang cross-compiler**, used to build Anka64 programs and
   eventually a compiler that runs and rebuilds itself inside Anka64.

Nano 9.3 remains the immediate implementation milestone. Planning and source-based
feasibility audits can proceed now so that evolving ISA, ABI and fabric decisions
account for future toolchains. This decision does not start either compiler port,
add C++ to AnkaCC, or make a new bootstrap chain a nano acceptance prerequisite.
AnkaCC remains the working native C compiler and its exact fixed-point requirement
is unchanged.

## What self-hosting and FPGA execution require

AnkaCC already has a self-hosting C lineage. The future goal here is native
C/C++ tooling and, separately, additional language toolchains and their runtimes.
Distinguish where a compiler executes, which ISA it emits, and which compiler
originally built its executable.

A faithful Anka64 FPGA implementation executes compatible Anka64 machine code
with the required ABI, protected metadata and fabric behavior. That code can be
produced by AnkaCC or a correctly implemented cross-compiler. FPGA execution
does not require every compiler ancestor to originate in AnkaCC. An ancestry
rooted in AnkaCC is a separate bootstrap objective that remains open for selection.

**There is no implemented Anka64 GCC or LLVM/Clang target in this plan.** An
existing Mac compiler cannot emit Anka64 programs merely by selecting a new target
name. Both options require real Anka64 target support and runtime integration.

## Option A: AnkaCC-rooted GCC bootstrap

Candidate sequence: extend AnkaCC as needed, build a ported C-buildable GCC,
use its C++ frontend to advance through a verified version chain, then consider
modern GCC and optionally LLVM/Clang.

GCC's prerequisite documentation states that releases before 4.8 can bootstrap
with a C89 compiler; GCC 4.8 changed its implementation language to C++.
GCC 4.7.x is therefore a candidate bridge, not a selected or demonstrated Anka
port. No particular GCC-to-GCC version ladder is accepted without checking each
release's compiler, library and build-tool requirements.

Compiling GCC's source with AnkaCC would not create an Anka64 code generator.
We must also implement its target/ABI, artifact and linker path, port required
libraries such as GMP/MPFR/MPC, and audit the compiler's own allocation, pointer
and OS assumptions. Older C code is not presumed capability-compatible.

The attraction is an explicitly AnkaCC-rooted compiler chain without writing
a C++ frontend in AnkaCC. The cost may include maintaining Anka-specific changes
across several compiler generations before reaching the desired toolchain.

## Option B: host-built LLVM/Clang cross-compiler

| Stage | Runs on | Produces |
| --- | --- | --- |
| Build LLVM/Clang with a new Anka64 target using an existing C++ compiler | Mac or another supported host | A host executable that emits Anka64 code |
| Validate Anka code generation and port target libraries | Host | Anka64 programs and runtime libraries |
| Cross-build the compiler and its dependencies for Anka64 | Host | An Anka64-native compiler executable |
| Rebuild programs and the compiler natively | Anka64 reference machine, later compatible FPGA hardware | Native build and self-hosting evidence |

This route uses the host's existing C++ compiler; it does not require C++ support
in AnkaCC. Target code generation and the later native port of LLVM itself are
distinct tasks. LLVM's internal host pointers remain host pointers during the
first stage. Its own pointer tagging, allocators and OS assumptions need an audit
before the compiler can run inside Anka64.

LLVM provides non-integral pointers and pointers with external state. These are
starting points for a compatibility investigation, not automatic preservation of
Anka authority, lifetime or required faults. See the detailed
[LLVM integration questions](LLVM_FUTURE_WORK.md).

Cross-compilation is not exclusive to LLVM: GCC could also be brought up on a
host first. Likewise, option A could eventually build LLVM. The two options record
different initial bootstrap strategies, not a claim that compiler family and
bootstrap ancestry are inseparable.

## Shared requirements and selection evidence

Before choosing a route, inspect pinned source versions and record concrete
blockers, required patches and maintenance costs. Compare target implementation
work, native-host compatibility, dependencies, and whether AnkaCC-rooted ancestry
is an explicit requirement. Keep upstream versions and Anka port revisions
separate under the [third-party policy](THIRD_PARTY_LIBRARIES.md).

Both routes need a documented compiler contract and Kleis work before accepting
their target lowering: data layout, protected pointer copies and lifetime,
calls/returns, spills, required faults, fabric effects, relocations, typed metadata,
linking and loader admission. Exercise hostile cases, mixed AnkaCC/ported-compiler
modules and optimization-sensitive cases. Do not weaken protection to accommodate
a source idiom or optimizer assumption.

Carry configurable source, output, workspace, table, stack, linker, owner/global
quota, work, trace and deadline policies through the entire new path. Audit
alignment, units, signedness and architectural field widths independently of
configurable policy; diagnose the limiting boundary before expensive builds.

Preserve AnkaCC's existing exact compiler fixed point. Establish separate
reproducible bootstrap evidence for a new compiler with pinned source, dependencies,
configuration and metadata; do not substitute normalized comparison or a reused
generation for the existing gate. Reproducibility alone is not semantic correctness.

A future Rust port has an additional bootstrap chain: rustc normally needs an
earlier Rust compiler. A native C++ compiler alone does not supply rustc, Rust's
target runtime, or a port of the current Rust reference implementation.

## References

These references inform planning; they are not selected dependency versions.

- [GCC prerequisites](https://gcc.gnu.org/install/prerequisites.html).
- [GCC 4.8 implementation-language change](https://gcc.gnu.org/gcc-4.8/changes.html).
- [Cross-building LLVM/Clang](https://llvm.org/docs/HowToCrossCompileLLVM.html).
- [LLVM pointer semantics](https://llvm.org/docs/LangRef.html#non-integral-pointer-type).
- [Rust compiler bootstrap](https://rustc-dev-guide.rust-lang.org/building/bootstrapping/what-bootstrapping-does.html).
- [Nano priority and exit criteria](NANO_MILESTONE_ROADMAP.md),
  [FPGA/RTL future work](RTL_FUTURE_WORK.md).
