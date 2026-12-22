# Anka64 next-session note: compiler, development shell and remote sessions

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

**Immediate handoff, 2026-12-17:** [checked addressing](CHECKED_ADDRESSING.md)
is implemented with 104/104 Kleis witnesses and 90 passing Python checks. The
[corrected laptop build and 129 focused tests](CHECKED_ADDRESSING_FOCUSED_ACCEPTANCE.md)
pass. The [full ordinary regression](CHECKED_ADDRESSING_ACCEPTANCE.md) also
passes: 2,476 passed, zero failed, 42 ignored in 2,789.68 seconds. Prepare the PR;
merge is not yet recorded. The preceding
[header guest continuation](DEPENDENCY_HEADERS_LAPTOP_ACCEPTANCE.md) passed in
498.57 seconds. After this correction, return to measured nano union/ctype/locale gaps.

> **TC135 acceptance, 2026-12-12:** the structures baseline is merged. The integration/current-request follow-up passed 157 native checks, 14 watchdog checks, 73 positive and 73 hostile integration witnesses, the full release library (2,400 passed, zero failed, 29 ignored), and all ten explicitly selected guest tests. The developer confirmed this follow-up merged into `main`. [Correction and verification](STRUCTURES_INTEGRATION_IMPLEMENTATION.md).

Recorded: 2026-12-06. Discussion seed for the next session, not an approved implementation specification.

## Current checkpoint, updated 2026-12-17

**Current continuation:** [TH141 limits and dependency headers](DEPENDENCY_HEADERS.md)
adds integer `limits.h` and pinned gettext/libcharset header generation. All
116 native checks and 235 positive/235 hostile Kleis witnesses pass. The [supplied laptop continuation](DEPENDENCY_HEADERS_LAPTOP_ACCEPTANCE.md)
now passes the build, exact fixed point and expanded probe through both profiles
in 498.57 seconds. The refreshed audit
exposes `ctype.h`, gettext's `union`, locale/stdio services and the unresolved
iconv multibyte-state choice. Nano still reaches `signal.h`; it remains priority.

**Earlier accepted implementation:** [TH141 target headers/configuration and `#line`](TARGET_HEADERS_RUNTIME.md).
The earlier 101 native checks and Stage-3 launches pass. The new laptop run
passes the Rust build, 37 focused tests, exact fixed point and ABI-2 continuation
in 478.52 seconds. [Evidence by run](TARGET_HEADERS_ACCEPTANCE.md) preserves the
separate scopes. Full ordinary regression now passes: 2,468 passed, zero failed,
42 ignored in 2,714.86 seconds. TH141 is merged by developer confirmation.
[Timing evidence](TARGET_HEADERS_REGRESSION_TIMING.md) identifies six
fixed-point constructions as 75.93% of suite elapsed and preserves the cold/mutation
controls required by any future setup reuse. That earlier dependency audit advanced regex/gettext to
`limits.h` and all sixteen nano units to `signal.h`. Remaining generated package
configuration and C/runtime gaps stay explicit.


**Current accepted follow-up:** [validated producer reuse](PRODUCER_REUSE_ACCEPTANCE.md)
passes its Rust build, five focused tests and the complete TC140 ABI-2 workload.
One prepared producer feeds 25 fresh, independently charged workload services;
two additional isolation realms also pass. The test took **441.46 seconds**,
versus the historical 3,547.45 seconds (8.04×). Keep
`target/producer-reuse-acceptance/20261216T213404Z-6i9zxnyt/`.
The fixed-point lineage now takes about 284 seconds and producer construction
128 seconds; profile those remaining costs next. The full library and separate
Stage-3 guest suites were not rerun for this follow-up.

TC139 and TC140 are merged by developer confirmation. [TC140 static storage/linkage](STATIC_STORAGE.md)
has passed 301 positive/301 hostile Kleis witnesses and 73 gate-runner checks;
[implementation across both compiler and loader paths](STATIC_STORAGE_RUNTIME.md)
has passing native diagnostics, exact fixed point and ABI-2 service acceptance.
The earlier ordinary suite reported 2,453 passes, six failures and 40 ignored
tests. All six failures now pass the [eight focused checks](STATIC_STORAGE_REGRESSION_ACCEPTANCE.md).
ABI-2 and the full sweep were not repeated. The dedicated Stage-3 suite now passes
in 288.34 seconds; [final acceptance](STATIC_STORAGE_ACCEPTANCE.md) records both
guest paths. The developer confirmed the TC140 merge on 2026-12-16. No new test
run is implied by this documentation update.
The [third-party library plan](THIRD_PARTY_LIBRARIES.md) records version pinning,
Anka port revisions and AnkaCC builds of the full selected dependency closure.

