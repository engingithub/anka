# Anka64 milestone: upstream nano 9.3

**Delivery priority — GNU nano 9.3 on MCPUR2 and standalone QEMU.**
Both machines must pass the [same acceptance scenario](#nano-milestone-acceptance).
Keep the pinned GNU builds moving while bringing up the guest kernel,
terminal and storage on both machines. The dated records below describe
earlier checkpoints. They do not establish delivery on either target.

**Compiler milestone.** TC198 produced byte-identical nano.c objects
through both protected guest compilers. The [TC199 inventory](TC199-nano-inventory.md)
tracks the remaining units and missing providers. [TC200](TC200-regex-abi.md)
clears all 12 regex ABI conflicts in the native graph. [TC201](TC201-strtol.md)
brings the direct editor build to eight of sixteen translation units.

[TC202](TC202-getline.md) resolves both getline imports and adds history.c
as the ninth direct editor unit. The projected link still needs 13 providers
by symbol name.

[TC203](TC203-access.md) resolves the access checks for configuration files,
locking and writable paths. Nine units compile directly. Twelve provider
symbols remain missing from the projection.

[TC204](TC204-libgen.md) provides basename and dirname. The projected
graph resolves 1,694 of 1,706 imports. Nine editor units compile directly.
Track the remaining headers and source overlays separately from the count
of ten missing symbols.

[TC205](TC205-multibyte.md) supplies mbstowcs and wctomb using TC142.
The native projection resolves 1,698 of 1,708 imports with no ABI conflicts.
Nine of sixteen units build directly. Eight symbols remained missing.

[TC206](TC206-qsort.md) resolves both qsort calls in the native projection.
The graph has 1,700 compatible imports out of 1,708 and no ABI conflicts.
Seven symbols remain missing. Browser now reaches realpath.

[TC207](TC207-realpath.md) resolves both realpath imports and brings
browser.c into the direct build. Ten of sixteen editor units compile
directly. The native projection resolves 1,702 of 1,708 imports with
no ABI conflicts.

[TC208](TC208-chdir.md) adds a protected working directory to each
guest directory binding. The native projection resolves 1,703 of 1,708
imports. Ten of sixteen editor units build directly.

[TC209](TC209-glob.md) adds protected include pattern expansion and
cleanup. The native projection resolves 1,713 of 1,716 imports with zero
ABI conflicts. Ten of sixteen editor units build directly.

[TC210](TC210-sscanf.md) adds protected integer and byte scanning for
nano's color parser. The native projection resolves 1,718 of 1,720 imports
with zero ABI conflicts. Ten of sixteen editor units compile directly.

[TC211](TC211-time.md) adds per-process clock authority and protected
time(). Eleven of sixteen editor units compile directly. The native
projection resolves 1,720 of 1,721 imports with zero ABI conflicts.

[TC212](TC212-curscr.md) adds forced redraw and an explicit screen grant.
All 1,726 projected imports resolve with zero ABI conflicts. Eleven of
sixteen editor units compile directly. Profile 3 rejects nano's two-argument
main. Interactive acceptance remains open on both machines.

[TC213](TC213-arguments.md) adds protected two-argument main and a one-shot
argument grant. The native diagnostic link succeeds with all 1,728 imports
resolved. Eleven of sixteen editor units build directly. Guest editor
execution and interactive acceptance remain open.

[TC214](TC214-nano-direct.md) builds all 16 editor units directly through
both native compiler adapters. Profile 3 links 81 modules with all 1,727
imports resolved. The next comparison is the protected guest link
against the saved native reference.

**Parallel work — [AnkaCC C23 conformance audit](C23_CONFORMANCE_AUDIT.md).**
Use independent C tests to identify gaps and compare both compiler paths.
Keep the external baseline outside the nano acceptance criteria. Prioritize
a language gap for nano when the pinned GNU workload demonstrates it.

**TC185 protected GNU regex passed.** The [laptop acceptance record](ACCEPTANCE.md#tc185-protected-gnu-regex)
covers the guest link, two protected runs and exact consumer compilation
through both guest compiler paths. Next, check the pinned nano translation
units against the current target headers and record the first remaining
build failure on each path.

**TC157 inline functions (2026-12-24)**

The [formal gate](INLINE_FUNCTIONS.md) and [full laptop regression](INLINE_FUNCTIONS_RUNTIME.md)
passed, including the two-generation compiler fixed point and the protected
guest checks for TC144, TC156 and TC157. Next, repeat the pinned
207-unit audit under the original diagnostic profile and use the first
remaining compiler diagnostic to select the next nano task.

**Post-TC156 pinned audit (2026-12-24):** [fresh native evidence](POST_TC156_DEPENDENCY_AUDIT.md) uses the existing explicit PP136 diagnostic profile and unchanged three pinned GNU archives. All 207 units were audited; all 26 previously accepted AOMs are unchanged in both paths. The complete 1,111,669-byte regex unit passes preprocessing and the former bit-field site; both producers reported status 10 at `lib/malloc/dynarray.h:109`, `static inline size_t`. Source-derived controls isolate the inline specifier. This finding motivated TC157. The audit is not a protected library build or nano acceptance.

**TC156 corrected protected guest acceptance (2026-12-24):** [protected scalar bit-fields](BIT_FIELDS.md) passed eight paired Kleis families (409 positive / 409 explicitly disproved hostile; 12 supporting Python checks). [Runtime work](BIT_FIELDS_RUNTIME.md) extends both AnkaCC producers, both metadata validators and the existing protected aggregate service without changing integer/pointer representations or configured limits. The earlier full regression reported 2,599 passed, one failed TC144 metadata mutation test and 58 ignored. [Canonical type-evidence correction](BIT_FIELDS_REGRESSION_FIX.json) preserves ordinary ATY1 v6 and requires genuine bit-field evidence for v7. The [corrected laptop acceptance](BIT_FIELDS_CORRECTED_LAPTOP_VERIFICATION.json) passed nine focused Rust tests (including the previously failing TC144 test), nine native guest fixture checks, exact compiler AOM/image equality (811,408 / 532,008 bytes), all seven cases through each producer and zero transient storage after each ABI-2 case. The corrected source also passed 83 native selected checks, 20 TC144 native extended-call checks and native compiler preflight. The [later TC157 regression](INLINE_FUNCTIONS_RUNTIME.md) passed after the correction. A [subsequent pinned dependency audit](POST_TC156_DEPENDENCY_AUDIT.md) establishes the next actual blocker.

**PP136 workspace investigation (2026-12-24):** [pinned GNU regex diagnostics](PP136_WORKSPACE_INVESTIGATION.md) reproduce the default 32 MiB workspace refusal, then the TH141 location-map refusal. With explicit 64 MiB workspace and 393,216 records, PP136 emits the complete 1,111,669-byte translation unit; peak workspace is 51,786,184 bytes. The existing default 1 MiB source envelopes refuse; a separate explicit 2 MiB native diagnostic makes both AnkaCC paths reach the same bit-field in lib/regex.h:446 (status 10). No AOM for the full regex unit, no changed default policies or production code, and no guest/Rust acceptance. This establishes the TC156 scalar bit-field blocker; native workspace lifetime improvements are a separate optimization.

**TC154 selected runtime acceptance (2026-12-24):** [C32 interface acceptance](UCHAR_ACCEPTANCE.md) combines 342 positive / 342 explicitly disproved hostile Kleis witnesses, 11 supporting tests, 68 native checks and two developer-reported laptop selections. Complete-byte compiler fixed point passed twice (780,504-byte AOM / 509,056-byte image); both positive probes exited 42 and all eleven protection-fault fixtures passed through each AnkaCC path cumulatively. The original retained-publication refusal remains recorded; the corrected ABI-2 continuation passed all five cases with exact storage reclaim and unchanged resource policies. No full-regression rerun or remote Rust compile/test. The [pinned audit](UCHAR_DEPENDENCY_AUDIT.md) advances GNU regex past uchar.h to PP136 workspace status 14 at lib/regcomp.c:1112; 26 units emit matching AOMs, preserving the 25 earlier artifacts. GNU replacement semantics, complete dependency builds and nano remain separate.

**BA155 laptop acceptance (2026-12-24):** [protected byte access](BYTE_ACCESS_ACCEPTANCE.md) passes the unchanged formal gate (243 positive / 243 explicitly disproved hostile witnesses), 63 native diagnostics, bootstrap preflight, seven focused laptop tests, exact complete-byte compiler fixed point (780,504-byte AOM / 509,056-byte linked image) and all eight guest cases through each AnkaCC path. The complete TC134 Stage-3 witness processed 1,757,172 transactions with one retained at teardown. The developer-reported full regression passed (2,595 passed, 0 failed, 55 ignored in 3,127.62s); measured performance comparison remains separate. No new ISA instruction, resource-limit increase or remote Rust compile/test. Nano remains the immediate milestone; at that checkpoint the next pinned dependency blocker was uchar.h.

**TC153 laptop guest checkpoint (2026-12-23):** developer-supplied `--guest-only` output confirms the exact complete-byte fixed point (777,896-byte AOM / 506,448-byte linked image), both compiler paths, missing-provider refusals and test-only linkage; one guest test passed in 642.07s. This does not establish real NLS translations or full dependency integration.

The [development methodology](DEVELOPMENT_METHODOLOGY.md) covers the two delivery targets and the hosted reference.

**TC153 interface checkpoint (2026-12-23):** [target libintl.h](NLS_RUNTIME.md) and truthful target configuration passed 55 focused native checks with both compiler paths producing matching AOMs and a separate test-only provider linkage; missing provider is refused. The [pinned dependency audit](NLS_DEPENDENCY_AUDIT.md) moves GNU regex to `lib/regex_internal.h:127` (`uchar.h`); all 25 previously accepted units retain identical artifact hashes. NLS/UTF-8 remain enabled. Actual gettext translation and full dependency integration remain open; the protected guest header/linkage acceptance subsequently passed as recorded above. No compiler/kernel change or remote Rust build/test; use the change-impact testing policy.

**TC153 formal checkpoint (2026-12-23):** [selected NLS interface and protected catalog contracts](NLS.md) preserve the enabled UTF-8/NLS profile. Six paired Kleis families passed (227 positive / 227 explicitly disproved hostile; ten Python checks) and cover nine public gettext entry points, truthful header versus runtime evidence, scoped FM150 bindings/catalog snapshots, revision-0 MO geometry, protected lookup/fallback and configurable resource accounting. The target header, actual translation runtime and fresh pinned build audit remain separate. [Change-impact-based testing](DEVELOPMENT_METHODOLOGY.md#change-impact-based-testing-effective-2026-12-23) replaces routine full regression for small isolated changes; exact compiler convergence and broad/integration regression remain required when applicable.

**TC152 accepted (2026-12-23):** [developer laptop acceptance](INTEGER_HEADER_ACCEPTANCE.md) confirms 652 positive / 652 explicitly disproved hostile Kleis witnesses, ten Python checks, 127 native tests plus preflight, the exact complete-byte compiler fixed point (777,896-byte AOM / 506,448-byte linked image), both protected compiler paths and eight fresh launches returning 42 with zero ABI-2 transient retention. Full ordinary Rust regression: **2,591 passed, zero failed, 53 ignored; 3,160.26s**. [Runtime implementation](INTEGER_HEADER_RUNTIME.md) supplies truthful target `stdint.h`, shared `inttypes.h` aliases, checked PP136 constant tokens and generated target facts. The [pinned dependency audit](INTEGER_HEADER_DEPENDENCY_AUDIT.md) advances regex to `libintl.h` and three gettext printf-support units to the unsupported exact `int32_t`. No invented integer ranks, pointer round trips, budget increases or remote Rust build/test.

**Post-TC151 pinned dependency audit (2026-12-23):** [native diagnostic sweep](POST_TC151_DEPENDENCY_AUDIT.md) at verified merged main `10fc2d4` advances the selected GNU regex source from `stdcountof.h` to `stdint.h` (`lib/regex_internal.h:32`). All 16 nano units still stop at `curses.h`. All 25 jointly accepted units have matching artifact hashes across both compiler paths; zero resource refusals. This was the basis for TC152 truthful C23 integer header exports (reuse TC137/TH141; no invented exact-width types or pointer integer round trip). Generated configuration and complete upstream dependency builds remain open. No remote Rust build/test or guest execution.

**TC151 accepted (2026-12-23):** [developer laptop evidence](ARRAY_COUNT_ACCEPTANCE.md) confirms the exact complete-byte compiler fixed point (777,896-byte AOM / 506,448-byte linked image), twelve protected launches through both compiler paths returning 42, zero ABI-2 transient retention and the full ordinary Rust regression (**2,590 passed, zero failed, 52 ignored; 3,167.82s**). After Kleis PR #95 corrected integer precision, seven Anka gates revalidated: 2,067 positive / 2,067 explicitly disproved hostile assertions, 98 theory files with unchanged witness counts and 228 supporting test executions. [Implementation](ARRAY_COUNT_RUNTIME.md) retains configurable resource policies and eleven pinned predecessors. The subsequent pinned audit is recorded above; upstream library builds and nano remain open.

**TC151 formal checkpoint (2026-12-22):** [checked fixed-array count](ARRAY_COUNT.md) refines TC139 array descriptors and TC137 size_t. GNU stdcountof.h is a portability interface, not a C23 header; the selected contract suppresses outer decay and operand effects, rejects pointer/incomplete/variable-bound queries, and retains existing configurable limits. Target header, both compiler paths, exact fixed point and fresh pinned audit remain separate.

**FM150 accepted (2026-12-22):** [developer laptop acceptance](FILE_METADATA_ACCEPTANCE.md) confirms 315 positive / 315 hostile formal witnesses, seven runner checks, six focused runtime checks, the exact complete-byte compiler fixed point (770,520-byte AOM / 500,208-byte linked image; both protected guest paths exit 42, 666.36 s), and the full ordinary Rust regression (**2,589 passed, zero failed, 51 ignored; 2,921.19 s**). [Runtime](FILE_METADATA_RUNTIME.md) supplies native scoped metadata, pinned version, guarded save and selected user-space sys/stat.h without changing existing file/AOM admission contracts. Production trusted timestamp provisioning and the nano port remain separate. [FM150-era pinned audit](FILE_METADATA_DEPENDENCY_AUDIT.md): all 16 nano units now stop at curses.h (definitions.h:71); next isolated compiler/library task is stdcountof.h in GNU regex (regex_internal.h:31).

**Post-session pinned dependency audit (2026-12-22):** [fresh measurement](POST_SESSION_DEPENDENCY_AUDIT.md) advances all 16 nano units from signal.h to sys/stat.h at src/definitions.h:66. Regex still stops at stdcountof.h; gettext portability and libiconv USE_MBSTATE_T configuration remain unresolved. No resource refusals. This is the measured baseline for FM150; checked array count remains an independent regex task.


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

**TC144 functional acceptance complete, 2026-12-21:** protected function pointers,
extended fixed arguments and typed variadics pass the exact compiler fixed point,
Stage-3 and ABI-2 guest construction, fresh launches and cleanup. The dedicated
guest witness passed in **584.28s**; the full ordinary suite passed **2,525 tests,
zero failed, 46 ignored in 2,916.32s**. All 47 focused prerequisites, P107 and four
frame-loader checks passed. The [acceptance record](CALLS_ACCEPTANCE.md) keeps
these evidence scopes separate. TC144 is now merged to `main`, verified at
`796765f53f39982bf286288305ea723692c2d913`; this audit does not rerun guest acceptance.
Nano remains the immediate milestone.

## TC143 functional acceptance complete; resume nano blockers, 2026-12-18

[TC143](COMPACT_EMISSION.md) is the narrow, approved pre-nano emission change
motivated by measured padding NOPs. Its Kleis contracts cover compact layout,
four-byte patches, OFF22 relocations, protected metadata, linking, configurable
resources, exact fixed-point acceptance and publication. [Laptop functional
acceptance](COMPACT_EMISSION_ACCEPTANCE.md) now covers both guest paths, the exact
fixed point, all 33 corrected focused checks and P107, and the reported ordinary
regression: **2,503 passed, zero failed, 45 ignored in 1,726.00 seconds**.
The full-byte/code/literal/entry comparison remains unchanged. TC143 is merged
to main; the separate anka-qemu measurements are not rerun by this dependency audit.

## Accepted baseline: TC142 merged, 2026-12-18

[TC142 runtime implementation](UNIONS_LOCALE_RUNTIME.md) adds unions to both
compilers, protected member/copy/static-relocation handling, character/locale
headers and services, and 16 typed Unicode 17.0.0 table modules. Native and focused
checks, the exact fixed point and both complete guest library builds pass. The
[corrected ordinary regression](UNIONS_LOCALE_ACCEPTANCE.md) passes **2,490 tests,
zero failed, 45 ignored in 3,365.09 seconds**. Its six focused publication
prerequisites also pass. The [storage-profile correction](UNIONS_LOCALE_PUBLICATION_FIX.md)
closes the fixture failures without changing production compiler/runtime code.
TC142 runtime acceptance is complete and the developer confirmed it merged to main.

The [207-unit dependency audit](UNIONS_LOCALE_DEPENDENCY_AUDIT.md) compiles all 16
ported Unicode units with both native AnkaCC profiles. Regex now reaches
`stdio.h`; all 16 nano units still reach `signal.h`. Generated package
configuration remains incomplete. Gettext, libiconv, regex and nano have not
become complete guest-built libraries/programs.

TC145 stdio/formatting and TC146 checked integer are accepted. The
integrated NE147/SA148/SM149 runtime/terminal and FM150 native metadata
acceptance have passed, including their separate protected guest witnesses
and the full ordinary regression. TC151 checked array counting and TC152
truthful integer header acceptance also passed.
The [fresh TC152 pinned audit](INTEGER_HEADER_DEPENDENCY_AUDIT.md) identifies
`libintl.h` as the next isolated regex blocker. Generated configuration,
remaining source-derived C/pointer/aggregate-call blockers, truthful production
clock evidence and actual curses/nano integration remain open. Preserve
UTF-8/NLS intent and distinct truncation, append and replacement-rename
backends. Additional compiler-port, RTL, post-quantum and general
peephole/register-allocation implementation stay deferred behind nano.

## Future self-hosting: retain two options

The [2026-12-18 decision](SELF_HOSTING_OPTIONS.md) retains an AnkaCC-rooted GCC
bootstrap and a host-built LLVM/Clang cross-compiler followed by native rebuilding.
Neither route is selected or implemented. Feasibility planning and compiler-contract
work may proceed now to inform the evolving ISA, ABI and fabric. These are future
toolchain choices, not additional prerequisites for nano or a claim that an
Anka64 cross-compiler already exists.

## Earlier checkpoint: TH141 accepted and merged, 2026-12-17

[Target headers and line control](TARGET_HEADERS_RUNTIME.md) are implemented.
All 101 native checks pass. The [refreshed dependency audit](TARGET_HEADERS_REGEX_RESULTS.md)
now reaches `<limits.h>` in regex/gettext `plural.c` and `<signal.h>` in all sixteen
nano units. [Laptop acceptance](TARGET_HEADERS_ACCEPTANCE.md) now passes
the Rust build, 37 focused tests, exact fixed point and ABI-2 continuation in
478.52 seconds. Stage-3 passed in the earlier run. Full ordinary regression now
passes: **2,468 passed, zero failed, 42 ignored in 2,714.86 seconds**. TH141 is
merged to main, confirmed by the developer and commit `584245086e79a7d896b378d0485dd576908c645b`.
[Timing evidence](TARGET_HEADERS_REGRESSION_TIMING.md) identifies
repeated fixed-point setup and preprocessing as the next performance investigation.
Complete generated package headers and the remaining target/runtime/C
requirements remain open; the library build is not yet accepted.

## Deferred security work: post-quantum migration

The [TLS, boot identity and Keycloak migration plan](POST_QUANTUM_MIGRATION.md)
records future Kleis contracts, authenticated credential transitions and
configurable resource limits across the full path. **Nano 9.3 remains the current
priority.** Post-quantum implementation is not a prerequisite or an additional
acceptance gate for this milestone; current cryptographic profiles remain in
place until a separately reviewed migration is accepted.

## Regex dependencies pinned and measured, 2026-12-16

Validated producer reuse is accepted and developer-confirmed merged; its
[measured TC140 run](PRODUCER_REUSE_ACCEPTANCE.md) preserves fresh-instance
isolation. Continue the nano dependency work using the
[new regex/NLS baseline](REGEX_DEPENDENCIES.md): nano 9.3's bundled GNU regex,
gettext 1.0 and libiconv 1.19.1, with exact archives, per-file hashes and separate
Anka port revision 0. No upstream sources are patched.

The native audit attempts 175 library/support candidates and all 16 editor units.
Regex itself stops at `errno.h`; authorizing its real bundled public header
advances the sixteen editor units to `sys/types.h`. One complete gettext helper
passes both AnkaCC native adapters. Twenty isolated forms/controls expose
bitfields, unions, cleanup `goto`, five-argument calls and additional declarator,
pointer and allocation requirements. These are measured diagnostics, not guest
library acceptance. Generated configuration and the exact active portability
closure remain open; full UTF-8/NLS/editor intent is retained.

That baseline motivated TH141. Its implementation and refreshed audit above
supersede those first blockers. After guest acceptance, select the next missing
target headers/generated package configuration and remaining C/call contracts
from the new evidence, followed by protected realloc and Unicode/locale/NLS services. Preserve the existing directory/file adapters and the separate backend
mutation gaps. The historical checkpoints below retain their original results.

## TC140 acceptance checkpoint, 2026-12-16

[TC140](STATIC_STORAGE_RUNTIME.md) implements global/static objects, linkage,
constant initialization and protected per-instance lifetime across both compilers,
AOM, guest linking, capture, publication and execution admission. The native
regression sweep, exact compiler fixed point and ABI-2 service suite pass. The
six failures from the ordinary library now pass the [eight focused checks](STATIC_STORAGE_REGRESSION_ACCEPTANCE.md).
Keep that continuation distinct from the earlier full sweep. Preserve the
successful ABI-2 evidence; do not rerun it for these test-only changes. The
Stage-3 suite now passes in 288.34 seconds. [Final acceptance](STATIC_STORAGE_ACCEPTANCE.md)
closes the last known test blocker. The developer confirmed TC140 merged into
`main` on 2026-12-16; no new test run is implied by that confirmation.
Formal verification remains 301 positive/301 hostile witnesses and 73 gate checks.

The TC140 [native audit](STATIC_STORAGE_NANO_AUDIT.md) measures the new
compiler support; all 16 full nano units still stop at missing `regex.h`.
Continue the [dependency plan](THIRD_PARTY_LIBRARIES.md): pin upstream versions,
keep Anka port revisions distinct and build all selected target libraries with
AnkaCC. Callbacks, argument/variadic transport, pointer operations and the remaining
real target services are subsequent blockers. No complete nano build is claimed.

**Host execution planning:** [harness reuse and JIT/QEMU evaluation](HOST_EXECUTION_ACCELERATION.md)
may proceed before nano to improve development throughput. Measure redundant
producer construction first; retain fresh per-case authority and the Rust
reference. Host translation must preserve exact guest artifacts, architectural
behavior and selected accounting. General native compiler optimization, LLVM and RTL
hardware work retain their sequencing, with TC143 compact emission the explicit
pre-nano exception; no JIT is implemented here.

## TC139 accepted scope and next work, 2026-12-15

[Array/public-record and protected path/directory adapters](NANO_ADAPTERS_RUNTIME.md)
are accepted through the existing compiler/DR132/GF130/FS129 paths. Both guest
suites and the exact fixed point passed. The earlier full library recorded
2,438 passes and one P107 failure; the corrected P107 passes separately in
510.11 s. The final laptop preflight passed 262 native and 14 watchdog checks.
[Acceptance by run](NANO_ADAPTERS_ACCEPTANCE.md) preserves source identity and
the distinction between that continuation and a complete release-library sweep.

The [refreshed nano audit](NANO_ADAPTER_TARGET_AUDIT.md) now accepts 35/45 paired
probes and advances all 16 unchanged nano source units past `dirent.h` to
`regex.h` at `definitions.h:63`. Full nano compilation remains blocked.
Continue with actual target dependencies and the next major
protected-storage feature, global/static objects and linkage. File-stream,
seek/metadata and error integration still need work. Truncation, atomic append
and replacement rename require distinct backend contracts/operations. Callbacks,
variadics and the browser terminal remain on the full milestone path.

## TC138 accepted; refresh the nano audit next, 2026-12-14

The [control-flow and expression implementation](CONTROL_FLOW_RUNTIME.md) covers
both compiler paths, selected limits and lexical local lifetimes. The laptop
passed the exact fixed point, all 14 Stage-3 cases, three compiler lifetime-dispatch
tests and all 14 ABI-2 cases. The earlier full suite recorded 2,428 passed, one
P107 failure and 36 ignored; the corrected P107 passed separately in 456.64 s.
[Acceptance by run](CONTROL_FLOW_ACCEPTANCE.md) preserves that distinction.
TC138 is merged, with eight accepted formal pairs.

At that checkpoint the audit recorded 26/45 paired probes and missing
`dirent.h` in all 16 units. The TC139 audit above supersedes those measurements. Target headers and remaining declarations stay open. Globals/static
storage is the next major protected-storage feature; use the refreshed audit
to select concrete work. This record does not claim that nano builds.

## TC137 acceptance passed, 2026-12-13

The [implementation and acceptance](TYPES_INTEGERS_RUNTIME.md) advance the isolated audit to 26/45 accepted paired probes and fix octal/suffix semantics. Dedicated guest checks passed, and all six reported library regressions passed focused reruns. The [refreshed audit](NANO_TARGET_AUDIT_RESULTS.md) still records missing `dirent.h` in all 16 source units. Incomplete declarator coverage, required headers, globals and callbacks remain on the roadmap. TC137 is merged into `main`, verified at `e7de939ef085e3f3a5a2b82ffddf8baebc55ba7f`.

**PP136 preprocessing, 2026-12-13:** [implementation and acceptance evidence](PREPROCESSING_RUNTIME.md) cover conditionals, macros, continuations and authorized headers. The 235 positive/235 hostile Kleis witnesses and original 142 native checks passed; the added fixture check also passes. The reported library regression is closed: 2407 tests passed in the full run, and corrected P107 passed separately. The original native nano baseline without a target profile stops at the missing authorized Anka `config.h`; the target audit below advances it to missing `dirent.h`. The two dedicated PP136 guest witnesses have separate acceptance records.

Decision recorded 2026-12-12 after the developer confirmed the TC135 integration
and current-request correction merged into `main`. The inspected main revision is
`1c8bb092216e6f264cb2b8ad358ba21728242d33` was the revision at that decision.
The later baseline, PP136 and TC137 results above advance this roadmap; the
[current audit](STATUS_AUDIT_2026-12-13.md) records the merged revision. Complete
production configuration and successful nano compilation are still open.

## Target configuration checkpoint, 2026-12-13

[Target settings and reproducible diagnostics](NANO_TARGET_CONFIGURATION.md)
now pin full-editor/UTF-8/NLS selections separately from verified availability.
The partial diagnostic config advances all 16 units to missing `dirent.h` at
`definitions.h:62`. [The concrete gap list](NANO_GAPS.md) records 45 paired
compiler probes, including existing typedef/enum support, missing declaration
forms, operators and the former 64-KiB Stage-3 consumer limit. TC137 subsequently
implemented the reported types/integer forms and configurable source admission.
Complete production configuration and the remaining declaration/header forms
are still open.

## Goal and starting point

On each delivery target, build upstream nano 9.3 through Anka's guest preprocessing, compiler
and linker, then run an interactive editor that opens, edits, saves, closes and
reopens files through delegated file/directory authority. Use the documented
browser/HTTP-terminal direction. A replacement toy editor, host-built executable
or compile-only result does not complete this milestone.

The supplied source is already pinned in [the target review](NANO_COMPILER_TARGET.md):
`nano-9.3.tar.xz`, SHA-256
`a9affc52c9596ee0682bcdd4ceb3c0b235eb221d83d733dfd9b0dff45897cb0d`.
Reuse the [existing source/string inventory](NANO_STRING_INVENTORY.md); its lexical
scan is not a configured dependency graph or successful compilation.

The accepted foundation includes checked division/remainder, protected C strings
and byte operations, file saving, directories, TC135 structures, TC137 types,
integer semantics and configurable source admission, and TC138 control flow and
expressions. TC135 already
supports local/nested structures, fixed arrays of structures or pointers, typed
copying, protected member views, nested/designated initialization, and
structure/array `sizeof`. TC140 now supplies accepted general static storage
and linkage; callbacks and variadic transport remain open. [Exact structures scope](STRUCTURES_RUNTIME.md) and
[final integration acceptance](STRUCTURES_WORK_STATUS.md#final-laptop-acceptance)
remain authoritative over older gap lists.

## Ordered work and exit evidence

Track external compiler findings in the
[compiler gap inventory](C_COMPILER_CONVERGENCE.md#gap-inventory).
When the pinned build reproduces one, cross-reference the case in the
blocker ledger with the failing translation unit, stage and replay evidence.
Investigate incorrect acceptance and compiler disagreements independently.
Keep the interactive acceptance scenario on both delivery machines unchanged.

These are planning stages, not new TC identifiers or a requirement for a PR per
operator. Group related contracts, compiler paths, runtime changes and acceptance
into coherent features. Actual source blockers may refine the order; record the
reason and retain the complete target rather than silently reducing its scope.

| Stage | Work | Evidence required to close it |
|---|---|---|
| 1. Configured nano baseline | Pin source, feature configuration, generated headers, dependencies and selected compiler/resource profiles. Attempt each selected upstream translation unit through the available Anka path. | A reproducible build manifest and per-unit results showing the first meaningful blocker and the stage reached. Known dependencies beyond that first blocker remain visible. No claim that the whole build succeeds. |
| 2. Preprocessing and required declarations | Implement the macros, conditional compilation and authorized header lookup required by that build. Audit actual uses of typedefs, enums, qualifiers, declarators, conversions, operators and block declarations. | Real nano headers/source advance through the guest path; extracted positive and hostile cases cover expansion, declaration semantics and resource refusal. Existing include support, `sizeof` and initializer forms are reused. |
| 3. Globals and static storage | Add per-instance objects, initialization, linkage and lifetime. Reuse TC135 layouts, typed initialization and protected pointer cells. | Nano-derived global/static declarations work across modules. Separate instances remain isolated; initialization failure publishes no usable partial instance; retired-instance pointers remain invalid. |
| 4. Callbacks and variadic calls | TC144 protected function pointers, indirect calls, extended fixed arguments and typed variadic transport are accepted. TC145 checked formatting is accepted through both guest paths and full regression. | [Accepted](CALLS_ACCEPTANCE.md): exact fixed point, Stage-3/ABI-2 fresh execution, invalid/stale target checks and full regression. [TC145 acceptance](STDIO_FORMATTING_ACCEPTANCE.md) covers real guest formatting calls, bounded output and fresh file-backed launches. Preserve these checks as dependency probes advance. |
| 5. Runtime and interactive integration | Complete required allocation, library, file and terminal adapters; connect nano to the [xterm.js web terminal](WEB_TERMINAL.md) through TC186 curses and SM149 Session Authority. | Guest-built nano performs the complete interactive open/edit/save/reopen workflow with exact retained contents, plus the protection and failure checks below. |

The configured baseline, PP136 and the delivered TC137 scope have acceptance
evidence. TC138 control flow, TC139 arrays/adapters and now
[TC140 globals/static storage](STATIC_STORAGE_ACCEPTANCE.md) have dedicated guest
acceptance. Continue the pinned target dependency/header inventory and measured
remaining C/runtime gaps. The [TC152 dependency checkpoint](INTEGER_HEADER_DEPENDENCY_AUDIT.md)
reaches `libintl.h` in regex and `curses.h` in all sixteen nano units. Generated
package configuration and complete dependency links remain open; metadata
acceptance is not a claim that those upstream translation units or nano now build.

## Build manifest and blocker ledger

Record the exact archive/content identity, Anka revision, compiler profiles,
configuration flags, enabled/disabled nano features, header versions, dependency
selection, entry point and repeatable commands. Do not infer host properties as
Anka target properties. A reduced configuration is a diagnostic checkpoint;
disabled functionality remains visible and is not silently accepted as the final
target.

For each selected translation unit, record:

- Source location and diagnostic, with the preprocessing, compilation, linking
  or execution stage reached.
- Classification: ordinary language support, library/runtime dependency,
  operational resource bound, or demonstrated protection conflict.
- Required behavior, relevant existing implementation, minimal extracted
  regression, and the full-source attempt that will demonstrate progress.
- Selected budgets and measured use where available; distinguish deliberate
  exhaustion from unsupported syntax or invalid source.

Keep an adaptation ledger for every modified upstream site: original behavior,
specific invariant or runtime-interface requirement, replacement, and retained
functionality. Unsupported ordinary C is a compiler gap until a concrete
protection conflict is demonstrated. Host preprocessing and native adapters may
help diagnosis, but their results are reported separately from guest acceptance.
Report Stage-3 and ABI-2 coverage separately.

## Globals and static storage contract scope

The [TC140 packet](STATIC_STORAGE.md) supplies these contracts, executable witnesses
and the implementation conformance map. The scope below remains the runtime goal.

Cover file-scope objects, function-local static objects, internal/external linkage,
declarations versus definitions, and cross-module symbol resolution. Define
zero/null initialization and supported constant initializers for scalars, arrays,
structures and pointer-bearing objects. A block-scoped static object's lifetime
belongs to its program instance rather than its calling frame.

Initialization and relocation must establish protected references to the correct
loaded instance; copying serialized integer bytes must not mint pointer or call
authority. Validate layouts, symbols, rights and complete reservations before
publishing usable state. Define read-only versus mutable objects explicitly.
Static initialization is separate from restoring durable file contents.

Acceptance includes two simultaneous instances with independent mutable state,
shared declarations resolving consistently within one instance, static values
persisting across calls, clean initialization of a fresh instance, stale reference
rejection after retirement, and failure without partial publication. Preserve
bootstrap dependency order and bind any changed storage/ABI policy through
producer, loader, linker, runtime and retained artifacts.

## Calls, libraries and terminal work

Function pointers must carry authenticated execution authority, compatible call
type evidence and the appropriate image lifetime. Storing/copying them in nano's
command structures must preserve those properties. Signature or lifetime failure
must refuse the indirect call. Do not assume a raw code address is sufficient.
Variadic calls need explicit type/width/pointer transport and argument validation;
parsing `...` alone does not supply `printf`/`vsnprintf` behavior. Audit aggregate
arguments/results against the selected source before choosing their priority.

Reuse upstream nano helpers where their operations are supported. In particular:

- Classify each `nrealloc` allocation as plain bytes or pointer-bearing storage;
  define relocation, alias lifetime and preservation of the old allocation on
  failure. Sorting pointer-bearing elements must preserve their protected kinds.
- Map nano file operations to existing file saving and directory capabilities.
  Audit required metadata, replacement and error behavior against those APIs;
  implement only demonstrated gaps. No ambient host-filesystem fallback.
- Keep UTF-8 decoding, character classification, case handling and display width
  distinct from byte-string operations. Editing tests must cover multibyte text;
  byte counts are not terminal column counts.
- Choose the required curses/terminal integration from nano's configured call
  inventory. Supply key input, output, screen updates and resize behavior through
  the [xterm.js web terminal](WEB_TERMINAL.md). Admit the application and
  browser participants as SM149 members. Authorize viewing and control
  separately and reject stale input after reattachment. The persistent
  gateway and terminal driver remain integration work. Browser-visible
  references must never expose protected pointers.

Monitor modes, scan rates and GPU rendering are not prerequisites for this
browser-terminal milestone. GPU use remains a separate architectural direction.

## Resource and verification discipline

Before implementation, trace selected limits and peak simultaneous use through
preprocessing, compiler tables, source/output buffers, linker, loader, frames,
local identities, heap, metadata, trace retention and runtime scheduling. Make
operational budgets configurable and propagate the selected values consistently.
Finite ISA/wire representation bounds remain explicit invariants; configuration
cannot override them. Boundary refusal must be diagnostic and preserve accounting
and previously valid state. Do not shrink the real workload to fit an unexplained
limit or treat a larger timeout as a correctness fix.

Each semantic feature follows Kleis contracts, implementation and separate native
and guest acceptance. Positive witnesses and explicit hostile disproofs are both
required; Unknown, timeout and evaluator errors are not proofs. Preserve the
[Apple-first review rule](../DESIGN_NOTES.md#apple-first-operation-review) before
choosing CPU-facing mechanisms. Use existing ISA/fabric enforcement where it
already supplies the required semantics.

Use focused checks to establish the changed boundary before expensive end-to-end
runs. Preserve full diagnostic logs and bounded progress reporting; routine output
should make the active phase, first failure and final result easy to find.
Successful cases do not need unconditional assembly dumps. Reuse accepted
unchanged prerequisites and cached build artifacts with explicit scope reporting.
Run the complete relevant regressions for acceptance; overlapping test selections
are not additive counts. Rust builds and guest tests remain laptop-run in the
current workflow.

Kleis investigation does not block source inventory and design work. Formal
acceptance must use a build that passes the relevant gates; record its identity
and keep tool regressions separate from Anka language/runtime failures.

## Nano milestone acceptance

Use the [acceptance portability audit](ACCEPTANCE_PORTABILITY_AUDIT.md)
to plan the MCPUR2 and standalone QEMU runs. It identifies which checks
stay on the host, which guest workloads can be adapted and where the
machines still need services or better observations.

**Completion requires two passing runs**, one on MCPUR2 and one on
standalone QEMU. Use the same pinned guest system image, nano sources,
dependency configuration and workload. Identify each machine build and
record its device configuration and resource limits separately.

1. Boot the guest OS and sign in. The guest kernel handles process launch,
   scheduling, system calls and cleanup. Disable the host kernel bridge.
   The emulator enforces the machine and Fabric contracts.
2. Use guest ankapp, AnkaCC and ankald to build the selected dependencies
   and upstream nano. Run the resulting editor. Retain the effective input,
   AOM and linked image identities. Preserve the exact compiler fixed point
   and protected call checks for the selected compiler lineage.
3. Through the authorized browser/HTTP terminal, open a file with delegated
   authority. Edit ordinary and multibyte text, exercise input and resize,
   save through durable storage, close, reopen and verify the exact bytes.
4. Exercise denied access and a failed save. Verify that the original data
   survives, authority stays within scope, and process exit releases resources.
   Check isolation and reference lifetimes on each machine.

Keep a separate record of each run and compare guest-visible results,
failure behavior and cleanup. Investigate differences against the accepted
Anka contract, including TRAP and ERET. Host timings may differ. A hosted
MCPUR run, a QEMU session with a host kernel bridge or a replay of a
prelinked editor supplies supporting evidence only.

Record all remaining adaptations, disabled features and unsupported requirements.
A stubbed runtime, host-assisted build or diagnostic reduced configuration must
not be reported as completing this acceptance. Full C23 conformance, unrelated
floating-point/threading work and a permanent ISA freeze are not prerequisites;
any such facility actually required by the selected nano build remains a visible
dependency.

Begin implementation of the selected [self-hosting route](SELF_HOSTING_OPTIONS.md)
after this milestone; [LLVM](LLVM_FUTURE_WORK.md) is one candidate. Planning may
proceed earlier. Broad userspace
modernization retains its [existing checkpoint](STRINGS.md#userspace-modernization-checkpoint):
strings, the core type model, aggregates and static storage working together with
a stable protected calling/storage ABI. That cleanup need not wait for all of C
or working nano. New and already-changing programs may use new capabilities
earlier; bootstrap and primitive regression sources retain the forms they need.

## Post-nano native optimization cycles

[Host execution acceleration](HOST_EXECUTION_ACCELERATION.md) is a separate
possible pre-nano activity: it executes the same Anka64 program faster on the
host. It does not change the guest compiler's emitted code or provide FPGA
cycle measurements.

After nano acceptance, introduce a structured instruction representation before
AOM serialization, then measured peephole/copy elimination and register allocation.
The [native optimization decision](NATIVE_COMPILER_OPTIMIZATION.md) defines the
protection/effect boundary, explicit metadata regeneration, deterministic resource
policy and separate fixed-point gates for unoptimized and optimized builds.
No optimizer or new command-line mode is implemented by that plan. Native compiler
optimization can proceed independently of the deferred LLVM project.

## First baseline measurement — 2026-12-13

[The reproducible baseline](NANO_BUILD_BASELINE.md) attempts all 16 editor units.
The original accepted baseline stopped at `definitions.h:22` (`#ifdef`).
The PP136 native rerun passes that directive and stops at line 23, the missing
explicitly authorized target `config.h`, with `HAVE_CONFIG_H=1` selected by the
build manifest. The guest implementation is supplied, with configurable policy,
and the reported library regression is closed by the P107 guest rerun. Record
the two dedicated PP136 guest results separately. The configured-build stage
remains open until target headers and dependency selection are established.
