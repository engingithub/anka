# GNU nano 9.3 as the protected C compiler target

AnkaCC is a C23 compiler under development with documented protection-related restrictions. The goal is to compile the actual pinned nano source, not redefine C around the compiler’s existing features. See the [C23 convergence policy](C_COMPILER_CONVERGENCE.md).

**Integrated TC146/NE147/SA148/SM149 acceptance (2026-12-22):** [developer laptop evidence](SIGNAL_TERMINAL_ACCEPTANCE.md) confirms nine terminal tests, the protected C terminal callback (exit 42), all 15 SM149 and 14 NE147 focused tests, both storage preflights, exact compiler fixed point (770,520-byte AOM / 500,208-byte linked image; both guest paths exit 42), and the uniform ordinary Rust regression: **2,583 passed, zero failed, 50 ignored (3,039.10s)**. The trusted reference terminal remains distinct from physical terminal/curses and guest-built nano. Next: rerun the pinned dependency audit.

**SM149 selected runtime acceptance (2026-12-22):** [protected session authority](SESSION_AUTHORITY_RUNTIME.md) is implemented as an opt-in trusted, protocol-independent reference registry with sealed NE147 backing. [Developer laptop evidence](SESSION_AUTHORITY_ACCEPTANCE.md) confirms 373 positive / 373 hostile formal witnesses, all 15 SM149 and 14 NE147 focused runtime tests, both compiler storage preflights and the exact SA148 complete-byte fixed point with both guest paths returning 42 (669.10s). That earlier selection did not include the full ordinary Rust regression; the subsequent integrated acceptance above now covers it. No guest ABI, POSIX/kernel policy, compiler source or existing Kleis contract change.


**SM149 session authority (formal checkpoint, 2026-12-22):** [common contract](SESSION_AUTHORITY.md) before SA148 trusted terminal integration; independent session/member/attachment/operation authority, configurable resource and control reservations, and NE147 refinement. Formal checks passed in the work environment and subsequently on the developer laptop (373 positive / 373 hostile). NE147 and SA148 formal regressions passed. This formal-only checkpoint introduced no runtime or protocol changes. Nano remains the immediate implementation target.

**SA148 ordinary local adapter accepted (2026-12-22):** [developer laptop evidence](SIGNAL_ADAPTER_ACCEPTANCE.md), [contract](SIGNAL_ADAPTER.md) and [implementation](SIGNAL_ADAPTER_RUNTIME.md). Formal checks passed (213 positive / 213 hostile); ten native C diagnostics, selected storage preflight and complete-byte fixed point (AOM 770,520 / image 500,208 bytes), both guest paths exit 42 on fresh launches. Full regression was not part of this earlier selection; trusted reference-terminal admission/provenance and cancellation have since passed, while the pinned nano port remains open; no POSIX semantics or new permissions in the kernel.

**TC146 checked integer implementation checkpoint, 2026-12-22:** [implementation and evidence](CHECKED_INTEGER_RUNTIME.md) cover C23 checked add/subtract/multiply through both AnkaCC paths. The developer confirmed all 342 positive and 342 hostile Kleis witnesses. Native compiler diagnostics and a fresh pinned audit pass their scoped checks; the audit advances regex to `stdcountof.h` (`lib/regex_internal.h:31`). The [developer laptop guest acceptance](CHECKED_INTEGER_ACCEPTANCE.md) confirms the exact complete-byte fixed point and both protected guest paths (594.84s); the full ordinary Rust regression is not shown. This does not establish complete upstream library acceptance.

**NE147 native event/process control (formal checkpoint):** [native contracts](NATIVE_EVENTS.md) separate capability-scoped event channels, atomic waits, optional bounded upcalls, lifecycle control, operation cancellation and terminal sessions from POSIX behavior. All 251 positive and 251 hostile witnesses pass. The formal-only packet introduced no kernel or header implementation; see the subsequent wait-first runtime checkpoint.

**NE147 native runtime checkpoint, 2026-12-22:** [wait-first implementation](NATIVE_EVENTS_RUNTIME.md) adds the native registry, configurable resource accounting, exact syscall wait/return, process control, operation ledger and terminal session APIs. The developer confirmed the formal gate on the laptop. Laptop Rust build and all 14 focused runtime tests passed (twice); ordinary regression reported 2,557 passed, 1 failed, 48 ignored. The sole failure was a TC145 compiler-storage preflight using the smaller default profile. The [corrected-profile exact rerun](NATIVE_EVENTS_REGRESSION_FIX.md) passed 1/1 on the developer laptop; the subsequent integrated regression passed under the selected profile. Optional asynchronous upcalls and physical frontend integration remain separate. Restricted compiler/application envelopes are not widened.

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