TC134 strings, TC135 structures and its integration, PP136 preprocessing, and
TC137 types/integers/source-policy support are accepted and merged. The
[current audit](STATUS_AUDIT_2026-12-13.md) records the inspected main revision
and distinguishes historical failures from remaining work. TC137's dedicated
guests passed; its six full-sweep failures passed separate focused reruns.
This is not a claim of a new single-run full-suite pass.

The pinned nano baseline and partial target configuration are present. The
[TC140 audit](STATIC_STORAGE_NANO_AUDIT.md) accepts 39/45 paired probes; all 16
complete editor units still stop at missing `regex.h`, after the real partial
`dirent.h`. TC139 arrays/public records and protected path/directory streams
passed both guest suites; its corrected P107 passed separately in 510.11 s.
[Acceptance by run](NANO_ADAPTERS_ACCEPTANCE.md) preserves the evidence without
claiming a new full-library sweep. Continue the pinned target dependencies after the accepted TC140 merge. Truncation, atomic append and replacement rename
remain separate backend gaps; the full nano build is still open.

**Sequencing decision, 2026-12-12:** continue native C, library, ISA and fabric
work toward a running nano 9.3 with protected open/edit/save/reopen acceptance.
The [2026-12-18 clarification](SELF_HOSTING_OPTIONS.md) retains two future routes:
AnkaCC-rooted GCC and a host-built LLVM/Clang cross-compiler followed by a native
port. Neither is selected or implemented. Feasibility planning may proceed now;
compiler-port implementation follows nano. [LLVM future work](LLVM_FUTURE_WORK.md)
retains the candidate integration questions without selecting a target ABI.

**RTL future work, 2026-12-14:** [the recorded bring-up plan](RTL_FUTURE_WORK.md)
starts with clock-level Kleis contracts and a small fabric prototype before a
native core. It preserves the existing hardware deferral; this documentation
does not start RTL implementation or change the active nano priority.

**Host acceleration discussion, 2026-12-16:** [the JIT/QEMU plan](HOST_EXECUTION_ACCELERATION.md)
records the comparison and corrections to the supplied ARM64 sketch. Validated
producer reuse has reduced 25 builds to one with passing isolation checks and
measured runtime. Refresh profiling around the remaining construction costs.
An integrated Rust JIT is a provisional option, not an implemented engine or
promised speedup. Preserve
the Rust reference, Kleis obligations, exact fixed-point output and fresh authority;
keep host durations distinct from RTL timing. This work may help pre-nano test
throughput while guest compiler optimization and LLVM remain post-nano.

## Historical TC138 checkpoint: superseded by TC139 and TC140 above

[TC138 implementation](CONTROL_FLOW_RUNTIME.md) passed both dedicated guest paths
and the exact fixed point. The earlier library sweep recorded 2,428 passes, one
P107 failure and 36 ignored; the corrected P107 now passes separately in 456.64 s.
[Final acceptance](CONTROL_FLOW_ACCEPTANCE.md) closes that reported regression.
Commit and PR preparation are next; no TC138 merge is asserted here. The accepted
formal result remains 261 positive/261 hostile witnesses and 65 gate tests.
The historical 26/45 paired nano audit has not yet been regenerated.

Use [the concrete gap list](NANO_GAPS.md) and
[milestone roadmap](NANO_MILESTONE_ROADMAP.md). Refresh the audit, then advance
real target headers and remaining declarations, protected global/static storage,
call/variadic transport and runtime/browser-terminal integration. Advance the
existing per-unit baseline after each relevant change; reuse the accepted
preprocessing, types and control-flow implementations.

Record compiler stages and profiles separately, keep full upstream functionality
visible, extract regressions from real source, and audit selected resource limits
through every producer/consumer before implementation. Completion means guest-built
nano can open, edit, save, close and reopen exact contents through delegated
file/directory authority. Existing file saving is reused. No monitor/GPU rendering
prerequisite or LLVM implementation is introduced.

The following discussion is the retained original planning context.

## Direction to elaborate next session

Coordinate compiler enhancements with a more useful development shell. As guest C becomes capable enough for larger userspace programs, use those programs and the shell workflow to drive language and library requirements. Consider a familiar Bash/Zsh-like experience and, eventually, remote access through SSH.

The proposed next compiler priority is connecting the existing foundational Kleis contracts to a concrete C data model and protected value-copy implementation: integer widths/conversions, object layout, aggregate assignment and preservation or exclusion of protected pointer metadata. Protection remains mandatory; incompatibilities with standard C should be explicit and may call for protected library alternatives informed by Rust library patterns.

## Proposed sequence, subject to further discussion

