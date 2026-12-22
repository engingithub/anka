> **Historical snapshot (2026-12-22).** Former `userspace/lib/README.md`. This preserves the pre-refresh explanation and checkpoint history; status claims and commands may be superseded. Relative Markdown links have been rebased. See the [live README](../../../userspace/lib/README.md) and [acceptance records](../../ACCEPTANCE.md) for current guidance.

# /lib

**SA148 first implementation slice:** See [ordinary signal adapter and compiler transport](../../SIGNAL_ADAPTER_RUNTIME.md). The selected target header and ordinary C library passed [local guest acceptance](../../SIGNAL_ADAPTER_ACCEPTANCE.md); trusted terminal/I/O integration remains pending, after [SM149](../../SESSION_AUTHORITY.md).

**TC146 checked integer implementation checkpoint, 2026-12-22:** [implementation and evidence](../../CHECKED_INTEGER_RUNTIME.md) cover C23 checked add/subtract/multiply through both AnkaCC paths. The developer confirmed all 342 positive and 342 hostile Kleis witnesses. Native compiler diagnostics and a fresh pinned audit pass their scoped checks; the audit advances regex to `stdcountof.h` (`lib/regex_internal.h:31`). Exact guest fixed point, protected runs and full Rust regression remain pending on the laptop. This is not functional acceptance of TC146 or the upstream libraries.

**TC145 functional acceptance complete, 2026-12-22:** [protected stdio
and checked formatting](../../STDIO_FORMATTING_RUNTIME.md) passes all 27 focused checks, the
unchanged exact compiler fixed point, and Stage-3/ABI-2 fresh file-backed
launches returning 42. Full ordinary regression: **2,543 passed, zero failed,
47 ignored in 2,839.62s**. The [acceptance record](../../STDIO_FORMATTING_ACCEPTANCE.md)
distinguishes the supplied guest log from the reported full-suite summary.
The libraries reuse TC139/DR132/GF130/FS129 with configurable, publication-bound
resource policies. The historical TC145 audit reached
`stdckdint.h` in regex and `signal.h` in nano. Generated configuration, complete
dependency builds and interactive nano acceptance remain open.

**TC142 implementation, 2026-12-17:** TC142 supplies `ctype.c`, `locale.c`, `wctype.c`, `multibyte.c` and 16 pinned Unicode 17.0.0 table modules. Link the exact selected providers and the existing `errno.c`. Native compilation/linking, protected guest execution and the subsequent full regression passed (see UNIONS_LOCALE_ACCEPTANCE.md).
[Scope, evidence and commands](../../UNIONS_LOCALE_RUNTIME.md).

TH141 `errno.c` supplies the protected `errno.h` accessor using TC140 per-execution
static storage. Link one provider with all consumers; it is not host errno or a
general TLS implementation. [Validation status](../../TARGET_HEADERS_RUNTIME.md):
TH141 and TC142 protected guest acceptance passed.

**TC139 accepted scope, 2026-12-15:** `dirent.c` provides `opendir`, `anka_opendir_at`, `readdir`, `rewinddir`, `closedir`, explicit per-stream error access, and protected path resolution/open. Link the actual module and authorize its headers; this is not a complete POSIX/errno or stdio implementation.

[Scope and tests](../../NANO_ADAPTERS_RUNTIME.md): both dedicated guest suites passed on the laptop.
The corrected P107 also passed in 510.11 s; [acceptance by run](../../NANO_ADAPTERS_ACCEPTANCE.md) preserves the separate results.

