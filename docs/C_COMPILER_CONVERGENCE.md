# AnkaCC C23 convergence and protected-library roadmap

**Next independent measurement — [C23 conformance audit](C23_CONFORMANCE_AUDIT.md).**
Run this work alongside nano. Start with pinned GCC language cases and
the winspool/stdtests header inventory. Record prerequisites and expected
diagnostics before drawing conclusions about coverage.

**TC152 accepted (2026-12-23):** [developer laptop acceptance](INTEGER_HEADER_ACCEPTANCE.md) confirms 652 positive / 652 explicitly disproved hostile Kleis witnesses, ten Python checks, 127 native tests plus preflight, the exact complete-byte compiler fixed point (777,896-byte AOM / 506,448-byte linked image), both protected compiler paths and eight fresh launches returning 42 with zero ABI-2 transient retention. Full ordinary Rust regression: **2,591 passed, zero failed, 53 ignored; 3,160.26s**. [Runtime implementation](INTEGER_HEADER_RUNTIME.md) supplies truthful target `stdint.h`, shared `inttypes.h` aliases, checked PP136 constant tokens and generated target facts. The [pinned dependency audit](INTEGER_HEADER_DEPENDENCY_AUDIT.md) advances regex to `libintl.h` and three gettext printf-support units to the unsupported exact `int32_t`. No invented integer ranks, pointer round trips, budget increases or remote Rust build/test.

[TC151](ARRAY_COUNT_RUNTIME.md) adds GNU checked fixed-array counting through
the existing canonical type graph in both paths. Native diagnostics pass;
the [laptop exact compiler fixed point, guest witness and full ordinary regression](ARRAY_COUNT_ACCEPTANCE.md) pass. The TC151 formal gate also passed corrected-Kleis revalidation. This portability
extension does not change the C23 language target.

**Integrated TC146/NE147/SA148/SM149 acceptance (2026-12-22):** [developer laptop evidence](SIGNAL_TERMINAL_ACCEPTANCE.md) confirms nine terminal tests, the protected C terminal callback (exit 42), all 15 SM149 and 14 NE147 focused tests, both storage preflights, exact compiler fixed point (770,520-byte AOM / 500,208-byte linked image; both guest paths exit 42), and the uniform ordinary Rust regression: **2,583 passed, zero failed, 50 ignored (3,039.10s)**. The trusted reference terminal remains distinct from physical terminal/curses and guest-built nano. Next: rerun the pinned dependency audit.

**SM149 selected runtime acceptance (2026-12-22):** [protected session authority](SESSION_AUTHORITY_RUNTIME.md) is implemented as an opt-in trusted, protocol-independent reference registry with sealed NE147 backing. [Developer laptop evidence](SESSION_AUTHORITY_ACCEPTANCE.md) confirms 373 positive / 373 hostile formal witnesses, all 15 SM149 and 14 NE147 focused runtime tests, both compiler storage preflights and the exact SA148 complete-byte fixed point with both guest paths returning 42 (669.10s). That earlier selection did not include the full ordinary Rust regression; the subsequent integrated acceptance above now covers it. No guest ABI, POSIX/kernel policy, compiler source or existing Kleis contract change.


**SM149 session authority (formal checkpoint, 2026-12-22):** [common contract](SESSION_AUTHORITY.md) before SA148 trusted terminal integration; independent session/member/attachment/operation authority, configurable resource and control reservations, and NE147 refinement. Formal checks passed in the work environment and subsequently on the developer laptop (373 positive / 373 hostile). NE147 and SA148 formal regressions passed. This formal-only checkpoint introduced no runtime or protocol changes. Nano remains the immediate implementation target.

**SA148 ordinary local adapter accepted (2026-12-22):** [developer laptop evidence](SIGNAL_ADAPTER_ACCEPTANCE.md), [contract](SIGNAL_ADAPTER.md) and [implementation](SIGNAL_ADAPTER_RUNTIME.md). Formal checks passed (213 positive / 213 hostile); ten native C diagnostics, selected storage preflight and complete-byte fixed point (AOM 770,520 / image 500,208 bytes), both guest paths exit 42 on fresh launches. Full regression was not part of this earlier selection; trusted reference-terminal admission/provenance and cancellation have since passed, while the pinned nano port remains open; no POSIX semantics or new permissions in the kernel.

**TC146 checked integer implementation checkpoint, 2026-12-22:** [implementation and evidence](CHECKED_INTEGER_RUNTIME.md) cover C23 checked add/subtract/multiply through both AnkaCC paths. The developer confirmed all 342 positive and 342 hostile Kleis witnesses. Native compiler diagnostics and a fresh pinned audit pass their scoped checks; the audit advances regex to `stdcountof.h` (`lib/regex_internal.h:31`). The [developer laptop guest acceptance](CHECKED_INTEGER_ACCEPTANCE.md) confirms the exact complete-byte fixed point and both protected guest paths (594.84s); the full ordinary Rust regression is not shown. This does not establish complete upstream library acceptance.

**NE147 native event/process control (formal checkpoint):** [native contracts](NATIVE_EVENTS.md) separate capability-scoped event channels, atomic waits, optional bounded upcalls, lifecycle control, operation cancellation and terminal sessions from POSIX behavior. All 251 positive and 251 hostile witnesses pass. The formal-only packet introduced no kernel or header implementation; see the subsequent wait-first runtime checkpoint.

**NE147 runtime evidence:** laptop build and 14 focused tests passed twice; ordinary regression reported 2,557 passed, 1 failed (TC145 storage selection), 48 ignored; the exact corrected-profile test passed 1/1 on the developer laptop. See [runner correction](NATIVE_EVENTS_REGRESSION_FIX.md). No compiler or POSIX ABI changes.

**TC145 functional acceptance complete, 2026-12-22:** [protected stdio
and checked formatting](STDIO_FORMATTING_RUNTIME.md) passes all 27 focused checks, the
unchanged exact compiler fixed point, and Stage-3/ABI-2 fresh file-backed
launches returning 42. Full ordinary regression: **2,543 passed, zero failed,
47 ignored in 2,839.62s**. The [acceptance record](STDIO_FORMATTING_ACCEPTANCE.md)
distinguishes the supplied guest log from the reported full-suite summary.
The libraries reuse TC139/DR132/GF130/FS129 with configurable, publication-bound
resource policies. The historical TC145 audit reached
`stdckdint.h` in regex and `signal.h` in nano. Generated configuration, complete
dependency builds and interactive nano acceptance remain open.