1. Concrete data model and protected copying.
2. Small protected text, argument, formatting and collection libraries.
3. Durable shell workflow: select/edit source bundles, build, link, run, inspect diagnostics/results, preserve named revisions and explicitly retire artifacts.
4. Streams, pipelines, cancellation and job control with explicit ownership and resource accounting.
5. Local and remote session contracts.
6. SSH integration after transport, authentication and session authority boundaries are defined.

The existing development shell can improve alongside the guest compiler. A shell need not itself be written in C. A familiar shell language and an unchanged port of Bash or Zsh are separate goals; no port or compatibility layer has been selected.

## Questions to carry forward

- What executable identity, execution authority and resource profile does a shell command receive?
- Which capabilities authorize redirection and durable writes?
- How do pipeline buffering, backpressure, cancellation and failure propagation work?
- Who owns background jobs, retained artifacts and their allowances?
- What authority can scripts receive or delegate?
- Which terminal and process facilities are needed for the desired interactive experience?
- How do SSH transport/authentication map to an authorized Anka session?
- What happens to running jobs on disconnect, reconnect, expiry or revocation?

An SSH login must not implicitly grant enrollment, boot or unrestricted artifact authority. Keycloak administration remains an external operator prerequisite, not a boot action. Preserve existing identities, provider journals and installed selections.

## Candidate milestone

Open a development session, edit a small program, build and run it, disconnect, then return to the preserved project without weakening Anka's protection model.

## Working agreement

At the original December 6 discussion, implementation was deferred to a later session. Continue Kleis-first development, changed-files ZIP delivery and laptop-run Rust compilation/tests. Treat this note as a discussion starting point, not a commitment to every proposed feature or ordering.

## Follow-up checkpoint, 2026-12-07

The next-session discussion has now advanced to ordinary files. OF128 Kleis
contracts passed, and OF128-R1's host-side Rust service passed laptop acceptance:
create/write/close/reopen/read, a fresh-process read, focused regressions and the
full release suite (2,268 passed, zero failed, 24 ignored). OF128 merge to main is confirmed by the developer. See [ordinary-file scope and remaining work](ORDINARY_FILES.md).

At that OF128 checkpoint, guest C bindings, unlink and published-version reclamation
were still open; GF130, DR132 and FS129 now implement them respectively. Production
trust-anchor integration, explicit truncation and shell workflows remain open. R1's explicit
lab authority is not production login. Remote access must authenticate through the
configured trust anchor; accepting an independent SSH key must not establish Anka
identity. A Zanzibar-style policy provider could complement this architecture,
but does not replace protected handles, Fabric checks or trust-anchor login.

The original proposed sequence above remains a discussion seed, not a fixed
implementation order; the accepted ordinary-file work is the current checkpoint.

## Current ordinary-file priorities, 2026-12-07

The [ordinary-file roadmap](ORDINARY_FILES_ROADMAP.md) supersedes the earlier
proposed ordering for this part of the project. [FS129](FILE_SNAPSHOTS.md) now
supplies the bounded process/executor-aware concurrency and lifetime contracts,
with laptop formal checks passed. The [FS129-R1 local service](FILE_SNAPSHOTS_RUNTIME.md)
has passed laptop runtime acceptance. [GF130](GUEST_FILE_INTERFACE.md) now
formalizes the guest interface and has passed the laptop formal gate.
[GF130-R1](GUEST_FILE_RUNTIME.md) now delivers the minimal C bindings and real
guest lifecycle, now laptop accepted and merged by developer confirmation.
[FT131](FILE_TOOLS.md) is laptop formally accepted.
[FT131-R1](FILE_TOOLS_RUNTIME.md) now supplies guest `cat`/`wc` using supplied file
capabilities; focused laptop runtime acceptance passed and FT131 is merged. DR132
directory runtime acceptance also passed. Shell navigation, broader tools and
redirection remain open. Literal-search
`grep`, `head` and `tail` follow as bounded clients; `tail -f` needs additional
change-observation contracts.

File following needs explicit append/truncate/replacement semantics; thread
sharing needs cursor, delegation and in-flight buffer rules. Neither threads nor
remote storage are prerequisites for the first tools. Efficient page storage,
database transactions and remote sessions remain later distinct milestones.

## Future browser console — discussion recorded, analysis deferred

Engin proposed a browser-based terminal as a development path after ordinary
files and general directories. A browser could render the console without
requiring monitor/GPU drivers inside Anka64. This is a planning note only:
no implementation, transport selection, frontend selection or security acceptance
is authorized by this entry. Further analysis is deferred to a later session.
The current file-binding tests and immediate file/tool/directory sequence continue.