TC134 implementation update (2026-12-11): protected C literals and the 28-function
`string.c` library are supplied with native diagnostics and laptop guest tests.
[Scope, limits and acceptance commands](../../STRINGS_RUNTIME.md). Rust/guest acceptance passed; both string guest suites also passed the TC135
integration regression run on 2026-12-12.
Link the explicitly supplied `userspace/lib/string.c` module and include `string.h` / `strings.h`.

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
See [accepted evidence](../../ACCEPTANCE.md#hb117-live-accepted) and
[post-acceptance operation](../../../SETUP.md#hosted-boot-accepted).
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

Hosted boot is accepted and merged. The [compiler evolution plan](../../../DESIGN_NOTES.md#compiler-evolution-plan)
now starts with CF119 formal foundations, then language usability, diagnostics,
explicit headers/libraries and supported storage interfaces. General byte copying
of protected values, asynchronous buffer lifetimes, CRUD and thread APIs require
their own runtime refinements. This delivery adds no library/API or ambient include
search and requires no rebuild of the selected runtime.

Current setup/boot acceptance is maintained in [the central checkpoint](../../ACCEPTANCE.md#current-checkpoint); historical guest witnesses above do not
constitute whole-machine boot acceptance.

The current hosted boot integration and remaining acceptance are tracked in
[the complete boot path](../../../SETUP.md#hosted-boot-critical-path);
this directory does not supply enrollment or boot authority.

## OF128 ordinary files: host backend before guest binding

[The durable-storage review and file contracts](../../ORDINARY_FILES.md) define the proposed
minimal protected file operations. Existing upload/download probes transfer
compiler artifacts; they are not a general file API. Ordinary contents are plain
bytes, while metadata and protected live handles remain separate. OF128 itself supplied no C header; GF130-R1 now adds the minimal protected
`anka/file.h` interface. OF128-R1 now implements a separate host-side Rust
backend and lifecycle witness; laptop Rust acceptance and the retained
fresh-process demonstration passed. OF128 merge to main is confirmed by the developer.
GF130-R1 enforces protected buffers in the local development runner; its synthetic
lab verifier still needs a production trust-anchor adapter.

[The ordinary-file roadmap](../../ORDINARY_FILES_ROADMAP.md) prioritizes concurrency
and lifetime contracts, the protected guest file interface and shared bounded
reader/writer helpers. Initial clients are `cat`, `wc`, literal-search `grep`,
`head` and `tail`. File following and thread sharing need separate explicit
semantics; no tool, guest C binding or thread support is implemented by this note.

[FS129](../../FILE_SNAPSHOTS.md) now specifies independent handles, snapshot
reads, in-flight buffer custody and deletion/refund ordering; laptop formal checks
passed. [FS129-R1](../../FILE_SNAPSHOTS_RUNTIME.md) now supplies a configurable
local multi-handle Rust service with laptop runtime acceptance passed (2,291
release library tests passed, zero failed, 24 ignored). It uses host Rust borrows.
[GF130](../../GUEST_FILE_INTERFACE.md) adds opaque-handle, protected-buffer,
completion and cleanup contracts, with laptop formal acceptance confirmed.
[GF130-R1](../../GUEST_FILE_RUNTIME.md) now adds minimal protected C bindings
and actual guest lifecycle/readback programs. Laptop runtime acceptance passed;
GF130-R1 is merged by developer confirmation.
FT131 supplied-capability `cat`/`wc` are accepted and merged; DR132 directory
runtime acceptance passed. Shell workflows remain open.
The ordinary call ABI is unchanged; dedicated protected file intrinsics carry
the extra pointer lanes without exposing scalar file descriptors.


## FT131-R1 current file tools

GF130-R1 is laptop accepted and merged; older pending labels above are historical.
FT131 formal acceptance also passed. `cat.c` and `wc.c` now share
`userspace/include/anka/file_tools.h`: bounded snapshot reading, exact byte output,
LF/byte counts, bounded decimal rendering and cleanup. The helper uses existing
file intrinsics and `write_bytes`; it adds no separate runtime library or ABI.
[Runtime gate and usage](../../FILE_TOOLS_RUNTIME.md); focused laptop guest execution acceptance passed; FT131 is merged by developer confirmation.

## DR132-R1 directory helpers

Directory helpers live in `include/anka/directory.h` and use existing protected
file intrinsics. No duplicate file-content library or new compiler opcode is
introduced. Existing cat/wc work through an explicitly supplied nested file scope.
[Directory runtime](../../DIRECTORIES_RUNTIME.md); laptop runtime acceptance passed.
