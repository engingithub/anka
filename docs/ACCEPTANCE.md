# Acceptance records

## GNU nano 9.3 delivery criteria

[Interactive acceptance](NANO_MILESTONE_ROADMAP.md#nano-milestone-acceptance)
requires a separate result for **MCPUR2** and **standalone QEMU**.
For each, record the machine revision, system image digest, guest build
artifacts, selected limits, bridge status, terminal transcript, reopened
file contents, rejection cases and cleanup. Report hosted MCPUR and
bridged QEMU results separately. Both delivery results remain open here.

## TC185 protected GNU regex

The developer reported that both `--probe` and `--all` passed on the laptop
with [R5](../scripts/check-anka110-regex-execution-runtime.sh). The pinned
[Anka variant](../third_party/gnu-regex/token-port.json) builds on the TC179
index port and initializes the parser token before its first aggregate copy.

- Native Stage3 and ABI2 adapters emitted identical regex AOMs. The target
  provider audit resolved 37 of 37 imports and checked 118 ABI edges.
- Guest ankald linked 36 modules. The complete linked bytes matched the native
  reference. Both protected launches of the [consumer](../scripts/fixtures/regex-execution/consumer.c)
  exited 42 with empty output. Each compiled `a`, matched `ba` at `[1, 2)`
  and called `regfree`.
- The CC2 fixed point passed. Guest Stage3 and the ABI2 compiler service each
  reproduced the complete 23,592-byte consumer AOM from the expanded source.

The [regex profile](pp136-workspace/regex-structures.conf) selects 16,384
tracked objects and 32,768 application slots. The largest frame requires
10,229 registrations. The conservative nested check includes a conditional
bitset helper and totals 19,498 locals. The ordinary structures profile is
unchanged. This gate covers one literal match. Full guest compilation of the
library and interactive nano acceptance remain open.

## Prior acceptance records

**TC157 laptop acceptance (2026-12-24)**

The [formal gate](INLINE_FUNCTIONS.md) passed 351 positive witnesses, 351
explicitly disproved hostile witnesses and 11 supporting checks. The developer
reported that [both laptop runs](INLINE_FUNCTIONS_RUNTIME.md) passed.
The focused run completed 13 cases through Stage-3, ABI-2 and ankald with
exact compiler AOM and linked image convergence. The full run also covered
the TC144 and TC156 guest tests. The ordinary Rust library suite finished
in 2,622.92 s with **2,601 passed, 0 failed and 59 ignored**.
The post-TC157 GNU audit remains pending.

**Post-TC156 pinned audit (2026-12-24):** [fresh native evidence](POST_TC156_DEPENDENCY_AUDIT.md) uses the existing explicit PP136 diagnostic profile and unchanged three pinned GNU archives. All 207 units were audited; all 26 previously accepted AOMs are unchanged in both paths. The complete 1,111,669-byte regex unit passes preprocessing and the former bit-field site; both producers reported status 10 at `lib/malloc/dynarray.h:109`, `static inline size_t`. Source-derived controls isolate the inline specifier. This finding motivated TC157. The audit is not a protected library build or nano acceptance.

**TC156 corrected protected guest acceptance (2026-12-24):** [protected scalar bit-fields](BIT_FIELDS.md) passed eight paired Kleis families (409 positive / 409 explicitly disproved hostile; 12 supporting Python checks). [Runtime work](BIT_FIELDS_RUNTIME.md) extends both AnkaCC producers, both metadata validators and the existing protected aggregate service without changing integer/pointer representations or configured limits. The earlier full regression reported 2,599 passed, one failed TC144 metadata mutation test and 58 ignored. [Canonical type-evidence correction](BIT_FIELDS_REGRESSION_FIX.json) preserves ordinary ATY1 v6 and requires genuine bit-field evidence for v7. The [corrected laptop acceptance](BIT_FIELDS_CORRECTED_LAPTOP_VERIFICATION.json) passed nine focused Rust tests (including the previously failing TC144 test), nine native guest fixture checks, exact compiler AOM/image equality (811,408 / 532,008 bytes), all seven cases through each producer and zero transient storage after each ABI-2 case. The corrected source also passed 83 native selected checks, 20 TC144 native extended-call checks and native compiler preflight. The [later TC157 regression](INLINE_FUNCTIONS_RUNTIME.md) passed after the correction. A [subsequent pinned dependency audit](POST_TC156_DEPENDENCY_AUDIT.md) establishes the next actual blocker.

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

**TC144 functional acceptance complete, 2026-12-21:** protected function pointers,
extended fixed arguments and typed variadics pass the exact compiler fixed point,
Stage-3 and ABI-2 guest construction, fresh launches and cleanup. The dedicated
guest witness passed in **584.28s**; the full ordinary suite passed **2,525 tests,
zero failed, 46 ignored in 2,916.32s**. All 47 focused prerequisites, P107 and four
frame-loader checks passed. The [acceptance record](CALLS_ACCEPTANCE.md) keeps
these evidence scopes separate. TC144 was subsequently merged to main; TC145 is based on the merged formal packet.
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

## Checked scalar addressing — full ordinary regression accepted, 2026-12-17

[Scope and commands](CHECKED_ADDRESSING.md): 104 positive/104 explicitly
disproved hostile Kleis witnesses, 85 gate checks and five runner checks pass.
Eight new Rust tests and core/spawn regressions are selected by the focused
runner. The supplied laptop run passed the formal/Python gate, but its Rust
build failed before execution with 13 visibility/assertion diagnostics. The
[build correction](CHECKED_ADDRESSING_BUILD_FIX.md) fixes their two causes;
the subsequent [laptop continuation](CHECKED_ADDRESSING_FOCUSED_ACCEPTANCE.md)
passes the corrected build, **112 core tests and 17 mapping tests**, including
all eight new addressing tests. The developer subsequently reports
[full ordinary regression acceptance](CHECKED_ADDRESSING_ACCEPTANCE.md):
**2,476 passed, zero failed, 42 ignored in 2,789.68 seconds**, watchdog exit 0.
Header acceptance below remains evidence for the preceding revision.

## TH141 limits/dependency continuation — native and formal, 2026-12-17

[Implementation and commands](DEPENDENCY_HEADERS.md) record **116 passing native
checks**, **235 positive/235 explicitly disproved hostile Kleis witnesses**,
81 gate checks and five formal-manifest checks. The refreshed 191-unit source
audit advances regex to `ctype.h`, gettext `plural.c` to compiler rejection of
`union`, and generated-header consumers to real locale/stdio gaps. Full library
configurations and `iconv.h` remain incomplete. [Verification identities](DEPENDENCY_HEADERS_VERIFICATION.json)
bind this run. The modified TH141 guest probe has compiled/linked through both
native adapters. The [supplied laptop continuation](DEPENDENCY_HEADERS_LAPTOP_ACCEPTANCE.md)
now passes the Rust build, exact fixed point and both protected guest paths in
498.57 seconds. The earlier full-suite acceptance below does not cover this revision.

## TH141 full ordinary regression accepted — 2026-12-17

The [full laptop transcript](TARGET_HEADERS_REGRESSION.log) records **2,468 passed,
zero failed, 42 ignored in 2,714.86 seconds**; watchdog exit 0 at 2,714.907 seconds.
All 1,499 comparable files in the supplied source archive match the workspace
before the documentation-only acceptance update. The earlier recorded runtime
source hashes still match. No code or policy was changed for this record.

[Acceptance by run](TARGET_HEADERS_ACCEPTANCE.md) retains the previous 37 focused
passes, the explicitly selected ABI-2 continuation and the earlier Stage-3/line
results. The 42 ignored tests are not counted as passes. TH141 was subsequently confirmed merged by the developer; the
limits/dependency continuation above has its own acceptance record.

[Timing analysis](TARGET_HEADERS_REGRESSION_TIMING.md) finds six complete compiler
fixed-point constructions contributing 2,061.322 seconds of recorded phases,
75.93% of suite elapsed. Broader validated setup reuse and preprocessing profiling
are future work. No speedup or FPGA performance claim is made.

## TH141 focused guest acceptance — 2026-12-16

The [latest laptop run](TARGET_HEADERS_ACCEPTANCE.log) passes the Rust build,
**37 focused tests** and the exact ABI-2 continuation in **478.52 seconds**.
CC2_1 and CC2_2 remain identical at 764936 code/backing bytes, entry 445832.
All three modules compile and link; two independent launches return 42. The
unauthorized include is rejected with status 2 and final transient usage is zero.

[Evidence by run](TARGET_HEADERS_ACCEPTANCE.md) and
[source identities](TARGET_HEADERS_ACCEPTANCE.json) separate this pass from the
earlier line-control/Stage-3 pass. All 1496 comparable files in the new source
archive match the tested workspace. The continuation did not rerun Stage-3 or
the full Rust suite. The subsequent full ordinary suite passed as recorded above.
The failures below are historical checkpoints, superseded by these accepted runs.

## TH141 storage-check build correction — 2026-12-16

The supplied storage-fix run passes all four runner tests, then stops during
Rust compilation with three E0624 private-method errors and one E0596 missing
mutable binding. No new Rust test or guest bootstrap ran. The uploaded source
archive matches all 1493 compared files in the delivered workspace.

[The focused correction](TARGET_HEADERS_STORAGE_BUILD_FIX.md) moves account-based
preflight/diagnostics under the OS service, preserves the private account API and
adds the missing `mut`. Four runner tests and a whole-source account-reference
audit passed in delivery. The later focused acceptance above verifies the build. Earlier guest
passes below belong to the preceding source revision, not this correction.

## TH141 laptop partial acceptance and storage correction — 2026-12-16

The [supplied log](TARGET_HEADERS_STORAGE_FAILURE.log) passes the Rust build,
18 focused tests, exact CC2 fixed point, line-control cases and both Stage-3
launches. CC2_1 and CC2_2 are identical at 764936 code/backing bytes, entry 445832.
The prepared ABI-2 producer builds in 126.271101 seconds, but the first service
submission fails its combined owner quota after 469.27 seconds overall.

Retained storage is 127348736 bytes; preprocessing requests 145546551 bytes,
rounded to 145547264. Together they exceed 256 MiB by 4460544 bytes.
[The correction](TARGET_HEADERS_STORAGE_FIX.md) connects both service constructor
paths to the existing configurable storage profile, adds early real-ledger
checks and provides an ABI-2 continuation. Twenty-three focused Python/native
checks passed in delivery. The later laptop continuation above verifies the
corrected Rust/ABI-2 checks; the later full regression is recorded above. No Rust build/test was
run in delivery.

## TH141 laptop build correction — 2026-12-16

The supplied laptop log passes all 101 native checks. Rust compilation then
fails with two E0271 errors in source-map word-reader closures; no Rust tests
or guest acceptance ran. [The correction](TARGET_HEADERS_BUILD_FIX.md) gives
both indices explicit `usize` types. It is supplied for laptop verification,
not recorded as a passed build at that checkpoint. The subsequent build and
partial guest acceptance above supersede that status.

## TH141 implementation validation — 2026-12-16

[Implementation and commands](TARGET_HEADERS_RUNTIME.md): all **101 native checks**
pass, including the exact three-module guest probe through both AnkaCC profiles
and all three bootstrap sources through the native CC_B parser/emitter.
[Native log](TARGET_HEADERS_NATIVE.log) and [verification](TARGET_HEADERS_IMPLEMENTATION_VERIFICATION.json)
record the scope. The refreshed audit covers 191 full source units/candidates and
20 paired compiler probes. It remains a blocked library build.

**Rust compilation/tests, the updated fixed point and protected guest execution
have not run here.** The laptop runner compiles tests first, then focused checks
and one shared-lineage guest integration. Historical formal acceptance follows.

## TH141 target headers/configuration formal acceptance — 2026-12-16

The [contract](TARGET_HEADERS.md) passes **210 positive witnesses and 210
explicit hostile disproofs**, split into seven pairs. The packaged command also
passes **81 gate-runner tests and five manifest/fixture checks**. The
[transcript](TARGET_HEADERS_KLEIS.log) and [verification record](TARGET_HEADERS_VERIFICATION.json)
pin source, solver and imported contract identities. The supplied current archive
matches the merged regex-audit baseline for all 1,430 comparable files.

This records the earlier formal-only checkpoint. The 51 source/transport cases
are contract obligations, not 51 executed guest tests. The later implementation
record above supersedes its implementation status without changing this proof result.


## TC140 producer reuse focused acceptance — 2026-12-16

[The laptop result](PRODUCER_REUSE_ACCEPTANCE.md) passes the Rust build, five exact
focused tests and the complete ABI-2 TC140 workload. It performs one producer build
for 25 fresh workload realms, plus two simultaneous isolation controls. Runtime
is **441.46 seconds**, versus the historical 3,547.45 seconds: **8.04×**, an
87.56% elapsed-time reduction. The exact CC2 fixed point remains unchanged.

The laptop also passes 10 measurement tests, 77 gate-runner tests, 20 positive
Kleis witnesses and 20 explicit hostile disproofs. All 20 delivered files match
the supplied source archive. [Structured evidence](PRODUCER_REUSE_ACCEPTANCE.json)
and [the transcript](PRODUCER_REUSE_ACCEPTANCE.log) preserve source identities
and timings. This is focused acceptance; it does not claim a new full-library
or Stage-3 rerun, a translator implementation, or a Git merge.

## TC140 final implementation acceptance — 2026-12-16

The [final laptop log](STATIC_STORAGE_ACCEPTANCE.log) passes the dedicated
Stage-3 guest test in **288.34 seconds**, including 21 source cases, four access
controls and the exact compiler fixed point. CC2_1 and CC2_2 both have 764,936
code/backing bytes and entry 445,832. Both entry tests pass in 5.09 seconds;
280 native checks across 21 suites, five linker-memory checks, eight continuation
checks and 14 watchdog checks also pass.

[Acceptance by run](STATIC_STORAGE_ACCEPTANCE.md) and its
[machine-readable record](STATIC_STORAGE_ACCEPTANCE.json) retain the earlier
ABI-2 service pass (3,547.45 seconds), the ordinary suite (2,453 passed, six failed,
40 ignored), and the eight focused Rust passes that closed all six failures.
Both dedicated guest paths are now accepted. No new single-run full-suite pass,
completed nano build or completed Git merge is claimed. This final update changes
documentation only; the last known TC140 test blocker is cleared.

## TC140 implementation checkpoint — 2026-12-15

[Implementation and laptop commands](STATIC_STORAGE_RUNTIME.md),
[native log](STATIC_STORAGE_NATIVE.log), [resource preflight](STATIC_STORAGE_PREFLIGHT.json)
and [source identities](STATIC_STORAGE_IMPLEMENTATION_VERIFICATION.json) are supplied.
Both native compiler paths accept/link the positive source cases and reject the
negative cases. The native regression sweep passes. The first supplied laptop
run built the Rust tests and passed eight focused groups, then stopped at the
linker group: **5 passed, 22 failed, 1 ignored**. The
[linker correction and source identities](STATIC_STORAGE_LINKER_FIX.md) distinguish
the two causes and provide a continuation. The rebuilt continuation now passes
linker control (**5 passed**), linker (**28 passed, 1 ignored**), loader
(**13 passed**) and publication (**23 passed**). It also completes the exact
fixed point: CC2_1 and CC2_2 both have 764,936 code/backing bytes and entry 445,832.
The first Stage-3 case, `scalar_null_zero`, then reports `ProtectionFault` at its
root `RET` (PC 0x220) instead of `Exited(42)`.
[Entry correction](STATIC_STORAGE_ENTRY_FIX.md) uses the existing protected
CALL/return-to-exit launcher. Its native checks pass; the supplied focused Rust
preflight is separate from full guest acceptance.

The earlier excerpt completed the fixed point again and successfully emits the
1,922,536-byte protected producer, then fails before the first ABI-2 source case:
`Link(Placement(OutOfMemory))`. The [memory correction](STATIC_STORAGE_LINKER_MEMORY_FIX.md)
replaces hardcoded linker geometry with selected application/producer profiles,
checks the complete placement/virtual peak and charges the selected shared-service
RAM. The exact peak is 7,860,224 bytes against a 7,340,032-byte pool.
**27 focused native/Python tests and measured preflight passed.** The new complete
laptop log now confirms the following separate runs:

| Selection | Result | Rust elapsed |
|---|---|---:|
| Linker memory | 7 passed | 35.10 s |
| Linker storage | 2 passed | 0.00 s |
| Publication consumer | 85 passed | 6.96 s |
| Loader | 13 passed | 0.01 s |
| Publication | 23 passed | 0.04 s |
| TC140 ABI-2 service, including exact fixed point | 1 passed | 3,547.45 s |
| Ordinary library | 2,453 passed, 6 failed, 40 ignored | 2,339.93 s |

[Regression correction and identities](STATIC_STORAGE_REGRESSION_FIX.md) identify
all six stale test failures and the continuation. **The subsequent laptop run
passes all eight exact Rust tests**, closing those six failures and checking two
adjacent fixture consumers. Eight continuation tests and 14 watchdog checks also
pass on the Mac. [Acceptance by run and current identities](STATIC_STORAGE_REGRESSION_ACCEPTANCE.md)
record 7.35 seconds of focused Rust testing and a 17.448-second incremental build.
ABI-2 and the ordinary suite were not rerun in that continuation. The later
Stage-3 pass is recorded above. Nano remains blocked by target dependencies.
Counts across overlapping selections must not be added together.

## TC140 static storage/linkage formal packet — 2026-12-15

[Contract and implementation obligations](STATIC_STORAGE.md): eight theory pairs
passed **301 positive witnesses and 301/301 explicitly disproved hostile
assertions**. The expanded gate runner passed **73 tests**. The
[executed log](STATIC_STORAGE_KLEIS.log) and [input identities](STATIC_STORAGE_VERIFICATION.json)
record the supplied Kleis executable and exact theory/import/script hashes.
Timeout, unknown, parse/import failure and incomplete evidence remain failures.

That packet was formal evidence only. The implementation checkpoint above now
supersedes its implementation-pending status; its Kleis evidence is unchanged. The developer confirmed
TC139 merged; that confirmation supplies no new full-suite result or commit hash.
The [third-party dependency policy](THIRD_PARTY_LIBRARIES.md) is also recorded.

## TC139 accepted scope — final P107 continuation, 2026-12-15

The supplied laptop log records **1 passed, 0 failed in 510.11 s**, watchdog
exit 0. It confirms the exact fixed point, three output retries, cleanup,
stale-token refusal, publication and the corrected array fixture. The preceding
**262 native tests in 19 suites**, **14 watchdog tests** and Rust test build
also passed. [Acceptance record, source hashes and excerpts](NANO_ADAPTERS_ACCEPTANCE.md).

Both dedicated TC139 guest suites had already passed. The final continuation
closes the sole failure in the earlier full-library run; it is a separate run,
not a new complete release-library sweep. The following correction entries
retain their historical results. The developer subsequently confirmed the merge.
Truncation, atomic
append and replacement rename remain distinct backend gaps.

## TC139 P107 continuation: obsolete array rejection — 2026-12-15

The supplied continuation advanced beyond the repaired output-retry stage, then
failed after 471.87 s at TC124's old rejection of `int a[2][2]`. That declaration
is valid under TC139. [Fixture correction and full rejection-list audit](NANO_ADAPTERS_ARRAY_FIX.md)
add the multidimensional form to the positive probe and retain a genuinely
invalid zero-inner-bound negative case. Native preflight now reads all 54 shared
negative cases and 11 later inline P107 refusals from the real Rust sources.
**262 native tests pass in 19 suites.** Compiler/runtime/configuration are
unchanged by that fixture correction. The subsequent corrected P107 passed on
the laptop in 510.11 s; earlier successful TC139 guest suites are separate evidence.

## TC139 implementation/native checkpoint — 2026-12-15

[Implementation and remaining scope](NANO_ADAPTERS_RUNTIME.md) covers the array
and public-record compiler paths plus protected path/directory adapters. Existing
GF130/FS129 writes and DR132 operations are reused; no truncate, atomic append or
replacement rename is supplied.

[Native log](NANO_ADAPTERS_NATIVE.log): **254 tests in 18 suites passed**. This
includes the 69 gate-runner checks, both compiler sources, all 13 original
array/declaration probes, cross-module compatibility/refusal cases, exact guest
fixture compilation/linking, bootstrap source/output checks and P107 source
regressions. These are host diagnostics of Anka's C sources, not guest execution.
[Resource preflight](NANO_ADAPTERS_PREFLIGHT.json) records exact sources/policies.
[Unchanged nano audit](NANO_ADAPTER_TARGET_AUDIT.md) records 35/45 accepted paired
compiler probes and all 16 units blocked at `definitions.h:63`, `<regex.h>`.

**Subsequent laptop results:** the Rust build, all selected groups, exact fixed
point, Stage-3 guest suite (279.41 s) and ABI-2 service suite (1527.63 s) passed.
The full library recorded **2,438 passed, 1 failed, 38 ignored** in 1920.32 s.
The single failure was P107: output-tail scratch exhaustion was reported as
`RepresentationRejected { cursor: 162, diagnostic: 8 }` instead of requesting
output growth. [Correction, complete native retry sequence and evidence](NANO_ADAPTERS_OUTPUT_RETRY_FIX.md)
record 260 passed native checks at that delivery checkpoint. The subsequent
fixture correction and final successful P107 are recorded above.
The previous 260 positive / 260 hostile Kleis results remain separate formal
evidence; these theory files are unchanged in this implementation.

```sh
bash scripts/check-anka110-nano-adapters-runtime.sh --p107-only
```

## TC139 adapter/declarator formal packet — 2026-12-14

[Contracts, scope and implementation obligations](NANO_ADAPTERS.md) reuse
DR132 directories, GF130/FS129 files, TC135 module layouts, TC137 types/source
policy and PP136 header authorization. The check command is
`bash scripts/check-anka110-nano-adapters.sh`. The
[retained Kleis log](NANO_ADAPTER_KLEIS.log) records the executable hash,
69 gate-runner checks and eight formal pairs: **260 positive witnesses and
260 matching hostile assertions explicitly disproved**.

[Thirteen paired declaration probes](NANO_ADAPTER_DECLARATION_BASELINE.json)
record six accepted controls and seven remaining syntax/declarator refusals in
both native compiler paths. These are parsing/emission diagnostics, not guest
execution. This delivery ran no Rust builds/tests and implements no guest adapter
or compiler feature. Full nano preprocessing, linking and interactive acceptance
remain open. TC138's merge was confirmed at
`12e6ddbdc8d98075a48fdc021a433c8fc892850c` before this work.

## TC138 accepted — final P107 continuation, 2026-12-14

The developer reports **P107 passed in 456.64 s**, watchdog exit 0, followed by
`Selected TC138 guest acceptance completed`. Its final error-9 diagnostic is an
expected negative compiler case. The wrapper requires the short Fabric lifetime
check before P107. [Final record and verbatim excerpt](CONTROL_FLOW_ACCEPTANCE.md).

The earlier library sweep remains **2,428 passed, one failed, 36 ignored**;
the successful focused P107 closes that reported failure. This is not a new
single-run full-suite result. All 14 Stage-3 and 14 ABI-2 guest cases, the exact
fixed point and the separately recorded formal checks were already accepted.
The following failure/correction entries retain their historical delivery status;
their pending P107/guest results are superseded by this record. This final update
changes documentation only. TC138 is merged into `main`; the complete nano audit refresh remains open.
The TC139 entry above records the next formal adapter/declarator work.

## TC138 byte probe passes — rejection scope correction, 2026-12-14

`test-output-anka110-control-flow-byte-probe-fix.txt.zip` confirms the corrected
byte probe exits 365 and the protected-pointer probe exits 10. P107 then fails
in 446.44 s at the newly added root-scalar rejection fixture: actual `Exited(0)`,
expected `ProtectionFault`. That fixture wrongly assumed TC138 block activation
applies to the outer function declaration list.

The [scope correction](CONTROL_FLOW_P107_REJECTION_SCOPE.md) keeps all three
uninitialized-read rejections under explicit nested-block activation. Native
preflight checks that activation in both compiler outputs and rejects the
unscoped mutation. All nine rejection cases now report independent outcomes
before a final failure assertion. The wrapper runs an expanded short Fabric
renewal check before P107. **23 native tests pass**; the new Rust check and full
P107 acceptance remain pending. Compiler/runtime/policy and fixed-point code
are unchanged. No Rust build/test ran in delivery.

## TC138 P107 advances — byte-store assertion correction, 2026-12-14

`test-output-anka110-control-flow-local-init-fix.txt.zip` confirms the corrected
local-initialization probe, malloc/free, TC122 null truth and short circuit,
TC123 entry handling, TC124 subscripts, TC125 unary minus, TC127 comparisons and
TC133 division/remainder all pass inside P107. The focused test then fails at
`userspace_rebuild.rs:360` before executing the byte probe, in 448.69 s.

The assertion requires a byte store through r5; TC138's saved-destination lowering
uses r6. The [correction](CONTROL_FLOW_BYTE_PROBE.md) tests byte semantics and
retains exit 365, truncation and neighboring sentinels. It passes 13 native
subscript checks (including wrong-width mutations) and 14 native type checks
(including P107's 23 inline and six included sources). Compiler/runtime/policy
and fixed-point implementation are unchanged. Complete corrected P107 guest
execution remains pending; no Rust build/test ran in delivery.

## TC138 ABI-2 accepted — one P107 fixture failure, 2026-12-14

`test-output-anka110-control-flow-workspace-budget-fix.txt.zip` passes the 141
native checks and 14 watchdog checks, then all three compiler lifetime-dispatch
tests in 0.02 s and the complete 14-case ABI-2 service test in 677.49 s. The
ordinary release-library sweep records **2,428 passed, one failed and 36 ignored**
in 1,822.59 s. The earlier 14-case Stage-3 result remains separately accepted.

The remaining P107 failure occurs in `local_initialization_probe.c`: its first
uninitialized local-byte read faults at `0xd8` with `NoCapability`, while the
older fixture expects successful zero-valued reads. TC138 lexical activation
zeros backing and resets semantic initialization; those are separate obligations.
The later TC122 null-truth fixture inside P107 has the same implicit-null
assumption. The [fixture correction](CONTROL_FLOW_LOCAL_INITIALIZATION.md)
adds explicit zero/null initializers and three uninitialized-read rejection
cases, preserving the runtime's current checks and existing raw-scrubbing tests.

The correction passes **142 native checks in 14 suites**; [the log](CONTROL_FLOW_LOCAL_INITIALIZATION_NATIVE.log) is retained. At this delivery checkpoint the focused Rust result was pending; the later run above passes the corrected positive probes. Use `--p107-only`
with the existing runtime wrapper; the supplied full run still has one failure
until the corrected case is executed. No Rust build/test ran in delivery.
The accompanying [post-nano native optimization plan](NATIVE_COMPILER_OPTIMIZATION.md)
is future work; it requires exact fixed-point acceptance for each optimization
mode and introduces no optimization implementation or new accepted compiler mode.

## TC138 producer construction passes — compiler dispatcher correction, 2026-12-14

`test-output-anka110-control-flow-execution-budget-fix.txt.zip` confirms 141
native checks and 14 watchdog checks. CC2_1 and CC2_2 again match at code/backing
637,312, entry 438,288. The protected ABI-2 producer now constructs successfully:
125,122 source bytes, 1,600,496 output-module bytes, compiler error/exit zero,
1,175,000,000 charged dispatches in 70.945 s. Its linker also exits zero after
431,600,000 charged dispatches in 27.875 s. Both fit the selected four-billion
allowances. These are charged scheduler slices, not exact retired instructions.

The first 4,834-byte control-flow service input preprocesses successfully. Its
compiler then terminates at the trap gate with `ProtectionFault`; the service
reports `Flow(Capture(Runtime(ExecutionFailure)))` after 328.38 s. The dispatcher
only permits exit/malloc/free, while the compiler's emitted code now contains
syscall 33 modes 4/5 for its own block-local lifetimes. No full regression runs.

The [correction and call inventory](CONTROL_FLOW_COMPILER_DISPATCH.md) route
only those modes through the existing protected-frame handler. Three short
admitted-compiler tests cover resumption, renewal/retirement, denied stale and
uninitialized access, malformed selectors and exclusion of other aggregate modes.
The ABI-2 continuation runs these before rebuilding the lineage. All **141 native
checks pass**, and resource/call preflight is regenerated. The new Rust tests,
ABI-2 runtime acceptance and full regression remain pending. No Rust build or
test was run in delivery; the prior 14-case Stage-3 acceptance remains separate.

## TC138 Stage-3 acceptance — ABI-2 construction budget correction, 2026-12-14

The supplied `test-output-e-fix.txt(1).zip` confirms 11 focused TC138 passes
(2 ignored), 3 request, 13 loader and 23 publication passes. The fixed point
closes with CC2_1 and CC2_2 both code/backing 637,312, entry 438,288.
**All 14 actual Stage-3 guest cases pass**, including lifetime, initialization,
checked arithmetic and pointer-boundary cases; the dedicated test takes 237.96 s.

ABI-2 constructs its own matching lineage, then exhausts the selected
1,000,000,000 compiler-dispatch allowance while constructing the protected
producer. The last periodic observation is source cursor 122,042/125,122,
output cursor 975,624/4,194,304, 971,900,000 charged dispatches and error 0.
The failure reports the full 1,000,000,000 spent, after 10,000 scheduler rounds.
The service test ends after 295.37 s; it has not submitted its first guest job.
The full regression sweep is not reached.

The [budget audit and correction](CONTROL_FLOW_EXECUTION_BUDGET.md) selects
4,000,000,000 compiler dispatches, removes the separate fixed service-test work
allowance, and records terminal compile/link work and exhaustion cursors.
The linker retains its independent 4,000,000,000 selection. All **141 native
tests in 14 suites pass** after the correction, and native resource preflight
is refreshed. No Rust build or guest execution was performed in delivery.
Successful ABI-2 construction cost, ABI-2 runtime acceptance and the full Rust
regression remain pending; resume with `--abi2-only`, then `--regressions-only`.

## TC138 complete program passes — source-fixture/preflight correction, 2026-12-14

[Diagnosis and verification](CONTROL_FLOW_PREFLIGHT_FIX.md). The supplied
`test-output-aanka110-control-flow-frame-exit-fix.txt.zip` run passes 11 focused
TC138 tests (2 ignored), 3 request, 13 loader and 23 publication checks. The
updated compiler's fixed point closes: CC2_1 and CC2_2 both have code/backing
637,312 and entry 438,288. The first Stage-3 guest case, the complete control-flow
program, compiles, links and returns 42. The second case fails preprocessing with
status 9 at physical offset 94; the test ends after 231.91 seconds.

All 13 inline TC138 source members lacked terminal newlines. The same actual
preprocessing engine reproduces those refusals natively; the standalone complete
probe was already well formed. The correction adds newlines to the shared
fixtures, extends native preflight through preprocessing and both compiler/linker
paths, and verifies that removing the newlines still returns status 9 with no
output. **141 native tests in 14 suites pass.** The short Rust preflight now
preprocesses the exact source bundles and links the admitted modules before
validating closed images. That expanded Rust check and the remaining guest,
service and full library tests await laptop execution. Production C sources and
resource selections are unchanged. No Rust was built or run in delivery.

## TC138 fixed point closes — protected function-exit correction, 2026-12-14

[Diagnosis and patch evidence](CONTROL_FLOW_FRAME_EXIT_FIX.md). The supplied
`test-output-aanka110-control-flow-seal-probe-fix.txt.zip` run passes 11 focused
TC138 tests (2 ignored), 3 request, 13 loader and 23 publication checks. It closes
the exact self-hosting fixed point: CC2_1 and CC2_2 both have code/backing 630,496
and entry 434,312. The first compiled application then fails with
`Adapter(InvalidProtectedManifest)` before guest execution. ABI-2 service and
full regressions were not reached.

Native reproduction identifies branches to exclusive frame ends and trailing
dispatch instructions after returns. Both compilers now emit a terminal epilogue
before finalizing frame ranges. Admission rules are unchanged. Strict native
frame checks fail on the supplied source and pass after correction; **141 tests
in 14 suites pass**, including all shared guest sources in both compiler paths.
Resource preflight checks all 175 producer frames and 40 application frames;
the same configured resource limits suffice. The focused Rust preflight now
validates all 14 guest fixtures with the actual protected constructors before
the lengthy self-hosting stage. This new Rust check, the changed compilers' fixed
point, guest/service execution and full regressions await the laptop run. Rust
was not compiled or executed in delivery. Earlier entries below are historical.

## TC138 branch probe — seal fixture correction, 2026-12-14

[Follow-up diagnosis and verification](CONTROL_FLOW_BRANCH_FIX.md).
The supplied run builds Rust, passes the probe's actual-ISA branch checks, and
executes the linked probe without a fetch fault. It stops at `OutputNotSealed`:
the new fixture called `seal(0)` and ignored the refusal. The correct target is
the output virtual address, 73728. The corrected fixture returns the seal status.

Production compiler sources and protection checks are unchanged. The new native
fixture test verifies the exact emitted program's syscall registers, sentinel,
and success/denial return paths. **141 native tests in 14 suites pass.** Rust
execution of this correction, fixed-point closure, guest/service cases and the
full library regression remain pending on the laptop. No new Kleis contract is
needed for correcting the existing seal ABI in a test.


## TC138 rebuilt laptop run — branch encoding correction, 2026-12-14

[Diagnosis, verification and rerun](CONTROL_FLOW_BRANCH_FIX.md).
The supplied rebuilt run passes 10 TC138, 3 request, 13 loader and 23 publication
checks. Its Stage-3 fixed-point run then faults on the CC2_1 → CC2_2 edge after
fetching at `0x5dc250`. The new control emitter encoded backward displacements
with 20 bits; the actual ISA field is 22 bits. The native diagnostic interpreter
had repeated the same mistake.

Both C emitters and the native decoder are corrected, including the older
short-circuit helper's range. Verification here: 140 native tests in 14 suites,
65 gate-harness tests, and 56 positive / 56 disproved hostile short-circuit Kleis
witnesses. New code-generation range checks inspect the full emitted compiler
sources. The new focused Rust decode/execute test, fixed-point closure, protected
guest cases and full regressions still require the laptop run. No resource
budgets were increased.


## TC138 first laptop run — loader fixture correction, 2026-12-14

[Failure, adjacent header audit and rerun](CONTROL_FLOW_LOADER_FIX.md).
The supplied transcript confirms 138 native and 14 watchdog checks, successful
Rust compilation, 9 focused TC138 tests (2 guest tests ignored), and 3 request
validator tests. The loader suite passed 12 tests and failed one: its expected
header still ended with profile 3, while the loader correctly produced profile 4.
The runner stopped before the full publication suite, fixed-point/guest stages
and full Rust regression suite. None of those stages is recorded as passed.

The correction changes that expectation to 4 and uses one shared current-profile
definition for the request builder and validator. The builder had still placed
profile 2 in publication plans; the loader's profile override concealed that
inconsistency in the executable request. The override is removed, and a new
focused test requires both the request and plan to carry profile 4 and 1,216 bytes.
A native guest-compiler check still accepts profile 4 and rejects 0–3. The Rust
correction and remaining acceptance stages have not been run in this environment.


## TC138 implementation delivery — native checks passed, laptop runtime pending

2026-12-14. [Implementation and commands](CONTROL_FLOW_RUNTIME.md),
[native log](CONTROL_FLOW_NATIVE.log), [measured preflight](CONTROL_FLOW_RESOURCE_PREFLIGHT.json).
Both guest compilers implement the grouped control flow/expressions. Policy
transport, current request geometry, workspace retry ceilings and lexical local
lifetime/initialization transitions are included. All 138 native tests in 14
suites pass. Rust was not built or run here; actual fixed-point, protected guests,
publication and full Rust regression acceptance remain pending on the laptop.
Nano's existing audit measurements are unchanged.

## TC138 — control flow and expressions: laptop formal acceptance, 2026-12-14

[Contracts and implementation obligations](CONTROL_FLOW.md),
[case manifest](CONTROL_FLOW_CASES.json), and [verification log](CONTROL_FLOW_KLEIS.log).
The inspected baseline is main `c619a33cd300d0ad5f8407b94592b8598946f35b`.

**Developer laptop confirmation:** the supplied run of
`bash scripts/check-anka110-control-flow.sh` passes all 65 gate tests in
**1.044 seconds**, all 261 positive witnesses and all 261 hostile disproofs.
[Transcript identity and result excerpt](CONTROL_FLOW_LAPTOP_ACCEPTANCE.log).
The successful formal run is separate from future compiler/guest acceptance.

- Gate runner: **65 tests passed**, including exact selector registration and
  fail-closed checks for every new pair.
- Kleis: **261 positive witnesses passed; 261/261 hostile assertions explicitly
  disproved**, in eight focused pairs.
- Original delivery-environment Kleis 1.0.0 SHA-256:
  `6f497a7d08aa0567e0dfa17a70c5b60bd40b09e9df2d31e1a1688bf370b089a3`.
- [A direct-match diagnostic](CONTROL_FLOW_KLEIS_NOTES.md) is retained separately.
  Final acceptance contains no unknown results; the deliberately failing
  diagnostic files are outside the selector/default sweep.

Run `bash scripts/check-anka110-control-flow.sh`. This evidence is formal only:
no C/Rust implementation change, Rust build, fixed-point rebuild or guest test
was performed by that earlier formal packet. The later implementation delivery
is recorded above. Nano's existing diagnostic measurements remain unchanged.

## TC137 — dedicated guest acceptance passed; reported regressions closed

The dedicated laptop run passed guest preprocessing (5.83 s), complete Stage-3
acceptance (197.86 s) and real ABI-2 service acceptance (1512.56 s), including
65,560-byte and 1,048,600-byte source payloads. The large service input consumed
21,442,800,000 guest preprocessing instructions across six output reservations,
within the configured 32-billion cumulative allowance.

The typed-linker correction passed five focused tests (one ignored). The following
full library suite completed with **2,409 passed, six failed, 34 ignored** in
1421.79 seconds. Five failures passed the first focused continuation. The final
P107 rerun now passes: **1 passed, 0 failed, 2448 filtered out**, in **329.04 s**;
watchdog exit 0. Its 14 native type/fixture checks and 14 watchdog checks passed.
The current archive contains the exact eight-file P107 correction. This closes
all six reported failures across the full sweep and focused continuations; it
does not claim a fresh single-run full-suite pass or execution of all 34 ignored
tests. The three dedicated TC137 guest results remain separate evidence.
No Rust build/test was run in the delivery environment. TC137 is merged into `main`, verified at `e7de939ef085e3f3a5a2b82ffddf8baebc55ba7f`.
[Final transcript identity and results](TYPES_INTEGERS_ACCEPTANCE.log).
[Causes, verification and commands](TYPES_INTEGERS_RUNTIME.md).

The formal baseline remains 338 positive/338 explicitly disproved witnesses and
61 runner checks. The corrected Kleis build passes the binding reproducer/control.
The nano audit accepts 26 of 45 paired probes; all 16 full units still stop at
missing `dirent.h`. These results do not establish full nano compilation.

**PP136 preprocessing, 2026-12-13:** [implementation and acceptance evidence](PREPROCESSING_RUNTIME.md) cover conditionals, macros, continuations and authorized headers. The 235 positive/235 hostile Kleis witnesses and original 142 native checks passed; the added fixture check also passes. The reported library regression is closed: 2407 tests passed in the full run, and corrected P107 passed separately. The original baseline stops at missing Anka `config.h`; the later [target audit](NANO_TARGET_AUDIT_RESULTS.md) supplies a partial diagnostic config and advances all 16 units to missing `dirent.h`. The two dedicated PP136 guest witnesses have separate acceptance records.

> **TC135 acceptance, 2026-12-12:** the structures baseline is merged. The integration/current-request follow-up passed 157 native checks, 14 watchdog checks, 73 positive and 73 hostile integration witnesses, the full release library (2,400 passed, zero failed, 29 ignored), and all ten explicitly selected guest tests. The developer confirmed this follow-up merged into `main`. [Correction and verification](STRUCTURES_INTEGRATION_IMPLEMENTATION.md).

## PP136 — reported library regression closed, 2026-12-13

The full release-library run reported **2407 passed, 1 failed, 31 ignored** in
1156.41 seconds. Its only failure was P107. The correction adds the missing final
newline to the heap-return module fixture, with a native test that reads the real
fixture. It does not relax preprocessing or change production code.

The attached focused laptop rerun passes P107: **1 passed, 0 failed, 2438 filtered
out**, in **262.86 seconds**; watchdog exit 0. The fixture preflight also passes.
The source archive matches the four-file correction. Together these runs close
the reported library regression; do not report them as a single fresh full-suite
run. The original 31 ignored tests were not all executed by that sweep.

| Evidence | Recorded result |
|---|---|
| Kleis gate | 235 positive witnesses; 235/235 hostile witnesses explicitly disproved |
| Original native gate | 142 checks passed on the laptop |
| Updated preprocessing native suite | 18 checks passed in delivery; includes the new fixture regression |
| Corrected P107 guest | Passed on the laptop; full self-hosted lineage and retained guest regressions |
| `pp136_guest_conformance` | Explicitly selected: 1 passed, 0 failed, 23.57 s; watchdog exit 0 (`guest.log`, developer-supplied tail) |
| `pp136_rebuild_integration` | Explicitly selected: 1 passed, 0 failed, 187.20 s; watchdog exit 0 (`integration.log`, developer-supplied tail) |
| Nano baseline | 16 native diagnostic attempts stop at missing authorized Anka `config.h`; no nano compilation claim |

The supplied P107 transcript does not contain the two dedicated PP136 results;
the developer supplied their successful log tails separately before confirming
merge of PR #83. Integration reports unchanged fixed point, Stage-3 = 42,
ABI-2 = 42 and denied-header refusal. These explicitly selected guest passes are
independent evidence, not inferred from P107 or the default library sweep.
[Transcript identity, corrections, scope and commands](PREPROCESSING_RUNTIME.md).

## TC135 integration and current request — laptop acceptance passed, 2026-12-12

The final `--resume-rust` run completed all 15 commands with exit zero:
**2,400 release-library tests passed, zero failed, 29 ignored**, followed by
**ten passing explicit guest tests** covering TC135, TC134, workspace/source
growth, retry, recursive structures, wide type tables and typed heap modules.
Both TC135 compiler paths executed all 13 shared cases twice. The six focused
request/retry/publication groups passed and overlap the full-library count.

This completes the preceding successful 157 native, 14 watchdog, 53 gate-runner
and 73 positive / 73 hostile integration checks. The continuation intentionally
did not repeat that prefix. Ten of the 29 ignored tests ran explicitly; 19 remain
outside this acceptance scope. [Detailed results, durations and transcript
identity](STRUCTURES_WORK_STATUS.md#final-laptop-acceptance).

The developer confirmed both the baseline TC135 feature and this integration/
current-request follow-up merged into `main`. The inspected main revision is
`1c8bb092216e6f264cb2b8ad358ba21728242d33`. The
[nano milestone roadmap](NANO_MILESTONE_ROADMAP.md) defines subsequent work.
The following entries preserve earlier checkpoints and do not override this result.

## TC135 full-suite corrections — focused rerun passed, 2026-12-12

The latest supplied log passes 11 AOM tests, 6 producer-entry/trace tests, the
new two-process trace regression and the complete P107 integration test:
**19 selected Rust tests, zero failures**. P107 completes in 124.61s; its real
concurrent B/C malloc completion phase takes 0.085s. All four watchdog commands
exit zero. Native bootstrap 4, linker 11 and watchdog 14 also pass.

The source archive matches all ten files in the correction package. Earlier
focused structures acceptance remains below. This rerun fixes the three
previously failing assertions and completes the previously interrupted P107
path, but does not establish full-library or separate ignored-test acceptance.
[Exact evidence and remaining checks](STRUCTURES_WORK_STATUS.md).

## TC135 structures — focused guest acceptance passed, 2026-12-12

[Runtime scope and commands](STRUCTURES_RUNTIME.md) extend the existing struct
implementation. Native compiler/linker diagnostics pass, including exact guest
sources, both profiles, layout descriptors and configurable resource boundaries.
The preceding focused laptop log passes 23 Rust checks (6.24s), including
all six new execution-policy regressions, and the ABI-2 service test (187.24s):
11 cases, each executed twice with the expected result. It also passes 4 native
bootstrap checks, 10 native linker checks and 14 host-watchdog tests. The previous
run passed all 11 Stage-3 cases; that guest suite was skipped in this ABI-2 rerun.
The earlier full native gate passed 154 checks here. These are separate,
overlapping results, not a full-library total. No Rust was run here.

The two ignored tests in the focused Rust filter were the expensive Stage-3 and
ABI-2 guests. ABI-2 was subsequently run explicitly in the same log; Stage-3
acceptance comes from its earlier explicit run. Full release-library and retained
TC134/C3.3–C3.5 regression results, plus integration conformance review, remain
required before declaring merge readiness.

The developer confirmed the formal gate: 52 runner tests; layout 30/30,
initialization 25/25, copy 26/26, lifetime 25/25, modules 27/27 and resources 34/34
(positive/explicit hostile disproofs). Total: **167 positive, 167 explicitly
disproved**. The prior [baseline audit](STRUCTURES_BASELINE_PROBES.json) is
historical evidence of gaps before this implementation, not current acceptance.

Documentation status review: [current versus historical gaps](STATUS_AUDIT_2026-12-08.md).

This is the current acceptance index and the retained BR110/LK110 evidence.
Historical counts describe their named source revision and run; overlapping checks
are not additive. A documentation update does not rerun tests or establish a merge.

<a id="string-semantics"></a>
## TC134 runtime delivery — accepted and merged

The eighth supplied laptop log confirms the final ordinary release-library suite:
**2,364 passed, 0 failed, 27 ignored, 586.26s**. Together with the separately
executed Stage-3/ABI-2 string guests and C5/TC133/TC126 service regressions below,
TC134 runtime acceptance is complete. The 27 ignored tests were not executed by
the ordinary full-suite command; only their explicitly named focused runs are
claimed. The developer subsequently confirmed merge; GitHub independently reports
[PR #80](https://github.com/engingithub/anka/pull/80) merged into `main` on
2026-12-12, with accepted head `125bd3d15b2671a3fb922e8fb7b6696dc93326b5`.
No additional CI or review result is inferred.
[Final full-suite evidence](STRINGS_RUNTIME.md#eighth-laptop-run-full-release-suite-accepted).

The seventh supplied laptop log completes `--regressions-only` successfully:
the two new registry tests, existing configuration/entry/accounting checks,
**297 bootstrap tests, P107 (221.48s), C5 (318.90s), TC133 (192.40s) and TC126
(126.23s) all pass**. The previously failing nested TC122 compile completes in
0.26s under the selected 20,480-slot direct compiler profile. The native live-frame
diagnostics also pass on the laptop. Together with the sixth run's complete
Stage-3 and ABI-2 string guest passes, focused acceptance is complete.
The eighth run above subsequently completes full release-library acceptance.
[Seventh-run evidence](STRINGS_RUNTIME.md#seventh-laptop-run-compiler-regressions-accepted).

### Sixth-run failure and repair

The sixth full-wrapper laptop run confirms **both complete string guest suites
passed (863.68s), 23 small TC134 checks passed, and all 297 bootstrap regressions
passed**. P107 subsequently failed while compiling `1||(0&&*p)`: `q7` requested
647 protected local identities with only 445 free in the direct compiler's
4,096-slot registry. The dedicated configurable single-compiler profile is
supplied, with native diagnosis and small Rust regressions. The seventh run
above accepts that repair and the C5/TC133/TC126 continuation. The eighth run
subsequently passes the final release suite.
[Failure, repair and evidence](STRINGS_RUNTIME.md#sixth-laptop-run-direct-compiler-registry-reservation).

The preceding Stage-3-only laptop log confirms **14 watchdog Python tests and 23 small
TC134 Rust tests passed**, including callable entry and retained-history checks.
The complete Stage-3 suite passed all **18 cases, each executed twice**, in
118.55s including compiler construction. The full probe's two executions returned
`Exited(0)` in **2.339s and 2.289s**. The bounded-runner correction resolved the
observed stall while retaining every byte operation and protection assertion.
At that checkpoint the complete wrapper regressions and final release suite
remained separate checks; the seventh run now completes the wrapper regressions.
[Stage-3 repair evidence and exact logs](STRINGS_RUNTIME.md#latest-laptop-acceptance-stage-3-completed).

### Earlier ABI-2 acceptance and C-entry correction

The fifth laptop run passed **18 small TC134 checks and the complete ABI-2 guest
suite**, including all 28 APIs and 17 boundary/fault cases, repeated execution,
module-order variations and retained-receipt accounting. The Stage-3 probe then
reached its final `return 0` but faulted at `RET` (`0xecd8`): its test used direct
process entry instead of the existing C CALL/return-to-exit launcher. The test now
selects that C launcher, with a small assembled regression sharing the same
runner. Stage-3 acceptance was pending at that checkpoint and subsequently
passed as recorded above. [Fifth-run evidence](STRINGS_RUNTIME.md#fifth-laptop-run-abi-2-accepted-stage-3-launcher-correction).

### Interrupted rerun and diagnostics

The subsequent run was manually stopped after compiler fixed-point construction
and the old `complete probe` label, which preceded the entire rebuild. It does
not identify the stalled phase or establish an infinite loop. Stage-3 now has
case/rebuild/execution timings and opt-in phase/PC/frame diagnostics, plus a
configurable per-phase deadline and external test-process silence watchdog.
The wrapper saves complete output in `target/compiler-strings-debug/`.
The initial eight watchdog checks passed on Linux, but the laptop then failed
three cleanup cases with `PermissionError` from `killpg(pgid, 0)` before Cargo ran.
The corrected wrapper removes that probe and bounds cleanup waits; **14 Python
checks passed on Linux**, including an injected reproduction of the macOS error
that fails on the preceding runner. The latest laptop run now confirms the
watchdog checks on macOS, the Rust diagnostic checks and completed Stage-3 execution.
[Cleanup correction and evidence](STRINGS_RUNTIME.md#macos-watchdog-cleanup-correction).

### Located Stage-3 execution slowdown

The next supplied log reaches complete-probe execution after a 5.559s rebuild.
The repeated PC `0x83c` maps to the return from `anka_swrite`'s byte-service trap;
three frames and 289 locals match `main` / `memset` / `anka_swrite`. Native
compilation confirms the mapping and the counter-preserving loop backedge.
The Stage-3 harness selected a general runner that retains all transactions,
while heap access repeatedly scans that history. It now selects the same
bounded application runner already used by ABI-2. Debug output adds pointer
offsets and transaction counts; a small Rust regression checks retained history
against increased loop work. The latest laptop run passes that regression and
the complete Stage-3 suite; its observed probe times are recorded above.
[Mechanism, evidence and correction](STRINGS_RUNTIME.md#repeated-byte-write-pc-and-retained-transaction-history).

### Fourth run

The fourth laptop run reports **17 passed, one failed, two ignored** in 18.22s.
Literal capture and configurable-budget admission passed. The small scheduling
witness had an incorrect branch displacement that reset its loop counter; it
now uses Anka's current-PC-relative offset. The existing integer diagnostic
reproduces the old loop and verifies corrected exit 42, without modeling yields.
The wrapper stopped before either string guest suite. Corrected Rust/guest
acceptance was pending at that checkpoint; the later TC134 runs passed: [fourth-run evidence](STRINGS_RUNTIME.md#fourth-laptop-run-correction-to-the-small-scheduling-witness).

The third supplied laptop log passed **150 native/Python checks**, all **536/536
formal witnesses**, and **13 TC134 Rust tests**. Both compiler fixed points now
complete: CC2_0 242,952 bytes; CC2_1/CC2_2 296,632 bytes, entry 293,448. The
construction repair below is accepted. ABI-2 then rejected the literal pool at
capture; Stage-3 exhausted the old 10,000-round runner policy. Those two failures
and the repair are recorded in the [runtime ledger](STRINGS_RUNTIME.md#third-laptop-run-literal-capture-and-configurable-execution-budgets).

The preflight now recognizes bounded v3 literal tails. Execution budgets are
operator-configurable through `config/application-run.conf`, including the
aggregate ceiling and network dispatch cap. Defaults allow 40,000 turns at the
same two-billion aggregate ceiling. Five new small Rust regressions precede
compiler construction. Seventeen focused native checks passed here; repaired
Rust/guest acceptance was pending at this checkpoint and subsequently passed.
`--guest-only` reruns the focused path;
`--rust` retains full formal/native/regression acceptance.

### Earlier delivery and repair evidence

The [runtime packet](STRINGS_RUNTIME.md) implements protected Stage-3/ABI-2
literals, version-3 literal manifests, linker relocation, process-lifetime views,
eight argument lanes and all 28 guest string/memory functions. All 115 native/Python
checks passed: 9 string compiler, 7 string library, 48 gate-runner, 6 inventory
and 45 bootstrap/language/file regression checks. The complete
536/536 formal gate was previously confirmed on the laptop and is unchanged.

The first supplied laptop log subsequently passed those 115 checks, all 536/536
formal witnesses, the release build and eight TC134 protection/manifest tests.
Both real-guest tests failed before string execution: CC_B rejected the `>` in
Stage-3's array initializer at source position 30124. Later wrapper regressions
were not reached.

The repair extends active CC_B to all six scalar comparisons, corrects their
precedence relative to bitwise AND/OR, and retains the initializer as written.
The frozen construction seed and formal contracts are unchanged. **36 focused
native checks passed**; three real CC_B comparison tests are supplied but have
not been run here. The updated wrapper selects them along with the strings
guest suites. [Failure, repair and evidence limits](STRINGS_RUNTIME.md#first-laptop-run-and-cc_b-comparison-repair).

Run `bash scripts/check-anka110-strings-runtime.sh --rust`, then the full release
library suite as described in the runtime document. No TC134 merge or new
full-suite pass is claimed. Earlier formal-only entries below are historical
delivery checkpoints.

The second laptop log supersedes the comparison repair's pending status:
**132 native/Python checks, 536/536 formal witnesses, release build and all
11 TC134 Rust checks passed**, including the three CC_B comparison tests.
Both actual strings guest suites then failed at Stage-3 self-compilation.
Native reproduction showed 306,744 output bytes required against a 262,144-byte
arena. After recording exhaustion, an unguarded branch patch attempted to write
the adjacent source header; Fabric rejected it.

The new repair checks all output patch slots, preserves the first diagnostic,
and selects a 512-KiB arena for compiler construction. ABI-2 producer construction
gets separate 128-KiB source admission. Application source/output limits, the
published producer limit and the owner quota stay unchanged. **150 native/Python
checks passed**; two new Rust checks are supplied for the laptop. The full
strings guest acceptance was pending at this checkpoint and subsequently passed.
[Reproduction, limits and evidence](STRINGS_RUNTIME.md#second-laptop-run-output-bounds-and-construction-limits).

## TC134 literal decoding/lowering and byte-library semantics

2026-12-09 (America/Chicago). [Contracts and proof boundary](STRINGS_SEMANTICS.md).
The named profile covers ordinary C literals and 28 byte-string/memory functions,
including overlap, exact returned views and independent owned duplicates.

| Evidence | Delivery result |
|---|---|
| Ten new semantic pairs, supplied Kleis 1.0.0/Z3 | 423 positive witnesses passed; all 423 hostile assertions explicitly disproved |
| Combined twelve-pair strings gate | 536 positive witnesses passed; all 536 hostile assertions explicitly disproved |
| Gate-runner Python checks | 48 passed; exclusive selectors, exact default registration and rejection of incomplete/uncertain evidence |
| Inventory scanner checks | 6 passed |
| Whole-process proof timeout | Unchanged at 180 seconds per file |
| Foundation laptop confirmation | 113/113, 45 runner and six inventory checks; developer supplied output |
| New semantic packet laptop confirmation | Not yet reported |
| Compiler/library implementation and new guest acceptance | Remain in the same strings PR; not established by this formal packet |
| Rust builds/tests | Not run here |

The byte relations have arbitrary extent, with small concrete fixtures and
universal laws; these are not 536 machine-code correctness proofs. Runtime
metadata, stable observations and custody must be supplied by the protected
implementation. No axioms, raw pointer transport, whole-call rollback promise or
new CPU opcode were introduced. Unicode source validation is separate from
arbitrary decoded bytes. Case-insensitive operations specify the C/POSIX locale;
full nano locale/wide-text dependencies remain open and visible.

```bash
bash scripts/check-anka110-strings.sh
```

The following foundation section records the earlier packet separately.

<a id="string-foundations"></a>
## TC134 first task — string inventory and Kleis foundations

2026-12-09 (America/Chicago). [Scope and proof boundary](STRINGS.md),
[source inventory](NANO_STRING_INVENTORY.md). TC133's subsequent full-suite pass
and developer-confirmed merge are recorded [below](#division-remainder-runtime).
All TC134 formalization, compiler/library work and runtime acceptance belongs to
one strings PR. This first task changes no runtime or compiler source.

| Evidence | Delivery result |
|---|---|
| Representation pair, supplied Kleis 1.0.0/Z3 | 46 positive witnesses passed; 46/46 hostile assertions explicitly disproved |
| Lifetime pair, supplied Kleis 1.0.0/Z3 | 67 positive witnesses passed; 67/67 hostile assertions explicitly disproved |
| Python gate-runner checks | 45 passed, including exact exclusive selection, default registration and failure of incomplete/unknown evidence for either pair |
| Python inventory scanner checks | 6 passed |
| Exact supplied nano source inventory | Reproduced from the recorded archive SHA-256; 18 source files pinned; 17 direct byte-string/memory names at 532 lexical sites |
| Laptop TC134 foundation confirmation | Developer supplied the 45 + 6 Python passes and 113 positive / 113 explicitly disproved hostile checks |
| New string compiler lowering, library functions and guest acceptance | Not implemented or run in this first task |
| Rust builds/tests | Not run here; remain on the developer's laptop |

The 113 positive witnesses include quantified laws and boundary examples; these
are not 113 compiler implementation proofs. Runtime authenticity, current lifetime,
plain-byte metadata and byte observations are refinement premises. There are no
new axioms. The model does not verify literal decoding, a first-NUL scan, an entire
copy algorithm, concurrent mutation or a replacement pointer ABI. It states
per-access behavior rather than whole-call rollback. The source scan includes
conditional branches and omits macro expansion/indirect calls, so it is not a
configured nano build or complete transitive dependency graph.

```bash
bash scripts/check-anka110-string-foundations.sh
```

<a id="guest-file-interface"></a>
## GF130 guest file interface — laptop formal acceptance confirmed

2026-12-07 (America/Chicago). [Contract and limits](GUEST_FILE_INTERFACE.md).
This packet follows the laptop-accepted FS129-R1 local service. It formalizes the
guest boundary and does not implement C bindings, guest IPC or a directory service.

| Evidence | Result |
|---|---|
| Supplied prebuilt Kleis/Z3 positive suite | 152 positive witnesses passed |
| Supplied prebuilt Kleis/Z3 hostile suite | 152/152 assertions explicitly disproved; no unknown/import/parse errors accepted |
| Python gate-runner regression suite | 35 passed; exclusive GF130 selector and exactly-once default registration included |
| Static and package checks | Bash/Python syntax, paired witness identities, changed paths, documentation links, whitespace and apply-script checks |
| Laptop GF130 gate | Confirmed in supplied log: 35 runner tests, 152 positives, 152/152 explicit hostile disproofs |
| Rust compilation / guest lifecycle | Not run; no Rust or guest C source changes in this packet |

Witnesses cover protected carrier registration and aliases, rejection of scalar
forgeries and stale metadata, current actor/scope checks, protected plain-byte
buffers, exact prefix delivery, zero/EOF, finite work/ranges, exact FS129 admission
and outcome correlation, durable full writes, unknown effects, close/cancellation,
process exit and session fencing. A scoped create guard composes OF128; its concrete
create/open bridge is supplied by the separate GF130-R1 implementation below.

The one-lane/eight-byte finite model and selected quantified laws do not prove a
production VM implementation or arbitrary capacity. Payload verification,
quiescence and current authority are trusted internal observations; no guest may
assert them. No live identity, provider, selection, file store or boot is changed.

```bash
bash scripts/check-anka110-guest-files.sh
```

GF130-R1 and FT131 cat/wc are accepted and merged. DR132 directories have passed
focused runtime acceptance; shell navigation/redirection remain open. See
[the agreed sequence](ORDINARY_FILES_ROADMAP.md#agreed-immediate-sequence).

<a id="guest-file-runtime"></a>
## GF130-R1 protected guest runtime — historical delivery and repairs

The implementation supplies non-addressable protected carriers, a synchronous
FS129 bridge, Stage-3/ABI-2 compiler intrinsics, a C header and real guest lifecycle
and fresh-process readback commands. [Scope and commands](GUEST_FILE_RUNTIME.md).
The repair chronology below is superseded by [final laptop acceptance and merge](#guest-files-runtime-accepted).

| Evidence | Status |
|---|---|
| Native compiler checks | Six checks passed, including actual guest preprocessing before both protected compiler profiles, unavailable/unsupported include rejection, and the Stage-3 seed-syntax guard |
| Compiler regressions | Comment, bootstrap table, short-circuit, subscript and comparison native checks passed; self-compilation and recursive frame bounds checked |
| Python formal-runner regressions | 35 passed; the existing GF130 theories were not changed |
| First laptop GF130-R1 attempt | Formal 152 positive / 152 hostile and all 100 Python/native checks passed; Rust compilation stopped with E0603 because the shared `component` validator was private |
| Second laptop GF130-R1 attempt | Rust compilation succeeded; 9 focused tests ran: 1 passed, 8 failed. The guest witness hit unsupported seed prototype syntax; seven fixtures replaced the cleanup worker agent and failed worker authentication |
| Third laptop GF130-R1 attempt | Rust compilation and CC2 fixed point succeeded; 9 focused tests ran: 7 passed, 2 failed. Demo angle includes were rejected; heap pointer-cell bytes were incorrectly accepted for file output |
| Fourth laptop GF130-R1 attempt | Formal 152 positive / 152 hostile and all 102 Python/native checks passed. Rust compiled; 12 focused tests ran: 11 passed, including all buffer-boundary regressions; the real guest hit `ProtectionFault` because the bounded runner omitted file syscalls from its dispatch allowlist |
| Fourth-run repair (historical) | Admit file syscalls only for the exact current guest binding; keep socket realms and unbound guests excluded. Add an outer-dispatch Rust regression and clearer lifecycle assertion context. 35 Python gate-runner plus 6 native checks passed in delivery; Rust/guest acceptance was pending at delivery and subsequently passed |
| Later runtime acceptance | FS129/C5 regressions, binary subprocess checks and full suite were not reached by the failed focused gate |
| Full release suite | At repair delivery this had not run; final GF130 acceptance subsequently passed 2,304 tests, zero failed, 24 ignored. The prior 2,291-pass result belongs to FS129-R1 |
| Production trust-anchor integration, multi-client guest concurrency | Not implemented by this synthetic-authority local witness |

```bash
bash scripts/check-anka110-guest-files-runtime.sh --rust &&
CARGO_TARGET_DIR="$PWD/target/guest-files-build" \
  cargo test --release --lib -- --test-threads=1
```

<a id="file-snapshots-runtime"></a>
## FS129-R1 local snapshot service — laptop runtime acceptance confirmed

The implementation adds a separate local service and `ANKAFS02` catalog with
configurable handle, operation, version and byte capacities. It preserves existing
OF128 stores. [Runtime scope, recovery and commands](FILE_SNAPSHOTS_RUNTIME.md).
The developer reported success and supplied `test-output-oanka110-file-snapshots-runtime.txt.zip`.
The results below supersede the delivery-time outstanding labels; merge is not inferred.

| Evidence | Status |
|---|---|
| FS129 formal laptop gate | Confirmed: 33 runner tests, 207 positive witnesses, 207/207 explicit hostile disproofs |
| Delivery Python gate regressions | 33 passed again; mocked gate behavior, not Rust evidence |
| Delivery static checks | Python syntax, Bash syntax, changed-file paths, links and whitespace checked |
| New Rust tests | 23 passed on laptop (4.84s) |
| Real binary subprocess tests | Four passed on laptop (0.910s), including fresh-process reads |
| OF128 / D110 regression gates | 18 OF128 passed (2.64s); 16 D110 passed (0.48s) |
| Full release library suite | 2,291 passed, zero failed, 24 ignored (330.18s) |
| Binary build / guest C / production trust anchor | FS129 binary build passed; GF130-R1 subsequently supplies the accepted and merged guest bridge; production authority adapter remains open |

The tests cover old/new snapshot visibility, position-independent reads, independent
cursors, close with admitted I/O, revoked completion, cancellation, exact actor and
instance binding, conflicting writers, larger/configured capacities, live-version
capacity reuse, exact refunds, interrupted publication/deletion/refund/recovery,
restart fencing, resource exhaustion, strict profiles and corrupted/symlinked data.
The binary witness also reopens in a fresh process and checks persistent accounting.
These are host-client interleavings under one serialized custodian; no concurrent
guest-process, thread-runtime, power-loss or distributed acceptance is claimed.

```bash
bash scripts/check-anka110-file-snapshots-runtime.sh --rust
CARGO_TARGET_DIR="$PWD/target/file-snapshots-build" \
  cargo test --release --lib -- --test-threads=1
```

The existing identity/selection/provider/boot state is outside this packet. The
runtime demonstration uses a new private directory and explicit synthetic lab
authority. Directory trees, enumeration, guest file CRUD and networking remain
separate milestones. FS129 formal acceptance alone does not establish general
Rust refinement or arbitrary-capacity safety.

<a id="file-snapshots"></a>
## FS129 snapshot handles — laptop formal acceptance confirmed

2026-12-07 (America/Chicago). [Specification and model limits](FILE_SNAPSHOTS.md).
This implements priority 0 of the ordinary-file roadmap. The previously accepted
OF128-R1 runtime remains single-handle and host-local; its acceptance below is
unchanged. The developer subsequently supplied the passing laptop log: 33 runner
tests, 207 positive witnesses and 207 explicit hostile disproofs. Merge status is
not inferred. The FS129-R1 runtime delivery is recorded above.

| Evidence | Result |
|---|---|
| Actual supplied prebuilt Kleis/Z3, positive file | 207 witnesses passed |
| Actual supplied prebuilt Kleis/Z3, hostile file | 207/207 assertions explicitly disproved; expected exit 1; no unknown/import/parse errors |
| Python gate-runner regressions | 33 passed; includes exclusive FS129 selector and exact once-only default registration |
| Static delivery checks | Shell syntax, unique paired witness names, documentation links and `git diff --check` passed |
| Rust compilation/tests | Not run; no Rust source changes |
| Runtime / guest C / threads | No multi-handle runtime, guest binding or thread implementation in this packet |

The model covers independent handles/cursors, positioned reads, old-version reads
across publication, exact execution/custody binding, revocation at disclosure and
commit, close with admitted I/O, confirmed cancellation, serialized stale-head
conflicts, quota/work exhaustion, derived pins, deletion confirmation and exact
refunds. Recovery witnesses exercise the D110 old/new cuts, session fencing and
nonreuse of operation/content watermarks. A free slot gets a new content ID;
a stale deletion receipt cannot refund its replacement.

These are concrete positive/hostile interleaving witnesses and selected quantified
laws over a bounded model, not an inductive proof of all reachable states, a
performance result, or a Kleis-to-Rust refinement proof. Negated hostile assertions
are solver disproofs, not runtime fuzzing. Trusted physical/custody observations
must be enforced by the future implementation, never accepted as guest claims.
The 33 runner checks use mocked solver output; they are not additional Kleis proofs.

```bash
bash scripts/check-anka110-file-snapshots.sh
```

The formal gate invokes only Python and Kleis. The subsequent FS129-R1 delivery
adds the bounded local multi-handle service; its laptop runtime acceptance passed.
Rust builds and tests remain laptop-run; no live identity or boot action is part
of either packet.

<a id="ordinary-files"></a>
## OF128 ordinary files — R1 laptop accepted and merged

The developer confirmed TC127 merged to main. The new [review and specification](ORDINARY_FILES.md)
traces durable compiler output through AS110/CS110/AR110/SR110 and identifies the
ordinary-file additions. Existing immutable compiler publication and separate
execution admission are unchanged.

| Evidence | Result |
|---|---|
| Actual OF128 Kleis/Z3 | 177 positive witnesses passed; 177/177 hostile assertions explicitly disproved |
| Gate-runner regressions | 31 passed; exclusive selector, exact default registration and rejection of unknown/incomplete proof output |
| Scope | Create, scoped lookup/open, read/EOF, bounded write, seek, shrink/truncate, sync, close, unlink, accounting/reclaim, exact retry and recovery in a single-entry/single-handle model |
| Reused-contract regressions | D110 51 positives / 45 hostile disproofs; TC126 39/39; CF119 data model 37/37, value copy 41/41 and ABI 29/29 all passed |
| OF128-R1 host Rust implementation | Release production build and focused runtime acceptance passed on the laptop |
| Focused R1 unit tests | 18 passed, zero failed (2.69s) |
| Existing D110 file backend regressions | 16 passed, zero failed (0.45s) |
| Real-binary subprocess checks | Four passed (0.521s): lifecycle/fresh process, explicit lab authority, corruption refusal and help |
| Full release library suite | 2,268 passed, zero failed, 24 ignored (312.56s) |
| Retained demonstration | create/write/close/reopen/read and second-process read passed; revision 2, 36 bytes, owner charge 53,248 bytes |
| Guest C binding / production evidence adapter | GF130-R1 subsequently implements the accepted guest binding; production evidence adapter remains open. The OF128 lab witness uses synthetic authority |
| Installed identities, selections and boot state | Untouched |

The formal gate uses an existing supplied Kleis executable; it does not compile Rust.
The newer supplied executable handled the nested records (SHA-256
`1c4af4ced450f5df7a71e43d5d1bba707a40680def583e05250e7eadf74bef0a`). An older local executable
could not verify them; its unknown/error output was correctly rejected, not counted
as a hostile disproof. This is a model-level result, not verification of a future
codec, backend, guest ABI, cryptographic provider or concurrent filesystem.
Trusted evidence/custody/byte-validation/physical-deletion inputs are explicit
refinement obligations described in the review.

```bash
bash scripts/check-anka110-ordinary-files.sh
```

The script runs Python gate checks and `--only-ordinary-files`; it has no `--rust`
mode and contacts no service. The developer subsequently reported this formal gate
passed on the laptop. R1 adds a separate runtime gate:

```bash
bash scripts/check-anka110-ordinary-files-runtime.sh --rust &&
CARGO_TARGET_DIR="$PWD/target/ordinary-files-build" \
  cargo test --release --lib -- --test-threads=1
```

R1 preparation reran the 177 positive / 177 hostile Kleis pair and all 31 Python gate regressions and checked shell/Python syntax,
parsed all changed Rust sources with a syntax parser, and checked patch whitespace.
Rust builds/tests were subsequently run by the developer on the laptop. The
attached `test-output-ordinary-files-runtime.txt.zip` records the successful
focused gate, production build, full suite and retained demonstration summarized
above. Compiler warnings remain; the log contains no failing tests. These counts
overlap and must not be added together; 24 ignored tests were not exercised by
the full-suite invocation.
The failure-point tests model interruptions; they are not a physical power-loss
experiment. No full OF128-to-Rust refinement proof is claimed. Prior TC127 Rust
acceptance is not R1 evidence. The developer subsequently confirmed OF128 merged to main.

The subsequent [ordinary-file roadmap](ORDINARY_FILES_ROADMAP.md) initially recorded
process/thread concurrency, guest tools and storage priorities as documentation
only. FS129 formal delivery evidence is now recorded above. Neither these R1
results nor FS129 establish runtime concurrency; the R1 separate-process demo
was sequential.

<a id="compiler-comparisons"></a>
## TC127 / TC-6 comparisons — laptop accepted; merged to main by developer confirmation


TC127 / TC-6 implements scalar `>` and `>=` in Stage-3 and ABI-2. The current
signed 64-bit `int` model and zero-extended `char` promotion produce an `int`
rvalue of 0 or 1. Both operands are evaluated once in written left-to-right order;
this is an Anka choice, not a general ISO C sequencing guarantee. Relational
precedence and left associativity match `<`/`<=`; `>>` and ABI-2 `->` retain their
existing tokenization. Pointer ordering, pointer/integer comparisons, void and
aggregate operands remain rejected, including in a skipped short-circuit branch.
No protected pointer metadata is converted or compared as an address.

| Evidence | Status |
|---|---|
| Actual comparison Kleis/Z3 | Passed: 45 positive witnesses and 45/45 explicit hostile disproofs |
| Gate-runner regression | Passed: 29 tests, including exclusive comparison selection, default registration and unknown-result rejection |
| New native comparison diagnostics | Passed: 12 tests against the actual compiler sources; signed extremes, lexer, precedence, effects, type rejection and output exhaustion |
| Existing native regressions | Passed: comments 15, tables 10, short circuit 11, entry 7, subscripts 13 (including bootstrap/frame checks), unary minus 10 |
| Existing selected Kleis pairs | Passed: subscripts 40/40, trace 35/35 and unary minus 34/34 |
| Rust production build and real fixed point | Passed; release build completed and p107 passed in 187.53s |
| Stage-3 raw/protected and actual ABI-2 service witnesses | Passed: p107 covers Stage-3; the explicitly selected TC127 service passed in 82.79s |
| Existing default C5 / larger-profile TC126 service regressions | Explicitly passed on this candidate: 132.92s / 92.10s |
| Full release library suite | Passed: 2,250 passed, zero failed, 24 ignored (324.07s) |
| Commit / PR / merge | Developer confirmed TC127 merged to main |

The native checks are host-compiled diagnostic execution, not Fabric execution.
The Kleis predicates model scalar semantics, lexer selection, lowering, type and
publication requirements; they do not prove the complete compiler or Rust runtime.
The real fixtures include eight execution cases (run twice in the new service)
and 18 invalid sources. Protected faults cover selected null dereferences,
out-of-bounds reads and use-after-free; short-circuit cases must skip null reads.

The new service witness uses a fresh default storage profile and retains receipts
while checking transient refunds. It does not accumulate its publications into
C5's existing service or increase its limits. No existing boot images, installed
selection, enrollment, provider authority or Keycloak state is changed.

```bash
bash scripts/check-anka110-comparisons.sh --rust &&
CARGO_TARGET_DIR="$PWD/target/compiler-comparison-build" \
  cargo test --release --lib -- --test-threads=1
```

The gate explicitly selects the ignored TC127, C5 and TC126 real-service tests.
A full suite without those explicit invocations would leave them ignored.

### TC127 laptop acceptance evidence

The supplied `test-output-anka110-comparisons.txt.zip` records the complete gate
and full release suite. The developer confirms the tests passed. The TC127
service ran all eight execution cases twice and rejected all 18 invalid sources.
Its default owner ceiling remained 268,435,456 bytes, with 134,705,152 retained
owner bytes, zero transient bytes and 212,223,184 global bytes at completion.
The larger-profile TC126 regression retained 179,302,400 owner bytes with zero
transient bytes (256,820,432 global bytes). No limits were raised for TC127.

The full suite's ignored count rose from 23 to 24 because the new TC127 service
witness is deliberately ignored by default. This log explicitly runs and passes
it, C5 and TC126 before the full suite. Overlapping results are not additive;
other ignored tests are not claimed to have run. This documentation-only update
changes no code and runs no Rust build, enrollment or hosted-boot operation.


<a id="compiler-storage-profiles"></a>
## TC126 storage profiles — laptop accepted and merged

The new `anka rebuild --storage-profile FILE` interface selects finite immutable
accounted ceilings for a fresh service. Defaults preserve existing owner/global
limits. See [the profile guide](COMPILER_STORAGE_PROFILES.md) for class semantics,
remaining limits and the complete laptop command.

| Evidence | Status |
|---|---|
| Actual storage-profile Kleis/Z3 | Passed: 39 positive witnesses, 39/39 explicit hostile disproofs |
| Gate-runner regressions | Passed: 27 tests, including exact selector/default registration and unknown-result rejection |
| TC126 Rust parsing, ledger, immutability, diagnostics and execution denial | Passed: 14 tests; the ignored combined service witness ran separately below |
| Existing host-storage / run-accounting / execution / launch / restart filters | Passed: 9 / 8 / 9 / 7 / 6 tests, respectively; overlapping full-suite coverage |
| Default C5 and new larger-profile combined real-service witness | Both explicitly passed: 1 test in 131.96s and 1 test in 91.05s, respectively |
| Production CLI build and help | Passed; the gate continued through all subsequent commands |
| Full release library suite | Passed: 2,250 passed, zero failed, 23 ignored (320.07s) |

The new model does not prove host allocations, Rust refinement or trusted
classification/drop ordering. The actual combined witness now demonstrates that
TC124 and TC125 retain their publications in the same larger-profile realm while
transient charges are refunded. The supplied
`test-output-anka110-storage-profiles-visibility-fix.txt.zip` records final usage of
179,269,632 retained owner bytes, zero transient bytes and 256,787,664 global bytes.
This acceptance comes from the new TC126 run, not the prior TC125 result. Counts
from overlapping filters are not additive; the other ignored tests were not run
by the full-suite command. The user confirms the tests passed; merge to main is confirmed by the developer. No installed state or live boot operation is part of this gate.

### TC126 first laptop build — module visibility repair

The laptop reran all 27 gate-runner tests and the 39 positive / 39 hostile Kleis
pair successfully. The initial `cargo build --release --bin anka` then failed
with two E0624 errors: `check_storage_growth` was private to `heap::storage_profile`,
while its callers are in parent `heap` and sibling `heap::host_storage`. The
focused Rust tests, real-service witnesses and full suite were not reached.

The repair makes the helper `pub(super)`, visible within `heap` and its descendants,
and removes the unused `StorageUsage` re-export. Quota arithmetic, admission checks,
refunds, profile limits and Kleis contracts are unchanged. This is a source-level
visibility repair, not Rust acceptance. No Rust compilation/tests were run while
preparing it. The subsequent laptop run passed the complete TC126 gate and full
release suite, as recorded above, superseding this first-build failure. No quota
or protection relaxation was needed.

<a id="compiler-unary-minus"></a>
## TC125 unary minus — laptop accepted and merged, 2026-12-06

TC124 and TC125 merges to main are confirmed by the developer. TC125 changes both guest C
compiler sources and adds shared Stage-3/actual ABI-2 fixtures for scalar negation,
char promotion, precedence, once-only effects, rejected operands and protected faults.

| Evidence | Status |
|---|---|
| Unary-minus Kleis contracts | 34 positive witnesses passed; 34/34 hostile assertions explicitly disproved |
| Unary-minus native diagnostics | 10 passed; actual C sources and raw emitted execution, not Fabric execution |
| Compiler gate-runner regression | 25 passed; mocked solver responses test gating, not formal truth |
| Existing native compiler regressions | Comments 15, bootstrap tables 10, short circuit 11, main entry 7, subscripting 13 passed |
| Subscript/trace formal regression | 40/40 and 35/35 positive/hostile pairs passed |
| Native self-source and parser-frame checks | Passed within the existing subscript regression suite |
| Laptop Rust build and p107 fixed-point/Stage-3 execution | Passed: 1 test, zero failures, 187.53s; TC125 raw/protected output, invalid sources and protected faults passed |
| Actual ABI-2 C5 service | Repaired test passed: 1 test, zero failures, 112.94s; TC125 cases 0–6 run twice and invalid sources rejected |
| Full release library suite for TC125 | Passed after the repair: 2,236 passed, zero failed, 22 ignored (290.08s) |

The [roadmap](C_COMPILER_CONVERGENCE.md) records ISO gaps and the protection-first
library direction; that planning work implements no additional language/library
facilities. No installed selection, identity, grant, runtime or boot image changed.

```bash
bash scripts/check-anka110-unary-minus.sh --rust &&
CARGO_TARGET_DIR="$PWD/target/compiler-unary-build" \
  cargo test --release --lib -- --test-threads=1
```

The focused gate explicitly runs C5 because the full suite ignores that expensive
integration witness. The supplied laptop logs confirm p107, repaired C5 and the
full release suite passed. The developer subsequently confirmed merge to main.
[Implementation scope](../DESIGN_NOTES.md#compiler-unary-minus).

### TC125 first laptop run — historical failure, superseded by successful rerun

The supplied `test-output-anka110-cnary-minus.txt` confirms all 91 Python/native
checks and 34/34 unary, 40/40 subscript and 35/35 trace formal results. Rust compiled.
The p107 test passed in 187.53s, including the TC125 Stage-3 success/rejection and
protected-fault witnesses. The fixed point reached identical CC2_1/CC2_2 code
sizes of 222,648 bytes with entry 219,688.

C5 passed the original concurrent-service checks, TC123 module orders and every
TC124 case, including repeated execution and invalid-source rejection. TC125's
694-byte probe then compiled and published at epoch 31 and linked. Its first
`run` returned `Heap(Capacity(OwnerBytes))`; the overall test failed in 91.45s.
There is no successful ABI-2 TC125 execution in this log. The command used `&&`,
so the full release suite did not start. Expected fault messages from hostile
cases are not additional unexpected test failures.

Source inspection shows that the service retains module/link payloads and their
charges for receipt validation. The test accumulated C5/TC123/TC124 publications
in one service before TC125. The custodian owner ceiling is 256 MiB; each run
also needs a temporary charged machine (96 MiB plus an image-dependent allowance)
and output report. These are conservative accounted capacities, not measured RSS.
The transcript does not provide the exact remaining owner balance at failure.

The repair changes only the service test harness: after TC124 and its rejection
checks finish, assert no jobs remain, destroy that test service, and construct a
fresh fully accounted service from the same fixed-point lineage for TC125. Assert
a distinct realm identity. This boundary is unconditional, not an automatic retry
after quota failure. Each case still runs the same retained image twice; new
assertions require temporary run/report charges to return to their pre-run value
while the linked receipt remains valid. Production quotas, compiler sources,
Kleis contracts and installed state are unchanged.

Native unary-minus diagnostics and gate-runner checks passed again on the attached
source. No Rust compiler or tests were run while preparing this repair. Rerun the
failed integration test and then the complete suite on the laptop:

```bash
CARGO_TARGET_DIR="$PWD/target/compiler-unary-build" \
  cargo test --release --lib c5_service_real_concurrent_rebuild -- --ignored --nocapture --test-threads=1 &&
CARGO_TARGET_DIR="$PWD/target/compiler-unary-build" \
  cargo test --release --lib -- --test-threads=1
```

The complete suite also reruns p107; there is no need to rebuild a separate target
or change a live runtime selection. At this repair-delivery checkpoint acceptance
was still open. The supplied `test-output-anka110-cunary-minus-service-lifetime-fix.txt.zip`
subsequently recorded C5 passing in 112.94s and the full suite passing
2,236/0/22 in 290.08s. TC125 acceptance and merge are now complete; the failed
run above remains diagnostic history and does not override that result.

<a id="compiler-subscript"></a>
## TC124 / TC-4 subscripting — laptop accepted, 2026-12-06

TC123 is accepted and merged by developer confirmation. TC124 adds typed postfix
subscripting, read/write/address categories and pointer-preserving lowering to
both compiler sources. It retains existing declaration and allocation limits.

| TC124 delivery evidence | Result |
|---|---|
| Actual Kleis/Z3 | 40 positive witnesses; 40/40 explicit hostile disproofs |
| Python gate-runner checks | 23 passed after trace-selector additions; mocked replies validate only the runner |
| Native comment/table/logical/entry regressions | 15 + 10 + 11 + 7 passed |
| Subscript diagnostics using actual Stage-3 and ABI-2 C sources | 12 passed in original delivery/laptop run; 13 passed after byte-probe repair |
| Recursive ABI-2 parser frame, native-emitted manifest | 128 locals; existing regression budget retained |
| Real fixed point and repaired p107 Stage-3 integration | Second laptop run: 1 passed, 0 failed, 2,247 filtered out; 183.90s |
| Actual ABI-2 service subscripting | Fourth laptop run passed at 4,096 records: one C5 integration test, 83.31s; all 11 execution cases ran twice, nine invalid sources rejected |
| Compiler trace contracts | 35 positive witnesses and 35/35 explicit hostile disproofs |
| Trace repair Rust regressions | Fourth laptop run: 10 passed; zero failed |
| Admission/publication regressions | Fourth laptop run: eight admission and 11 publication tests passed; zero failed |
| Real Stage-3 TC124 bounds/lifetime faults | Passed in the first laptop run |
| Entry/storage/restart gates | Fifth laptop run: `tc123_` eight; linker 27 (one ignored); application entry nine; stored launch seven; restart six; zero failures |
| Full release library suite for TC124 | Fifth laptop run: **2,236 passed, zero failed, 22 ignored; 320.51s** |

The supplied laptop logs collectively pass the focused gates and full release
suite with `CARGO_TARGET_DIR="$PWD/target/compiler-subscript-build"`. TC124 is
laptop accepted and merged to main by developer confirmation. For a fresh
focused rerun, use `bash scripts/check-anka110-subscript.sh --rust`. No Rust build
or test was run in delivery. Native execution of compiler source is diagnostic;
it does not establish guest VM/Fabric acceptance. The 2,226-pass result below
belongs to TC123, not this changed compiler. Installed hosted images and grants
remain untouched. [Design and scope](../DESIGN_NOTES.md#compiler-subscript);
[planned resource profiles](../DESIGN_NOTES.md#compiler-resource-profiles).

### TC124 first laptop run and byte-probe repair

The supplied 2026-12-06 laptop log passed all 76 Python/native checks and 40/40
Kleis gates. CC2 fixed-point construction and the new Stage-3 TC124 fixtures
passed, including retained-image execution, single evaluation and bounds/lifetime
faults. The enclosing p107 test then failed at `userspace_rebuild.rs:334` because
it prohibited every `LD r4,[r4]` in the byte-pointer probe. TC124 legitimately
uses this word load to materialize a raw pointer local before its byte access.
This is an obsolete register-pattern assertion, not evidence that the char target
was loaded as a word.

The repair retains positive byte-opcode checks and replaces the two whole-image
word-opcode bans with execution against an unaligned char target between adjacent
byte sentinels. Expected exit remains 365. The native diagnostic executes the
exact revised probe and confirms deliberate byte-to-word load/store mutations
cannot pass it. Compiler sources, resource limits and production code are unchanged.
The repair gate passed **77 Python/native checks** and **40 positive / 40 explicit
hostile Kleis results**. No Rust tests were run during repair.

The failed laptop run recorded CC2_0 code/backing 181,656 bytes, byte-identical
CC2_1/CC2_2 code/backing 221,128 bytes (entry 218,168), and the protected producer
at 431,032 code / 632,536 backing bytes (entry zero). These are observations from
that partial run, not full TC124 acceptance. The gate stopped before the ABI-2
service and subsequent focused invocations; the chained full suite did not run.
The second laptop run below supersedes the pending repaired-p107 status.


### TC124 second laptop run and ABI-2 diagnostics

The supplied `test-output-anka110-compiler-subscript-2.txt` confirms all **77
Python/native checks**, **40 positive / 40 explicit hostile Kleis results**, and
**the entire repaired p107 test passed**. The byte-probe repair is validated.

The next invocation, `c5_service_real_concurrent_rebuild`, passed its C5
concurrency/exhaustion checks and TC123 compilation/module-order checks, then
failed at `service/tests.rs:312` while polling a TC124 compiler job:
`Flow(Capture(Runtime(ExecutionFailure)))`. This is a compiler-process failure,
not an observed exit of the compiled test program. The old log has no fixture
label and cannot establish the exact case or cause. Later focused gates and the
chained full suite were not reached.

The diagnostic patch adds case labels and read-only, test-only observations before
fault cleanup and trace clearing. It distinguishes execution-depth and trace
refusals, stopped processes and invalid exit images; records PC/instruction,
active/pending frames and stack state; and retains a pre-slice workspace snapshot
using the trusted loader token. No compiler semantics, resource bounds, authority
or installed laptop state are changed. Existing Kleis contracts cover this
observation-only change; the native/formal gate was rechecked at this checkpoint.
Rust compilation and this diagnostic rerun remain for the laptop.

Run the targeted service command in the [compiler README](history/readme-2026-12-22/userspace__system__compiler.md#tc124-second-laptop-run--abi-2-diagnostic-checkpoint).
That diagnostic patch collected missing evidence; the next checkpoint records
the identified cause and implementation repair. TC124 was still unaccepted at
that intermediate checkpoint; the fifth run below supersedes it.

### TC124 third laptop run — trace accumulation identified and repaired

The supplied diagnostic log confirms successful Rust compilation of the diagnostic
patch and a 72.09s C5 integration run. TC124 case 0 was refused at PC zero:
6,688 terminal records, capacity 8,192, no faults, no active frames/locals, and
valid compiler admission. The existing 4,096-record bound was exceeded by
provenance-read history, before the compiler parsed this source.

The implementation now retires only each synchronous provenance read's own
completed record. Earlier evidence and transaction IDs remain intact. A typed,
prepaid trace configuration accepts 4,096..262,144 records, keeps 4,096 as default,
and cannot change during the arena lifetime. The fixed fault-log limit is 128;
parser/local/frame limits are unchanged. This is an implementation correction
with laptop acceptance pending at that checkpoint. The fourth run below now
confirms the repaired real ABI-2 service passed.

Delivery validation: **79 Python/native tests**, **40 positive / 40 hostile
subscript witnesses**, and **35 positive / 35 hostile trace witnesses** passed.
At delivery, the new ten Rust regressions, existing admission/publication checks
and real C5 acceptance remained for the laptop; no Rust build/test ran in delivery.
The fourth supplied laptop log below passes each of those checks.

```bash
ANKA_SERVICE_TRACE_RECORDS=4096 bash scripts/check-anka110-compiler-trace.sh --rust
```

After that passes, run the complete TC124 focused gate and release library suite.
See the [trace design](../DESIGN_NOTES.md#compiler-subscript-trace-repair) and
[configuration instructions](../userspace/system/compiler/README.md#compiler-trace-configuration).

<a id="compiler-subscript-remaining"></a>
### TC124 fourth laptop run — trace repair and ABI-2 service passed

`test-output-anka110-compiler-subscript-4.txt` records the complete
`ANKA_SERVICE_TRACE_RECORDS=4096 bash scripts/check-anka110-compiler-trace.sh --rust`
run on 2026-12-06. This is the original default trace capacity, not the larger
optional profile.

| Check | Observed result |
|---|---|
| Python gate runner | 23 passed |
| Trace Kleis contracts | 35 positive; 35/35 hostile assertions explicitly disproved |
| `tc124_compiler_trace` Rust regressions | 10 passed, zero failed; 0.03s |
| `c2_admission` Rust regressions | Eight passed, zero failed; 0.01s |
| `c25_publication` Rust regressions | 11 passed, zero failed; 0.00s |
| `c5_service_real_concurrent_rebuild` | One passed, zero failed; 83.31s |

C5 retains its existing concurrency, work-exhaustion, slot-reuse and TC123
module-order checks. TC124 cases 0..10 all compiled, published, linked and ran
twice with their exact expected result. Bounds/null/stale-pointer faults are
expected successful rejection witnesses. All nine invalid-source fixtures were
rejected by the compiler. The earlier deliberate C5 work-budget exhaustion is
also expected; its diagnostic ProtectionFault does not indicate a failed test.

The selected trace profile reported 4,096 records with a 1,068,032-byte charge on
this laptop. This is the trace reservation, not total compiler memory; its byte
count includes platform-sized Rust metadata and is not a portable ABI constant.
The run used CC2_0 code/backing 181,656 bytes and byte-identical CC2_1/CC2_2
code/backing 221,128 bytes (entry 218,168).

This confirms the trace fix and actual ABI-2 subscripting. It does not establish
the remaining integration or full-suite results, a merge, or an installed-image
upgrade. The earlier repaired p107 Stage-3 pass remains recorded separately.
Continue with the checks not yet completed, then the full suite:

```bash
cd /Users/enginatik/git/cee/anka
(
  export CARGO_TARGET_DIR="$PWD/target/compiler-subscript-build"
  export ANKA_SERVICE_TRACE_RECORDS=4096
  for filter in tc123_ ankald_tests application_entry sr110_live_kernel rr110_boot; do
    cargo test --release --lib "$filter" -- --test-threads=1 || exit "$?"
  done
  cargo test --release --lib -- --test-threads=1
)
```

Do not interpret a future full-suite ignored-test count as rerunning the ignored
C5 test; its explicit successful invocation is the evidence above. Overall TC124
acceptance was still pending at this fourth-run checkpoint; the fifth run below
closes it; the developer subsequently confirmed the TC124 merge. This historical checkpoint
updates documentation only and runs no Rust build or test in delivery.

<a id="compiler-subscript-accepted"></a>
### TC124 fifth laptop run — focused and full-suite acceptance passed

The supplied `test-output-anka110-compiler-subscript-5.txt` confirms the finishing
script completed on 2026-12-06:

| Check | Result |
|---|---|
| `tc123_` | Eight passed; zero failed; 2.24s |
| `ankald_tests` | 27 passed; zero failed; one ignored; 9.92s |
| `application_entry` | Nine passed; zero failed; 0.00s |
| `sr110_live_kernel` | Seven passed; zero failed; 2.71s |
| `rr110_boot` | Six passed; zero failed; 3.81s |
| Full release library suite | **2,236 passed; zero failed; 22 ignored; 320.51s** |

The full suite reran and passed the repaired p107 witness. Its 22 ignored tests
include C5, whose explicit successful 83.31s fourth-run invocation is recorded
above; no ignored test is counted as a pass. Focused filters overlap the full
suite and must not be summed into a distinct-test count.

TC124 array subscripting and the configurable trace repair are laptop accepted
at the original 4,096-record setting. The optional 8,192-record end-to-end run is
not claimed; configured-capacity unit coverage passed. No code changed in this
final acceptance documentation update. The developer subsequently confirmed merge
to main. Earlier failed/pending entries above are
historical and superseded by this acceptance record.

<a id="compiler-main-entry"></a>
## TC123 / TC-3 main entry — laptop accepted, 2026-12-06

TC122 is accepted and merged by developer confirmation (2026-12-06). TC123
removes the application entry-zero restriction in the common linker, publication
and launch path used by both compilers. It retains symbol/signature validation,
exact-image binding and distinct raw versus callable entry policies.

| TC123 laptop evidence | Result |
|---|---|
| Actual Kleis/Z3 | 51 positive witnesses; 51/51 explicit hostile disproofs |
| Python gate-runner checks | 19 passed; mocked solver output tests the runner only |
| Native comment/table/logical regressions | 15 + 10 + 11 passed |
| Actual compiler/linker native entry diagnostics | 7 passed |
| Rust compilation and focused startup/storage tests | Passed: `tc123_` 8; linker 27 (1 ignored); application entry 9; stored launch 7; restart 6. Filters overlap; counts are not additive. |
| Both compiler paths, fixed point, module order and concurrent service | Passed: `p107` and explicitly selected ignored `c5_service_real_concurrent_rebuild`, one each |
| Full release library suite | 2,226 passed; zero failed; 22 ignored; 311.79s |

The supplied laptop log confirms `bash scripts/check-anka110-main-entry.sh --rust`
and the full release library suite with
`CARGO_TARGET_DIR="$PWD/target/compiler-entry-build"` passed. No Rust build or
test was run in the delivery environment. Native diagnostics and real VM/Fabric
execution are separate evidence; both passed. Merge to main is confirmed by the developer.

CC2_0 remains 182,264 code/backing bytes. CC2_1 and CC2_2 remain byte-identical
at 207,632 code/backing bytes with entry 204,736. The protected ABI-2 producer
remains 431,808 code / 636,576 backing bytes with entry zero. Stage-3 and
ABI-2 service tests exercised helpers before main and both module orders.
Publication/storage/reopen/launch and restart admission also passed.

This accepts TC-3 within its application-entry scope, including distinct direct
and CALL-based startup. It adds no argc/argv ABI, constructors or general C
runtime initialization. Installed hosted images, identities and boot grants are
unchanged; no new live hosted boot acceptance is claimed. The 2,218-pass result
below remains the historical TC122 record.
See [TC123 design and boundaries](../DESIGN_NOTES.md#compiler-main-entry).

<a id="compiler-short-circuit"></a>
## TC122 / TC-2 logical operators — laptop accepted, 2026-12-06

TC120 and BT121 are accepted and merged by developer confirmation (2026-12-06).
TC122 implements `&&` and `||` in Stage-3 and protected ABI-2, with checked
conditional branches, normalized scalar/pointer truth and left-to-right operand
selection. Skipped right operands still require valid source and consume compiler
resources. No installed runtime or authority state changes.

| TC122 accepted laptop evidence | Result |
|---|---|
| Actual Kleis/Z3 | 53 positive witnesses; 53/53 explicit hostile disproofs |
| Python gate-runner checks | 17 passed; mocked solver outputs test the runner, not the laws |
| Native comment and BT121 regressions | 15 + 10 passed |
| Native logical diagnostics | 11 passed: precedence/truth, side effects, skipped/selected faults, invalid RHS, token adjacency, output exhaustion, paired emitters, branch geometry, scalar eager emission, recursive-frame size and explicit standalone exits |
| Rust compilation and focused guest tests | Passed; 17 focused tests including real workspace and concurrent service |
| CC2 fixed point and protected producer/workspace/service | Passed with default registry profiles |
| Full release library suite | 2,218 passed; zero failed; 22 ignored; 310.82s |
| CC2_0 | Code/backing 182,264 bytes |
| CC2_1 and CC2_2 | Byte-identical; code/backing 207,632 bytes; entry 204,736 |
| Protected ABI-2 producer | Code 431,808; backing 636,576; entry 0 |

No Rust builds or tests were run in the delivery environment. The host C harness
adapts Anka's 64-bit shifts and memory access and uses a small instruction
diagnostic; it does not replace real VM/Fabric evidence. BT121's 2,213 full-suite
passes and recorded image sizes below belong to that earlier accepted revision.
TC122 has 68 Stage-3 and 68 protected compiler definitions; the accepted
image sizes are recorded above. Formal model inputs and the exact semantic boundary
are documented in [TC122](../DESIGN_NOTES.md#compiler-short-circuit).

Run `bash scripts/check-anka110-short-circuit.sh --rust`, then the full release
library suite with `CARGO_TARGET_DIR="$PWD/target/compiler-logical-build"`.
Preserve the installed hosted binaries and earlier accepted/failed-run journals.
TC-2 is closed within its documented profile; merge to main is confirmed by the developer.
TC-3 is accepted and merged by developer confirmation. TC124 / TC-4 is accepted and merged. TC125 / TC-5 is accepted and merged; TC127 / TC-6 is implemented, with formal/native and laptop Rust acceptance passed; merge to main is confirmed by the developer.

### First TC122 laptop run: frame-pressure failure retained

The uploaded log passed the initial 50 Python/native checks and 45/45 formal
checks, compiled Rust and passed ten focused Rust tests. The real CC2 fixed point
matched: CC2_0 182,264; CC2_1/CC2_2 207,632 bytes, entry 204,736. The protected
producer built at code 429,584 / backing 633,456 bytes. During the logical probe's
compilation, a frame requested 126 slots with only 32 free from a 4,096-slot
registry. p107 failed; later service/workspace tests and the full suite did not run.

The repair moves eager lowering out of recursive `q47`, reducing its native
Stage-3-generated manifest from 419 locals to 118. Registry defaults stay unchanged.
Explicit configuration now controls compiler/service registry slots, scopes and
accounted bytes before realm creation. Native checks grew to 52 and the formal
pair to 53/53; both passed in delivery. Rust repair acceptance was pending at that checkpoint
and subsequently passed in the final run below.
[Configuration and exact evidence](../DESIGN_NOTES.md#compiler-short-circuit).

### Second TC122 laptop run: registry issue passed, exit fixture failure retained

The second log passed 52 Python/native checks, 53/53 formal checks and 14 focused
Rust tests. CC2 remained byte-identical at 207,632 bytes (CC2_0 182,264; entry
204,736). The repaired protected producer built at code 431,808 / backing 636,576.
Both logical compilations completed under the default 4,096-slot registry with
matching bytes. The direct-runner guest then faulted at `0xf28`, the RET following
the expected value 42 in the native source reproduction.

The fixture expected a process exit but supplied no CALL-to-main launcher.
Three standalone TC122 probes now explicitly invoke SYS_EXIT on every main exit;
helper returns and the accepted hosted callable-entry policy remain unchanged.
The extra native fixture guard passes, bringing the delivery total to 53
Python/native checks. Rust fixture acceptance and the later service/full-suite
runs were pending at that checkpoint and subsequently passed. No Rust was
compiled or tested in the delivery environment.

### Final TC122 laptop run: accepted

The final uploaded test log passes all 53 Python/native checks, the 53 positive
and 53 hostile Kleis checks, all 17 focused Rust tests and the full release suite
recorded above. The accompanying source archive matches the repaired delivery.
The direct compiler used 4,096 slots / 4,096 scopes / 64 MiB; the concurrent
service used 36,864 slots / 4,096 scopes / 512 MiB. No increased profile was
needed. The focused gate explicitly ran the long workspace compiler and
concurrent service tests; the full suite's 22 ignored tests remain reported as
ignored, not as passes.

The frame-pressure and standalone-entry failures are resolved. This acceptance
covers short-circuit behavior, selected/skipped faults, left-to-right effects,
pointer truth and retained-image execution. It does not change the earlier
hosted boot acceptance, installed runtime, enrollment or revoked permission.

<a id="bootstrap-tables"></a>
## BT121 compiler-build tables — laptop accepted, 2026-12-06

Active CC_B and Stage-3 now require bounded function/fixup/frame storage with no
historical 64-slot fallback. Default policy is 128 functions and 1,024 deferred
calls. The protected compiler's existing runtime growth protocol remains intact.
At this checkpoint Stage-3 had 66 definitions and the protected producer 65. Ordinary system boot
still uses precompiled images and does not construct or invoke the compiler.

| BT121 accepted laptop evidence | Result |
|---|---|
| Actual Kleis/Z3 gate | 35 positive laws/examples; 35/35 explicit hostile disproofs |
| Native comment regressions | 15 passed after extracting the shared transition |
| Native descriptor/table and seed-token checks | Repair: 10 passed using actual extracted guest functions, bounded host memory and seed-literal regressions |
| Python formal-runner tests | 15 passed; mocked solver output is not proof evidence |
| Focused Rust/real guest checks | 33 passed, including seven BT121 checks, real fixed point and protected workspace/retry/service witnesses |
| Full release library suite | 2,213 passed; zero failed; 22 ignored; 300.55s |
| CC2_0 | Code/backing 175,848 bytes |
| CC2_1 and CC2_2 | Byte-identical; code/backing 200,264 bytes; entry 197,368 |
| Protected producer | Code 418,608; backing 617,136; entry 0 |

The uploaded second laptop log passes the entire focused gate and full suite.
The accompanying archive matches the repaired delivery exactly. This closes
BT121's testing gate; the developer subsequently confirmed TC120 and BT121
merged to main (2026-12-06). No Rust compilation or tests
were run in the delivery environment.

The 33 focused Rust passes comprise seven BT121 checks, four extended-CC_B
regressions, 17 source-bundle checks, the producer function-count guard, the real
p107 rebuild, and the three explicitly selected long tests
`c31_real_workspace_compiler`, `c3_workspace_retry_real_compiler` and
`c5_service_real_concurrent_rebuild`. They overlap the full suite and are not
additional unique passes. Full-suite ignored entries are not counted as passes.

The native harness alone does not prove guest execution. The successful laptop
guest tests cover 63/64/65/configured-limit boundaries, read-only header transport,
fixed point, protected workspace growth and service regressions. [Contract, limits and commands](../DESIGN_NOTES.md#compiler-bootstrap-capacity).
No installed selection, pinned runtime, identity or provider state is changed.

### BT121 first laptop failure and repair (2026-12-06)

The first native table harness failed to compile under Apple Clang because
`-Werror` promoted `-Wbitwise-instead-of-logical`. The earlier 15 gate tests and
15 comment tests passed; the script stopped before its formal/Rust steps.
The separately invoked Rust release suite compiled and reported **2,014 passed,
198 failed, 22 ignored in 49.71s**. All 198 failures share the constructor's
`CompilerRejected(1)` at source position 147; this is one cascading compiler-build
failure, not 198 separately diagnosed runtime defects. Table geometry and the
read-only-header transport test passed in that run.

The shared initializer used numeric tokens above the frozen seed scanner's
131,071 limit. The first offending token was `16777088`; the magic and other
large bounds also exceeded it. The repair composes the same values from small
shifted tokens. Descriptor bytes, accepted capacities and rejection policy are
unchanged; no legacy fallback is added. Python checks exercise the seed-token
limit and original failures; a Rust regression audits the complete generated
constructor source. Static inspection reports 19,557 bytes and 47 functions,
within the seed's existing input and function reservations.

The native harness now scopes a Clang-only diagnostic suppression around the
extracted guest bodies. Their eager bitwise semantics remain unchanged; all
other warnings remain errors. The repair gate passed **40 Python/native checks
and 35 positive / 35 explicit hostile Kleis results on Linux**. The subsequent
second laptop log passed the macOS native harness, full focused Rust gate and
release suite recorded above. That executed evidence supersedes the repair's
pending-validation status and closes both reported failure causes. Continue to
run the focused gate before the full suite, using `&&` so a failed prerequisite
stops the sequence.

<a id="compiler-comments"></a>
## TC120 / TC-1 comments — laptop accepted, 2026-12-06

CF119 is merged by developer confirmation. TC120 changes the Stage-3 and protected
ABI-2 lexers and guest include preprocessor. Its laptop logs and the developer's
confirmation close TC-1 within the documented lexical profile. TC120 is now
merged by developer confirmation. The original delivery fit the old 64-function construction limit;
BT121 above supersedes that implementation constraint.

| TC120 evidence | Result |
|---|---|
| Actual Kleis/Z3 comments | 48 positive laws; 48/48 explicit hostile disproofs |
| Native scanner/preprocessor checks | 15 passed |
| Python gate wiring/fail-closed checks | 13 passed at the TC120 checkpoint |
| Focused laptop Rust | 22 passed, including actual fixed point, protected producer, charged include growth and concurrent service |
| Full release library suite | 2,206 passed; zero failed; 22 ignored; 288.91s |
| CC2_0 | Code/backing 171,336 bytes |
| CC2_1 and CC2_2 | Byte-identical; code/backing 194,568 bytes; entry 191,880 |
| Protected producer | Code 418,312; backing 616,616; entry 0 |

These measurements belong to the tested TC120 revision. Ignored tests in the full
suite are not counted as passes; the selected long witnesses ran separately in
the focused gate. No Rust compilation/tests ran in delivery. The accepted hosted
boot evidence belongs to its pinned executable, not these changed compiler sources.
[TC120 scope and commands](../DESIGN_NOTES.md#compiler-comments).

<a id="compiler-foundations"></a>
## CF119 compiler evolution foundations — laptop accepted, 2026-12-06

The developer confirmed the preceding observation-expiry repair/evidence update
merged to main. This new delivery documents the compiler roadmap and starts its
Kleis contracts. It changes no Rust or guest C code, runtime selection, installed
identity, provider state or boot permission. All six TC language gaps were open
at that delivery checkpoint; TC120 and TC122–TC127 subsequently closed those six
items with laptop acceptance and confirmed merges. Broader CF119 refinement
and full C compatibility remain open.

| Contract pair | Positive examples/laws | Explicit hostile disproofs |
|---|---|---|
| `anka110_compiler_data_model` | 37 | 37/37 |
| `anka110_compiler_value_copy` | 41 | 41/41 |
| `anka110_compiler_abi_compatibility` | 29 | 29/29 |
| Total | **107** | **107/107** |

The actual Kleis/Z3 gate passed in the Linux delivery environment, using the
previously supplied `kleis-linux-x86_64(4)` executable and the BR110-r2 bundled
standard library. All six files ran through `--only-compiler-foundations`; hostile
failure counted only with an explicit Z3 disproof for every named assertion.
The three pairs import one shared definition-only core; no new axioms or duplicate
semantic snapshots are introduced. No Kleis/Rust binary was compiled in delivery.

Eleven Python gate checks passed separately. They exercise exact pair selection,
default-sweep registration, exclusive selection and rejection of unknown, generic
failure, missing disproofs, import errors, missing positive witnesses, timeout,
missing solver and empty/duplicate witness sets. These mock solver output to test
the runner; they are not the formal proof evidence above.

The models cover layout overflow/bounds, exact protected-value copying, finite
local copy work, persistent-data versus live-authority separation, exact ABI
identity/feature checks and execution authority after cache reuse. Trusted Boolean
validators, canonical digest identities and complete dependency validation are
assumptions, not proofs of runtime enforcement or cryptography. No new language
semantics, complete C data model, general memcpy, CRUD service or loader ABI is
implemented. The conservative byte-copy model is not a claim of full ISO C behavior.

The developer laptop subsequently passed all three pairs: **37/37, 41/41 and
29/29 positive/hostile checks**, totaling **107 positive witnesses and 107 explicit
hostile disproofs**. All **11 Python gate checks passed in 0.016s**. CF119 formal
acceptance is confirmed on 2026-12-06; runtime refinement remains open. The developer
subsequently confirmed CF119 merged to main. The reported extra blank line at the end of
`DESIGN_NOTES.md` was removed in this documentation-only correction.
No new CC2 fixed-point, guest execution or Rust result belongs to this packet.
Use the [roadmap, commands and exact exclusions](../DESIGN_NOTES.md#compiler-evolution-plan).
Keep the accepted runtime and all installation state unchanged while running it.

<a id="hb117-live-accepted"></a>
## Real HB117 hosted boot, fresh-process restart and revocation accepted — 2026-12-05

The developer's live terminal transcript reports all three acceptance checks and
the final `PASS: HB117 real hosted boot acceptance`:

| Live check | Established result |
|---|---|
| `initial_real_guest` | Public boot completed; the selected guest exited with 42 and consumed a fresh provider attempt. |
| `fresh_host_process_real_guest` | A separate host process booted the same installed guest to exit 42 using another consumed attempt. |
| `revoked_boot_denied_without_execution` | After explicit provider revocation, boot was refused without additional consumption or a success report. |

The existing acceptance runner requires process exit 0 and the actual guest
`Exited(42)`/completion output for each positive case. It also checks one new
consumption and serial increment, the retained consumed receipt, unchanged enrolled
record and unchanged installed image/dependency bytes. The negative case requires
a nonzero exit, no completion claim and unchanged consumption. These are executed
public-command checks, not inferred success from compilation or a saved receipt.

### Tested candidate and migration

| Binding | Value |
|---|---|
| Original enrolled runtime | `31c78c4fb3ddde9375f35c1ce424021cd19afddec00f69b1833d4c0b9aba3a3f` |
| Previous selected runtime | `62069b922530695ff06eddd6939f3610d58186930bbc8c8b894b1e76cbe6dbf6` |
| Accepted runtime | `3b5ea8a2f5e5ac2dbbcda6c756b0f6389ff7ed398d8dd4ada604d67d5f13587c` |
| Reviewed plan | `4f2d8219e2f857584634960bb28afec377b3dc1f0a5834df550c1e2f17a8bc82` |
| Installed Boot selection | `e23e9579e6e6ee796b9c87d12dc8801471d99879a9d3de91395ad840a3919679` |
| Executable | `target/hosted-observation-build/release/anka` |
| Acceptance directory | `target/hosted-runtime-04/acceptance` |

The explicit installer retained the previous Boot tree at
`/Library/Application Support/Anka64/Boot.retired-9036ac35e76428db-f41aca86fc5f0321`.
Authorization reported committed migration with enrollment/history retained.
Pre-acceptance status confirmed version 4, serial 2, consumed count 1, empty current
slot, both committed/reply-recorded flags true and an exact installed/proposed hash
match. The passing runner's two increments imply serials 3 and 4 and total
consumption 3, including the earlier failed consumed attempt. These final counter
values are derived from the validated increments; no separate post-run database
dump was supplied. Revocation intentionally leaves the boot grant inactive.

### Laptop validation before the live run

The supplied candidate-test archive matched the delivered source files. Every
suite in `check-anka110-boot-observation.sh --python-only` passed: nine observation
regressions, ten provider migration tests, twelve operator/policy tests, the 44-check
hosted-boot gate and the 28-check connection/operator gate. That is 103 test
executions; six operator tests run in both existing gates, so counts overlap.

Focused Rust suites passed 16 `hb110_`, seven `hb117_` and four `su116_` tests.
The full release library suite passed **2,202 tests, zero failed, 22 ignored in
255.21s**. The isolated candidate build passed, followed by **seven compiled CLI
checks in 2.209s**. Focused tests overlap the full suite; ignored witnesses are
not claimed as executed. The original and prior selected executables were preserved.
The existing hosted-boot Kleis gate passed **35 positive witnesses and 35/35 hostile
disproofs** in delivery; the earlier RM118 gate also passed 35/35. No new formal
transition or new Rust execution is claimed for this documentation-only update.

### Scope and retained state

This closes the live HB117 public boot/restart/revocation gate for the tested
hosted laptop profile. The bootstrap and target were durable precompiled images;
ordinary boot invoked no compiler, browser, issuer or Keycloak administration.
The two earlier failures remain part of the record: serial 1 was fenced before
consumption; serial 2 was consumed before storage-reply rejection. Neither was
refunded or replayed. The observation-expiry correction is now exercised by the
successful run; the earlier generic failure log alone still does not identify
every internal cause retrospectively.

Preserve all instance-02 identity/authority data, the three runtime executables,
installed/retired selections, `target/hosted-live-02`, `target/hosted-runtime-03`
and `target/hosted-runtime-04`. The provider can be stopped with Ctrl+C after this
completed run. Restarting it does not restore revoked permission. Do not repeat
acceptance or remove its started marker. Further execution requires separately
reviewed current boot authorization.

The earlier implementation/operator/RM118 work is merged by developer confirmation.
The developer subsequently confirmed the observation-expiry repair and final
evidence update merged to main on 2026-12-06. Binary installation/service packaging, richer guest
compiler/libraries/services, remote storage, independent provider rollback defense
and native/FPGA boot retain their own scope. Keycloak backup integrity passed;
the full PostgreSQL/Keycloak restore drill remains untested. See
[post-acceptance operation](../SETUP.md#hosted-boot-accepted).

<a id="boot-observation-repair"></a>
## Historical stop: serial 2 consumed; observation-boundary repair — 2026-12-05

The corrected complete Python gate passed on the laptop: suites of 10, 11, 9, 5,
8, 6, 16, 22 and 6 tests all reported OK (93 executions, with six repeated operator
tests). Its supplied source archive matched the delivered files. The user then
confirmed merge to main. Prior laptop Rust evidence remains 2,202 passed / zero
failed / 22 ignored, plus the isolated candidate build and seven CLI checks.

The provider restarted and fenced serial 1. The user explicitly installed the
reviewed runtime selection, retaining the prior Boot tree, then authorized plan
`5e4bd29e7fd10ec61a80ec5e6e9d9f43720f281bcbaf3a28670e48f4a7f429e1`.
Status confirmed migration committed at version 3, serial 1, zero consumed and
no current slot. The new installed Boot fingerprint matched
`9036ac35e76428db29963d13509d8516c266ff7b058e11a0d26646ec6feb414a`.

The subsequent acceptance failed with no passed checks and no second-process or
revocation log. Its first log reports `guest Select: storage reply refused`, then
`StoredAdmissionRejected`. Provider state: **version 3, consumed attempts 1,
serial 2, phase consumed, active grant, one retained runtime migration**.
The bootstrap reached the storage-reply path; target guest completion is unproven.

Read-only diagnostic evidence: remaining work 99,991; reservations 31; provider
calls 17; provider wall 1796504995; attempt expiry 1796505113; grant expiry
1796508460; failure-log mtime 1796504996.0418618; elapsed 2.212s. Those limits were
not exhausted at failure. Do not infer current permission from this saved snapshot.

Source inspection and deterministic tests reproduced a different expiry defect:
the Python worker capped a valid observation at the next integer wall-clock second.
It could emit `(observed, until) = (101, 101)`, or Rust could receive a reply at its
artificial expiry despite the provider authorizing through 105. The failure near a
second boundary is consistent with this defect; the generic saved log cannot prove
it was the only cause. The repair retains the original provider expiry separately
from the existing 250 ms monotonic cache, refuses expiry at final encoding, and adds
bounded authority-observation diagnostics. Provider grants, consumption and the
Rust expiry validator are unchanged; no retry or provider-deadline extension is introduced.

Nine deterministic tests cover second-boundary transit, cache expiry/reuse,
forced refresh, provider expiry/denial and attempt bounds. Five failed against the
old source; all nine pass with the correction. Existing Python migration/hosted
gates also pass in delivery. The operator/policy suite now has 12 checks, including
a second real-TLS migration after consumption: the earlier executable, plan,
enrollment and history remain unchanged, and the new attempt advances counters. The existing hosted-boot Kleis gate passed 35 positive witnesses and 35 hostile
disproofs again; no formal authority transition changed. No Rust compilation/tests or new live boot were run
in delivery. At that delivery checkpoint the new candidate still needed laptop validation and
explicit migration. Both subsequently passed, followed by real boot/restart/revocation
acceptance [recorded above](#hb117-live-accepted). Preserve consumed serial 2 and
all earlier evidence. The full backup restore drill remains untested.

<a id="runtime-migration-laptop"></a>
## RM118 laptop build passed; Python clock fixture corrected — 2026-12-05

The supplied source archive matches the delivered source files byte-for-byte.
The attached laptop transcript records:

| Gate | Laptop result |
|---|---|
| Migration provider Python | Nine passed; `test_migration_bounded_history_is_never_pruned` errored with `clock_rollback`. The shell gate stopped; later Python suites were not reached. |
| Focused Rust `hb110_` / `hb117_` / `su116_` | 16 / 7 / 4 passed, zero failures. These overlap the full suite. |
| Full release library | **2,202 passed, zero failed, 22 ignored, 259.06s**. Ignored tests were not run. |
| Candidate release build | Passed at `target/hosted-runtime-build/release/anka`; the original executable was preserved. |
| Compiled CLI | **Seven passed in 1.688s**. |

The fixture injected a fixed `self.now` into provider requests but used live wall
time in `Store.startup()`. Crossing a second advanced the persisted wall clock;
the next request then correctly failed the production clock-rollback check.
The correction freezes startup to the same fixture time. The capacity test now
forces the surrounding clock one second ahead, making the original error
reproducible without sleeps. Production clock checks and all runtime code remain
unchanged. The original fixture reproduced the error deterministically in delivery.

After correction the complete delivery Python gate passed: 10 migration-provider,
11 operator/policy, 44 hosted-boot and 28 connection/operator checks (the latter
suites overlap). **The corrected laptop Python rerun subsequently passed, and merge to main was
confirmed; the later live outcome is recorded above.** The accepted Rust/build/CLI results remain
valid: this follow-up changes only the test fixture and documentation. No Rust
compilation/tests were run in delivery, and no new Kleis contract changed.

No live runtime migration or successful guest boot/restart/revocation is established
by this log. Preserve all instance-02 state, the failed live run and both runtimes.
Keycloak administration remains external; backup restore remains untested.

<a id="runtime-migration"></a>
## RM118 reviewed runtime migration implemented — 2026-12-05

**Laptop repair evidence received:** `check-anka110-readonly-artifacts.sh` passed
all **four new Rust regressions in 0.35s** and all **92 artifact-module tests in
10.62s**, zero failures/ignored. The four are included in the 92. The isolated
library build did not replace `target/release/anka`. This accepts the concrete
read-only opener repair, not a successful public boot or a new full Rust suite.

RM118 now supplies an explicit runtime successor for the already enrolled machine.
It retains the original draft, key, certificate, receipt and images. A reviewed
root Boot selection and a separate exact provider `boot-migrate` request are
required. An explicit provider restart first fences reserved attempt 1. Migration
preserves serial/consumption counters and stores the old lane in bounded durable
history while advancing the authority version. It refuses revoked predecessors,
pending reservations, stale scope, implicit runtime regrants and uncertain replay.
The embedded worker checks the actual candidate and the original enrollment binding.

Delivery validation:

- **35 positive Kleis witnesses and 35/35 explicit hostile disproofs** passed
  using the supplied Linux Kleis/Z3 runtime. The contract checks retained identity,
  version/serial/consumption/history, pending-attempt refusal and exact runtime binding.
- **10 new provider Python tests** passed with SQLite, including lost-commit reply,
  old-ticket denial, capacity and consumed-history preservation.
- **11 new operator/policy Python tests** passed with real local TLS/SQLite and a
  modeled Rust peer. They cover review/install/authorization, successor boot-worker
  consumption, preserved identity, lost replies, tampering, expiry and no replay.
  Fixture connection packaging is mocked; the existing connection gate covers it.
- Existing **44 hosted-boot** and **28 hosted-live/operator Python checks** passed
  with the shared changes. These suites overlap by six operator checks; do not add
  their counts as distinct tests.

No Rust compilation/tests were run in delivery. The changed embedded worker, IPC
source list and bounded boot diagnostics subsequently passed the laptop's isolated
Rust/build/CLI gate recorded above. The corrected Python rerun subsequently passed
and RM118 was merged. At original delivery, no migration or successful guest boot
had occurred; authority was version 2 / serial 1 / attempts 0 / reserved. Later
explicit migration and live acceptance are recorded [above](#hb117-live-accepted).
No identity was recreated. Keycloak administration remains external; backup restore remains untested.
Follow [the exact continuation](../SETUP.md#runtime-migration). A failed/uncertain
step preserves journals and blocks replay; new report names are not recovery.

<a id="readonly-artifact-repair"></a>
## Real enrollment committed; first boot reserved; read-only artifact repair — 2026-12-05

The laptop passed **22 connection/workflow/review checks in 17.274s** and **six
boot-operator checks in 10.199s**. The reviewed selection was installed, the previous
selection retained, and status reported matching staged/installed hash
`7326e37425bc35a513b2c142c91c74a158d16e68ce6f792250ce2810cdf5613e`.
Provider and issuer services started, and live preflight passed.

The live runner completed offline CC2 image construction with the existing pinned
binary, installed the local permit, verified committed public enrollment, selected
the images and obtained boot permission at version 2. The first boot then stopped.
The retained live result has `enrolled: true`, `hosted_boot: false`; the boot
acceptance result has no passed checks. The first boot log contains the generic
refusal and no guest completion; no second-process log exists. Read-only provider
observation: **version 2, consumed attempts 0, boot serial 1, slot phase `reserved`,
boot grant active**. This is enrollment success and a retained reservation, not
successful guest execution or permission to replay the attempt.

Inspection found that `ArtifactStore::open_readonly()` calls `payload_file()` during
payload checksum validation, but that helper unconditionally requested `O_RDWR`.
Operator-installed images are correctly root-owned mode `0444`, so ordinary-user
access fails before bootstrap admission/consumption. This is a concrete defect
consistent with the observed boundary; the generic log alone does not exclude
additional defects later in the path. No permission relaxation or sudo boot is a
valid repair.

The helper now requests write access only for mutable stores. Four Rust regressions
check the descriptor access mode (including root-run tests), successful immutable
read with all writes denied, corruption refusal without repair, publication/scope/
limit checks and preserved mutable behavior. A local unprivileged OS fixture
confirmed `O_RDONLY` succeeds and `O_RDWR` fails on a `0444` file, with bytes unchanged.
Shell syntax and documentation links were checked. Rust compilation/tests were
not run in delivery; the subsequent laptop log passed four new regressions and
all 92 module tests, as recorded above. The file-access fix changed no formal
authority contract. RM118 separately adds the reviewed migration contract.

The original repair alone did not implement runtime migration or resume the failed
run. Continue with [RM118](../SETUP.md#runtime-migration), preserving the reserved
attempt and enrollment. Real guest boot, fresh-process restart, revoked-run denial
and the full backup restore drill remain untested. Historical
pending statements below refer to their earlier checkpoints.

## Selection-review laptop fixture isolation repair — 2026-12-05

The laptop ran the expanded connection/review suite: **21 of 22 checks passed**.
The missing-input CLI check expected exit 1 but received 0 because it invoked
`status` with repository-based defaults and found the real staged connection.
Changing the subprocess working directory did not isolate those defaults. The
six boot-operator checks were not reached because the gate stops on failure.

The test now uses an exclusive temporary directory and explicit absent fixture
paths for `status`, `review` and live `preflight`, with an explicit temporary repo
for the connection commands. It still exercises CLI imports from outside the
checkout and checks that no files are created. It no longer reads the operator's
real staged connection or probes real services in its missing-input cases.

The separate laptop review succeeded: three issuer/trust files would change and
seven handoff files would be added; no installed permit/revocation files were
found. The installed hash remains
`8d556e37095c372411c0f5c702c45dbbedddfd3de5e0b899d46a249b519eefbf`; the proposed hash remains
`7326e37425bc35a513b2c142c91c74a158d16e68ce6f792250ce2810cdf5613e`.
Nothing was installed, no identity created, no service contacted and no boot attempted.

Delivery validation after the fixture repair: **28 focused Python checks passed**
(22 connection/workflow/review plus six boot-operator). The laptop subsequently
passed all 28, as recorded in the first-live-run evidence above.
Only test isolation and this evidence record changed; no runtime/operator behavior,
Rust source or Kleis contract changed. No Rust compilation/tests or new Kleis run
was performed. Reviewed activation and actual public boot acceptance remain next.

<a id="selection-review"></a>
## Read-only installed-selection review — 2026-12-05

The latest laptop observation still reports staged selection
`7326e37425bc35a513b2c142c91c74a158d16e68ce6f792250ce2810cdf5613e` and installed selection
`8d556e37095c372411c0f5c702c45dbbedddfd3de5e0b899d46a249b519eefbf`, with no replacement.
No live-run report directory exists at the default `target/hosted-live-02` path.
This establishes the next action as review of the existing connection; it does not
justify creating a new installation or rerunning preparation.

`hosted_connection.py review` now reports the exact file additions, modifications
and removals that activation would produce, with hashes/sizes instead of contents.
It explicitly distinguishes matching-selection permit preservation from retention
of an old permit/revocation only in a retired tree. Reads are rechecked before
reporting; the install action still requires its own exact installed-fingerprint
check. No review result approves replacement or supplies runtime authority.

Delivery validation: **28 focused Python checks passed** (22 connection/workflow/
review checks and six boot-operator checks). Seven new checks cover absent and
matching selections, actual differing files, permit/revocation handling, changed
snapshots, unsafe files, and the CLI using a real existing-PKI fixture with network
and activation calls forbidden. Installed bytes/file metadata and original source
state remain unchanged. This gate overlaps the 44-check hosted-boot gate in six
boot-operator checks; counts are not additive.

No Rust source, embedded worker, formal contract or runtime transition changed.
No Rust compilation/tests or new Kleis run was performed for this extension.
Laptop acceptance of this extension subsequently passed, followed by real public
enrollment/boot/restart/revocation; see [accepted evidence](#hb117-live-accepted). The previously verified backup still lacks a full restore drill.
The merge confirmation below applies to the preceding operator-workflow revision.

<a id="hosted-live-connection"></a>
## Operator connection and runnable live workflow — 2026-12-05

Developer-reported laptop checkpoint: the existing Keycloak upgrade apply/status
succeeded, PostgreSQL/Keycloak backup completed, and file integrity verified.
**Full restore drill remains untested.** The existing installation, provider,
issuer and Keycloak state are retained. No real public enrollment or hosted boot
success is inferred from these results.

The developer confirmed merge to `main`; repository inspection verified commit
[`4587867`](https://github.com/engingithub/anka/commit/45878677d28b358b76bb7423c37282928df512d3)
(`Connect existing enrollment state to hosted boot operator workflow`). All source
and documentation files in the review copy matched that commit before this audit.

The merged change added `hosted_connection.py`, `operator_selection.py`, `hosted_live.py`,
a focused Python gate, and explicit reviewed Boot-selection replacement in the
operator installer. No Rust source, embedded Python worker or Kleis contract was
changed. No Rust compilation/test or deployed Keycloak operation ran in delivery.
The original pinned executable must be preserved for this prepared installation.

Latest validation (the two Python gates also passed in the supplied laptop log):

| Gate | Result | Scope |
|---|---|---|
| `bash scripts/check-anka110-hosted-live.sh` | 21 passed | 15 connection/runner checks and 6 boot-operator checks |
| `bash scripts/check-anka110-hosted-boot.sh --python-only` | 44 passed | 9 provider boot-authority, 5 publication, 8 boot-worker, 6 boot-operator and 16 formal-runner checks |
| Boot-identity Kleis gate | 57 positive witnesses; 57/57 false witnesses explicitly disproved | Existing contract, executed with the supplied Linux Kleis 1.0.0 binary and standard library |
| Hosted-boot Kleis gate | 35 positive witnesses; 35/35 false witnesses explicitly disproved | Existing contract, same Linux environment; both gate runners exited 0 |
| Python syntax and shell syntax | Passed | New/changed operator tooling |

These gates overlap in the six boot-operator checks; do not add their totals.
The 16 Python formal-runner checks test runner behavior. The two separate Kleis
executions above validate the existing contracts; no new formal contract was added.
The historical 43-check HB117 Python count below predates the sixth boot-operator
check. No new Rust compilation or test run is claimed for this operator revision.
The new connection checks use actual RSA certificates, CSR verification, SQLite
read-only observations and TLS with distinct provider and credential-issuer CAs.
They verify acceptance of both selected role and issued machine credentials and
rejection of a third CA, exact source preservation, exclusive staging, installed
selection conflict/refusal/retention, existing revocation preservation, changed
runtime/secret/provider/CA rejection and unsafe input rejection. Orchestration
failure tests simulate subprocess results; they prove no automatic retry or boot
grant after incomplete enrollment and retention after an uncertain grant, not
actual public guest execution.

Laptop `hosted_connection.py stage` and `status` subsequently passed input
verification and reported these distinct selection trees:

| Selection | SHA-256 |
|---|---|
| Reviewed/staged | `7326e37425bc35a513b2c142c91c74a158d16e68ce6f792250ce2810cdf5613e` |
| Installed, retained unchanged | `8d556e37095c372411c0f5c702c45dbbedddfd3de5e0b899d46a249b519eefbf` |

Status reported “Installed connection differs. No replacement performed.” No
service was contacted, identity created, permission granted or boot attempted.
These are observed fingerprints, not authorization to replace a selection. Review
the staged and installed selections, recheck current status, then explicitly
acknowledge the installed fingerprint when activating. Do not restage or recreate
the existing identities to resolve this difference.

The [runnable continuation](../SETUP.md#existing-02-live-workflow) drives the real
public handoff, image selection, explicit boot grant, two distinct public boots
and optional revoked-run denial on the laptop. The composed run subsequently
passed after the two recorded repairs and explicit runtime migrations. The full backup restore drill, native/FPGA suppliers and independent
whole-provider rollback protection remain separate outstanding evidence/work.

## Live Keycloak upgrade configuration accepted; backup tooling — 2026-12-05

The developer reported **39 Python gate checks passed**, followed by successful
real `keycloak_enrollment.py apply` and `status` on the existing Podman lab. This
establishes the upgraded container/client configuration and reachable realm, not
an actual holder-token exchange or Anka enrollment/boot. The fresh `02` provider
and issuer were previously prepared; keep those and the existing upgrade state.

The separate backup helper passed **13 delivery checks**, covering output content,
private permissions, checksums, failure without a completion marker, changed state,
symlink/existing-path refusal, binary subprocess streaming and private error capture.
Podman/PostgreSQL operations were simulated in those delivery tests. The developer
subsequently reported a completed real backup and successful file-integrity
verification on the laptop. No full restore drill has been reported. No Rust
compilation or test was performed in delivery. The helper reports structural dump
validation separately from a restore drill.

## Real client mapper diagnostic and exact-setting repair — 2026-12-05

The laptop gate passed **37 Python checks**. Upgrade preparation then succeeded;
the live apply stopped with `client_mapper_conflict`. The subsequent read-only
report showed both owned clients present and every selected client field and
attribute equal. The holder audience mapper had exactly one additional setting,
`userinfo.token.claim` with the string value `false`; all four previously expected
configuration values matched and there were no unknown fields or configuration keys.

The request/expected mapper now explicitly includes that setting. Strict equality
is unchanged. Delivery validation: **39 gate checks passed** (8 existing lab,
31 upgrade/HTTPS) plus **5 diagnostic checks**. The new regression uses the observed
mapper representation and proves reconciliation reuses existing clients and the
resource secret. Hostile variants cover missing, boolean, enabled and extra settings.
Podman mutations are simulated; no Rust compilation/tests or live upgrade was run
in delivery. At this repair checkpoint the next operation was `apply`, then
`status`, using retained state. Those operations subsequently passed, as recorded
above; the configured holder-token enrollment and public boot subsequently
completed, as recorded in [accepted evidence](#hb117-live-accepted).

## Container environment compatibility repair — 2026-12-05

The developer's continuation verified the existing `setup-enroll-02` draft,
prepared `setup-provider-02`, provisioned `setup-issuer-02`, and resumed the existing
Keycloak browser lab. Upgrade preparation then stopped with `environment` before
writing its plan or making client/container changes. The source parser rejected
ordinary lowercase container environment identifiers; it now accepts standard
mixed/lowercase names while retaining duplicate-name and configuration checks.

Delivery validation: **37 Python checks passed** (8 existing lab regressions and
29 upgrade/transport checks). Both container fixtures now include `container` and
`PATH`; new checks cover accepted values, empty values, duplicates and malformed
names. Podman mutations remain simulated. No Rust compilation/tests or live
Keycloak upgrade was run in delivery. Upgrade preparation and apply/status
subsequently succeeded using the retained issuer, as recorded above. Public boot, restart and revocation acceptance subsequently passed.

## Local preparation driver and laptop upgrade checks — 2026-12-05

The developer's macOS transcript confirms all **35 Keycloak upgrade Python checks
passed** (8 existing lab checks plus 27 upgrade/transport checks). The tests simulate
Podman mutation; their “Pulling” and “Ready” messages are not live lab acceptance.

The subsequent shell sequence created `setup-enroll-02`, then stopped because
`anka setup` returned its documented **3** (`prepared_not_enrolled`) under `set -e`.
The pasted block was also corrupted. No later provider/issuer/Keycloak success is
established by that output. The new explicit operator continuation verifies the
existing installation through read-only JSON status and handles this expected code.
It refuses existing downstream state and stops on the first failed provisioning step.

Delivery: **9 driver checks passed** with simulated child commands, including
expected-exit handling, invalid/duplicate JSON, false authority flags, existing
state, missing/symlinked inputs and failure at each step. No Rust compilation/tests
or live provisioning were run for that delivery. Real public enrollment/boot
acceptance subsequently passed, as recorded above.

<a id="keycloak-enrollment-upgrade"></a>
## Existing-Keycloak enrollment configuration tooling — 2026-12-05

The supplied archive and realm export show a public browser client only and
`KC_HTTPS_CLIENT_AUTH=none`. The new explicit operator helper adds the missing
holder/resource clients and optional client-certificate HTTPS with the selected
credential CA. It retains the existing database and original server for rollback.
See the [operator runbook](../KEYCLOAK_DEPLOYMENT.md#local-enrollment-upgrade).

Delivery validation: **35 Python checks passed** (8 existing Podman-lab regressions,
27 upgrade/transport checks). These use real OpenSSL certificates and local HTTPS
with distinct server/credential CAs, plus simulated Podman/Admin mutation and crash
boundaries. They cover certificate-free browser access, correct/foreign holder
certificates, client readback, lost create replies, interrupted stop/rename/run,
rollback, restart, private files, conflicts, redirects and response limits.

**No Rust compilation/tests, Kleis run, live Podman mutation or actual Keycloak
holder-token exchange was performed for this delivery.** Existing authority
contracts and embedded runtime sources are unchanged. These checks do not establish
SU116 enrollment or HB117 guest execution. Real configuration acceptance subsequently
passed, as recorded above. The complete public boot/restart/revocation run
subsequently passed; its candidate and latest laptop Rust evidence are recorded
in [the accepted live checkpoint](#hb117-live-accepted).


<a id="hb117-delivery"></a>
<a id="hb117-laptop-validation-after-status-test-correction"></a>
## SU116 / HB117 merged implementation and laptop validation — 2026-12-05

The developer confirmed merge to `main` after the final laptop gate passed.
This records acceptance of the implementation and regression suite at that
checkpoint. The real public hosted boot/restart/revocation run subsequently
passed; see [accepted live evidence](#hb117-live-accepted).

| Validation | Result and provenance |
|---|---|
| HB117 Python gate | Developer macOS laptop: **43 passed** (9 durable provider, 5 publication, 8 machine boot, 5 operator and 16 runner checks) |
| Focused Rust gate | Developer laptop: **23 passed** (16 HB110, 3 HB117 and 4 SU116) |
| Full release library | Developer laptop: **2,198 passed, 0 failed, 22 ignored**, 271.53 seconds |
| Release binary and public CLI | Developer laptop: build succeeded; **7 compiled CLI checks passed** |
| Full-width boot identity Kleis | Linux delivery: **57 positive witnesses / 57 hostile assertions explicitly disproved** |
| Hosted boot transition Kleis | Linux delivery: **35 positive witnesses / 35 hostile assertions explicitly disproved** |
| SU115 prerequisite | Earlier laptop gate: **356 Python**, **68 positive / 68 hostile disproofs**, **75 focused Rust**, release build and **11 CLI** checks passed; included in the merged implementation |
| Real SU116/HB117 composition | Pending at this implementation checkpoint; subsequently **passed** existing-Keycloak enrollment publication, selected guest execution, fresh-process restart and revoked-run denial. See [accepted live evidence](#hb117-live-accepted). |

The focused filters overlap the full suite; do not add their counts. The 22 ignored
tests are not claimed as executed. The final transcript includes 28 test-build and
339 library-build warnings, with no compilation failure. Test durations are
correctness-run durations, not boot performance measurements. This documentation
review reran no Rust, Python runtime or Kleis gates.

Two intermediate failures were repaired before this final run: the publication
fixture needed an explicit LibreSSL CSR configuration, and a setup codec test
incorrectly treated the newly assigned status 12 as reserved. The final passing
run supersedes those failed/pending reports; the status repair changed the test,
not runtime authorization. Delivery Python tests model the private Rust peer and
cannot establish actual Kernel guest execution.

Use [SETUP.md's current workflow](../SETUP.md#hosted-boot-runbook). Complete the
existing operator prerequisites and real live enrollment before running the public
boot acceptance harness. Record its `result.json` only after it passes. Required
observations are the initial actual guest exit 42, fresh-process guest exit 42 with
a distinct consumed attempt, immutable image files, and revoked-run denial without
undoing retained effects. The boot command itself returns 0 on success. Normal boot
uses machine mTLS with no browser, Keycloak administration or guest compilation.
Same-host SQLite is not a hostile whole-host/provider rollback defense.

## Current checkpoint

The following rows retain evidence and remaining boundaries **at each named checkpoint**.
The latest merged operator-connection and SU116/HB117 status is above; older rows describe their historical boundaries, not missing implementation in the merged revision.

| Milestone | Established evidence | Remaining boundary |
|---|---|---|
| HB117 live acceptance with observation repair | Laptop initial guest exit 42, fresh-process exit 42 with separate consumption, and revoked-run denial all passed. Candidate gate: 2,202 Rust tests, build, seven CLI checks and all Python suites passed. | Repair/evidence merge confirmed by the developer on 2026-12-06. Boot grant deliberately revoked. Binary packaging, native boot, provider rollback protection and backup restore are separate. |
| Operator connection/live workflow | Merged at `4587867`; reviewed selection installed with prior tree retained; real public enrollment committed. Existing formal and Python gates passed. | Original failed runs remain retained; live boot gate subsequently passed as above. No identity recreation or routine re-enrollment is needed. |
| RM118 runtime migration | Merged; two explicit runtime successions preserved the original enrollment and prior attempt history. Latest migration committed at version 4 before successful acceptance. | Credential/issuer rotation and automatic uncertain-outcome recovery remain separate. |
| SU116/HB117 original runtime revision | Historical merged checkpoint: 43 Python, 23 focused Rust, 2198 full release library tests, build and seven CLI checks passed. | Latest repaired candidate and real execution evidence above supersede the earlier live-acceptance gap. |
| SU112 setup issuance | Core runtime/formal slice merged; laptop 267/267 formal checks, nine Rust tests, release build and six compiled CLI checks accepted. Subsequent 125 Python checks and all nine real existing-Keycloak/issuer cases passed on 2026-12-04; [evidence](#su112-real-acceptance). | SU112 alone yields a certificate candidate. Later SU116/HB117 exercised holder-bound evidence, IE110/EP110 publication and real boot. Independent retention remains separate work. Follow-up tooling/documentation merge is confirmed by the developer. |
| SU113 handoff | Original slice accepted and merged: 124 positive/124 hostile, 183 Python, ten Rust, release build, six CLI checks on laptop. Ordinary-client refinement accepted and merged: 214 Python, eleven Rust, release build and seven CLI checks on laptop. Private continuation accepted and merged: 229 Python, 53 focused Rust, release build and seven CLI checks on laptop. | The SU113 slice alone stopped before enrollment/boot. Later SU116/HB117 live acceptance exercised the configured continuation, BR110 inventory and authorized publication. |
| SU115 local enrollment permit | Accepted and merged: 253 Python checks across two laptop runs, 60 focused Rust tests, release build and seven compiled CLI checks. | Focused slice evidence; later SU116/HB117 live acceptance exercised the signed local permit and boot composition. |
| SU115 provider checkpoint/journal/full-width owners | Laptop Python, Kleis, focused Rust, release build and CLI gates passed; included in the confirmed merge. | SU115 alone stops at checkpoint/journal; SU116/HB117 now implements publication/boot. Real composed enrollment/boot/restart/revocation acceptance has now passed. |
| SU110/SU111 hosted setup | Laptop: 40 Python checks (20 preparation + 20 login), eight focused Rust tests, release build and four compiled CLI checks passed. Real positive browser login subsequently succeeded against the operator-provisioned Podman Keycloak lab. | SU111 alone supplies no local entitlement or issuance. Later SU112/SU116/HB117 supplied issuance, hosted enrollment and accepted boot; production registration remains outside this profile. |
| EP110 provider | Formal 125 positive / 125 explicit hostile disproofs and hosted 104 Python checks accepted and merged. Supervised integration: eight Rust / four CLI checks accepted; input workflow: 20 Python checks accepted on macOS; complete Python gate: 136 delivery checks. | Real three-holder existing-Keycloak enrollment composition, independent retention and production registration remain pending. SU111 login does not satisfy these gates. |
| IE110 hosted inspection | Accepted and merged; historical full release library suite: **2,128 passed, 0 failed, 22 ignored, 270.84s**, at IE110 acceptance. | Candidate inspection is not production enrollment. |
| BR110 hosted readiness | Accepted and merged; detailed evidence [below](#br110). | Missing production suppliers keep the diagnostic `not_ready`. |
| LK110 Keycloak/guest/file bridge | Ten real cases accepted and merged; detailed evidence [below](#lk110-laptop-acceptance). | Hosted localhost composition does not enable production live/boot admission or remote TLS storage. |
| SC110 performance | Accepted and merged; [measurements](../PERFORMANCE.md#sc110-accepted-results). | No subsequent setup/enrollment test duration is a new performance result. |

The developer subsequently confirmed hosted setup/login, enrollment integration
and consolidated documentation merged to `main`. SU112 formal validation subsequently passed on the laptop: 267 positive witnesses,
267/267 hostile disproofs and 15 runner checks. The developer subsequently accepted its repaired runtime and confirmed merge
to `main`; details are recorded below. The final HB117 full release suite above supersedes IE110 as the latest reported regression run.
For the next task and boot sequence, see [the roadmap](../README.md#current-checkpoint--hosted-boot-implementation-delivered).

<a id="su112-contract"></a>
## SU112 setup authorization and issuance contract

The SU112 formal slice defines a live private login/action/key binding, separate
local issuance permission, durable issuer reservation/outcome, one-use candidate
handoff and fresh read-only reconciliation. It frames the whole installation store
and exports no production approval or boot authority. The [setup guide](../SETUP.md#setup-enrollment-contract)
is the canonical runbook; no new root document was introduced.

Delivery validation on 2026-12-04:

- **267 positive witnesses passed; 267/267 hostile counterparts explicitly disproved.**
  The gate rejects unknowns, parser/import errors, wrong counts and missing disproofs.
- **46 Python runner checks passed:** 15 SU112 plus 13 EP110, nine IE110 and nine BR110
  regressions. These test routing/rejection behavior, not the truth of the model.
- Three solver mutation probes detected deliberately removed private-login,
  separate-local-permission and exact-credential-key guards. The delivered model
  retains all three guards.
- All 400 local Markdown links/anchors resolve; the repository still has 25 Markdown
  files. Runtime source is byte-identical to the supplied archive.

The final full pair used the available Linux AMD64 Kleis 1.0.0 binary with SHA-256
`1c4af4ced450f5df7a71e43d5d1bba707a40680def583e05250e7eadf74bef0a` and its matching
standard library. The developer now uses local Kleis on macOS; Podman is not needed.
The earlier combined resource inequalities returned unknown and were not accepted.
The final laws factor exact state-update equations from universal spend/minimum
bounds; their composition proves that work cannot refill and expiry cannot extend.
All final positive and hostile results above are from the complete final pair.
The previous full formal sweep was not rerun.

The developer subsequently reproduced the entire formal gate on the laptop: all
267 positive witnesses and all 267 hostile disproofs passed, as did all 15 runner
checks. No formal-file change is required for the runtime slice below. The prior
SU111 real positive sign-in and merged integration remain separate accepted evidence.

### SU112 hosted runtime delivery

The bounded certificate-candidate continuation and independently verifying reference
issuer are implemented. The [runbook](../SETUP.md#hosted-issuance) distinguishes this
slice from final IE110 intent construction, EP110 publication and independent retention.
Delivery validation: **88 Python checks passed** (20 SU110, 20 SU111, 33 SU112 runtime,
15 formal-runner checks). The runtime tests use real local PKCE callback, signed ID
tokens, TLS, machine-key signatures, certificate signing/verification and SQLite.
They cover exact local permission, original observation age, expiry/clock rollback,
non-refilling work, revocation before/after issuance, dropped acknowledgement,
read-only reconciliation, replay, redaction, exclusive operator provisioning and
selection installation. Six fresh-subprocess crash cases exit before write,
before commit and after commit for reservation/issuance; they do not use forked
Python crypto state. Embedded Python source loading is checked outside the checkout.

The gate contains nine focused Rust tests, a release build and six compiled CLI
checks **for the developer laptop**. None was executed in delivery. New real
Keycloak/issuer composition, independent storage/rollback acceptance, a new full
Rust suite and performance measurements were pending at that delivery checkpoint. The subsequent laptop
run below passed the repaired Python and compiled gates. The model's
complete selected-provider/IE110 final-intent refinement was also pending then;
a retained certificate candidate is not enrollment authority. Merge was subsequently
confirmed by the developer after the repaired laptop gates passed.

### SU112 Python 3.9 compatibility repair

The subsequent laptop run passed the 20 preparation and 20 login checks, then all
33 issuer checks failed during database initialization with
`TypeError: stat() got an unexpected keyword argument 'follow_symlinks'`.
This was a runtime compatibility defect in the delivered `issue_store.py`, not 33
separate authorization failures. The later runner checks were not reached.

The three no-follow database inspections now use `Path.lstat()`, which preserves
the inode, permissions and link-count checks while supporting Python 3.9. Three
regressions cover the Python 3.9 pathlib API, replacement by a symlink to the original
database, and replacement by an identical-byte database. The repaired delivery gate
passes **91 Python checks**: 20 preparation, 20 login, 36 issuer/runtime and 15
formal-runner checks. The compatibility regression emulates the older pathlib API;
it is not a claim of an actual macOS/Python 3.9 run in delivery. The developer
subsequently passed the complete repaired gate on the laptop. Rust and Kleis sources are unchanged; no Rust compilation or tests were run.

<a id="su112-laptop-acceptance"></a>
### SU112 laptop acceptance and merge

The developer's terminal output confirms:

- Kleis: **267 positive witnesses; 267/267 hostile assertions explicitly disproved**.
- Repaired Python gate: **91 passed** (20 preparation, 20 login, 36 issuer/runtime,
  15 formal-runner checks).
- Focused release Rust gate: **nine passed**, zero failed, 2,158 filtered out.
- Release binary build succeeded; **six compiled CLI checks passed** in 1.545s.
- The developer subsequently confirmed the PR merged to `main`.

These are focused tests, not a new full Rust suite or real SU112 Keycloak acceptance.
The previous real SU111 sign-in and historical full-suite results remain separate.

<a id="su113-formal"></a>
## SU113 private handoff — formal and runtime status

The developer accepted the complete native pair: **124 positive witnesses and
124/124 hostile disproofs**, plus **16 runner checks**. The original runtime then
passed **183 Python checks, ten focused Rust tests, a release build and six compiled
CLI checks** on the laptop. Merge to main is confirmed. The release library emitted
433 warnings (429 dead-code and four unused imports); cleanup is separate, and
this was not a new full Rust suite.

The ordinary-client refinement registers `anka setup handoff`, a fixed embedded
supplier and a phase-zero inspector. Its test gate passed **214 Python checks** in delivery:
125 SU112 regressions, 42 private handoff, 31 supplier/operator, 16 formal-runner.
Fixtures use real RSA, TLS/mTLS, PKCE callbacks, SQLite issuance and files, with
synthetic identity-provider responses. The positive path authorizes the second
code before issuance and redeems it with the actual issued certificate after take.
Hostile cases cover callback/signature/person/holder/nonce substitutions, inactive
introspection, input replacement, deadlines, single-use terminal behavior and
exclusive/redacted operator provisioning. An SSO interaction error stops before
issuance; no repeated login fallback exists.

The developer subsequently passed all 214 Python checks, eleven focused Rust tests,
a release build and seven compiled CLI checks and confirmed merge to `main`.
Real deployed-Keycloak acceptance was pending at the SU113 checkpoint; the
later SU116 live run completed enrollment. That revision inspected
the private proposal inside Python and returned only a status to Rust. The next
boundary is implemented below; historical SU112 acceptance is unchanged.

<a id="su113-rust-continuation"></a>
## SU113 private Rust owner continuation — accepted and merged

The supervised exchange imports the exact live IE110 owner, preserves full binding
and original budget/lifetime, reinspects the source after acknowledgement, charges
both sides' work and closes on absent local approval. It does not create approval,
checkpoint, journal, provider publication, BR110 inventory or boot authority.

Delivery validation: **229 Python checks passed on Linux** (214 regressions +
15 new private-protocol checks). The new tests use actual RSA/TLS/SQLite fixtures
with a simulated Rust protocol peer; they do not execute Rust. Python 3.9 syntax
compatibility is checked, not execution under that version in delivery.

**No Rust compilation or Rust tests were run in delivery.** The laptop gate expects
28 IE110 regressions, eight new bridge tests, six new duplex tests, eleven setup
tests, a release build and seven CLI checks. Cross-process tests cover fragmentation,
EOF/tails, child failure and deadline termination. The developer subsequently passed all 229 Python checks, all 53 focused Rust
tests, the release build and seven compiled CLI checks on macOS and confirmed
merge to main. The build reported 433 warnings. Real Keycloak acceptance was
pending at that checkpoint and was later exercised by SU116 live enrollment;
no full Rust suite or performance improvement belongs to this slice.
The unchanged Kleis pair retains its prior 124 positive/124 hostile laptop evidence.

Run [the continuation gate](../SETUP.md#private-rust-continuation). Hosted Linux and
macOS are required; native FPGA/network suppliers remain future work under the
[same boot guarantees](../SETUP.md#hosted-and-native-platforms). Earlier accepted or
revoked lab state must be preserved. SU113 continuation merge is confirmed by the developer.

<a id="su112-real-acceptance"></a>
## SU112 real existing-Keycloak/issuer acceptance — 2026-12-04

**All nine real cases passed on the developer laptop.** Evidence source: the
operator's pasted terminal output, ending in `PASS: SU112 existing-Keycloak acceptance`.
The runner reported `target/setup-acceptance-01/result.json` as its retained evidence.
That JSON file has not been attached or independently inspected; no run ID, binary
hash or timing is inferred here.

The standalone import repair was applied, and the laptop passed **125 Python
checks** (20 preparation + 20 login + 36 issuer + 15 formal runner + 19 acceptance
runner + 15 provider preparation checks). Local reference provider preparation,
credential-issuer provisioning, public selection installation and read-only
preflight then succeeded. The real gate used the existing accepted release binary,
existing Keycloak deployment and these separate reference components.

| Case | Result |
|---|---|
| `offline_prepared` | PASS |
| `fresh_login_certificate_candidate` | PASS |
| `original_owner_cannot_retry` | PASS |
| `issuer_restart_preserves_outcome` | PASS |
| `fresh_reader_after_restart` | PASS |
| `issuance_revocation_preserves_effect` | PASS |
| `fresh_reader_after_issuance_revocation` | PASS |
| `read_revocation_denies_disclosure` | PASS |
| `installation_stays_unenrolled` | PASS |

The gate reached and passed all four fresh-sign-in checkpoints. It exercised the
compiled setup command, real Keycloak identity verification, machine-key custody,
local TLS issuer and retained certificate outcome. The original owner could not
issue again; issuer restart preserved the outcome. Fresh reconciliation succeeded
after restart and after issuance permission was revoked. Revoking read permission
then denied disclosure without undoing the retained effect.

Final state and scope:

- The installation remains **unenrolled**, with no boot authorization or live
  admission and no boot attempt consumed.
- The dedicated issuer's local **issue and read permissions are revoked**. Its
  retained outcome and the installation/candidate files are preserved. The runner
  stopped its owned issuer service; it did not administer or change Keycloak.
- The local EP110 profile/database was prepared, but SU112 only pins that profile.
  This run did **not** publish an enrollment record through EP110, validate the
  separate three-holder EP110 gate, or establish independent storage/rollback safety.
- No new full Rust suite, Kleis witness count, performance result or production
  admission is claimed. The earlier SU112 core merge remains confirmed; the later
  runner/provisioning fixes and acceptance documentation were subsequently confirmed merged.

Retain the reported result and private issuer/installation state. Do not delete the
intent, reset the database, restore permissions or rerun the mutation against this
consumed acceptance instance. A new acceptance run requires separately provisioned
and authorized resources; see the [runbook](../SETUP.md#existing-keycloak-acceptance).

The next implementation boundary is the exact issued-candidate and required
holder-bound access-credential handoff to IE110 authorization and EP110 publication.
Independent retention/recovery, boot-attempt consumption and final boot/read/execute
admission remain later gates, before broad guest compiler enrichment.

<a id="su112-local-provider-preparation"></a>
## SU112 local operator provisioning follow-up

The developer laptop passed all **110 Python checks** from the existing-Keycloak
runner delivery (20 preparation, 20 login, 36 issuer, 15 formal runner, 19 acceptance
runner checks). Its updated archive matches that delivery. The subsequent local
preflight correctly stopped because the new installation/issuer paths and installed
Enrollment selection were absent. The installation draft was then prepared.

Operator provisioning now includes `scripts/setup/provider_lab.py`: it creates real
EP110 reference configuration, distinct role certificates and an empty database
from the prepared installation/public CSR and explicit existing person subject.
It makes no network calls and starts no provider. Issuer provisioning checks the
profile before generating keys and rejects pending or changed provider input.

Delivery validation: **123 Python checks** (the preceding 110 plus 13 new operator
preparation/provisioning tests). The new tests use real crypto/SQLite and verify
profile pinning through actual issuer provisioning. They do not claim real Keycloak,
Rust, production provider or independent-retention acceptance. The real SU112 gate was pending at that delivery checkpoint and has now
[passed](#su112-real-acceptance); use the [complete sequence](../SETUP.md#local-provider-preparation).

### Standalone provider command import repair

The developer laptop passed the full 123-check operator-helper gate, then the
actual `provider_lab.py prepare` command failed at import with
`ModuleNotFoundError: preflight`. The test process had already added the shared
Keycloak directory, hiding the standalone startup defect. The failure occurred
before argument handling or filesystem mutation; no provider state was created.

The helper now initializes that path before importing `login`. Two fresh-process
regressions cover help and controlled refusal from an unrelated current directory
with a minimal environment; unknown arguments must also produce a controlled
refusal rather than a traceback. The corrected gate has **125 Python checks**
(110 existing plus 15 provider-helper checks), passing in delivery and subsequently
on the laptop. The standalone provider command then succeeded. The later
[real acceptance](#su112-real-acceptance) passed separately; this import repair
itself changed no Rust or Kleis contract. Preserve the accepted issuer/installation state.

<a id="su112-real-runner"></a>
### Existing-Keycloak acceptance runner

The implemented `scripts/setup/acceptance.py` provides `--preflight` / `--real`
modes on the SU112 gate. It uses an already-built binary, existing root-installed
profiles and an unused dedicated one-slot issuer. It starts only the reference
issuer process it owns and drives four fresh browser sign-ins through the compiled
setup command. It never builds Rust, provisions Keycloak, installs trust, infers
permission from a public login report, or retries uncertain issuance.

Nine cases require actual CLI outcomes, exact candidate and private SQLite evidence:
offline preparation, fresh issuance, no replay, issuer restart, fresh reconciliation,
issuance revocation preserving the effect, reconciliation after that revocation,
read revocation denying disclosure, and unchanged unenrolled installation state.
An explicit revocation option is required because the dedicated issuer's permission
ends revoked. The exclusive evidence directory holds a unique attempt record and
redacted result; a partial run, unknown reply, crash or cleanup failure cannot pass.
The result is diagnostic evidence, never an enrollment/boot grant.

Delivery validation: **110 Python checks passed** (the accepted 91-check suite plus
19 acceptance-runner checks). The composed fixture uses actual Python PKCE, RSA,
TLS, certificate and SQLite paths, and tests an actual issuer subprocess lifecycle.
It substitutes the Python entry point for the compiled CLI and a local identity
fixture for Keycloak; it is **not** a live Keycloak or new Rust acceptance result.
The real four-login/nine-case gate subsequently [passed on the laptop](#su112-real-acceptance).
See the [runbook](../SETUP.md#existing-keycloak-acceptance).

Documentation review consolidated the two redirect-only guides into their existing
canonical destinations, updated their CLI messages, and retained 23 Markdown files.
No new root guide was added. Rust, Kleis and authority-transition sources are unchanged
by this acceptance-tooling/documentation task.

<a id="su111-real-login"></a>
## SU111 positive real browser-login acceptance

The developer's Mac terminal output confirms the following sequence:

1. Podman client/server 6.1.2 was reachable; the explicit operator helper started
   Keycloak 26.8.1 and PostgreSQL 17 in the separate `target/keycloak-login-01` lab.
2. The lab responded at `https://localhost:9444/admin/`. Its native public client
   is `anka-setup` in realm `anka-setup-lab`, with S256 PKCE and the `basic` scope.
3. The operator trusted the generated lab CA in the user login keychain and installed
   the deployment bundle through `sudo /usr/bin/python3 scripts/setup/deployment.py install`.
4. The person account `anka-user` signed in through
   `target/release/anka setup login --directory target/setup-login-01`.

Observed terminal result:

```text
Personal sign-in verified for this setup attempt. Credentials were discarded.
This machine is NOT enrolled or boot-authorized. Local entitlement, holder-bound credential issuance and independent registration remain pending. See KEYCLOAK_DEPLOYMENT.md.
```

This establishes the **positive real hosted sign-in path** after explicit external
provisioning. The earlier `deployment_untrusted_or_changed` refusal was followed by
successful operator provisioning and login; it is no longer the current blocker.
The implemented success state is `authenticated_not_enrolled` with exit 3. The
pasted transcript did not separately print `$?` or a JSON result; those are interface
semantics, not additional observations from this run.

Real-Keycloak cancellation, incorrect-client/redirect and missing/untrusted-CA
acceptance were not separately reported. Local automated negative tests remain
distinct evidence. The lab-helper delivery passed eight checks with actual crypto
and mocked Podman; the subsequent terminal run supplies actual container/login
evidence, not a claim that the helper's eight tests were rerun on the laptop.

Anka setup/boot neither creates realms nor uses administrator credentials. The
explicit operator-only lab helper provisions the disposable realm; the normal
login command consumes an installed profile. The real sign-in does not grant local
enrollment rights, issue a holder-bound machine credential, register an independent
provider, consume a boot attempt, or start a guest. It also does not complete the
EP110 three-holder enrollment acceptance. Reproduce the operator workflow in
[the Keycloak guide](../KEYCLOAK_DEPLOYMENT.md#local-podman).

<a id="br110"></a>
## BR110 hosted readiness acceptance — 2026-11-29

The hosted diagnostic slice passed the developer's laptop gate. This is acceptance
of bounded readiness diagnostics, not production boot readiness or authorization.
The implementation retains missing production suppliers and disabled live/boot
admission. The developer subsequently confirmed merge to `main`.

| Check | Observed result |
| --- | --- |
| Kleis contract, earlier laptop Podman run | 239 positive witnesses; 239/239 hostile witnesses explicitly disproved |
| Initial Python attempt | 1 failure and 10 errors; group-writable Python rejected before an initial snapshot was established |
| Full release library suite | 2100 passed, 0 failed, 22 ignored in 411.82s; includes all 20 BR110 Rust tests |
| System-Python file diagnostic | All four fixture file roles accepted; Python mode 0755, OpenSSL mode 0555 |
| Focused Python worker/file/crypto/mTLS checks | 20 passed in 1.782s |
| Gate-runner checks | 9 passed in 0.166s |
| Focused Rust owner/transport checks | 20 passed, 0 failed in 0.90s |
| Release binary build | Completed; reported duration 7.38s |
| Compiled CLI acceptance | All five checks printed PASS |

The five compiled checks were:

- `br110_real_rust_worker_files_and_required_supplier_gap`
- `br110_wrong_manifest_pin_denies_before_positive_observations`
- `br110_invalid_arguments_redacted`
- `br110_help_entrypoint`
- `br110_sigterm_reaps_stalled_private_worker`

<a id="br110-interpreter-issue-and-accepted-command"></a>
### Interpreter issue and accepted command

The first interpreter had mode **0775**. Ownership, canonical path, regular-file
shape and size passed; group-write permission correctly failed the unchanged
readiness policy. Downstream `Refused: 1` errors followed because no valid initial
snapshot existed. This was not a Rust test failure or a reason to relax the check.
The source archive matched the delivered implementation.

The diagnostic then passed with `/usr/bin/python3`. The focused gate completed with:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-boot-readiness.sh
```

No installed permissions, source checks or semantic deadlines were changed.
The PATH override applies only to that invocation and selects system tools ahead
of the group-writable interpreter. Selecting tools this way is not production
installation enrollment, manifest authentication or complete dependency provenance.

The full-suite command, run earlier on the same delivered source, was:

```bash
cargo test --release --locked --lib -- --test-threads=1
```

The 22 ignored tests were not run by that command. Focused counts overlap the full
suite and are not additive. Compiler warnings were present; they did not prevent
build or test completion. No automated `cargo fix` or unrelated warning cleanup
was performed. No Rust compilation/tests were run in the delivery environment.

<a id="br110-scope-and-next-gate"></a>
### Scope and next gate

The tests cover the actual Rust-to-embedded-Python-to-file diagnostic path, exact
manifest/input bindings, deliberate missing-provider denial, argument redaction,
help and SIGTERM cleanup. The Python crypto/network fixtures use local real
RSA/mTLS endpoints; this is not a fresh BR110 acceptance against deployed Keycloak.
Prior LK110 real-Keycloak/guest/file acceptance remains a separate checkpoint.

The public diagnostic still returns `not_ready` and cannot emit boot permission,
consume an attempt or launch a guest. Production artifact-service registration,
independent rollback-resistant attempt readiness and complete installation recovery
suppliers remain unimplemented. The accepted CLI checks deliberately require that
denial. Enrollment and final admission were separate work at this BR110
checkpoint; SU116/HB117 subsequently passed the bounded hosted composition.
Native/FPGA boot, production registration, independent rollback retention and
remote TLS storage remain separate; no profiling or performance improvement is claimed.

The subsequent [IE110 formal slice](../INSTALLATION_ENROLLMENT.md) specifies installation
enrollment, authenticated trust selection and machine-credential provisioning,
rotation and recovery. IE110 formal acceptance passed on the developer laptop and
PR #48 is merged. Its hosted owner/inspection adapter subsequently passed the
laptop gate, including all BR110 regressions, and the full release library suite
(2128/0/22 in 270.84s); [IE110 evidence](../INSTALLATION_ENROLLMENT.md#accepted-laptop-evidence-2026-11-30)
records the exact scope. Hosted changes are now merged by user confirmation; production enrollment
providers remain absent. Local boot policy, independent attempt consumption/crash reconciliation
and final admission follow. Broad guest compiler enrichment remains after boot
completion. IE110 does not alter the BR110 acceptance results above.

<a id="br110-evidence-and-delivery-records"></a>
### Evidence and delivery records

Acceptance was read from the supplied terminal archives:

- `test-output-bood-readiness-2.txt.zip` — earlier formal Podman acceptance.
- `test-output-boot-readiness-hosted.txt.zip` — initial Python failure and complete
  passing full-library run.
- `test-output-boot-readiness-diagnostics.txt.zip` — successful system-Python
  diagnostic and complete focused gate including five compiled CLI checks.

The earlier `BR110_HOSTED_DELIVERY.md` and generated `*_FILES.json` manifests describe
what was known at delivery time; this document supersedes their pending-validation
notes. They are handoff records rather than runtime inputs. Temporary diagnostics,
ZIP files, delivery manifests and Python caches need not be staged for this PR.

<a id="lk110"></a>
## LK110 combined Keycloak and guest read acceptance

The original implementation was based on `327992b94149bb011e0c409d0bda5ace30ce2a1f`.
LK110 and its repairs are now merged to `main` by user confirmation (2026-11-28).
**All ten real laptop acceptance cases passed (2026-11-28), including successful
recovery, release compilation and final lab restoration.**
This overlay does not enable live executable or boot admission.

<a id="lk110-reproduce-the-accepted-gate"></a>
### Reproduce the accepted gate

Use the merged checkout and an existing private disposable Keycloak lab. If an
interrupted run left `bridge-recovery.json`, recover it before starting another
run using the conditional recovery instructions below. The accepted run already
restored its lab; it needs no further recovery.

From the repository root:

```bash
bash scripts/check-anka110-keycloak-bridge.sh --python-only

python3 scripts/keycloak/lab.py resume --state target/keycloak-bridge-01

bash scripts/check-anka110-keycloak-bridge.sh --real target/keycloak-bridge-01

cargo test --release --locked --lib -- --test-threads=1
```

Use the existing **disposable** Keycloak lab. The real gate compiles the release
library test executable without running unrelated tests, selects it from Cargo's
JSON output, then requires exactly one ignored test with the full LK110 name.
The driver runs that test with `--exact --ignored --nocapture --test-threads=1`.
The usual full suite skips this external-lab witness; its success cannot substitute
for the explicit real gate.

A successful real run prints ten `LK110 PASS` lines, the complete witness marker,
and a private `bridge-acceptance-<timestamp>.json` evidence path. Acceptance requires
all ten cases in order, the completion marker, exactly one passing libtest result,
and successful child exit. A trace, saved log, zero tests or partial output is not
acceptance. The default overall driver timeout is 900 seconds; `run --timeout`
accepts 60–1800 seconds without changing any adapter or guest deadline.

<a id="lk110-covered-path-and-cases"></a>
### Covered path and cases

The ignored witness compiles the real CC2 fixed point, compiles the guest download
pump and a small stored image, seals and reopens the artifact file, then uses:

ordinary Keycloak token/signature/mTLS introspection → LA110 private worker → the
retained LG110 grant and actual hosted socket pair → guarded file read → virtual
TCP frames, NIC DMA and typed sockets → guest output → Kernel-accounted private
image → final E11 read/content/dependency checks.

The expected artifact and dependency identity are explicitly pinned by disposable
local installation policy. They are not inferred from a Keycloak token. The E11
embedding is test-only and supports one exact range and one trusted virtual stream;
it is not a general production provider registry, remote TLS endpoint or enrollment
workflow. Other verifier operations retain their default denial.

| Case | Required result |
| --- | --- |
| Positive | Exact stored image accepted into private, charged custody |
| Outage while original observation remains fresh | Same retained grant can finish; no age/deadline refill |
| Outage after original freshness expires | Guest read fails closed |
| Verified inactive token | Real realm not-before change causes correlated introspection to revoke |
| Local grant exclusive expiry | Read rejected with a still-fresh observation and remaining work/deadline |
| Real token exclusive expiry | Read rejected at signed expiry, independently of observation age |
| Changed input | Exact runtime token-file change revokes the retained binding |
| Revocation between reply fragments | Exactly the first 64 bytes sent; suffix denied |
| Revocation after final proof preparation | Final E11 image validation denies the already downloaded image |
| Independent content/dependency policy denial | Final image validation denies despite valid identity evidence |

Every case checks unchanged publication epoch, artifact record and bytes, and
release of Kernel private-image charges. Independent cases receive separate,
explicitly allocated grants. Within each case refresh, outage, fragmenting and final
delivery retain the exact owner, grant ID, token, original work and deadline.
The provider asserts that required fault/final checkpoints were actually reached;
an unrelated early failure cannot satisfy a negative case.

The hosted adapter still has a maximum five-second observation age and a
nonrenewable 30-second worker lifetime. The test may discard up to three proof
preparations that cross a seconds-clock tick **before submission**, spending the
existing preparation/worker allowance each time. It does not retry an effect or
relax tick equality. A slow laptop can therefore expose a real bounded-operation
failure; do not change limits merely to make the witness green.

<a id="lk110-lab-state-and-recovery"></a>
### Lab state and recovery

The parent driver alone performs administrative negative-test setup. The Rust
witness is configured with a temporary ordinary-client directory containing the
holder certificate/key, CA, introspection secret, exact token and ordinary-client
configuration. Admin and workload-issuance secrets are not copied into it. This
is trusted-host credential custody, not OS sandbox isolation from the same user.
No token, key, secret or worker reply is printed in the public status output.

The driver coordinates through the existing `control.lock`, records a private,
durable `bridge-recovery.json` before changing realm policy, preserves the database,
and restores the original realm not-before and token lifespan. Recovery checks the
realm identity and expected policy values before writing. Outage tests stop and
restart only the lab's verified Keycloak container. Do not run other lab mutation
commands concurrently; this remains an administrative test convention, not control
over Keycloak or exclusion of external administrators.

If the driver fails, inspect its newest private `bridge-acceptance-*.log`. If the
journal remains, run:

```bash
python3 scripts/keycloak/bridge_acceptance.py recover \
  --state target/keycloak-bridge-01
```

A recovery conflict must be resolved explicitly; the driver does not overwrite
unexpected remote policy. Successful recovery is not acceptance of the failed test.

<a id="lk110-validation-scope"></a>
### Validation scope

The repair delivery passed 80 Python checks and static Rust syntax parsing. The
subsequent laptop run passed 16 driver checks, compiled the release library test
executable and passed all ten real Keycloak cases. See the final evidence below.
No Rust compilation/tests or Podman run was performed in the documentation workspace.

No LG110 contract or production authority semantics change in this slice, and no
new Kleis witness count is claimed. The accepted LG110 264/264 remains the formal
baseline; this work tests its composition using real credentials. The bounded hosted
credential-chain witness is now accepted. Remote TLS storage remains a separate
Kleis-first task; live/boot admission and native bootstrap retain their prerequisites.


<a id="lk110-lk110-strict-tls-certificate-repair-2026-11-28"></a>
#### LK110 strict TLS certificate repair (2026-11-28)

> Historical checkpoint, superseded by the successful ten-case laptop run below.

The laptop compiled the LK110 additions and passed the full library suite:
**2080 passed, 0 failed, 22 ignored in 412.20s**. The combined real witness was
pending at this checkpoint (the later ten-case run passed). Both disposable
containers started, but realm readiness failed with TLS
verification code 85 (missing Authority Key Identifier).

The lab generator now explicitly supplies Subject Key Identifier and Authority
Key Identifier on each issued leaf certificate. The repair helper reissues only
the existing server certificate with the same server key and CA, validates it with
a strict Python TLS handshake, updates the mounted certificate and restarts the
verified lab Keycloak container. It preserves holder certificates/keys (including
their token-binding fingerprints), CA, client/admin secrets and database. TLS chain,
purpose and hostname checks remain enabled. No runtime authority semantics change.

From the repository root after applying the repair overlay:

```bash
python3 scripts/keycloak/repair_server_certificate.py --state target/keycloak-bridge-01
python3 scripts/keycloak/lab.py doctor --state target/keycloak-bridge-01
bash scripts/check-anka110-keycloak-bridge.sh --real target/keycloak-bridge-01
```

The repair uses the existing administrative-test lock, refuses pending recovery,
foreign container images and unsafe key paths, and retains public certificate
backups. If interruption leaves the certificate copies different, rerunning repair
reissues and installs a matching pair without changing any key or CA. If readiness
still fails after repair, use `doctor`; do not disable TLS verification.

Five new certificate regressions pass, including real reproduction of error 85,
strict handshake after repair, wrong-hostname rejection and key/holder preservation.
Together with existing checks the Python-only gate passes 76 tests. No Rust compile,
Rust tests or real Podman/Keycloak run was performed in this repair workspace.
At this checkpoint the real LK110 run remained unaccepted; it subsequently passed.
Live/boot admission remains disabled.


<a id="lk110-lk110-delivery-refresh-and-failure-recovery-2026-11-28"></a>
#### LK110 delivery refresh and failure recovery (2026-11-28)

> Historical checkpoint, superseded by the successful ten-case laptop run below.

The laptop's certificate repair passed strict TLS. The subsequent real witness
completed CC2 bootstrap and initial grant issuance, then failed in its first
positive case with `storage reply refused` / `Run(SocketProvisionRejected)`.
The old log does not identify the denied predicate; it is not evidence that the
credential chain passed. A recovery journal remained from that failed attempt;
it was successfully processed before the accepted rerun.

The test embedding now refreshes the same retained grant before host EOF processing
and before ordinary virtual-NIC reply frames/FIN. This addresses the scheduling gap
between expensive signed host writes and guest delivery. Refresh uses a correlated
real observation outside the authority lanes; it does not replace the owner or
reset work, the five-second freshness bound, or the original deadline. Delivery
refresh is suppressed after an intentionally injected fault. First-denial diagnostics
report fixed stages/errors and nonsensitive counters to identify any remaining failure.

The Python driver preserves test, cleanup and restoration errors separately in a
private schema-2 report. Pipe cleanup cannot skip restoration, and a restoration
conflict retains the journal. All **80 Python checks passed** in this delivery,
including 16 driver checks; both changed Rust files passed static syntax parsing.
No Rust compilation/tests or real Podman witness were run here. The earlier laptop
full-suite result remains **2080 passed, 0 failed, 22 ignored in 412.20s**.
At this checkpoint real ten-case acceptance was pending. It subsequently passed
on the laptop; live and boot admission remain disabled.

<a id="lk110-delivery-refresh-retry"></a>
<a id="lk110-recover-the-existing-lab-and-retry"></a>
##### Recover the existing lab and retry

The delivery-refresh repair is merged. For an interrupted run with a remaining
`bridge-recovery.json`, run from the repository root:

```bash
python3 scripts/keycloak/bridge_acceptance.py recover \
  --state target/keycloak-bridge-01 &&
bash scripts/check-anka110-keycloak-bridge.sh \
  --real target/keycloak-bridge-01
```

For the historical failed attempt, the journal was present and recovery was
required before retry. That recovery and rerun have now succeeded. These commands
are retained for a future failed attempt with a journal; do not rerun recovery
without a journal or delete one manually. Recovery validates the recorded
realm and allowed values before restoring the disposable lab. If recovery fails,
the `&&` stops the test; retain its redacted output for diagnosis. The certificate
repair already succeeded and need not be repeated. The real gate rebuilds the
Rust test executable on your laptop.

Success still requires all ten case markers, exact one-test libtest success,
completion marker, unchanged executable, and successful restoration. On failure,
the new JSON report identifies the private log basename, completed cases, phase,
primary failure, cleanup failure, restoration failure and whether recovery remains
required. Any `LK110 DENY` line in the log reports the first denied stage, local
eligibility, owner state, tick/deadline, observation age, work/worker/preparation
counters and disclosure progress. It contains no token, private key or raw worker
output. Share the redacted report and relevant log tail if another case fails.


<a id="lk110-laptop-acceptance"></a>
<a id="lk110-real-laptop-acceptance-passed-2026-11-28"></a>
### Real laptop acceptance passed (2026-11-28)

Source: uploaded `test-output-anka110-keycloak-delivery-refresh-fix.txt.zip`,
reviewed against `Archive(20261128-160638).zip`. The terminal output records:

- Recovery: `LK110 disposable lab restored.`
- Driver regressions: 16 passed in 0.466s.
- Rust release test executable: successfully compiled in 22.64s (warnings only).
- Real witness: all ten ordered case markers, followed by `LK110 accepted; live and boot admission remain disabled.`
- Evidence reported by the driver: `target/keycloak-bridge-01/bridge-acceptance-1795881897234389000.json`.

| Case | Laptop result |
| --- | --- |
| `positive` | PASS |
| `outage_fresh` | PASS |
| `outage_stale` | PASS |
| `inactive` | PASS |
| `grant_expiry` | PASS |
| `token_expiry` | PASS |
| `changed_input` | PASS |
| `suffix_revoked` | PASS |
| `final_revoked` | PASS |
| `content_denied` | PASS |

The schema-2 driver's acceptance path requires exact witness completion, one
passing libtest result, successful child exit, unchanged executable and successful
restoration. The attached terminal output supplies that driver's final acceptance;
the private JSON and complete child log were not separately attached for this review.
The earlier recovery journal was successfully processed; no further recovery is
needed for this accepted run.

This establishes the bounded hosted localhost credential/holder/grant/guest/file
composition. It does not enable production provider registration, live executable
admission, boot admission, native bootstrap or remote TLS storage. Anka64 still
neither controls Keycloak nor requires runtime administrator access.

The prior full-suite result is **2080 passed, 0 failed, 22 ignored in 412.20s**.
This focused gate did not rerun that suite. The 22.64s value is compilation time,
not credential/read latency. No new profiling result or Kleis witness count is
claimed. The developer subsequently confirmed LK110 merged to `main` (2026-11-28).
Merge confirmation is separate from the test evidence above.

## Earlier artifact and local-authority checkpoints

These retain historical reproduction commands and test scope. For current setup
and production gaps use the checkpoint at the top of this document.

| Evidence | Accepted scope |
|---|---|
| Phase 10.8 closure | Protected allocation/free, compiler jobs, typed modules, charged linking/execution and rebuilt network services; historical final evidence is retained in DN-71 |
| Artifact upload (GA110) | 44 positive / 36 hostile Kleis witnesses; 7 quick tests and real CC2 upload/recovery witness (85.09s), including an 11,984-byte envelope in three chunks and exact lost-reply recovery |
| Stored retrieval and read transport (SR110 R1 / AR110) | SR110 92 positive / 78 hostile, 20 focused Rust cases; AR110 117 positive / 98 hostile, 23 focused read cases plus 24 upload compatibility cases |
| Guest download and live launch (GD110 / SR110 R2) | GD110 174 positive / 149 hostile; 11 focused live-admission cases and real download/live-launch witness (84.35s), target exit 42; merged to main on 2026-11-18 |
| Independent restart (RR110) | 234 positive / 192 explicitly disproved hostile witnesses; 14 focused cases passed in 4.21s; separately selected real restart witness passed in 92.13s |
| SC110 full release library suite (historical) | **1,964 passed, 0 failed, 20 ignored** in 267.06s, verified in the developer Mac SC110 acceptance log on 2026-11-22 |
| LG110 full release library suite (historical) | **2,050 passed, 0 failed, 20 ignored** in 267.41s, verified in the developer laptop log on 2026-11-24; runtime merged to main (user confirmation, 2026-11-27) |
| Historical IE110 full release library suite | **2,128 passed, 0 failed, 22 ignored** in **270.84s** at IE110 hosted acceptance (2026-11-30); includes the 28 IE110 and 20 BR110 focused Rust cases |
| IE110 hosted inspection | 55 Python checks, 28 IE110 Rust tests, 20 BR110 Rust regressions, 6 IE110 and 5 BR110 compiled CLI cases passed; [evidence and limits](../INSTALLATION_ENROLLMENT.md#accepted-laptop-evidence-2026-11-30). Hosted changes are merged; production enrollment remains unavailable |
| LK110 real Keycloak/guest/file composition | All ten real cases passed; 16 driver checks passed and the release test executable compiled. Merged to main by developer confirmation, 2026-11-28. [Evidence and scope](#lk110-laptop-acceptance) |


RR110 persists the download pump A and target B, destroys the original compiler
and lineage, and reconstructs a fresh accounted guest under current boot
authority. The real witness covers service-only, guest-only and combined restarts,
then retrieves and runs B to exit 42 without recompilation. It checks stale
channels, revocation at launch commit, unchanged retained bytes/boot selection
and preservation of the same peer charge/state across a service-only restart.
The ignored real witness has its own passing result; the ordinary full suite
does not execute it or the other ignored tests. Overlapping groups are not added.

**Integration status:** the developer confirmed RR110 merged to `main`, followed
by the roadmap documentation merge. The developer has also confirmed the
profiling harness and SC110 checkpoint merged to `main`.
The original and SC110 comparison sessions have been reviewed; see
[accepted measurements and limitations](../PERFORMANCE.md#sc110-accepted-results).

The runtime consumes trusted evidence. Earlier persistence tests use deterministic
fixtures; LK110 now supplies real token and holder verification through the hosted
adapter. Hosted installation/enrollment subsequently passed through SU116/HB117.
Production provider registration, external nonrollback boot freshness and native
whole-machine reboot integration remain open.
This does not provide general guest file CRUD, arbitrary process migration,
concurrent peer application progress or a standalone deployed storage server.
The [SC110 scalar payload contract](../DESIGN_NOTES.md#scalar-read-contract) passes
on the developer Mac: 146 positive witnesses and 146/146 hostile assertions
explicitly disproved. **Rust correctness and the measured laptop improvement are
accepted.** CPU fetches, ordinary scalar loads and protected-local
scalar reads keep inline committed snapshots through the existing Fabric checks.
Bulk/asynchronous reads and private heap-pointer access keep their general paths.
All 15 focused tests passed. Reproduce the full/real acceptance on the laptop:

```bash
bash scripts/check-anka110-scalar-read.sh --real
```

The script runs focused tests, the full release library suite, and separately
selects the ignored real CC2 guest-download, stored-launch and RR110 restart
witnesses; all three passed separately (70.30 s, 69.50 s and 69.53 s). The 20 ignored
tests in the ordinary suite are not all claimed as executed. Median unprofiled
rebuild time fell **72.93 → 58.49 s (19.8%)**, and the complete restart workload
fell **85.05 → 70.11 s (17.6%)**, over three runs per workload and build. These
are emulator measurements on one laptop, not isolated restart latency or FPGA
speedup. Preserve both [profiling sessions](../PERFORMANCE.md#sc110-accepted-results).

The **KC110 Keycloak preflight milestone is accepted and merged to `main`**
(user confirmation, 2026-11-23): **201 positive / 201 hostile Kleis witnesses,
40 Python checks, a successful Rust binary build, and all 14 real Keycloak lab
acceptance cases**. This includes certificate-bound tokens, realm-not-before
inactivity, key rotation/withdrawal, exclusive expiry, outage and persistence
across server restart. The import filename repair preserved credentials and the
database. A new full Rust suite was not reported for KC110.
See [lab setup and acceptance](../scripts/keycloak/README.md).

**SA110 and AC110 are accepted and merged to main.** SA110 passed 185 positive /
185 hostile Kleis disproofs and 33/33 focused Rust tests. The
[AC110 administrative test harness](../DESIGN_NOTES.md#keycloak-control-probe) passed
56/56 formal witnesses, 21 new Python checks plus 40 regressions, 15/15 focused Rust
tests and the real Podman probe. That checkpoint’s full library suite passed
**2012 tests, 0 failed, 20 ignored** (272.04s), as reported by the developer.
The probe stays closed with `current_authority: unknown`, `live_admission: false`
and `boot_authorized: false`; it does not supply runtime grants.

**Anka64 cannot control Keycloak.** The [revised plan](../DESIGN_NOTES.md#external-identity-local-authority)
treats Keycloak as externally administered. Ordinary runtime uses identity evidence
and ordinary client access, with no administrator credentials or internal policy
inspection. Anka64 controls its own grants and local revocation. AC110's privileged
credentials belong only to the disposable lab test harness.

**LG110 formal gate accepted and merged:** [external identity evidence and local grants](../DESIGN_NOTES.md#local-grant-contract).
The developer confirmed 264 positive witnesses and 264/264 explicit hostile
disproofs on the laptop, followed by merge to main. The pair
reuses KC110 identity/scope checks, keeps local authority distinct from remote
observations, and adds bounded issuance/refresh/revocation transitions. The gate is
included in the default formal sweep and can be selected independently:

```bash
python3 scripts/check-anka109-gates.py \
  --kleis "$HOME/.cargo/bin/kleis" \
  --kleis-root "$HOME/git/cee/kleis" \
  --only-local-grants --timeout 1800
```

**LG110 runtime accepted and merged:** the bounded local grant owner and
default-denying trusted evidence interface passed **38/38 focused Rust tests** and
**33/33 SA110 regressions** on the developer laptop. The full release library suite
passed **2050 tests, 0 failed, 20 ignored in 267.41s**. Reproduce the focused gate:

```bash
bash scripts/check-anka110-local-grants.sh
```

Ordinary client verification stays outside the local effect guard; no Keycloak
administrator credential is involved. The hosted ordinary-client evidence adapter and holder-proof encoding are now
accepted and merged as LA110 below. LK110 passed the real credential/CC2/typed-
socket/NIC/file composition; production live admission remains a separate gate. The current
CLI still publishes no live or boot authority. See the
[runtime boundary](../DESIGN_NOTES.md#local-grant-runtime) and
[boot dependency plan](../DESIGN_NOTES.md#boot-dependency-readiness).
The existing diagnostic CLI and default-denying live source are unchanged.

To reproduce the accepted administrative lab probe:

```bash
python3 scripts/check-anka109-gates.py \
  --kleis "$HOME/.cargo/bin/kleis" \
  --kleis-root "$HOME/git/cee/kleis" --only-keycloak-control

python3 scripts/keycloak/lab.py resume --state target/keycloak-preflight-01
bash scripts/check-anka110-keycloak-control.sh --real target/keycloak-preflight-01
```

The `--real` gate compiles/tests Rust on the laptop and temporarily changes the
disposable lab realm's `notBefore`; it restores and verifies the original value
on success. Do not run other lab administration concurrently. See
[recovery and trust boundaries](../scripts/keycloak/README.md#ac110-control-probe)
before retrying an interrupted probe. This administrative harness is not a runtime
dependency. Live artifact-path admission under the revised contract, enrollment
and external boot-attempt consumption remain separate gates.

Reproduce the restart acceptance from the repository root:

```bash
python3 scripts/check-anka109-gates.py \
  --kleis "$HOME/.cargo/bin/kleis" \
  --kleis-root "$HOME/git/cee/kleis" --only-stored-restart
bash scripts/check-anka110-stored-restart.sh --real
cargo test --release --lib -- --test-threads=1
```

The restart script checks test discovery, runs the focused RR110/T2 and existing
live-launch/download/read/upload/retrieval regressions, then selects the real
restart witness. Omitting `--real` skips that costly witness. The GD110 deadline
test now constructs under a live budget and explicitly expires it using the
existing test-only hook, avoiding a one-nanosecond constructor race. Production
deadline checks and the number of tests are unchanged.

Individual gates remain available as `check-anka110-guest-artifact.sh`,
`check-anka110-artifact-read.sh`, `check-anka110-guest-download.sh`,
`check-anka110-stored-retrieval.sh` and `check-anka110-stored-live-launch.sh` in
`scripts/`. Use `--real` for the guest upload, download and live-launch witnesses.
The formal runner also accepts `--only-guest-artifact`, `--only-stored-retrieval`,
`--only-artifact-read` and `--only-guest-download`.

See [DN-72 current status](../DESIGN_NOTES.md#dn72-status),
[RR110 acceptance](../DESIGN_NOTES.md#stored-restart-runtime) and the
[compiler compatibility backlog](../DESIGN_NOTES.md#toolchain-compatibility-backlog).
The legacy CC_B/shared-buffer network stack remains a protocol regression oracle;
its retention does not reopen Phase 10.8. Podman deployment with persistent host
files, S3/Ceph adapters and Metal execution remain later work.


## LA110 hosted identity adapter — accepted and merged

The ordinary-client adapter now feeds verified identity evidence into LG110 through
private bounded worker pipes. It verifies detached holder signatures over the full
local proposal, exact token and trusted channel binding. It requires no Keycloak
administrator access and does not consume diagnostic JSON as authority.

Delivery checks passed: **15 new Python tests**, **26 preflight**, **14 lab** and
**21 administrative-harness regressions**. Real local RSA/mTLS fixtures are included.
No Rust compilation or tests were run for this delivery. On the laptop:

```bash
bash scripts/check-anka110-local-adapter.sh
cargo test --release --locked --lib -- --test-threads=1
```

The new gate runs Python checks, **19 LA110 Rust tests**, then the accepted
**38 LG110 and 33 SA110** regressions. `--python-only` skips all Rust commands.
This does not run ignored guest witnesses. LT110 below supplies the first hosted transport/read-provider bridge and an
ignored real CC2/typed-socket/NIC/file mechanics witness;
live/boot admission defaults stay disabled. See [LA110 details](../DESIGN_NOTES.md#local-adapter-runtime).


## LT110 hosted localhost read bridge — accepted and merged

The bridge explicitly registers the local grant and exact read range, owns both
localhost TCP endpoints, separates holder signing/verification from guarded use,
and rechecks authority for socket intake, file dispatch and every reply fragment.
Independent read/content checks remain mandatory. Remote TLS storage transport is
[now planned separately](../DESIGN_NOTES.md#remote-storage-tls-plan).

Laptop evidence (2026-11-28): **59 Python checks, 11 LT110 focused tests,
19 LA110, 38 LG110 and 33 SA110 regressions passed**. The ignored real CC2/socket/
NIC/TCP/file mechanics witness passed separately in **103.82s**. The LT110 checkpoint full suite
passed: **2080 passed, 0 failed, 21 ignored** in **409.66s**. The repaired
N110 fixture also passed its exact focused rerun (1/1, 0.01s). Reproduction commands:

```bash
bash scripts/check-anka110-local-bridge.sh --real
cargo test --release --locked --lib -- --test-threads=1
```

The gate includes eleven focused bridge tests, LA110/LG110/SA110 regressions and one
ignored real CC2/typed-socket/NIC/TCP/file witness. The guest witness uses private
authority fixtures; it does not prove the full deployed Keycloak credential chain.
LK110 above passed the combined real credential-chain acceptance on the laptop. See [LT110 scope and acceptance](../DESIGN_NOTES.md#local-transport-runtime).


<a id="su115-local-permit"></a>
## SU115 signed local enrollment permit — delivery validation

**Original delivery: 252 Python checks passed on Linux:** 229 continuation regressions and 23 local
permit tests. Actual RSA signatures/certificates, TLS, PKCE, mTLS, issuer SQLite
and private files are used. The Python private-pipe peer simulates Rust; these
checks are not Rust execution or real deployed-Keycloak acceptance.

Tests cover exact signed scope, selected signer/key, domain separation, expiry,
clock rollback, unknown/boolean fields, certificate tails, symlinks/hardlinks,
permissions, same-bytes replacement, revocation during handoff, no grant from
unsigned policy, operator-only install/revoke and exclusive/partial output handling.
A checked permit still closes without a provider checkpoint; no local installation
flag, enrollment record or boot authority changes.

No Rust compilation/tests were run in delivery. The laptop gate discovers seven
new `su115_permit_` cases and the accepted 53 focused regressions (60 total), builds
the executable and runs seven CLI checks. Existing Kleis files are byte-identical;
this adapter uses IE110's existing initial-permit predicate and does not add a
publication/admission rule. No repeated long formal run is required for this slice.
At original delivery, macOS/Rust and real-Keycloak acceptance were pending.
The subsequent laptop acceptance and merge are recorded below; no new full suite is claimed. [Runbook and commands](../SETUP.md#local-enrollment-permit).

### SU115 macOS fixture path correction

The supplied laptop output passed all 229 continuation checks, then all 23 permit
cases stopped in their shared fixture setup at `hosted.read_file`'s canonical-path
check. The fixture passed certificate/key paths through the temporary-directory
alias (for example macOS `/var` versus `/private/var`). Rust was not reached by
the chained command.

The fixture now resolves its generated signer paths before calling the operator.
Production path, symlink, permission and signature checks are unchanged. The
wrong-signing-key case also uses its canonical fixture key, so path rejection
cannot disguise a signature failure. A new alias regression verifies successful
staging with canonical signer inputs while raw aliased paths remain rejected.

All 24 permit cases passed on Linux after the correction, including a run with
an explicitly aliased `TMPDIR`. The current composed Python gate contains 253
checks (229 existing + 24 permit). The 229 preceding checks were not rerun for
this fixture-only repair; they passed in the supplied laptop log. The subsequent macOS rerun and Rust results below supersede those pending checks.
That fixture repair alone did not establish deployed-Keycloak SU115 acceptance;
the later live enrollment exercised its signed local permit.

### SU115 laptop acceptance and merge

The attached repair log passed **24 permit Python tests**, **60 focused Rust tests**
(7 SU115, 28 IE110, 8 bridge, 6 duplex, 11 setup), the release build and **7 compiled
CLI checks**. Together with the preceding 229 Python checks, the two laptop logs
cover **253 Python checks**. Test builds reported 26 warnings and the library build
433, with no errors. The user confirmed merge to main. This is not a full-suite
run or proof of production enrollment/boot. The supplied archive matches delivery.

<a id="su115-provider-checkpoint"></a>
## SU115 provider checkpoint, journal and full-width owner validation

The current composed Python gate has **356 checks**: 253 preceding setup checks,
36 EP110 provider regressions, 9 checkpoint-store checks, 7 full-width provider
checks, 27 live checkpoint/journal/operator checks, 16 formal-runner checks
and eight existing provider integration checks. Linux delivery results are
recorded in the ZIP validation metadata. No Rust compilation/tests run in delivery.

Actual TLS, certificates, PKCE/mTLS, SQLite and files are used. The private-pipe
peer in Python simulates Rust. Full-width provider tests separately exercise actual
mTLS grant/observe/reserve/commit and separately authorized reconciliation, but do
not imply that live user setup now publishes its enrollment. Setup tests stop at
authenticated checkpoint and durable intent, with no provider mutation. Tests
cover stale generation, pending state, wrong role/epoch/root, reply nonce/tail,
changed inputs, expiry, alias-safe fixtures, exclusive install, root-operator reads bound to the selected installation owner, failed fsync,
journal replacement/replay and full-bit identity substitution.

The laptop gate selects **75 focused Rust tests** (7 new SU115 + 60 prior setup/
owner + 8 EP110 supervisor), builds release and runs **11 compiled CLI checks**
(7 setup + 4 provider). The new `--only-provider-checkpoint` formal refinement
passed **68 positive witnesses and 68/68 explicit hostile disproofs** in delivery.
Identities are `BitVec(256)`; separate bounded counters remain 64-bit. A 1024-bit
witness also guards against conflating arbitrary bitvector widths with machine words.
The gate tests models of trusted suppliers, not TLS/OS correctness or boot completion.
The subsequent laptop SU115 gate passed all 356 Python checks, 68/68 formal
witnesses, 75 focused Rust checks, the release build and 11 CLI checks. SU115 is
now included in the confirmed merge. The final HB117 full-suite result is above;
real SU116/HB117 enrollment and public boot acceptance subsequently passed
([accepted evidence](#hb117-live-accepted)).
[Runbook](../SETUP.md#provider-checkpoint) and
[remaining end-to-end acceptance](../SETUP.md#hosted-boot-critical-path).


<a id="guest-files-runtime-accepted"></a>
## GF130-R1 final guest-file runtime acceptance and merge (2026-12-08)

Source: `test-output-oanka110-guest-files-runtime-5.txt(2).zip` supplied in this
session and the developer's explicit tests-passed and merged-to-main reports.
This supersedes earlier GF130-R1 pending and repair checkpoints.

- Python/native checks: 102 passed (35 + 6 + 15 + 10 + 11 + 13 + 12).
- GF130 formal gate: 152 positive witnesses; 152/152 hostile assertions disproved.
- Focused GF130 Rust tests: 13 passed. FS129 regressions: 23 passed.
- Real-binary subprocess checks: three passed, including lifecycle/readback.
- Full release library suite: 2,304 passed, zero failed, 24 ignored.
- The separately selected ABI-2 service test was ignored, not executed.

The archive predates this acceptance report. Historical pending labels are not a
claim that the now-merged guest bridge is still untested. No production authority
integration, general directories or terminal service is inferred from this gate.

<a id="file-tools"></a>
## FT131 bounded cat/wc formal packet (2026-12-08)

Scope: [FILE_TOOLS.md](FILE_TOOLS.md). One supplied read-only file capability,
one bounded byte window, exact `cat` output and decimal LF/byte counts for `wc`.
Theories import GF130/FS129 and add no axioms or runtime code.

Delivery checks observed in this workspace:

- All 186 positive assertions passed; all 186 hostile assertions were explicitly
  disproved by Z3 using the available prebuilt Kleis 1.0.0 executable.
- Assertions were checked in temporary batches to accommodate the local evaluator.
  Completed checks were retained only for identical assertion text and unchanged
  core/imported definitions; changed witnesses were checked again. This is not a
  claim that the complete laptop wrapper was run here.
- Shared Python gate-runner tests: 37 passed, including FT131 selection,
  registration, exclusivity and rejection of unknown proof results.
- Shell syntax and formal-only argument handling checked.
- No Rust build, Rust tests or guest `cat`/`wc` implementation was run or added.

The separate laptop formal gate subsequently passed: the developer supplied
37 passing runner tests, 186 positive witnesses and 186/186 explicit disproofs.

Separate developer laptop gate:

```bash
bash scripts/check-anka110-file-tools.sh
```

The subsequent FT131-R1 implementation and focused laptop acceptance completed
the shared bounded helpers and real guest clients. Its runtime obligations cover empty/binary input,
multiple chunks, final short reads, explicit EOF, missing/revoked capabilities,
pointer-cell refusal, exact output and `wc` counts, output exhaustion and cleanup.
Exercise both supported compiler paths as separately reported evidence; do not
count ignored tests as executed. Keep installed identities, selections, provider
state, boot images and existing stores unchanged.


<a id="file-tools-runtime"></a>
## FT131-R1 guest cat/wc delivery

[Runtime packet](FILE_TOOLS_RUNTIME.md): two C entry points, one bounded shared
helper, and `guest-files-demo cat|wc` modes using READ|LOOKUP on the existing store.
The formal theory is unchanged from the accepted FT131 gate.

Observed here: eight native client behavior tests passed; six compiler test
methods passed, including compilation of both new tools and the two previous
file witnesses in protected and ABI-2 profiles. Native doubles do not establish
Fabric enforcement. No Rust build, Rust tests or real-binary subprocess checks
were run here. The focused Rust test covers exact binary output, empty/exact/
short/multiple chunks, missing/read-denied/revoked input, output exhaustion and
fresh runners. Subprocess tests also retain the previous lifecycle/read behavior.

The subsequent focused laptop gate passed; see [accepted FT131 results](#file-tools-runtime-accepted). Repeat with:

```bash
bash scripts/check-anka110-file-tools-runtime.sh --rust
```

This runs the protected Stage-3 guest path. ABI-2 runtime execution and a full
release library regression suite are not implied by the native compiler checks.


### FT131-R1 first laptop runtime run: test expectations corrected

The supplied `test-output-oanka110-file-tools-runtime.txt` reports eight native
behavior tests and six compiler test methods passing. The release test build
succeeded. Of the two selected FT131 Rust tests, the comprehensive
`guest_files_demo::file_tools_tests` test passed; `file_tools::tests` stopped on
its revoked-read assertion (actual exit 3, stale expected exit 4). The gate stopped
there, so GF130 regressions, binary build and subprocess checks were not reached.

The latter test now uses the current helper's documented codes: 3 for denied
read, 1 for failed open, and 4 for output exhaustion. Exact output assertions
remain unchanged. Its temporary-store prefix is also distinct from the other
FT131 test module, preventing collisions when the full suite runs in parallel.
No guest implementation or authority behavior changed. Rust tests were not rerun
in the delivery workspace. The subsequent laptop rerun passed; see below.


<a id="directories"></a>
## DR132 directory-tree formal packet

FT131's focused laptop runtime gate passed: 14 native/compiler checks, two FT131
Rust tests, 13 GF130 regressions, release binary build and five subprocess tests.
The developer confirmed merge to main. A new full-library run is not inferred.

[DR132 scope](DIRECTORIES.md): hierarchy, scoped lookup/create/metadata/enumeration,
atomic subtree moves, unlink/rmdir, competing name changes, uncertain publication,
restart fencing, retained snapshots and charged retirement. No new axioms.

Delivery verification: 197 positive assertions passed and all 197 hostile
assertions were explicitly disproved with the available prebuilt Kleis 1.0.0,
using exact-source batches. The 39 shared Python gate-runner tests passed; shell
syntax was checked. The complete laptop wrapper was not run here. No Rust build,
guest execution or runtime acceptance is claimed.

Laptop gate:

```bash
bash scripts/check-anka110-directories.sh
```

The finite model is not a directory implementation or a proof for arbitrary-depth
production trees. Runtime, serialization, parent-ledger composition, scheduling
and disk-format migration require their own refinement and laptop acceptance.


<a id="directories-runtime"></a>
## DR132-R1 directory runtime delivery

The developer supplied successful complete laptop DR132 formal output: 39 runner
tests, 197 positive witnesses and 197/197 explicit hostile disproofs. Formal
acceptance is complete. [Runtime implementation](DIRECTORIES_RUNTIME.md) now adds
bounded trees, protected guest operations, atomic moves, cycle rejection,
serialized contention, durable recovery, independent FS129 files and reclamation.

Delivery verification: 39 shared runner tests, two new directory compiler tests
and six existing guest-file compiler tests passed. Both protected compiler profiles
accepted the actual preprocessed directory guest and unchanged cat/wc. Shell syntax
and Python syntax checks passed. **No Rust build or Rust/runtime test was run.**
At that delivery checkpoint the 25 DR132 Rust tests, file regressions, build and
subprocess checks were supplied but not yet run. The complete focused laptop gate
subsequently passed; see [accepted results](#directories-runtime-accepted).

```bash
bash scripts/check-anka110-directories-runtime.sh --rust
```

No installed state is touched and no OF128/FS129 migration is performed. The new
namespace layout is provisioned only in a new explicit directory. Hosted-boot
production delegation and arbitrary-path shell integration are not claimed.


## DR132-R1 first laptop run: backend visibility repair

The supplied laptop log confirms all 47 Python/compiler checks passed (39 runner,
two directory compiler and six guest-file compiler tests). Rust compilation
stopped with eight E0624 diagnostics: the parent directory service and sibling
tests called `commit`, `object_path` and `finish_delete`, which were private to
the `backend` child module. No Rust tests, release binary or subprocess checks ran.

Those three helpers now use `pub(super)`, limiting access to the enclosing
directory module and its children. The new unused test import was removed.
No operation, authority, accounting, persistence or guest ABI behavior changed.
At that repair-delivery checkpoint Rust/runtime acceptance was still pending.
The subsequent complete laptop run passed; see
[accepted DR132 evidence](ACCEPTANCE.md#directories-runtime-accepted). To repeat:

```bash
bash scripts/check-anka110-directories-runtime.sh --rust
```


<a id="file-tools-runtime-accepted"></a>
## FT131-R1 focused laptop acceptance and merge

The supplied `test-output-anka110-file-tools-test-fix.txt.zip` confirms the repaired
focused gate passed: 14 native/compiler checks, two FT131 Rust tests, 13 GF130
regressions, a release binary build and five subprocess tests. The developer
confirmed merge to main. This supersedes the first-run revoked-read expectation
failure and delivery-only status above. It is not a new full-library run or
ABI-2 guest execution acceptance.

<a id="directories-runtime-accepted"></a>
## DR132-R1 complete focused laptop acceptance (2026-12-08)

Evidence: `test-output-anka110-fdirectories-runtime-1.txt.zip`, paired with
`Archive(20261209-025257).zip`. The log ends with
`DR132-R1 directory runtime checks passed.` This supersedes the initial E0624
visibility failure and the repair-delivery status above. The date here uses
America/Chicago; the archive name retains its supplied timestamp.

| Check | Observed result |
|---|---|
| Shared Python gate-runner tests | 39 passed |
| Directory compiler tests | 2 passed |
| Existing guest-file compiler tests | 6 passed |
| DR132 Rust tests | 25 passed, zero failed, zero ignored |
| GF130 Rust regressions | 13 passed, zero failed, zero ignored |
| FS129 Rust regressions | 23 passed, zero failed, zero ignored |
| FT131 Rust regressions | 2 passed, zero failed, zero ignored |
| Release binary build | Passed |
| Real-binary subprocess test methods | 3 passed |
| Full release library suite | Not run by this gate; filtered test counts are not passes |
| DR132 merge to main | Not confirmed in the supplied conversation/log |

The subprocess methods cover the actual protected guest tree lifecycle,
fresh-process cat/wc on the resolved nested file, corruption and second-owner
refusal, preservation of an existing single-file layout, and missing store/
authority/help behavior. The focused Rust suite includes cycles, opposing moves,
revision contention, recovery and retained snapshots. These are bounded reference
runtime tests, not hardware power-loss or multithreaded/SMP acceptance.

Both compiler profiles were checked through native adapters. Actual protected
guest execution uses the Stage-3 path; ABI-2 runtime execution is not inferred.
Production hosted-boot directory delegation, existing-store migration, arbitrary
path parsing, shell navigation and editor replacement remain separate work.
The DR132 formal gate was separately confirmed: 39 runner checks, 197 positive
witnesses and 197/197 explicit hostile disproofs. These overlapping results must
not be combined into a claimed new full-suite total.

<a id="division-remainder"></a>
## TC133 division/remainder formal delivery and laptop confirmation (2026-12-09)

[Contract and implementation handoff](DIVISION_REMAINDER.md),
[nano compiler gap list](NANO_COMPILER_TARGET.md#short-list-of-c-gaps).
The original formal packet changed only documentation, Kleis definitions/witnesses
and formal-gate wiring. Subsequent CPU/compiler implementation is recorded below.

| Delivery check | Observed result |
|---|---|
| Complete `check-anka110-division-remainder.sh` wrapper | Passed using the previously supplied Linux Kleis 1.0.0 executable and supplied stdlib |
| Shared Python gate-runner checks | 41 passed; new selector exact/exclusive, default registration once, incomplete/unknown/import/timeout rejection |
| Positive Kleis file | 225 witnesses passed |
| Hostile Kleis file | 225/225 explicitly disproved by Z3; no generic failure or unknown counted |
| Shell syntax and formal-only argument rejection | Checked |
| Rust build/tests, guest compiler/runtime implementation | Not run or changed |
| Laptop formal confirmation | Confirmed by supplied log: 41 tests, 225 positives and 225/225 hostile disproofs; merge not reported |

The arithmetic model uses 64-bit unsigned magnitudes to specify signed quotient
and remainder, guarded against zero divisor and MIN/-1 for both operators. It
reuses existing scalar and short-circuit definitions and adds no axioms. Concrete
full-width arithmetic witnesses and selected quantified guard/promotion laws do
not establish a universally verified lowering algorithm or parser/runtime refinement.

```bash
bash scripts/check-anka110-division-remainder.sh
```

No new full-library result, actual guest division execution or nano compilation
is implied by this formal delivery. Keep the current subtraction-based file-tool
formatter until implementation and runtime acceptance justify replacing it.


<a id="division-remainder-runtime"></a>
## TC133 CPU/compiler focused runtime acceptance passed (2026-12-09)

[Implementation and gate](DIVISION_REMAINDER_RUNTIME.md). Both compilers now emit
CPU `DIV`/`REM` directly. The accepted 225-pair language contract is unchanged;
a separate 127-pair contract covers the machine refinement.

| Check | Delivery and subsequent laptop evidence |
|---|---|
| Combined native/formal runtime wrapper without `--rust` | Passed: 142 Python/C checks; original 225 positive and 225 hostile witnesses; CPU 127 positive and 127 hostile witnesses |
| Emission and diagnostic execution | Both compiler outputs checked against an independent integer oracle on 589 boundary/random operand pairs per operator/profile, including fault pairs; exactly one arithmetic instruction and no helper loop |
| Actual source parsing, short-circuit, effects, capacity, type refusal | Passed native checks; protected parsing is not protected execution evidence |
| Native compiler self-source and frame checks | Passed; ABI-2 diagnostic image 681,736 bytes; Stage-3-produced ABI-2 has 73 functions, q47 127 locals (limit 128), maximum frame 580 locals |
| CPU register/flag/PC/kind preservation and encoding tests | Laptop passed 7 description tests, 12 ISA tests and the 6-test CPU filter; the latter repeats one ISA test, so these counts are not additive. |
| Real Stage-3 raw/protected and ABI-2 service execution | Shared p107 test passed (208.09s). After the first fixture repair, the complete TC133 ABI-2 test passed (143.06s), with both batches retaining the default owner limit and refunding all transient storage. |
| Final native file checks and GF130 dispatcher regressions | `test-output-division.txt.zip`: 7 native checks and 2 Rust tests passed, with no failures. |
| Final complete C5 regression | Passed in 246.67s: concurrent compiler jobs, TC123 link orders, TC124/TC125 cases and rejections, GF130 normal-exit control and three independent unbound-file faults; repeated execution, receipts and storage refunds checked. |
| TC126 explicit-profile retained suites | Passed in 99.51s; one service retained both language suites, with 182,185,984 retained owner bytes and zero transient usage. |
| Full release library regression and merge | Developer subsequently reported **2,339 passed, zero failed, 25 ignored, 513.04s**, then confirmed merge to main. This is separate evidence from the focused logs. |
| FPGA divider RTL | Not implemented or verified by this packet |

The real service test executes each valid/faulting case twice, verifies retained
receipts and temporary-storage refunds, and requires invalid sources to fail
before publication. CPU tests distinguish zero-divisor, overflow and tagged-operand
faults; the existing kernel maps architectural faults to `ProtectionFault` and
ordinary cleanup. The failed run is recorded in
`test-output-anka110-division-remainder-cpu-1.txt.zip`. The new test partitions the
independent programs into two default-profile service lifetimes; it retains every
case, repeat-execution and refund check. No CPU/compiler or production quota
change is part of the repair. The second log,
`test-output-anka110-division-remainder-cpu-2.txt.zip`, confirms that complete TC133
test passed. Its C5 continuation then failed before executing TC124 case 10,
whose owner still retained the completed C5/TC123 workload. The new fixture
finishes that realm before TC124 and checks cleanup at each later suite boundary.
The fourth supplied log, `test-output-anka110-division-remainder-cpu-4.txt.zip`,
confirms that lifetime repair: concurrency/TC123/TC124/TC125 passed. GF130 then
exposed a stale test expectation for an unbound file call. The existing runner
contract requires `ProtectionFault`; its dispatcher policy is unchanged. The
corrected test covers reference, I/O and result calls separately, twice each,
with a normal-exit control and existing receipt/refund checks. The final
`test-output-division.txt.zip` confirms seven native checks, both dispatcher tests,
complete C5 acceptance and TC126 passed. This closes focused TC133 runtime
acceptance across the supplied runs. The final source archive matches the tested
patch; subsequent edits record this evidence only. See the [final results](DIVISION_REMAINDER_RUNTIME.md#final-focused-laptop-acceptance).
The subsequent developer-reported full release suite passed **2,339 tests, zero failed, 25 ignored (513.04s)**, and merge to main is confirmed.