Candidate browser frontends include xterm.js, wterm and hterm. They supply terminal
presentation; Anka64 still needs an authorized session service, guest process I/O
and explicit terminal behavior. The existing bounded HTTP application is a
foundation, not an already implemented interactive console. HTTPS/WebSocket and
HTTP streaming with separate input requests are transport candidates to evaluate,
not selected designs. Asset hosting and any host-side development bridge also
remain undecided.

Preserve these design requirements during later analysis:

- Login must use the configured trust anchor. A browser connection or independent
  SSH key must not establish Anka identity or unrestricted authority.
- A session must bind the authenticated principal, installation and fresh session
  incarnation to an explicitly authorized guest process and selected capabilities.
  Viewing output and controlling input need deliberate permission rules.
- Browser-visible session references must not serialize or mint protected guest
  pointers. File/directory operations remain subject to Anka64 capability checks.
- Define bounded input/output queues, ordering, flow control, replay handling,
  disconnect/reconnect, expiry, revocation, child lifetime and cleanup. Reconnection
  must not silently replay commands or revive grants.
- Treat terminal output as untrusted. Review escape sequences, clipboard and link
  behavior, origin isolation, cross-site requests, frontend dependencies and the
  separation of guest-writable files from executable terminal-page assets.
- Protected guest memory does not protect against a compromised browser issuing
  commands within a legitimately delegated session. Record that trust boundary.

When this work is scheduled, start with Kleis session/authority/lifetime contracts,
then consider a local guest console service and an authenticated browser frontend.
Richer terminal editing, resize/cancellation and job control follow explicit
semantics. Browser access and future SSH should share the session authority model;
no Bash/Zsh port, Unix PTY compatibility or remote-file protocol is selected.

References for that later review:
[xterm.js](https://github.com/xtermjs/xterm.js),
[its security guidance](https://xtermjs.org/docs/guides/security/),
[flow control](https://xtermjs.org/docs/guides/flowcontrol/), and
[wterm](https://github.com/vercel-labs/wterm).

## DR132-R1 current handoff

The directory Kleis gate passed on the laptop. [Runtime implementation](DIRECTORIES_RUNTIME.md)
now includes protected guest tree operations, cycle/contention checks, durable
namespace recovery and named FS129 files. The complete focused directory runtime
gate passed on the laptop; see [evidence](ACCEPTANCE.md#directories-runtime-accepted). The existing HTTP-terminal proposal
remains the session/UI direction. This packet adds no terminal/rendering subsystem.
Nano 9.3 is the compiler target. TC133 now implements division/remainder using
checked CPU instructions in both compiler paths. Laptop formal/native, ISA/CPU,
Stage-3 and TC133 ABI-2 checks passed. The final continuation passed both GF130
dispatcher tests, complete C5/TC123/TC124/TC125/GF130 and TC126 storage acceptance.
[Focused runtime acceptance is complete](DIVISION_REMAINDER_RUNTIME.md#final-focused-laptop-acceptance).
The subsequent full release suite passed 2,339/0/25 in 513.04s and merge to main
is confirmed. [TC134 strings](STRINGS.md) is one integrated PR. Its foundation
113/113 checks are laptop confirmed. The [literal/library contracts](STRINGS_SEMANTICS.md)
now cover decoding/lowering and 28 named functions; all 536 positive / 536 hostile
checks passed and were confirmed on the laptop. The combined
[compiler/library implementation](STRINGS_RUNTIME.md) and native checks are now
supplied. Both focused guest suites are now accepted: ABI-2 in the fifth run,
then all 18 Stage-3 cases twice, with 23 small Rust checks and 14 watchdog tests.
The repeated-byte-write slowdown was resolved by selecting the existing bounded
application runner. The sixth run repeats both guest suites successfully; the
seventh accepts the direct compiler's configurable registry repair and completes
P107, C5, TC133 and TC126. The eighth run passes the full release suite:
2,364 passed, zero failed, 27 ignored, 586.26s. TC134 is accepted and merged into `main` through
[PR #80](https://github.com/engingithub/anka/pull/80), confirmed on 2026-12-12.
For the next compiler feature, inspect existing implementation and resource profiles
before adding code; do not assume a documented language gap starts from zero.
[The acceptance ledger](STRINGS_RUNTIME.md#eighth-laptop-run-full-release-suite-accepted)
keeps the evidence and repeat commands. Continue toward
[nano's actual calls](NANO_STRING_INVENTORY.md). Preserve [the existing tests and CPU review](STRINGS_CPU_REVIEW.md)
and the [Apple-first rule](../DESIGN_NOTES.md#apple-first-operation-review).
The HTTP-terminal direction is unchanged.
