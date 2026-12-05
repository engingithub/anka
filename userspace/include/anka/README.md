# /include/anka

Location for explicit Anka64 guest-interface headers. This directory is not an
ambient include search path and has no associated runtime authority.

The include-only guest preprocessor resolves exact quoted names from the supplied
source bundle. The ordinary `anka rebuild --include FILE` command supplies each
file under its basename; callers of the source-bundle API may choose other exact
logical names. No host filesystem fallback, macros or conditional includes are
implied. CC_B itself remains a bootstrap compiler, not a header preprocessor.

The supported allocation declarations are currently in `../stdlib.h`; include
them explicitly when needed. Protected pointer and call rules are specified in
[ARCHITECTURE.md](../../../ARCHITECTURE.md), not by host C layout conventions.

The [agreed sequence](../../../DESIGN_NOTES.md#boot-then-compiler-plan) completes boot
before broad guest compiler enrichment. Explicit headers and reusable guest
libraries are part of that later work; no new library/API or ambient include
search behavior is introduced by the plan. File CRUD and thread interfaces depend
on separately specified and implemented OS services.

Current setup/boot acceptance is maintained in [the central checkpoint](../../../docs/ACCEPTANCE.md#current-checkpoint); historical guest witnesses above do not
constitute whole-machine boot acceptance.
