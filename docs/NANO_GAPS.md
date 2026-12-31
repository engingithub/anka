# Nano 9.3: concrete Anka gaps

**Open delivery requirement.** Track the guest build, boot, terminal
and protected storage gaps separately for MCPUR2 and standalone QEMU.
For each blocker, identify whether it affects both machines or one
implementation. Clearing a compiler diagnostic advances the build.
[Interactive acceptance on both machines](NANO_MILESTONE_ROADMAP.md#nano-milestone-acceptance)
closes the milestone.

**TC214 native checkpoint.** [The direct build](TC214-nano-direct.md)
compiles all 16 editor units and links all 81 modules without diagnostic
overlays. Both machines still need protected guest linking, admission,
launch and interactive terminal and storage acceptance.

**TC213 native checkpoint.** [Argument startup](TC213-arguments.md) clears
the projected entry rejection. The native diagnostic link succeeds.
Both machines still require direct builds of chars.c, files.c, rcfile.c,
text.c and winio.c and integration of the argument issuer with launch.

**TC212 native checkpoint.** [Protected curscr](TC212-curscr.md) resolves
the last missing projected provider. Both machines still need five direct
editor builds, an admitted argument-bearing entry and a terminal driver
connected to the display and input devices. The projected link stops at
entry validation (8) without producing an executable.

**TC211 native checkpoint.** [Protected time](TC211-time.md) brings
search.c into the direct build. Only curscr lacks a projected provider.
Search cancellation requires a progressing clock grant on both machines.

**TC210 native checkpoint.** [Protected sscanf](TC210-sscanf.md)
resolves the color parser call. The direct rcfile.c build now reaches
SYSCONFDIR. Both machines still need providers for curscr and time.

**TC209 native checkpoint.** [Protected glob and globfree](TC209-glob.md)
resolve both include expansion imports. The direct rcfile.c build now
reaches sscanf. Missing providers on both machines are curscr, sscanf
and time.

**TC208 native checkpoint.** [Protected chdir](TC208-chdir.md) resolves
the operating directory call in files.c. The five remaining symbols are
curscr, glob, globfree, sscanf and time. Files.c still needs sys/wait.h.

**TC207 native checkpoint.** [Protected realpath](TC207-realpath.md)
brings browser.c into the direct build. Ten editor units compile directly.
Six symbols remain unresolved. Files.c still needs sys/wait.h.

**TC206 native checkpoint.** [Protected qsort](TC206-qsort.md) resolves
both projected imports. Browser still needs realpath and files still needs
sys/wait.h. Nine editor units build directly.

**TC205 native checkpoint.** [Protected multibyte conversion](TC205-multibyte.md)
resolves mbstowcs in rcfile.c and wctomb in winio.c. Ten projected
references remain across eight symbols. Both units still use diagnostic
overlays. The winio.c variable-length array remains a direct build blocker.

**TC204 native checkpoint.** [Protected pathname components](TC204-libgen.md)
resolve basename and dirname on both targets. The next missing files.c
header is sys/wait.h. Twelve projected references to ten symbols remain.

**TC203 native checkpoint.** [Protected access](TC203-access.md) resolves
the two imports from files.c and rcfile.c on the shared build path.
The 73-module projection has 14 references to 12 missing symbols and no
ABI conflicts. Both consumers still require diagnostic overlays.

**TC202 native checkpoint.** [Protected getline](TC202-getline.md)
brings history.c into the direct build for both machines. Nine of sixteen
editor units compile directly. The projected graph has 16 references to
13 missing symbols and no ABI conflicts.

**TC201 native checkpoint.** [Integer conversions](TC201-strtol.md)
bring global.c and utils.c into the direct build on the shared path for
both machines. Eight editor units compile directly. The projection has
14 missing provider symbols and zero ABI conflicts.

**TC200 native checkpoint.** The [shared regex ABI](TC200-regex-abi.md)
clears all 12 conflicts. Both compilers accept the original GNU folding
checks. The projected graph still has 21 references to 16 absent symbols.

**TC199 inventory.** The [editor and provider graph](TC199-nano-inventory.md)
records six directly compiled units, ten blocked units and the regex ABI
experiment. All these build gaps affect both machines.

**TC198 guest milestone.** Both protected guest compiler paths produced
the same 1,349,016-byte [ported nano.c object](TC198-nano-main.md).
Import resolution, argument startup and interactive execution remain open.

**TC197 diagnostic checkpoint.** Both producers now fold the
[sizeof array bounds](TC197-array-bounds.md) for both machines. On the
cumulative command port, help.c emits matching objects and nano.c reaches
the unresolved NANO_REG_EXTENDED configuration at line 2351.

**TC196 diagnostic checkpoint.** The [linked catalog namespace](TC196-nano-catalog.md)
resolves LOCALEDIR for both machines. The TC195 port reaches the
flags_cmdline array bound at nano.c line 2208 in both compilers. Dynamic
catalog loading and interactive acceptance remain open.

**TC195 diagnostic checkpoint.** [Command identity](TC195-command-identity.md)
clears all six incompatible implant casts in the pinned port. Both compilers
emit matching prompt.c objects and reach the unresolved LOCALEDIR in nano.c
at line 1870. A diagnostic definition advances both to the flags_cmdline
array bound at line 2208. Both machines share these source gaps.

**TC194 diagnostic checkpoint.** [Conditional function pointers](TC194-callable-conditional.md)
clear nano.c line 1607 in the TC193 port on both compiler paths. The next
stop is the incompatible implant function cast at line 1666. The stock
prompt.c unit separately stops on a direct NULL return at line 449.
Both machines share these compiler gaps.

**TC193 diagnostic checkpoint.** The [signal port](TC193-nano-signals.md)
uses SA148 for Ctrl-C, resize and cooperative shutdown. The pinned variant
clears the stock crash registration blocker. Both compilers next stop at
nano.c line 1607 on a conditional function pointer. Both machines still
need the trusted terminal launch integration and interactive acceptance.

**TC192 diagnostic checkpoint.** [Process environment](TC192-getenv.md)
clears the first getenv calls in nano.c, history.c and utils.c. The next
stops are SA_RESETHAND, getline and strtol respectively. Twelve units
preprocess and three produce matching objects. The source gaps apply to
both machines. Full interactive startup still needs integration.

**TC191 diagnostic checkpoint.** [Error reporting](TC191-strerror.md)
clears strerror(errnumber) in nano.c. Both compilers next stop at
getenv("NANO_NOCATCH") on line 939. Environment access also blocks
history.c and utils.c. Twelve units preprocess and three produce
matching objects. The same build gaps affect both machines.

**TC190 diagnostic checkpoint.** [Process identity](TC190-getpid.md)
clears getpid() in emergency_save. Both compilers next stop at
strerror(errnumber) on nano.c line 872. Twelve units preprocess and
three produce matching objects. The same build gaps apply to both
machines. The four-byte lock writer remains disabled.

**TC189 diagnostic checkpoint.** [Process termination](TC189-exit.md)
clears exit(final_status) on both compiler paths. The next nano.c stop
is getpid() in emergency_save at line 332. Twelve units preprocess and
three produce matching objects. Both machines still need the remaining
build dependencies and separate execution evidence.

**TC188 diagnostic checkpoint.** [Option parsing](TC188-getopt.md) clears
getopt.h. Twelve units now reach both compilers. The first nano.c stop is
exit(final_status) at line 263. The same build gaps affect both machines.
The reference probe uses a dedicated input grant. Interactive argument
delivery alongside stdin on both machines remains open.

**TC187 diagnostic checkpoint.** The [descriptor subset](TC187-fd.md)
moves all five first refusals at fcntl.h and unistd.h past those headers.
Eleven units reach both compilers. Three produce matching objects. The
remaining first header refusals are getopt.h (nano.c), libgen.h (files.c),
time.h (search.c and text.c) and glob.h (rcfile.c). The source and library
gaps apply to both machines. MCPUR2 protected execution, standalone QEMU
service support and terminal integration require separate evidence.

**TC185 closed the protected literal-match probe.** The [accepted run](ACCEPTANCE.md#tc185-protected-gnu-regex)
used native adapters to generate the regex and provider modules. Building
those modules in the guest, exercising nano’s own search code and checking
broader regex behavior remain open. Track the Anka source variant separately
from the unmodified upstream sources.

**TC157 inline functions (2026-12-24)**

The [focused laptop run](INLINE_FUNCTIONS_RUNTIME.md) passed the isolated
`__dynarray_error_marker` helper and the protected linkage cases on both
AnkaCC paths. The next open question is how far the complete GNU translation
units now compile under the same PP136 diagnostic profile.

**Post-TC156 pinned audit (2026-12-24):** [fresh native evidence](POST_TC156_DEPENDENCY_AUDIT.md) uses the existing explicit PP136 diagnostic profile and unchanged three pinned GNU archives. All 207 units were audited; all 26 previously accepted AOMs are unchanged in both paths. The complete 1,111,669-byte regex unit passes preprocessing and the former bit-field site; both producers reported status 10 at `lib/malloc/dynarray.h:109`, `static inline size_t`. Source-derived controls isolate the inline specifier. This finding motivated TC157. The audit is not a protected library build or nano acceptance.

**TC156 corrected protected guest acceptance (2026-12-24):** [protected scalar bit-fields](BIT_FIELDS.md) passed eight paired Kleis families (409 positive / 409 explicitly disproved hostile; 12 supporting Python checks). [Runtime work](BIT_FIELDS_RUNTIME.md) extends both AnkaCC producers, both metadata validators and the existing protected aggregate service without changing integer/pointer representations or configured limits. The earlier full regression reported 2,599 passed, one failed TC144 metadata mutation test and 58 ignored. [Canonical type-evidence correction](BIT_FIELDS_REGRESSION_FIX.json) preserves ordinary ATY1 v6 and requires genuine bit-field evidence for v7. The [corrected laptop acceptance](BIT_FIELDS_CORRECTED_LAPTOP_VERIFICATION.json) passed nine focused Rust tests (including the previously failing TC144 test), nine native guest fixture checks, exact compiler AOM/image equality (811,408 / 532,008 bytes), all seven cases through each producer and zero transient storage after each ABI-2 case. The corrected source also passed 83 native selected checks, 20 TC144 native extended-call checks and native compiler preflight. The [later TC157 regression](INLINE_FUNCTIONS_RUNTIME.md) passed after the correction. A [subsequent pinned dependency audit](POST_TC156_DEPENDENCY_AUDIT.md) establishes the next actual blocker.

**PP136 workspace investigation (2026-12-24):** [pinned GNU regex diagnostics](PP136_WORKSPACE_INVESTIGATION.md) reproduce the default 32 MiB workspace refusal, then the TH141 location-map refusal. With explicit 64 MiB workspace and 393,216 records, PP136 emits the complete 1,111,669-byte translation unit; peak workspace is 51,786,184 bytes. The existing default 1 MiB source envelopes refuse; a separate explicit 2 MiB native diagnostic makes both AnkaCC paths reach the same bit-field in lib/regex.h:446 (status 10). No AOM for the full regex unit, no changed default policies or production code, and no guest/Rust acceptance. This establishes the TC156 scalar bit-field blocker; native workspace lifetime improvements are a separate optimization.

**TC154 selected runtime acceptance (2026-12-24):** [C32 interface acceptance](UCHAR_ACCEPTANCE.md) combines 342 positive / 342 explicitly disproved hostile Kleis witnesses, 11 supporting tests, 68 native checks and two developer-reported laptop selections. Complete-byte compiler fixed point passed twice (780,504-byte AOM / 509,056-byte image); both positive probes exited 42 and all eleven protection-fault fixtures passed through each AnkaCC path cumulatively. The original retained-publication refusal remains recorded; the corrected ABI-2 continuation passed all five cases with exact storage reclaim and unchanged resource policies. No full-regression rerun or remote Rust compile/test. The [pinned audit](UCHAR_DEPENDENCY_AUDIT.md) advances GNU regex past uchar.h to PP136 workspace status 14 at lib/regcomp.c:1112; 26 units emit matching AOMs, preserving the 25 earlier artifacts. GNU replacement semantics, complete dependency builds and nano remain separate.

**BA155 laptop acceptance (2026-12-24):** [protected byte access](BYTE_ACCESS_ACCEPTANCE.md) passes the unchanged formal gate (243 positive / 243 explicitly disproved hostile witnesses), 63 native diagnostics, bootstrap preflight, seven focused laptop tests, exact complete-byte compiler fixed point (780,504-byte AOM / 509,056-byte linked image) and all eight guest cases through each AnkaCC path. The complete TC134 Stage-3 witness processed 1,757,172 transactions with one retained at teardown. The developer-reported full regression passed (2,595 passed, 0 failed, 55 ignored in 3,127.62s); measured performance comparison remains separate. No new ISA instruction, resource-limit increase or remote Rust compile/test. Nano remains the immediate milestone; at that checkpoint the next pinned dependency blocker was uchar.h.

**TC153 laptop guest checkpoint (2026-12-23):** developer-supplied `--guest-only` output confirms the exact complete-byte fixed point (777,896-byte AOM / 506,448-byte linked image), both compiler paths, missing-provider refusals and test-only linkage; one guest test passed in 642.07s. This does not establish real NLS translations or full dependency integration.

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

**Earlier TH141 continuation, 2026-12-17:** [limits and dependency headers](DEPENDENCY_HEADERS.md)
pass 116 native checks and 235 positive/235 hostile formal witnesses. The
[191-unit audit](DEPENDENCY_HEADERS_AUDIT.md) advances regex to `ctype.h`,
gettext `plural.c` to unsupported `union`, gettext generated-header consumers
to `locale.h`, and libcharset to `stdio.h`. `iconv.h` needs a multibyte-state
contract; nano still reaches `signal.h`. The [updated guest integration](DEPENDENCY_HEADERS_LAPTOP_ACCEPTANCE.md) passes
in 498.57 seconds with an exact fixed point and both compiler profiles.

**Earlier TH141 implementation checkpoint, 2026-12-16:** [headers, configuration and
line control](TARGET_HEADERS_RUNTIME.md) pass 101 native checks. The refreshed
191-unit audit advances regex/gettext `plural.c` to `<limits.h>` and every nano
unit to `<signal.h>`. Canonical aliases, errno and bound `#line` maps are implemented;
the laptop build, fixed point, 37 focused checks and ABI-2 continuation pass.
Stage-3 passed in the preceding run; [full ordinary regression passes](TARGET_HEADERS_ACCEPTANCE.md)
on 2026-12-17: 2,468 passed, zero failed, 42 ignored.
Complete package configuration, Unicode,
locale/NLS and the remaining C/call gaps are still open.

**Regex dependency audit, 2026-12-16:** [pinned sources and measured results](REGEX_DEPENDENCIES.md)
cover nano-bundled GNU regex, gettext 1.0 and libiconv 1.19.1: 175 library/support
candidates plus sixteen editor units. With real bundled `regex.h` authorized for
the diagnostic, all editor units reach its missing `sys/types.h`; production
header availability is unchanged. Regex's own first blocker is `errno.h`.
Source-derived probes confirm bitfields, unions, cleanup `goto`, five-argument
calls, callback and pointer-operation gaps. Generated configuration and protected
realloc/locale/NLS services remain open. One full gettext helper compiles through
both native AnkaCC adapters; no library is linked or guest accepted.

**TC140 implementation update, 2026-12-15:** G06 has verified
[static-storage/linkage contracts](STATIC_STORAGE.md): 301 positive/301 hostile
witnesses and 73 gate checks. [Implementation](STATIC_STORAGE_RUNTIME.md) now
has passing native diagnostics, exact fixed point and ABI-2 service acceptance.
All six ordinary-suite failures now pass the [eight focused checks](STATIC_STORAGE_REGRESSION_ACCEPTANCE.md).
The dedicated Stage-3 suite now passes in 288.34 seconds; [both guest paths are accepted](STATIC_STORAGE_ACCEPTANCE.md).
The [refreshed native audit](STATIC_STORAGE_NANO_AUDIT.md) records the current
probe outcomes. The
[third-party dependency policy](THIRD_PARTY_LIBRARIES.md) covers exact versions,
Anka port revisions and AnkaCC builds of all selected target libraries.
TC139 is merged by developer confirmation; its measured audit below is unchanged.

**TC139 accepted scope, 2026-12-15:**
[array/public-record lowering and path/directory adapters](NANO_ADAPTERS_RUNTIME.md)
are implemented in both compiler paths and the existing DR132 bridge. All 13
[baseline declarator probes](NANO_ADAPTER_DECLARATION_BASELINE.json) now compile
and link natively. ATY1 v3 matches compatible anonymous/array graphs across
modules and rejects mismatches. `dirent.h` is a real partial target interface.
The [refreshed audit](NANO_ADAPTER_TARGET_AUDIT.md) accepts 35/45 paired probes;
all 16 full units now stop at `<regex.h>`, `definitions.h:63`. Both dedicated
TC139 guest suites and the exact fixed point passed. The sole full-suite failure
is closed by the corrected P107 run in 510.11 s; [acceptance by run](NANO_ADAPTERS_ACCEPTANCE.md)
keeps that continuation separate from the earlier full-library sweep. Full nano compilation remains blocked.

**TC138 acceptance, 2026-12-14:** G03 control flow and expressions are implemented and accepted through both guest paths and the exact fixed point. The sole reported library failure passed a focused P107 rerun. [Acceptance by run](CONTROL_FLOW_ACCEPTANCE.md) is separate from the historical nano audit below, which still needs to be refreshed; the [formal contract](CONTROL_FLOW.md) remains separate evidence.

**TC137 acceptance update, 2026-12-13:** [implemented scope and passed laptop
acceptance](TYPES_INTEGERS_RUNTIME.md) supersede the initial type/integer gap
results below. The refreshed [audit](NANO_TARGET_AUDIT_RESULTS.md) accepts 26/45
paired probes with matching Stage-3/ABI-2 outcomes. Every full nano unit still
stops at the unavailable `dirent.h`. These remain native diagnostics, not a
successful guest nano build. Compiler/source hashes identify the working tree.

TC139 implements the measured G02 array declarators/typedefs and public record
compatibility; both dedicated guest paths and the final P107 continuation passed.
G06 global/static storage and linkage is now accepted through TC140. TC137 guest acceptance and all six reported library regressions are
closed. Pursue the remaining source-derived blockers without disabling nano features.

## Existing support to preserve

The paired probes accept scalar typedefs, named enums with simple enumerators,
a separate `struct` definition followed by its typedef, local protected
structures, declarations following statements, `(void)` parameter lists,
hexadecimal integer literals, ordinary `void *` conversions and an `argc/argv`
entry declaration. Status zero establishes parsing/emission of these probes,
not general conformance or launcher delivery of nano arguments.

TC133 checked division/remainder, TC134 string literals and byte library, TC135
local/nested aggregates and typed copies, GF130 file operations/saving and DR132
directory trees are accepted foundations. They should not be implemented again.
In particular, "typedefs missing", "enums missing", "structures missing" and
"we need a file save operation" are inaccurate descriptions of the current work.

## Gaps and acceptance targets

All nano locations refer to the pinned, unmodified archive. Probe status pairs
are Stage-3 / ABI-2. A refusal alone does not establish a protection conflict.

| Gap | Concrete evidence | Required work / acceptance | Kleis |
|---|---|---|---|
| G01 — Target headers and configuration | The TC152 native audit reaches `libintl.h` in regex, `curses.h` in all 16 nano units, `varargs.h` under incomplete gettext portability selection, and unresolved generated `iconv.h` in libiconv. TC142 supplies character/locale/multibyte interfaces. | Implement actual missing interfaces; resolve truthful generated configuration against accepted target providers. Preserve unknown facts until justified. | TH141/TC142, TC145/TC146, NE147/SA148/SM149 and the selected FM150 runtime are accepted; production clock binding and the actual nano port remain open. [Current audit](INTEGER_HEADER_DEPENDENCY_AUDIT.md). |
| G02 — Types, qualifiers and declaration forms | `definitions.h:280` uses `typedef enum {...} name`; `:472` uses inline `typedef struct`. The TC137 paired probes now accept these forms, qualifiers, integer types and multiple declarators. TC139 now compiles/links the nested-array and anonymous public-record cases natively. | Preserve accepted widths, ranks, promotions, conversions, qualifiers and enum constant expressions. Complete the remaining declarators and real target typedefs. No textual erasure of `const`/`volatile` or signed-int stand-in for `size_t`. | TC137 implemented and accepted; TC139 array/declarator and public-record compatibility lowering has native, focused Rust and dedicated guest acceptance. The final P107 continuation closes the reported regression. |
| G03 — Remaining expressions and control flow | TC138 control flow and update expressions are accepted. Current reduced dependency probes still refuse cleanup `goto`, compound literals and wide character literals. | Use active dependency sources to order the remaining forms; preserve evaluation order, lifetime, checked arithmetic and control-transfer rules. | TC138 is accepted; extend contracts for new semantics. [Current paired ledger](NANO_DEPENDENCY_AUDIT_RESULTS.md). |
| G04 — Integer literal correctness | Additional grammar controls: TC137 now evaluates `0644` as 420, rejects invalid `09`, and accepts `42U`. Hex `0x2a` works. These controls are **not claimed as direct octal/suffix uses in the 16 editor units**. | Preserve accepted token bases, invalid digits, suffix/type selection and boundary values. PP136's `#if` evaluator is separate from the C lexer. | TC137 formal, native and dedicated guest acceptance passed; reported regressions closed. |
| G05 — Same-object pointer operations | `chars.c:613,624` subtracts pointers; `:492` orders pointers while scanning backward. Minimal subtraction/ordering probes reject 9/9. | Define difference and ordering for compatible views of the same live object, bounds/one-past cases and representable differences; refuse unauthorized/unrelated/stale pointers. No conversion to fabricated integer addresses. | Yes; extend existing pointer/view/lifetime contracts. |
| G06 — Global/static objects and linkage | `global.c:33` onward and `prototypes.h` externs; `nano.c:352` static local, `rcfile.c:41` static table. The historical TC137 audit rejected global, extern, static-local and static-function probes; the TC140 native audit now accepts these four probes in both paths. | Per-instance initialized storage, cross-module identity, internal/external linkage, zero/null and typed pointer initialization, lifetime, isolation and failure-atomic publication. | [TC140](STATIC_STORAGE.md): eight pairs, 301 positive/301 hostile checks passed, reusing TC137 and TC135/TC139 foundations. Native diagnostics, exact fixed point and ABI-2 service acceptance pass. All six ordinary-suite failures pass the eight focused checks; Stage-3 also passes in 288.34 seconds, completing the [recorded TC140 acceptance](STATIC_STORAGE_ACCEPTANCE.md). |
| G07 — Calls, callbacks and argument transport | TC144 is merged and accepted through both guest paths, the exact fixed point and full regression. Refreshed five-argument/callback/variadic-declaration probes pass both native paths. Gettext `plural-exp.h:134` still diagnoses an aggregate return. | Preserve accepted TC144 call transport and TC145 checked-formatting behavior. Aggregate-by-value calls remain separate work. | [TC144 acceptance](CALLS_ACCEPTANCE.md); [current source evidence](NANO_DEPENDENCY_AUDIT.md). |
| G08 — Allocation and pointer-bearing algorithms | `utils.c:294` nrealloc; `files.c` grows pointer collections; `browser.c:100` sorts `char *` entries with qsort. | Reuse malloc/free. Add failure-preserving realloc, correct aliases/lifetime and pointer-aware moves/sorts. Distinguish byte buffers from arrays containing protected pointers. | Yes for new relocation/generic typed-copy semantics; TC134/TC135 are existing foundations. |
| G09 — libc/gnulib services | TC145 stdio/formatting is accepted through both guest paths and full regression; the TC152 audit reaches `libintl.h`, gettext printf-support exact-32 assumptions and generated/portability branches; `uchar.h`, assertions and generated helper macros are other concrete blockers. A `realloc` declaration passes while its runtime remains absent. | Select truthful gnulib configurations, implement the remaining interfaces and build target libraries with AnkaCC. | Kleis for new behavior; inventory and this native audit add no new runtime semantics. |
| G10 — File/directory and process adapters | `browser.c:56,84,401` readdir/opendir; `files.c` file streams/stat/temp/rename; `text.c` tool execution; getenv/pwd calls and NLS data lookup. | TC139 delegated paths, independent streams and explicit EOF/error/borrow handling passed both guest paths. TC145 file streams and authenticated pinned-handle seek/metadata have guest and full-regression acceptance. Process services remain; truncate, atomic append and replacement rename are distinct backend gaps. Define authorized tool launch/pipes/wait, identity/environment and resource paths. Saving already exists; stream/POSIX integration is the gap. | TC139 formalizes path/stream/metadata adapter refinements over existing file/directory contracts. Process services and new backend mutation semantics remain separate. |
| G11 — Unicode and interactive terminal | TC142 character/locale services and all 16 pinned Unicode 17.0.0 port units are accepted; the current native audit recompiles those units in both paths. Complete dependency NLS configuration and curses/terminal integration remain open. | Reuse accepted Unicode/locale providers. Finish the remaining target conversions/NLS and actual curses behavior over authenticated browser sessions, including input, resize, rendering, reconnect and cleanup. | Preserve TC142 contracts; extend for new runtime/session semantics. |
| G12 — Source/resources and complete build | The post-TC151 native source sweep reports zero resource refusals: largest bundle 5,738,172 bytes, PP workspace peak 7,947,928 bytes, compiler input envelope 54,772 bytes and artifact 58,208 bytes. Gettext archive expansion uses 92.1% of its 256-MiB budget. These are early-blocker observations. | Preserve configurable complete-path limits and exact fixed-point acceptance. Measure again as headers/configuration advance; finish guest-built dependencies and interactive save/reopen acceptance. | Existing TC137/TC144 resource contracts remain; this diagnostic-only refresh introduces no new semantics. |

The current regex inventory retains bitfields, cleanup jumps, inline/restrict,
compound/wide literal and configuration gaps. Unions are accepted under TC142;
TC144 closes the measured five-argument/callback/variadic-declaration cases.
The [current probe ledger](NANO_DEPENDENCY_AUDIT_RESULTS.md) distinguishes
actual refusals, accepted controls, intentional rejection and conditional sources.
Pointer-bearing realloc/sorting and aggregate calls remain distinct work.

## Historical resource audit and current replacement

The table below records the **pre-TC137** audit and its original source locations.
Its fixed source ceilings have been replaced by `compiler-run.conf` version 3:
bootstrap/producer defaults are 262,144 bytes, application 1,048,576 and service
4,194,304, each including the eight-byte envelope. Allocation uses actual source
length. [Current resource keys and complete-path acceptance](TYPES_INTEGERS_RUNTIME.md#resource-selection-through-the-complete-path)
supersede those old limits; representation bounds and independently selected
work/output/owner budgets still apply.

| Stage / consumer | Observed bound or selection | Classification and consequence |
|---|---|---|
| PP136 bundle → ankapp | `config/preprocessing.conf`: 8 MiB source/output, 32 MiB workspace; all 19 settings transported and validated; selected native output 1 MiB | Configurable operator budgets already implemented. Does not enlarge downstream compiler input. |
| CC_A → extended bootstrap C compiler | `config/compiler-run.conf` version 2, `bootstrap_source_bytes=131072`, including 8-byte envelope | Configurable **bootstrap** admission only. It is not Stage-3 application's source policy. |
| Stage-3 source loader | `dev_compiler.rs:45` `DEVELOPMENT_COMPILER_SOURCE_SIZE=0x10000`; `:403` allows only named fixed source sizes; strict adapter requires this one | Incidental/operator size restriction still hardcoded. Usable source is 65,528 bytes; must become a validated selection across callers and geometry. |
| Stage-3 preprocess and publication | `compiler_adapter.rs:238` passes 65,528 as PP output reservation; `:327` validates the same bound | Hidden earlier and later enforcement of the same ceiling. Changing the parser's buffer alone is ineffective. |
| ABI-2 compiler-construction source | `dev_compiler.rs:46` `BOOTSTRAP_PRODUCER_SOURCE_SIZE=0x20000` | Separate fixed 131,072-byte construction envelope. Audit the full self-build path before changing it. |
| ABI-2 ordinary service input | `resources/growth/workspace.rs:8` `DIRECTORY_SOURCE_LIMIT=1024*1024-8`; loader and input custody enforce it | Current fixed 1,048,568-byte payload policy, not a guarantee that expanded nano/gnulib fits. Existing source-growth/page arithmetic and charged storage should be reused. |
| Compiler tables, output and metadata | Existing bootstrap-table/workspace directories, output growth and protected module evidence | Measure configured source and emitted artifacts. Don't invent a successful nano size from the early include failure. |
| Application and protected structures | `config/application-run.conf`, `config/structures.conf`: stacks, rounds/dispatch, frame/object/shape tracking, live locals | Existing configurable budgets plus representation bounds. Counts must include live and retained allocations; preserve custody/quota checks. |
| Fixed argument count | Both compilers' `q48` reject a fifth fixed parameter; paired controls verify it | Calling-convention boundary needing ABI work, not a source/output budget or arbitrary environment override. |

Four raw source files alone exceed 65,528 bytes: `files.c` 76,650, `nano.c` 73,494,
`text.c` 95,354 and `winio.c` 114,000. This establishes workload scale, **not** a
claim that their final preprocessed sizes are identical: excluded branches,
included headers and macro expansion change effective input. Those final sizes
are not yet measurable because preprocessing stops at the missing header.

TC137 now propagates the selected policy through PP output reservation, immutable
effective-source custody, compiler source backing/table geometry and artifact
validation/publication in both profiles. Boundary checks and real guest sources
larger than the old ceilings passed. Keep refusal before copying/allocation,
spent-work and retained-capacity accounting as regression obligations. No clipping,
source rewriting or silent clamping is authorized by a larger selected limit.

## Work order and proof boundary

1. Reuse the accepted TC134–TC146 compiler, Unicode/locale, typed calls and
   protected file/directory/stdio foundations, NE147/SA148/SM149 and FM150.
   Current measured source evidence is in the [post-FM150 audit](FILE_METADATA_DEPENDENCY_AUDIT.md).
2. TC151 checked array-count support (`stdcountof.h`) is accepted. Rerun the pinned audit, then
   re-audit the pinned sources and resolve truthful generated gettext/libiconv
   configuration. Formalize new behavior before implementation; do not
   substitute declarations for missing providers.
3. Resolve required declaration, aggregate-call and pointer-operation gaps
   from active source cases. Add failure-preserving realloc and pointer-aware
   sorting under explicit contracts. Do not repeat completed globals/call work.
4. Complete the actual curses/terminal integration, production clock-record
   binding and exact-version save integration in nano, real AnkaCC dependency
   builds and interactive durability acceptance. Measure resources as each
   first blocker moves; retain distinct truncation, atomic append and
   replacement-rename backend work.

The original configuration/source audit and this acceptance update introduce no
new Anka semantics. TC137's seven theory pairs cover its implemented contracts;
TC139 extends the appropriate existing theories for adapter/declarator semantics;
implementation and the remaining runtime groups still require their own acceptance.

Unsupported C has not been declared intrinsically unsafe. Pointer operations,
callbacks, realloc and qsort require concrete protected implementations; any
necessary upstream adaptation must name the actual invariant and preserve the
editor function. No upstream source change is made here, so the adaptation ledger
for this checkpoint is empty.
