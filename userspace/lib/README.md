# /lib

## Current integration status (2026-12-05)

The HB117 hosted adapters do not become guest libraries. Guest library expansion remains a follow-up after real boot acceptance, with explicit source/header dependencies and the existing protected execution contracts.

**Real HB117 hosted boot acceptance passed on the laptop (2026-12-05):**
initial guest exit 42, fresh-process guest exit 42 with a separate consumed attempt,
and denied boot after revocation. The selected runtime is the observation-repair
candidate; explicit migration committed at version 4 while preserving enrollment
and prior attempt history. Its full Rust gate passed 2,202 tests (22 ignored),
the build and seven CLI checks; all Python suites passed. The issuer, Keycloak
administration and compilation are not ordinary boot actions.

Boot permission is deliberately revoked after acceptance. Preserve the three
runtime executables, instance-02 state, earlier failed reports, and
`target/hosted-runtime-04/acceptance`. SU116/HB117, the operator connection and RM118
were previously merged; the observation repair and evidence update are also
merged by developer confirmation (2026-12-06).
See [accepted evidence](../../docs/ACCEPTANCE.md#hb117-live-accepted) and
[post-acceptance operation](../../SETUP.md#hosted-boot-accepted).
Binary distribution/service packaging, stronger provider rollback protection,
native/FPGA boot and the full backup restore drill remain separate work.
Earlier slice-specific acceptance and limitations below are historical.

Reserved for guest libraries shared by Anka64 programs. The current tree does
not install a complete libc, dynamic linker or Unix library hierarchy.

Supported `malloc/free` declarations live in `../include/stdlib.h`. Their
implementation is the compiler/runtime protected-allocation path, not a second
`lib/stdlib.h` or a host allocator linked into the guest. Do not copy that header
here to repair an include-path error: supply its correct explicit bundle name.

Reusable C modules can be compiled separately and guest-linked through the
protected rebuild service. Their interfaces must satisfy the supported scalar/
protected-pointer and module type-evidence ABI. Mutable globals and arbitrary
host ABI assumptions are not introduced by putting a source in this directory.

Hosted boot is accepted and merged. The [compiler evolution plan](../../DESIGN_NOTES.md#compiler-evolution-plan)
now starts with CF119 formal foundations, then language usability, diagnostics,
explicit headers/libraries and supported storage interfaces. General byte copying
of protected values, asynchronous buffer lifetimes, CRUD and thread APIs require
their own runtime refinements. This delivery adds no library/API or ambient include
search and requires no rebuild of the selected runtime.

Current setup/boot acceptance is maintained in [the central checkpoint](../../docs/ACCEPTANCE.md#current-checkpoint); historical guest witnesses above do not
constitute whole-machine boot acceptance.

The current hosted boot integration and remaining acceptance are tracked in
[the complete boot path](../../SETUP.md#hosted-boot-critical-path);
this directory does not supply enrollment or boot authority.

## OF128 ordinary files: host backend before guest binding

[The durable-storage review and file contracts](../../docs/ORDINARY_FILES.md) define the proposed
minimal protected file operations. Existing upload/download probes transfer
compiler artifacts; they are not a general file API. Ordinary contents are plain
bytes, while metadata and protected live handles remain separate. No new C header or
library function is supplied. OF128-R1 now implements a separate host-side Rust
backend and lifecycle witness; laptop Rust acceptance and the retained
fresh-process demonstration passed. OF128 merge to main is confirmed by the developer.
The next guest binding must enforce protected buffers and anchor-derived authority.

[The ordinary-file roadmap](../../docs/ORDINARY_FILES_ROADMAP.md) prioritizes concurrency
and lifetime contracts, the protected guest file interface and shared bounded
reader/writer helpers. Initial clients are `cat`, `wc`, literal-search `grep`,
`head` and `tail`. File following and thread sharing need separate explicit
semantics; no tool, guest C binding or thread support is implemented by this note.