**TC142 accepted, 2026-12-18:** [unions, character classes and locale support](UNIONS_LOCALE_RUNTIME.md)
pass the focused protected cases, exact compiler fixed point, all 22 Stage-3
modules and all 22 ABI-2 modules, with two fresh linked runs per profile. The
[corrected full ordinary regression](UNIONS_LOCALE_ACCEPTANCE.md) passes
**2,490 tests, zero failed, 45 ignored in 3,365.09 seconds**. ABI-2 previously
passed in 3,098.55 seconds. The inherited oversized-fixture quota is corrected
using the existing configurable storage profile; explicit owner/global denials
remain tested. TC142 runtime acceptance is complete. Nano remains the priority;
the next measured blockers include stdio/signal, generated configuration and
remaining C/call support. Complete upstream dependency builds remain open.

> **TC135 acceptance, 2026-12-12:** the structures baseline is merged. The integration/current-request follow-up passed 157 native checks, 14 watchdog checks, 73 positive and 73 hostile integration witnesses, the full release library (2,400 passed, zero failed, 29 ignored), and all ten explicitly selected guest tests. The developer confirmed this follow-up merged into `main`. [Correction and verification](STRUCTURES_INTEGRATION_IMPLEMENTATION.md).

## Historical target audit, 2026-12-17

TC140, producer reuse and the first TH141 implementation are merged; TH141's
Rust, guest and full-suite acceptance is recorded in [the accepted run](TARGET_HEADERS_ACCEPTANCE.md).
The new [limits/dependency continuation](DEPENDENCY_HEADERS.md) passes 116 native
checks and 235 positive/235 hostile witnesses, with its [extended guest integration](DEPENDENCY_HEADERS_LAPTOP_ACCEPTANCE.md)
now passing on the laptop in 498.57 seconds. The [fresh pinned audit](DEPENDENCY_HEADERS_AUDIT.md)
reaches `ctype.h` in regex, compiler rejection of `union` in gettext `plural.c`,
and `signal.h` in all sixteen editor units. Complete package-generated headers, Unicode/locale/NLS services,
bitfields, unions, cleanup jumps, five-argument calls, protected callbacks and
realloc remain concrete work. Upstream versions and full editor intent are unchanged.

The preceding TC139 checkpoint is retained below:

[Target configuration](NANO_TARGET_CONFIGURATION.md) and the
[TC139 audit](NANO_ADAPTER_TARGET_AUDIT.md) record 35/45 accepted paired native
compiler probes. All 16 unchanged editor units pass the new real `dirent.h` and
stop at `definitions.h:63`, `<regex.h>`. Both compilers implement array typedefs,
nested/pointer-to-array declarations and public record graph compatibility;
[TC139 acceptance](NANO_ADAPTERS_ACCEPTANCE.md) records both guest suites and
the final successful P107 continuation. A complete nano build remains open.

## Decision and order

**Sequencing decision, 2026-12-12:** continue improving native C and its libraries,
ISA and memory fabric until nano 9.3 works on Anka64. Begin LLVM work after that
milestone. Working nano includes guest compilation, linking and execution plus
an interactive open/edit/save/reopen workflow, as specified below. LLVM is
[deferred future work](LLVM_FUTURE_WORK.md); no LLVM target ABI is selected now.

Compile the supplied upstream nano 9.3 code, with explicit adaptations only where
required by demonstrated protection conflicts or the Anka runtime interface.
Do not replace the target with a small editor written for the present compiler.
Do not silently discard a feature because its C constructs are unsupported.
A reduced build can help isolate failures; it is not the final target.

The directory prerequisite has passed Kleis and focused laptop runtime acceptance
in [DR132-R1](DIRECTORIES_RUNTIME.md). TC135 and its integration/current-request
follow-up are now merged. The [nano milestone roadmap](NANO_MILESTONE_ROADMAP.md)
sets the current sequence and exit criteria. The pinned baseline and partial
diagnostic target configuration are established; complete production configuration,
target headers and a successful nano build are still missing.
The previously proposed browser/HTTP terminal remains the interactive direction;
no monitor/GPU rendering prerequisite is introduced by choosing nano.

## Milestone sequence