**Historical TC144 dependency audit, 2026-12-21:**
[207 source units and 20 probes](NANO_DEPENDENCY_AUDIT.md) were checked on merged
`main` (`796765f53f39982bf286288305ea723692c2d913`) with native PP136 and both
AnkaCC paths. Five-argument, callback and variadic-declaration probes now pass.
Of 61 complete nonempty source units, 25 compile in both paths; all 35 accepted
unit/probe artifact pairs are byte-identical. At that revision regex stopped at `stdio.h`,
nano at `signal.h`, and libiconv at unresolved generated `iconv.h`. No source
sweep resource refusal occurred; usage and reservations are recorded separately.
TC145 now supplies stdio and formatting as described above. Truthful package
configuration and full dependency/nano acceptance remain open.

**TC144 functional acceptance complete, 2026-12-21:** protected function pointers,
extended fixed arguments and typed variadics pass the exact compiler fixed point,
Stage-3 and ABI-2 guest construction, fresh launches and cleanup. The dedicated
guest witness passed in **584.28s**; the full ordinary suite passed **2,525 tests,
zero failed, 46 ignored in 2,916.32s**. All 47 focused prerequisites, P107 and four
frame-loader checks passed. The [acceptance record](CALLS_ACCEPTANCE.md) keeps
these evidence scopes separate. TC144 is now merged to `main`, verified at
`796765f53f39982bf286288305ea723692c2d913`; this audit does not rerun guest acceptance.
Nano remains the immediate milestone.

**TC143 functional acceptance complete, 2026-12-18; subsequently merged to main (developer confirmed).**
[Compact emission](COMPACT_EMISSION_RUNTIME.md) uses four-byte instructions
through active CC_B, Stage-3, ABI-2, AOM v4, manifest v6 and the guest linker.
The [laptop acceptance record](COMPACT_EMISSION_ACCEPTANCE.md) combines the
successful guest/fixed-point run, all 33 corrected focused checks and P107, and
the developer-reported full regression: **2,503 passed, zero failed, 45 ignored
in 1,726.00 seconds**. The exact comparator remains unchanged. All 15 earlier
regression failures are closed. Retain the per-selection evidence; the original
three performance benchmarks remain to be repeated. Nano is the next priority;
general peepholes/register allocation remain post-nano.

**TC142 accepted, 2026-12-18:** [unions, character classes and locale support](UNIONS_LOCALE_RUNTIME.md)
pass the focused protected cases, exact compiler fixed point, all 22 Stage-3
modules and all 22 ABI-2 modules, with two fresh linked runs per profile. The
[corrected full ordinary regression](UNIONS_LOCALE_ACCEPTANCE.md) passes
**2,490 tests, zero failed, 45 ignored in 3,365.09 seconds**. ABI-2 previously
passed in 3,098.55 seconds. The inherited oversized-fixture quota is corrected
using the existing configurable storage profile; explicit owner/global denials
remain tested. TC142 runtime acceptance is complete. Nano remains the priority;
after compact emission, measured dependency blockers include stdio/signal, generated configuration and
remaining C/call support. Complete upstream dependency builds remain open.

**TH141 continuation, 2026-12-17:** [integer limits and package headers](DEPENDENCY_HEADERS.md)
pass both native compiler/linker paths and extend the Kleis model to 235 matched
witness pairs. The real gettext `plural.c` now reaches unsupported `union`;
regex reaches `ctype.h`. Header generation preserves exact versions, authority
and cumulative configurable budgets. The [extended laptop probe](DEPENDENCY_HEADERS_LAPTOP_ACCEPTANCE.md) now passes
the exact fixed point and both guest profiles in 498.57 seconds. Compiler
implementation and fixed-point source bytes are unchanged.

**TH141 implementation checkpoint, 2026-12-16:** [target headers/configuration and
line control](TARGET_HEADERS_RUNTIME.md) implement the selected partial headers,
protected errno accessor, truthful fact generation and bound PP136 source maps.
Both native compiler paths and the 101-test native runner pass. The refreshed
191-unit dependency audit advances the concrete blockers. The laptop build,
37 focused tests, fixed point and ABI-2 continuation now pass; Stage-3 passed in
the preceding run. [Acceptance by run](TARGET_HEADERS_ACCEPTANCE.md) records
source identities and the 478.52-second continuation. Full ordinary regression
passed on 2026-12-17: 2,468 passed, zero failed, 42 ignored in 2,714.86 seconds.

**TC140 implementation checkpoint, 2026-12-15:** [globals/static storage and
linkage](STATIC_STORAGE_RUNTIME.md) now extend both compilers, AOM, the guest
linker and protected loaders. Native diagnostics pass, including declaration,
initializer, private-name/public-type and relocation controls. The exact fixed
point and ABI-2 service suite pass on the laptop. All six ordinary-suite failures
now pass the [eight focused checks](STATIC_STORAGE_REGRESSION_ACCEPTANCE.md);
the dedicated Stage-3 suite now passes in 288.34 seconds.
[Final acceptance](STATIC_STORAGE_ACCEPTANCE.md) closes the last known test blocker. The formal 301 positive/301 hostile
checks remain separate. Target libraries still require AnkaCC builds with exact
upstream and Anka port identities.

**TC139 accepted scope, 2026-12-15:** both C compilers now lower
array typedefs, nested/parenthesized array declarators, inferred outer bounds and
pointer-to-array forms. ATY1 version 3 compares public record/array graphs across
modules. Protected path resolution and independent directory streams reuse
DR132/GF130/FS129 through the new real `dirent.h`/`anka/path.h` library.
[Scope, resource preflight and laptop command](NANO_ADAPTERS_RUNTIME.md).
**TC139 laptop acceptance is recorded:** both dedicated guest suites and
the exact fixed point passed. The earlier full library had 2,438 passes
and one failed test; the corrected P107 now passes separately in 510.11 s.
[Acceptance by run](NANO_ADAPTERS_ACCEPTANCE.md) records 262 native
checks, 14 watchdog checks and the successful continuation.
The [refreshed nano audit](NANO_ADAPTER_TARGET_AUDIT.md)
accepts 35/45 paired probes and advances all 16 units to missing `regex.h`.
Truncation, atomic append and replacement rename remain separate backend gaps;
stdio/metadata/seek bridges and complete nano acceptance remain open.

