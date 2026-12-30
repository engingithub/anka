# TC194 — conditional function pointers in both AnkaCC compilers

Base revision `6fd0742`. The same compiler change applies to MCPUR2 and
standalone QEMU. No changes to nano, target headers, resource limits,
the linker, kernel or protected call machinery.

## Exact nano 9.3 inventory

[Machine-readable inventory](../scripts/fixtures/callable-conditional/nano.json)
pins 16 editor units and two shared headers. Review covered 178 lexical
question marks after removing comments and literals, including nested
operators, macro definitions and inactive branches. The inventory script
checks the two reviewed operand patterns against PP136 feature markers
and pins all member hashes so changes require another source review.

| Source | Context | Arms | Type |
|---|---|---|---|
| files.c 1525 | initializer | fclose / fflush | int (*)(FILE *) |
| global.c 532 | return | sc->func / NULL | void (*)(void) |
| nano.c 1607 | assignment | shortcut->func / NULL | void (*)(void) |
| prompt.c 464 | assignment | shortcut->func / NULL | void (*)(void) |
| prompt.c 767 | assignment | shortcut->func / NULL | void (*)(void) |

All five sites are selected. Source selection and successful compilation
are separate checks. The stock sweep stops earlier at libgen.h in files.c,
atoi in global.c, SA_RESETHAND in nano.c and a direct return of NULL in
prompt.c at line 449. Twelve units preprocess and three yield matching
objects. The TC193 port reaches the actual nano.c conditional in both
compilers. Reduced fixtures cover the other contexts. A separate compile
uses the target stdio.h declarations for fclose and fflush.

## Implementation

Stage3 and ABI2 already handled integer zero and matching function
designators. The target stddef.h expands NULL to ((void *)0). The cast
discarded the proven zero marker, so the conditional merged the callback
into void * and assignment failed with diagnostic 9.

Both cast paths retain the null marker only for an accepted integer zero
cast to plain void *. The existing conditional null rules then select the
other pointer type in either arm. For two non-null pointer types involving
a callable, qcfcommon requires qacompat before object-pointer merging.
An ordinary void * variable, even one initialized to zero, cannot substitute
for this constant. The existing branch emission, snapshots, callable
metadata and indirect-call checks remain in force. The shared null marker
also lets an object pointer retain its type when paired with this NULL.
Direct assignment or return of a void-pointer NULL to a callback outside
a conditional remains a separate conversion issue.

The TC193 port next stops at nano.c line 1666, casting implant to
functionptrtype. The source declares implant as void (const char *) and
the destination expects void (void). That cast remains rejected.

## Verification

Run `bash scripts/check-anka110-callable-conditional-runtime.sh --probe`
and then `bash scripts/check-anka110-callable-conditional-runtime.sh --all`.

* --gnu checks the inventory, the TC193 source variant and the stock sweep.
* --native compares object bytes and diagnostics across both compilers.
  Six accepted programs include a two-module link in both orders and
  a null call reserved for a protected fault. Ten invalid programs must
  fail without output. The suite also runs bootstrap, TC180 and TC172 tests.
* --formal checks 152 Kleis examples and disproves their negations.
  The model covers type selection, null marking and conditions for a live
  selected callable. These examples do not execute the compilers.
* --probe runs the shared native cases, then uses guest ankald to relink
  the nano and null-call fixtures. Each launches twice. Expected results
  are Exited(42) for nano and ProtectionFault for the deliberately invoked
  null pointer.
* --all adds the full checks and the guest fixed point with 16 shared cases
  on both compiler paths. Rust execution is reserved for laptop acceptance.