The [detailed roadmap](NANO_MILESTONE_ROADMAP.md#ordered-work-and-exit-evidence)
records the agreed order:

1. Maintain the established pinned baseline and partial target audit; supply real
   target headers and advance each translation unit's first-blocker record.
2. Preserve accepted PP136, TC137 types/integers, TC138 control flow and TC139
   declarators; complete additional forms exposed by the actual library sources.
3. Preserve accepted TC140 globals/static storage, initialization and linkage.
4. Implement extended fixed calls, authenticated callbacks and typed variadics.
5. Complete required library/file adapters and the browser-terminal/curses path,
   then demonstrate protected open/edit/save/close/reopen acceptance.

Reuse accepted compiler and storage support. Source blockers may refine the
order without hiding required functionality. Each semantic feature keeps Kleis,
implementation and guest acceptance distinct; operational limits and complete
pipeline accounting are part of its design.

## Short list of C gaps

Updated 2026-12-16 after TC140 acceptance and the regex dependency audit. This is the current short working list, not an exhaustive
language audit or a claim that every form in a partial area is unsupported.

| Area | Missing or incomplete work |
|---|---|
| Division and remainder | Binary `/` and `%` now emit checked CPU `DIV`/`REM` in both compiler paths. [TC133](DIVISION_REMAINDER.md) passed laptop formal/native, CPU, Stage-3 and repaired ABI-2 execution. [Focused runtime acceptance](DIVISION_REMAINDER_RUNTIME.md#final-focused-laptop-acceptance) now includes complete C5/GF130 and TC126 passes. The subsequent full release suite passed 2,339/0/25 in 513.04s and merge to main is developer-confirmed. TC138 implements and accepts compound `/=` and `%=` in both guest paths. |
| C string integration | Phase 7 already implements and tests length-based UTF-8 literals, read-only storage and guest output. TC134 extends that foundation into protected Stage-3/ABI-2 and implements the specified [C escapes, initialization and protected library semantics](STRINGS_SEMANTICS.md). [Existing tests and CPU review](STRINGS_CPU_REVIEW.md). |
| Struct objects and aggregates | [TC135 implementation](STRUCTURES_RUNTIME.md) extends existing struct support with local/nested objects, initialization, typed assignment, protected member views and Stage-3 parity. TC135 and its integration follow-up passed complete acceptance and are merged. Fixed arrays of pointers/structures, nested/designated initialization and structure/array `sizeof` are supported. Aggregate arguments/results by value remain separate work. |
| Globals and static objects | TC140 per-instance storage, initialization, linkage and lifetime are accepted. Preserve isolation and publication evidence. |
| Types and expressions | TC137 implements widths/ranks/conversions, qualifiers, integer casts, lexical block declarations, typedef/enum forms and integer tokens. TC138 control flow/operators are accepted; TC139 implements nested array declarators/typedefs and anonymous public-record compatibility, with both guest paths accepted and the reported P107 regression closed. Retain scalar/structure/array `sizeof` support. |
| Function pointers and calls | Extended fixed arguments (`regexec` needs five), authenticated indirect calls/callbacks, aggregate arguments/results and variadic transport. |
| Preprocessor | PP136 macros, conditionals, continuations and authorized header resolution are implemented and merged. Target config/header availability and gnulib-specific preprocessing requirements remain audit items; see the current target configuration. |

Division/remainder and **TC134 C strings are accepted and merged**. Strings closed
in [PR #80](https://github.com/engingithub/anka/pull/80) with separate focused
acceptance and the full release suite (2,364 passed, zero failed, 27 ignored).
The [nano inventory](NANO_STRING_INVENTORY.md),
[literal/library contracts](STRINGS_SEMANTICS.md) and
[runtime ledger](STRINGS_RUNTIME.md) remain the string baseline. Locale/C23 and
terminal dependencies are still open.

Next are the pinned regex/NLS target headers and remaining source-derived C/call
and runtime requirements. TC139 and TC140 acceptance are recorded above.
TC135 is accepted and merged, including its integration/current-request follow-up.
[Recorded acceptance](STRUCTURES_WORK_STATUS.md#final-laptop-acceptance) includes
2,400 library passes and all ten selected guest tests. Existing C3.3–C3.5 behavior
remains a regression requirement; it is not a new structures task.

Apply the [Apple-first review rule](../DESIGN_NOTES.md#apple-first-operation-review)
before choosing CPU-facing implementations. Use real nano translation units to
identify subsequent blockers, retaining minimal regressions. Unsupported ordinary
C is a compiler gap unless a specific protected-data conflict is demonstrated.
Each slice follows Kleis contracts, implementation and separate laptop acceptance.

Library/runtime work is separate: byte strings/memory/formatting, suitable
allocation/reallocation, file/directory adapters and terminal/curses integration.
Existing GF130/DR132 storage operations provide a foundation, not a completed
nano compatibility layer. Keep the documented HTTP-terminal direction. Broader
floating-point, threading and full C23 conformance remain in the
[C convergence roadmap](C_COMPILER_CONVERGENCE.md); this short list does not close them.

## Evidence inspected

Source: the developer-supplied `nano-9.3.tar.xz`.
SHA-256: `a9affc52c9596ee0682bcdd4ceb3c0b235eb221d83d733dfd9b0dff45897cb0d`.
This is an initial source review, not a compilation attempt, complete dependency
inventory, or proof that any listed operation violates a gate. Source locations
refer to the unmodified supplied archive.

| Source | Observed requirement | Classification / work |
|---|---|---|
| `src/definitions.h:22–107` | Conditional inclusion, function-like macros, casts, sizeof, division/remainder and compound assignment | Ordinary preprocessing/operator coverage; unsupported forms are compiler gaps. |
| `src/global.c:32` onward | Global objects, static initialization, typed scalar and pointer state | Implement protected per-instance global storage and correct initialization/linkage. |
| `src/definitions.h:472` | `linestruct` stores text pointers and linked-list pointers | Typed layouts, allocation, assignment and lifetime must preserve pointer metadata. A pointer field is not itself a gate violation. |
| `src/definitions.h:621–643` | Key/function records contain `void (*func)(void)` | Function-pointer types and authenticated indirect calls; establish execution authority rather than rejecting all callbacks. |
| `src/browser.c:37–101` | Two directory passes, pointer-array allocation, and qsort with a comparator | Bounded directory observation plus pointer-preserving collection/sort support. A byte-swapping qsort implementation cannot blindly copy protected pointer cells. |
| `src/files.c:2369–2390` | Completion grows a `char **` collection through nrealloc | Audit typed allocation/relocation and alias invalidation; separate from plain-byte realloc. |
| `src/utils.c:294–324` | Generic realloc wrapper and byte-string copy helpers | Classify actual allocations and callers. Byte-string copies are not evidence that every memcpy conflicts with protection. |
| `src/winio.c:2318`, `src/prompt.c:611` | Variadic formatting | Typed variadic transport and bounded formatting; libc integration is separate from recognizing the syntax. |
| `src/browser.c:56,84,401`, `src/files.c` | readdir/opendir, metadata queries, file operations and unlink | Map selected names and metadata to explicit directory/file authority; no ambient host filesystem fallback. |
| `configure.ac:416–469` | Curses detection and dependency | Library/terminal integration, separate from compiler acceptance. |

A callback, a struct containing pointers, realloc or qsort is not automatically
incompatible. The actual operation matters: integer fabrication of a pointer,
untyped copying of protected cells, stale alias use, bounds/custody violations
and unauthorized lookup must still fail. Where standard semantics can be supported
without violating these invariants, extend the implementation. Where they cannot,
record the smallest concrete conflict and a named protected replacement.

## Acceptance approach following the accepted directory baseline

1. Pin the archive and an explicit configuration, including every enabled or
   disabled feature. Keep the full source inventory visible.
2. Run the actual preprocessing/compiler path against upstream translation units.
   Extract minimal failing cases from nano itself and retain them as regressions.
3. Track each failure as ordinary language support, library/runtime dependency,
   resource bound, or a demonstrated protection conflict. Include source location,
   diagnostic, required behavior and its acceptance test.
4. Keep an exception ledger for every changed upstream site: invariant, evidence,
   replacement and retained functionality. Do not call rejected standard behavior
   full C conformance; keep the broader C23 roadmap intact.
5. Report preprocessing, compilation, linking and protected execution separately.
   Report both supported compiler profiles separately. Stubs or host preprocessing
   may diagnose a problem but cannot count as completed guest acceptance.
6. Establish interactive acceptance separately: open a file selected through a
   delegated directory, edit, save through existing storage plus any required
   explicit namespace operations, close and reopen with exact retained contents.

This review does not promise a schedule or claim nano already compiles. It replaces
an open-ended series of hand-selected examples with an externally defined source
target. Small tests still serve the large target and preserve its protection rules.

## Userspace modernization policy

The [2026-12-09 decision](STRINGS.md#userspace-modernization-checkpoint) batches
broad cleanup after strings, types, aggregates and static storage share a stable
protected ABI. New and already-changing programs can adopt improvements sooner.
Bootstrap sources and primitive regression tests retain the forms they require.