**TC138 acceptance, 2026-12-14:** both compiler paths implement the remaining G03 control-flow/operator group with checked updates, typed pointer/structure choices, lexical lifetime transitions and selected resource budgets. Both dedicated guest paths and the exact fixed point passed; the sole reported library failure passed a focused P107 rerun. [Acceptance by run](CONTROL_FLOW_ACCEPTANCE.md) records the evidence. TC139 refreshes the native nano audit above.

## TC137 — implementation and remaining coverage

[Implementation scope and acceptance](TYPES_INTEGERS_RUNTIME.md) replaces the formal-only status for integer tokens, ranks/conversions, checked arithmetic and source policy. Native and dedicated guest checks passed; all six reported library regressions passed focused reruns. TC139 implements nested array declarators/array typedefs and anonymous public record compatibility within G02; its focused Rust and dedicated guest acceptance passed, and the corrected P107 closes the reported regression. G06 global storage was subsequently accepted in TC140; the protected call-transport part of G07 is now accepted in TC144. TC145 covers formatting and [TC170](TC170-aggregate-parameters.md) adds fixed by-value record parameters.

**PP136 preprocessing, 2026-12-13:** [implementation and acceptance evidence](PREPROCESSING_RUNTIME.md) cover conditionals, macros, continuations and authorized headers. The 235 positive/235 hostile Kleis witnesses and original 142 native checks passed; the added fixture check also passes. The reported library regression is closed: 2407 tests passed in the full run, and corrected P107 passed separately. The original native nano baseline without a target profile stops at the missing authorized Anka `config.h`; the target audit below advances it to missing `dirent.h`. The two dedicated PP136 guest witnesses have separate acceptance records.

> **TC135 acceptance, 2026-12-12:** the structures baseline is merged. The integration/current-request follow-up passed 157 native checks, 14 watchdog checks, 73 positive and 73 hostile integration witnesses, the full release library (2,400 passed, zero failed, 29 ignored), and all ten explicitly selected guest tests. The developer confirmed this follow-up merged into `main`. [Correction and verification](STRUCTURES_INTEGRATION_IMPLEMENTATION.md).

## Target audit, 2026-12-13

The [target configuration](NANO_TARGET_CONFIGURATION.md) and [concrete gap list](NANO_GAPS.md)
record 16 full-source preprocessing diagnostics and 45 paired C probes. Reuse
existing scalar typedefs, simple enums and separate struct typedefs; extend the
actual missing forms. Record the discovered octal-token correctness defect
separately from syntax rejection. TC137 subsequently implemented and accepted the
reported type/integer additions and compiler-source admission path. Remaining
declaration forms and source-derived blockers are tracked in the gap list.
The original diagnostic checkpoint itself added no compiler/runtime semantics.

## Active target: complete the measured nano gaps, 2026-12-13

TC134, TC135 and its integration, PP136 preprocessing, and TC137 types/integers
are accepted and merged. The pinned upstream baseline and partial target audit
are established: 26/45 paired compiler probes pass, while all 16 editor units
stop at unavailable `dirent.h`. The [concrete gaps](NANO_GAPS.md) and
[nano milestone roadmap](NANO_MILESTONE_ROADMAP.md) now drive real target headers,
remaining declarator and pointer-operation gaps, global/static storage,
callbacks/variadics and runtime/browser-terminal integration. Advance the
existing per-unit blocker ledger; a complete production configuration and
successful guest nano build remain open.

Reuse TC135's local/nested aggregates, fixed pointer/structure arrays, typed
copying, nested/designated initialization, structure/array `sizeof` and protected
member lifetime. TC140 now implements globals/static storage; its laptop runtime acceptance remains open.
[TC171](TC171-calloc.md) adds checked protected `calloc` to both paths.
Laptop acceptance verified the exact CC2 fixed point and all 34 cases
on both protected compiler paths.
Bootstrap capacity is operator-selected with a default of 512 functions.

[TC184](TC184-gettext.md) adds a native libc gettext provider for linked
UTF-8 GNU MO catalogs. Both compiler paths passed seven laptop cases and
the exact CC2 fixed point. With TC183 folding and the native provider,
the protected-index regex unit links in both orders with either C32
selection. All 37 imports resolve and 118 references match per selection.
Execution of GNU regex in the guest remains open.

[TC183](TC183-case-folding.md) adds file-scope functions returning
pointers to complete arrays. Both compiler paths passed 29 laptop cases
and the exact CC2 fixed point. The opt-in GNU folding provider brings the
native audit to 34 of 37 direct imports and 108 compatible references
per C32 selection. Three gettext imports still block linking.

[TC182](TC182-regex-providers.md) adds protected flat struct values
to Stage3 and ABI2. Both compile unchanged GNU dynarray finalize.
The laptop verified the exact CC2 fixed point and 28 cases on each path.
The native audit matched 33 of 37 protected-index regex imports and
checked 103 compatible references per C32 selection. Case folding and
three gettext imports still block linking.

[TC181](TC181-postfix-chain.md) supports chained postfix updates and
preserves qualified pointer cells during initialization and aggregate
copying. Laptop acceptance verified the exact CC2 fixed point and 30 cases
per compiler path. Both native paths compiled the complete protected-index
regex unit to identical 5,519,296-byte AOMs. The linker probe identified
37 imports to resolve before execution.

[TC180](TC180-callback-storage.md) allows implicit conversions between
`void *` and pointers to callback storage while retaining the restriction
on direct callback conversions. Z3 verified 20 assertions and disproved
all 20 negations. The laptop verified the exact CC2 fixed point and all
24 cases on both Stage3 and ABI2. At TC180 the protected-index variant reached
`lib/regexec.c:2011` on both paths. Stock GNU stops at `lib/regcomp.c:2614`.

