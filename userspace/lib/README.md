# /lib

## Current integration status (2026-12-05)

The HB117 hosted adapters do not become guest libraries. Guest library expansion remains a follow-up after real boot acceptance, with explicit source/header dependencies and the existing protected execution contracts.

SU116/HB117 is merged to `main`. Laptop Python, focused Rust, full release library,
release build and compiled CLI checks passed. Real public hosted boot, fresh-process
restart and revocation acceptance remain pending. See [the current runbook](../../SETUP.md#hosted-boot-runbook).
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

The [agreed sequence](../../DESIGN_NOTES.md#boot-then-compiler-plan) completes boot
before broad guest compiler enrichment. Explicit headers and reusable guest
libraries are part of that later work; no new library/API or ambient include
search behavior is introduced by the plan. File CRUD and thread interfaces depend
on separately specified and implemented OS services.

Current setup/boot acceptance is maintained in [the central checkpoint](../../docs/ACCEPTANCE.md#current-checkpoint); historical guest witnesses above do not
constitute whole-machine boot acceptance.

The current hosted boot integration and remaining acceptance are tracked in
[the complete boot path](../../SETUP.md#hosted-boot-critical-path);
this directory does not supply enrollment or boot authority.