[TC179](TC179-regex-index.md) passes a protected snapshot of the GNU
subexpression index through the existing callback ABI. All 23 Kleis
checks and 31 native cases passed. At TC179, stock GNU stopped on line 2614 and
the optional port reached line 3510. Laptop acceptance verified the
exact CC2 fixed point and all 31 cases on both Stage3 and ABI2.

[TC178](TC178-fallthrough.md) supplies gnulib's portable FALLTHROUGH
fallback through the partial regex configuration. Both compilers passed
35 native cases and advanced to uintptr_t at lib/regcomp.c line 2614.
All 16 Kleis checks passed. Laptop acceptance verified the exact CC2
fixed point and all 35 cases on both Stage3 and ABI2.

[TC177](TC177-loop-termination.md) recognizes omitted-test for loops
without a break targeting the loop. Both compilers passed the 51 native
cases and advanced past GNU postorder and preorder to FALLTHROUGH at
lib/regcomp.c line 2054. All 46 Kleis checks passed. The laptop verified
the exact CC2 fixed point and all 51 cases on both Stage3 and ABI2.

[TC176](TC176-btowc.md) supplies protected `btowc` and the `btoc32`
interface selected by GNU regex. All 38 Kleis checks and 36 native cases
passed. Both paths advanced to `lib/regcomp.c` line 1238. The laptop
verified the exact CC2 fixed point and all 36 cases on both Stage3 and ABI2.

[TC175](TC175-abort.md) implements protected direct `abort()` calls.
Both compilers passed 43 native cases and advanced the GNU regex probe to
`__btowc (ch)` at `lib/regcomp.c` line 892. The 34 Kleis checks passed.
The laptop passed `--all`, verifying the exact CC2 fixed point and all
43 cases on both Stage3 and ABI2.

[TC174](TC174-sizeof-strings.md) folds ordinary string literal sizes in
integer constant expressions. Both paths passed the 49 native cases and
advanced the GNU regex probe to `abort ()` at `lib/regcomp.c` line 528.
All 37 Kleis checks passed. The laptop verified the exact CC2 fixed
point and all 49 cases on both Stage3 and ABI2 with `--guest-only`.

[TC173](TC173-braced-strings.md) supports braced ordinary string literals
in character array initializers. The TC173 probe passed the GNU message array and
reached the index expression at `lib/regcomp.c` line 182. Formal and native
checks passed. The laptop verified the exact CC2 fixed point and all 46
cases on both Stage3 and ABI2.

[TC172](TC172-function-parameters.md) adjusts direct, grouped and unnamed
function parameters to protected callback pointers. The TC172 native probe
passed the tree visitor declarations in `lib/regcomp.c` and reached line 177.
Laptop acceptance verified the exact CC2 fixed point and all 45 cases
on both protected compiler paths.

TC170 adds fixed by-value struct and union parameters for the GNU regex token
case. Aggregate returns and unnamed aggregate arguments remain open. The broader C23 inventory below remains in force.

Status: planning baseline, 2026-12-06. This roadmap implements no library, ABI or protection changes. The accompanying
[TC125 unary-minus slice](../DESIGN_NOTES.md#compiler-unary-minus) is accepted and
merged after p107, repaired C5 and full-suite laptop acceptance.
[TC126 storage profiles](COMPILER_STORAGE_PROFILES.md) are implemented with
formal and laptop Rust acceptance passed; merge to main is confirmed by the developer. This is part of the
[compiler enhancement plan](../DESIGN_NOTES.md#compiler-evolution-plan).
TC127 scalar `>`/`>=` has passed formal/native and laptop Rust acceptance in both
compiler paths. [Acceptance evidence](ACCEPTANCE.md#compiler-comparisons); merge to main is confirmed by the developer.

## Earlier accepted compiler slices, 2026-12-09 through 2026-12-12

The [nano gap short list](NANO_COMPILER_TARGET.md#short-list-of-c-gaps) records
arithmetic, strings, aggregates, globals, types, callbacks/variadics and preprocessing.
[TC133 division/remainder](DIVISION_REMAINDER.md) implements the first slice in
Stage-3 and ABI-2 using checked CPU `DIV`/`REM`: signed 64-bit int, char promotion,
truncation toward zero, checked exceptions and short-circuit behavior. Laptop
language/native/CPU-formal checks, ISA/CPU tests, shared Stage-3 execution and the
TC133 ABI-2 service test passed. The final continuation also passed both GF130
dispatcher tests, complete C5/TC123/TC124/TC125/GF130 and TC126 retained-suite
acceptance. [Focused acceptance is complete](DIVISION_REMAINDER_RUNTIME.md#final-focused-laptop-acceptance);
the subsequent developer-reported full release suite passed **2,339 tests, zero
failed, 25 ignored (513.04s)**, and merge to main is confirmed.
[TC134: one integrated strings PR](STRINGS.md) is accepted and merged, extending Phase 7
into Stage-3/ABI-2 and implementing the named byte-string/memory library scope.
The first task's 113/113 Kleis foundation checks are laptop confirmed. The
[literal/library contracts](STRINGS_SEMANTICS.md) extend the delivery gate to
536 positive / 536 hostile checks and cover the named 28-function scope.
The [nano dependency inventory](NANO_STRING_INVENTORY.md) remains the target;
both complete string guest suites passed in the sixth laptop run. Its later
P107 registry failure is repaired and accepted in the seventh run, which also
passes C5, TC133 and TC126. The eighth run passes the full release library suite
(2,364 passed, zero failed, 27 ignored; 586.26s), completing runtime acceptance.
[PR #80](https://github.com/engingithub/anka/pull/80) was confirmed merged into `main` on 2026-12-12. The
earlier length-based text literals and their guest tests remain implemented evidence;
TC134 adds their ordinary C token path and protected payload views. See the
[implementation inventory and CPU comparison](STRINGS_CPU_REVIEW.md). Apply the
[Apple-first review rule](../DESIGN_NOTES.md#apple-first-operation-review) before
choosing CPU-facing mechanisms.

## Direction and precedence

**AnkaCC is a self-hosting C23 compiler under development for Anka64, with
documented protection-related restrictions.** This names the language target,
not a completed conformance certification. Earlier feature checkpoints are
implementation evidence, not a distinct language specification.

The goal is to converge toward ISO C language and library behavior while keeping
Anka64's protected-data restrictions intact. **Protection takes precedence over
compatibility.** We will not weaken pointer authenticity, bounds, lifetime,
rights, custody, authority checks or protected storage separation to accommodate
an otherwise unsupported C operation.

Where both requirements can be satisfied, implement standard behavior. Where
there is a demonstrated conflict, retain the restriction, document the exact
compatibility departure and provide an explicitly named protected alternative.
Rust standard-library patterns are a design reference for these alternatives.
This does not commit to porting Rust's library, adding Rust syntax, importing its
ABI, implementing a borrow checker, or providing an `unsafe` protection bypass.

A required ISO operation that remains unsupported is a conformance gap even when
its rejection is intentional. Do not rename such a gap “implementation-defined,”
or claim full ISO conformance because an alternative API exists. Equally, do not
assume every protected-pointer representation conflicts with C. Establish each
conflict against a specific requirement and a concrete program first.

The published reference target is **C23, ISO/IEC 9899:2024**. Use earlier editions
for comparison and incremental milestones, not as an unannounced final target.
A C17 staging profile remains a possible decision, not an already selected mode.
Track later WG14 revisions separately; draft proposals do not silently change the
target. Freestanding is the first environment to assess. It reduces environment
and library obligations; it does not excuse missing mandatory core-language requirements.
Hosted-library coverage is a later track. Anka's “hosted boot” is not evidence of
an ISO C hosted implementation.

## Concrete external target: GNU nano 9.3

**Order agreed 2026-12-12:** native C/compiler-library improvements and the
necessary ISA/fabric changes first; working nano 9.3 next; LLVM work afterward.
Working nano includes interactive editing and protected save/reopen acceptance,
not compilation alone. [LLVM future work](LLVM_FUTURE_WORK.md) records the later
integration questions. This milestone does not require completion of the entire
C23 roadmap, and it does not freeze subsequent C, ISA or fabric development.

The developer selected compilation of the supplied nano 9.3 source as a concrete
compiler target, except where a construct has a demonstrated conflict with
Anka's protection gates. Small witnesses remain regression tests; they must not
define the ceiling of supported C. The prerequisite directory baseline now has
accepted [DR132 contracts](DIRECTORIES.md) and focused
[laptop runtime acceptance](DIRECTORIES_RUNTIME.md). The nano campaign remains
the next compiler target; it has not yet compiled.

See [the source review and acceptance target](NANO_COMPILER_TARGET.md). Preserve
upstream source where possible. Record a precise source location, violated
invariant and protected alternative for each exception. Unsupported ordinary C
is a compiler gap, not automatically a protection conflict. A tiny build may be
a diagnostic checkpoint; it does not replace nano 9.3 as the agreed target.

## What the accepted work establishes

TC-1 comments, TC-2 short-circuit logic, TC-3 checked `main` selection and TC-4
subscripting and TC-5 unary minus are accepted and merged by developer confirmation. TC124 includes
both compiler paths and the configurable compiler-trace repair. Its laptop
release library suite passed **2,236 tests, zero failures, 22 ignored**; the
explicit C5 integration test passed separately. See the
[acceptance record](ACCEPTANCE.md#compiler-subscript-accepted).

Self-hosting, fixed points, protected compilation/linking, durable artifacts and
real guest execution are substantial infrastructure. None measures the fraction
of ISO C implemented. Kleis witnesses establish the stated model properties;
they do not prove the whole compiler conforms. No conformance percentage or
freestanding/hosted conformance claim is made.

## Gap inventory

This is an initial engineering inventory, not a completed normative clause audit.
“Partial” means named supported forms exist; “missing” means an identified absent
feature; “audit” means coverage or exact semantics remain to be checked. Planned
alternatives are not implemented support. Split these rows into individually
traceable requirements during the first milestone.

| ID | Area | Current evidence and gap | Required next work |
|---|---|---|---|
| CCG-01 | Translation, tokens and diagnostics | Partial: comments and explicit source bundles work. Phase 7 retains its length-based UTF-8 profile; TC134 ordinary C literals, escapes and diagnostics passed focused guest acceptance in protected Stage-3 and ABI-2. Full translation phases and broader character/type profiles remain incomplete. | Inventory phases and lexical forms; preserve source locations; distinguish constraint violations from resource refusal. |
| CCG-02 | Preprocessing | PP136 implements object/function/variadic macros, conditional inclusion, continuations, stringizing, token pasting and both include delimiters with exact authorized bindings. Dedicated conformance and integration guests passed. | Complete truthful target headers/configuration and required predefined macros. General delegated-directory search is separate from the implemented exact bundle bindings. Preserve bounded expansion and dependency identity. |
| CCG-03 | Integer data model | TC137 implements documented widths/ranks, signedness, promotions, usual arithmetic conversions, narrowing, checked signed arithmetic and shifts, and unsigned wrapping/division. Formal, native and dedicated guest acceptance passed. | Supply target library typedefs such as `size_t` and `ptrdiff_t` against that model; complete remaining source-derived forms without importing host ABI assumptions. |
| CCG-04 | Expressions and evaluation | Short-circuit logic, typed subscripts, scalar comparisons and division/remainder are accepted. TC137 adds integer casts, `!`, `~`, mixed signedness and checked arithmetic. TC138 implements and has guest acceptance for `?:`, compound assignments and increments. [TC168](TC168-pointer-order.md) adds same-view protected ordering with laptop acceptance for 27 cases. [TC169](TC169-pointer-difference.md) adds signed element differences in the same authenticated view. Formal and native checks, the exact CC2 fixed point and all 29 cases on both protected guest paths passed. | Use the current pinned source audit to address remaining sequencing and same-object pointer operations. Do not infer all operators from accepted slices. |
| CCG-05 | Declarations and type system | TC137 adds inline tagged structure/enum typedefs, qualifiers, lexical declaration scopes, multiple local declarators and checked enum/array-bound expressions to existing structures/module evidence. | TC139 nested/parenthesized array declarators, array typedefs and anonymous public-record compatibility are accepted through both guest paths. TC142 adds accepted protected union forms; bit-fields and broader alignment forms remain gaps. |
| CCG-06 | Arrays and initialization | Partial: TC135 supports fixed local arrays of scalars, structures or pointers; TC137 adds fixed-array parameter adjustment. Supported initialization includes nested braces, `.member` and literal `[index]` designators, omitted zero/null leaves, character-array literals and array/structure `sizeof`. TC139 implements multidimensional and pointer-to-array forms and supported outer-bound inference, with both guest paths accepted. Variable-length arrays, brace elision and arbitrary constant-expression designators remain gaps. | Audit actual nano forms against this accepted scope; complete required decay, parameter and initialization behavior without reimplementing existing support. Keep edition-specific mandatory/conditional requirements visible. |
| CCG-07 | Objects, aliasing and copying | Partial: CF119 models, TC134 plain-byte operations and TC135 metadata-preserving typed aggregate copies/member lifetime are implemented within their accepted scopes. Complete object-representation semantics remain open. | Apply the protection-first decision process below to character access, copies, unions, alignment, effective types, subobjects and pointer representations. |
| CCG-08 | Storage duration and linkage | TC140 supplies globals/static locals, typed initialization and linkage across both paths. Native diagnostics, exact fixed point and ABI-2 service acceptance pass; all six ordinary-suite failures pass the eight focused checks. Stage-3 also passes in 288.34 seconds; [both guest paths are accepted](STATIC_STORAGE_ACCEPTANCE.md). | Scope/linkage matrix, tentative definitions, static initialization, per-instance mutable storage and required lifetime behavior. Initialization is distinct from durable restore. |
| CCG-09 | Calls and control flow | TC138 control flow and TC144 protected function pointers, extended fixed arguments and typed variadics are accepted, including both guest compiler paths and the exact fixed point. | [TC144 acceptance](CALLS_ACCEPTANCE.md) closes call transport. TC145 checked formatting has guest/fixed-point and full-regression acceptance. [TC170](TC170-aggregate-parameters.md) adds fixed by-value struct and union parameters. Formal and native checks passed. The laptop verified the exact CC2 fixed point and all 34 cases on each protected compiler path. |
| CCG-10 | [Floating point](Floating-point-roadmap.md) | Missing complete C floating types, operations, conversions and ABI. | Plan core language semantics independently of optional numerical extensions and later optimized hardware; document rounding and applicable library behavior. |
| CCG-11 | Standard headers and library | Partial selected-environment coverage: TC142 locale/Unicode, TC145 stdio, TC146 checked integer operations and SA148 ordinary local signal adapter have scoped guest acceptance. Existing `stdlib.h` declares `malloc(int bytes)`, not the ISO `size_t` signature; TC162 covers protected `realloc` and TC171 adds protected `calloc`. Further library coverage remains open. Names alone do not establish semantics. | Audit each header/function/type/macro by edition and environment. Keep Anka APIs clearly identified; evaluate protected alternatives where standard behavior conflicts. |
| CCG-12 | Startup and termination | Partial: TC123 chooses and validates `main`; this is not a complete hosted C runtime. | Define freestanding entry separately; later assess hosted `main` forms, arguments, termination, cleanup and environment obligations. |
| CCG-13 | Atomics, threads and special environments | Audit/planned: machine primitives are not a C memory model or library. | Determine mandatory/conditional facilities for the pinned edition; specify ordering, TLS, sharing, `volatile`, nonlocal control and any supported signals. Do not make POSIX a prerequisite. |
| CCG-14 | Translation limits and resources | TC126 storage and TC135 execution/aggregate policies are implemented. TC137 carries four configurable source roles plus output/table/work policy through compiler construction, loading and publication; dedicated guests exceed former 64-KiB and one-MiB source ceilings. | Measure actual nano resources as headers unblock full units. Keep independent representation, live-storage and work limits explicit; configurability alone does not establish standard minimum-limit conformance. |
| CCG-15 | C23 differences | Audit: the implementation has no complete edition-specific conformance inventory. | Track additions, changes and removals relative to earlier C, including new type/declaration facilities and header/library changes. Classify requirements before implementation. |

### Authorized header resolution

PP136 implements both `#include "..."` and `#include <...>` through exact
`(requester, delimiter, spelling)` bindings supplied with immutable source bundles.
Macro-generated header names acquire no extra authority. The actual guest
preprocessor passed conformance and integration acceptance, including refused
unauthorized headers. Existing GF130 literal include names remain valid bindings.

General configurable directory search is still future work. Reuse PP136 contracts
and DR132 directory authority to define search order, referring-file context,
authorized roots, shadowing and missing members. Pin chosen header contents to
the build's dependencies and bound traversal/expansion. There is no implicit
host-filesystem lookup or fallback. Target standard headers and libc adapters
are separate work; supporting angle syntax does not supply those headers.

Fixed local arrays containing protected pointers and typed structure copies
already work. TC170 extends typed copies to fixed parameters. Dynamic
pointer-bearing container relocation and aggregate returns remain open.

## Protected object semantics: decision procedure

For each operation, record the following before choosing an implementation:

1. Pin the edition, requirement and smallest example. Separate defined behavior,
   implementation-defined choices, unspecified behavior and undefined behavior.
2. Identify the protected invariant involved. Determine whether metadata-aware
   execution can preserve both the C result and that invariant.
3. If compatible, specify and verify that implementation. A different pointer
   representation or extra internal checks do not by themselves imply a departure.
4. If incompatible, retain protection, specify deterministic rejection and a
   protected alternative, and record the lost source compatibility. Do not silently
   provide different behavior under a standard API name.
5. Add positive and hostile Kleis witnesses, guest implementation tests and the
   exact diagnostic or runtime-fault expectation before closing the item.

Classify a restriction as an intentional departure only after this analysis.
Rejecting an operation for which C defines no behavior does not by itself create
a conformance gap. Rejecting required defined behavior does. A library substitute
cannot cure a core-language incompatibility.

| Operation | Protected requirement | Implemented scope and remaining work |
|---|---|---|
| Typed pointer/aggregate assignment | Preserve identity, generation, bounds and rights; never refresh expired authority. | TC135 implements metadata-preserving typed aggregate copy and member lifetime checks. General ownership transfer and relocating containers remain separate; copying a reference does not duplicate ownership. |
| Byte access or copying involving protected values | Never expose or reconstruct protected metadata through ordinary untrusted byte operations. | TC134 implements bounded plain-byte operations and rejects protected cells; TC135 supplies typed aggregate copy. General clone/move and full C object-representation equivalence remain unclaimed. |
| Pointer/integer conversion or union reinterpretation | No fabricated pointer, widened rights or forged executable identity. | Supported conversions only where the protected model permits them; explicit opaque handles otherwise. Do not promise optional integer-pointer round trips that cannot be provided. |
| Container relocation | No stale alias use, double ownership or partially published relocated state. | Typed relocation with a defined borrow/lifetime rule and atomic publication or specified failure state. |
| Persistent serialization | Stored bytes cannot resurrect a live pointer, permission or execution state. | Explicit data codecs and durable references resolved against current authority. |
| Indirect calls | Signature, executable identity and call/return authority remain checked. | Typed callable handles if conventional function-pointer operations cannot meet the rules. |

The existing conservative CF119 copy model remains unchanged. This document does
not authorize a raw-memory escape hatch or choose a new pointer ABI. Safe ordinary
C constructs should still be implemented where possible; Rust-inspired alternatives
are for genuine conflicts or useful additional APIs, not a reason to omit easy gaps.

## Rust-inspired library track

Use Rust's standard library as a reference for abstraction design, not as a
blanket safety endorsement. Its safe APIs operate with language/compiler rules,
and it also exposes unsafe raw-pointer operations. C wrappers cannot manufacture
Rust's static ownership guarantees. Anka contracts must identify what is checked
by the compiler, runtime/Fabric, library state and API admission. No operation,
including any trusted implementation helper, may bypass the protected-data rules.

| Pattern to study | Proposed Anka direction | Contract that must precede implementation |
|---|---|---|
| Slices and checked indexing | Typed bounded views; separate plain byte views from protected-value collections. | Element type, extent, rights, lifetime and index overflow; no view may widen access. |
| `Vec` and owned containers | Explicitly owned, quota-aware typed storage with fallible growth. | Initialization, relocation, alias invalidation, cleanup and failure atomicity; capacity is charged. |
| `Option` / `Result` | Explicit presence and success/error outcomes in C-facing APIs. | Discriminant and payload validity, documented output state on failure, no fabricated successful handle. |
| `Copy` / `Clone` / move distinction | Distinguish permitted duplication, resource-producing clone and transfer. | Type eligibility and ownership rules; copying bytes cannot duplicate unique ownership or mint authority. |
| I/O abstractions | Explicitly authorized reader/writer and durable-object handles. | Partial progress, EOF, revocation, cancellation and uncertain outcomes; no ambient filesystem authority. |
| Ownership and borrowing patterns | Controlled owned/shared/mutable access with auditable lifetime boundaries. | Enforcement design, stale-borrow rejection and cleanup; full static borrow checking is not yet planned or claimed. |

These are conceptual patterns, not adopted Rust types, generics, traits or concrete
C function signatures. Start with explicit typed C APIs and opaque objects where
appropriate. Before introducing a naming convention or descriptor, inspect the
existing Anka library and ABI and specify its enforcement. Retain a separate
compatibility layer only where it can truthfully implement the promised C behavior.

## Staged enhancement plan

**Stage 1 action — establish the [external baseline](C23_CONFORMANCE_AUDIT.md#first-baseline).**
Map each case to CCG-01 through CCG-15 as applicable. Begin with preprocessing,
paired native compilation and selected links on the developer laptop.
Publish a case ledger, skipped cases, first blockers and replay instructions.
Review false acceptance, wrong behavior and compiler divergence first.
Promote reduced examples to protected guest regressions as appropriate.

These milestones extend the existing roadmap; they are not an instruction to
implement all features immediately. TC125 / TC-5 is accepted and merged. TC126
storage profiles are accepted and merged. TC127 implements TC-6 scalar comparisons;
formal/native and laptop Rust acceptance passed; merge to main is confirmed by the developer. See the
[storage profile interface and boundaries](COMPILER_STORAGE_PROFILES.md).

| Stage | Planned work | Completion evidence |
|---|---|---|
| 1 — Inventory and immediate expressions | Refine CCG rows by selected edition/environment. TC-5 is accepted and merged; TC127 implements TC-6 scalar comparisons, with laptop Rust acceptance passed; merge to main is confirmed by the developer. | Requirement/test mapping, both compiler paths, exact semantics and accepted guest regressions. |
| 2 — Type and protection contracts | Set concrete data model; audit object/copy behavior, declarations and ABI; open explicit conflict records. | Positive/hostile contracts, implementation-defined choices documented, protected alternatives scoped before coding. |
| 3 — Core language and preprocessing | Conversions, declarations, initialization, storage, remaining expressions/statements and full required preprocessing. | Independent feature tests, valid/invalid programs and required diagnostics; source provenance retained. |
| 4 — Protected libraries and calls | Typed byte/value/container APIs, explicit errors, aggregate transport, callbacks and variadics as their contracts permit. | Real reusable guest clients; bounds, lifetime, quota, failure and authority tests; compatibility departures published. |
| 5 — Freestanding assessment | Required selected-edition core/header facilities, floating support, limits and C23 coverage. | Clause-level review with all unresolved gaps and deviations visible. Claim only the profile actually supported. |
| 6 — Broader applications and hosted coverage | Durable development workflow and application libraries; assess additional hosted C obligations separately. | Persistent application witnesses plus environment/library tests. No implication that files, threads, POSIX or shared libraries are already implemented. |

Stages overlap where dependencies permit. A milestone can deliver useful protected
C without qualifying for ISO conformance. If an intentional restriction conflicts
with a mandatory requirement, retain an explicitly documented Anka C profile rather
than weakening protection to close the checklist. No legacy 64-slot fallback or
old compiler mode is reinstated by this plan.

## Evidence, limits and maintenance

Each detailed requirement needs: ID, edition/clause, environment, mandatory or
conditional status, current implementation, exact gap, protection decision,
contract/tests, dependencies and acceptance evidence. Keep unsupported, audit-needed,
implementation-defined, intentional departure and implemented states distinct.
Update this inventory with every compiler enhancement; preserve historical results
without treating old tests as evidence for a changed implementation.

Use Kleis laws and hostile witnesses alongside independently derived language
tests, required diagnostic tests, real Stage-3 and ABI-2 compilation/execution,
fixed-point and affected publication/storage/restart gates. Differential tests
against other compilers are useful only with matched data models and defined
behavior; agreement alone is not a specification. Record external suite provenance
and license before adoption. Neither raw test counts nor self-compilation support
a percentage-complete claim.

Resource configuration must be explicit and charged before use. TC126 now
configures compiler-owner, shared-custodian, retained, transient and global storage
ceilings at fresh-service creation. It retains the 256 MiB default custodian
ceiling; operators can select a validated larger profile. Laptop acceptance has
passed; this does not establish ISO translation-limit conformance. Increasing a profile does not replace explicit artifact retirement or
resize physical pools. The broader stack/frame/local profile work remains planned. The parser's
128-local self-source regression budget is not a standard-wide source-variable
limit. The compiler trace's 4,096-record default and supported configurable range
are execution policies, not ISO translation-limit units. Review each relevant
compiler, preprocessor, linker and service limit against the chosen edition;
retain controlled failure when resources are exhausted. See
[resource profiles](../DESIGN_NOTES.md#compiler-resource-profiles).

The broader roadmap still includes durable storage, debugging, optimization,
service packaging and native/FPGA execution. These improve Anka but are not all
ISO C requirements. The roadmap changes no installed boot selection, identity, authority or runtime.
TC125 has passed laptop acceptance and is merged. TC126 has passed its separately
recorded laptop Rust acceptance; merge to main is confirmed by the developer. The
acceptance is based on the supplied test log, not this documentation update.

## References and source boundaries

Reviewed 2026-12-06:

- [ISO/IEC 9899:2024 publication](https://www.iso.org/standard/82075.html): published C23 target. The public catalog is not the complete normative text.
- [WG14 project/revision table](https://www.open-std.org/jtc1/sc22/wg14/www/projects.html): distinguishes published editions and working drafts. It labels N3220 an early C2y draft, not the exact published C23 text.
- [WG14 N1570, C11 committee draft](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf): useful earlier-edition navigation for conformance, environment, core language and library obligations. Do not transfer its clause numbers or conditional-feature rules to C23 without checking.
- [Rust standard-library overview](https://doc.rust-lang.org/std/index.html): library design reference, not Anka implementation evidence.
- [Rust Vec](https://doc.rust-lang.org/std/vec/struct.Vec.html): reference for owned collection, capacity and element-access design.
- [Rust copy_nonoverlapping](https://doc.rust-lang.org/std/ptr/fn.copy_nonoverlapping.html): explicitly unsafe, with caller obligations; its presence does not justify an Anka raw-copy bypass.

The detailed normative audit remains open. No claim is made that the full
published ISO text, every C23 change, or an independent conformance suite has
already been reviewed.

## Ordinary-file prerequisite for larger userspace programs

[OF128](ORDINARY_FILES.md) specifies a minimal protected ordinary-file service and
records the reuse/gap review of durable compiler outputs. OF128-R1 adds a host-side
Rust backend and lifecycle witness; laptop Rust acceptance passed, including the
full suite and retained fresh-process demonstration. OF128 merge to main is confirmed by the developer. Full `stdio`,
`FILE *` and POSIX descriptors remain open. GF130-R1 subsequently implemented the
protected guest C header and file calls, with laptop acceptance and merge confirmed.
Plain-byte file contents are separate from metadata and live handles.
The small read/write/create/open/seek/sync/close interface is implemented; DR132
adds authorized namespace unlink with retained-storage accounting. Explicit
truncation, elaborate shell syntax and full library compatibility remain open.

The [ordinary-file priority plan](ORDINARY_FILES_ROADMAP.md) uses small real guest
programs to drive the protected C interface: `cat` and byte/newline `wc`, then
literal-search `grep`, `head` and `tail`. Shared byte-reader/writer and line-scanner
helpers must handle bounded chunks, partial progress and arbitrary file bytes.
Full `stdio`, POSIX compatibility, regex syntax and thread support are separate
features. [FS129](FILE_SNAPSHOTS.md) now supplies the bounded file concurrency and
lifetime contracts, with laptop formal acceptance confirmed. The
[local Rust service](FILE_SNAPSHOTS_RUNTIME.md) passed laptop runtime acceptance.
[GF130](GUEST_FILE_INTERFACE.md) defines the laptop-accepted guest boundary
contracts. [GF130-R1](GUEST_FILE_RUNTIME.md) adds protected file intrinsics to
both compiler profiles and a minimal C header; its real guest lifecycle is
laptop accepted and merged by developer confirmation. [FT131](FILE_TOOLS.md)
is laptop formally accepted. [FT131-R1](FILE_TOOLS_RUNTIME.md) implements both
guest clients and one bounded helper without changing either compiler. Decimal
formatting retains fixed places and subtraction from its accepted implementation.
TC133 division/remainder is now accepted and merged; formatter simplification
remains a separate follow-up. Both protected and ABI-2 parser/emitter checks pass; real guest
runtime acceptance passed and FT131 is merged. The ordinary call ABI and protected
data rules remain intact. DR132 directories are also runtime accepted; shell
navigation/redirection remain open.

## DR132-R1 guest directory integration

FT131 focused runtime acceptance passed and the developer confirmed merge to main.
DR132 formal acceptance also passed. [Directory runtime](DIRECTORIES_RUNTIME.md)
now supplies protected guest tree operations using the existing file intrinsics;
no compiler changes are required. The actual directory lifecycle source and
unchanged cat/wc pass both protected compiler adapters. The complete focused
Rust/guest laptop gate passed; see [evidence](ACCEPTANCE.md#directories-runtime-accepted). Those directory witnesses predate TC134 literal support and retain initialized
byte arrays. TC133 is accepted and merged after focused and full regression;
decimal-formatter simplification remains a separate follow-up.

## Native optimization after the nano milestone

The [post-nano plan](NATIVE_COMPILER_OPTIMIZATION.md) introduces structured
instructions before AOM emission, then guarded peepholes, register allocation
and explicit final layout/metadata validation. Retain the unoptimized control
and require exact self-hosting fixed-point equality for each selected mode.
Optimization work budgets are configurable; encoding widths remain architectural
contracts. The optimizer and proposed mode switches are not implemented yet.
