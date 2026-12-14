# Documentation status audit — 2026-12-06

**Historical audit:** findings and test counts below describe that dated
revision. The [2026-12-13 audit](STATUS_AUDIT_2026-12-13.md) supersedes its current-work
labels after TC134–TC137 and PP136 acceptance and merge. Historical evidence is
retained; an old “pending” label is not a present implementation claim.

**Historical audit, with later follow-ups.** The current complete review is
[STATUS_AUDIT_2026-12-08.md](STATUS_AUDIT_2026-12-08.md). Counts and findings below
refer to their named checkpoints; current file/directory acceptance is recorded
in [ACCEPTANCE.md](ACCEPTANCE.md#directories-runtime-accepted).


The supplied merged-TC125 baseline contains 25 documentation files, including
14 `README.md` files. All were searched case-insensitively for `pending` and
`unimplemented`; surrounding status statements and nearby `await`/`untested`
claims were reviewed. Substrings such as “appending” are not unfinished work.
This audit and the storage-profile guide are new documents in the TC126 delivery.

The evidence is the supplied source, laptop logs and explicit developer merge
confirmations. No Rust builds, live boot, Keycloak action or restore drill
were performed during documentation preparation. The subsequently supplied
TC126 laptop log establishes its build, focused/real-service and full-suite
acceptance (2,250/0/23); it closes the earlier TC126 pending-acceptance row.
Merge to main is confirmed by the developer.

The TC127 follow-up reviewed the current TC-6 and TC126 merge-status references
throughout the Markdown documents, including directory READMEs. TC126 is merged;
TC127 has passed formal/native and laptop Rust acceptance; merge to main is confirmed by the developer. Historical test counts
retain their original scope.

## Corrections

| Documents | Current interpretation / update |
|---|---|
| Root `README.md`, `ARCHITECTURE.md`, `DESIGN_NOTES.md` | TC125 is accepted and merged. Repaired C5 passed in 112.94s; full release suite passed 2,236/0/22 in 290.08s. TC126 storage profiles have now passed laptop Rust acceptance; merge to main is confirmed by the developer. |
| `docs/ACCEPTANCE.md` | Current TC125 table records the successful rerun and merge. The initial owner-limit failure remains a historical diagnostic record. TC126 has a separate delivery/acceptance table. |
| `docs/C_COMPILER_CONVERGENCE.md`, `userspace/README.md`, `userspace/system/compiler/README.md` | Unary minus is accepted; storage configuration is implemented, not merely the next proposed task. TC127 now implements scalar TC-6 comparisons, with laptop Rust acceptance passed; merge to main is confirmed by the developer. Broader stack/frame/local configuration remains open. |
| `KEYCLOAK_DEPLOYMENT.md` | Removed the stale claim that actual public enrollment/boot remained untested after the lab upgrade. Subsequent SU116/HB117 passed; instance-02 must not be enrolled again. |
| Historical architecture/design sections | Marked old pointer-ABI, local-frame initialization, AR110 launch/restart and TC124 diagnostic/merge claims as superseded by their later accepted refinements. Distinguished reference hosted boot from production registration and native boot. |
| `PERFORMANCE.md` | Functional HB117 acceptance has passed; connected-boot profiling still lacks new measurements. Functional test duration is not boot latency. |
| `userspace/bin/README.md` | Added the explicit storage-profile entry point and its validation boundary. Probe descriptions, raw entry/CALL-to-main distinction and installed images remain unchanged. |

## Open work that remains open

| Item | Why its pending/unimplemented status remains |
|---|---|
| OF128 ordinary-file runtime and guest C API | Formal checks passed on the laptop. R1 supplies a host Rust backend and lifecycle witness, with laptop Rust acceptance passed and merge to main confirmed by the developer. GF130-R1 subsequently adds the accepted and merged guest binding; FS129-R1 adds safe version reclamation. DR132 now implements namespace unlink/rmdir with runtime acceptance. Truncation remains open. |
| Complete C data model, standard library and ISO convergence | Scalar comparisons do not close these language/library gaps. Protected-data restrictions remain mandatory; pointer ordering is still unsupported. |
| Coherent stack, call-depth, live-local and bootstrap-local profiles | TC126 only configures accounted storage. Trace/registry settings already exist but do not configure every resource. |
| Explicit retained-artifact retirement and durable build-cache lifecycle | Larger ceilings are finite. TC126 does not evict receipts or add a retirement policy. |
| Separate EP110 three-holder existing-Keycloak/compiled-Rust acceptance | SU116/HB117 is a different accepted composition, not evidence that this named gate ran. |
| Production provider registration, independent rollback/epoch retention and deployment recovery | Hosted reference SQLite/mTLS acceptance does not establish production registration or resistance to whole-host rollback. |
| Full PostgreSQL/Keycloak restore drill | Backup completion and file-integrity verification passed; restoration has not been demonstrated. |
| Binary distribution/managed service packaging, native/FPGA boot, threads/SMP, production file/directory delegation and remote ordinary-file TLS storage | These remain separately scoped implementation/validation work, not consequences of the bounded hosted acceptance. |
| Profiling templates and unmeasured results | Template placeholders are intentional; no measurements were fabricated. |

## Reviewed text retained without changing its meaning

`pending` also names real protocol states: outstanding interrupts, in-flight
requests, pending reservations, unfinished durable journals and queued cleanup.
These are still valid states of implemented systems. Removing the word would
misdescribe their behavior. Quoted original terminal output and stable historical
anchors retain their original text; surrounding notes identify later acceptance.

The following existing documents were reviewed and retain accurate scoped
limitations: `ENROLLMENT_PROVIDER.md`, `INSTALLATION_ENROLLMENT.md`, `SETUP.md`,
`docs/assessments/ANKA64_BOOT_ASSESSMENT_2026-12-05.md`,
`scripts/boot/README.md`, `scripts/enrollment_provider/README.md`,
`scripts/keycloak/README.md`, `scripts/setup/README.md`,
`scripts/profiling/RESULTS_TEMPLATE.md`, `userspace/lib/README.md`,
`userspace/etc/README.md`, `userspace/include/anka/README.md`,
`userspace/system/README.md`, `userspace/system/services/README.md` and
`userspace/system/services/net/README.md`. Their older evidence counts remain tied
to their named revision; they are not overwritten with the latest compiler count.

The accepted hosted run deliberately revoked boot permission. Its selected
executables, instance-02 enrollment/provider/issuer/Keycloak state, retired
selections and failed/successful run journals remain preserved. Documentation
changes do not authorize another enrollment, an uncertain retry or an installed
runtime replacement. Keycloak administration remains an external operator task.

## 2026-12-07 follow-up

TC127 is now merged by developer confirmation. [OF128](ORDINARY_FILES.md) adds
ordinary-file Kleis contracts and a durable compiler-output reuse/gap review.
Its 177 positive and 177 hostile checks passed, along with 31 gate-runner checks
and selected existing-contract regressions; the developer confirmed the formal
gate passed on the laptop. OF128-R1 now supplies a host Rust backend and separate-process
lifecycle witness, with laptop Rust acceptance passed and merge to main confirmed by the developer. At that OF128 checkpoint guest C file APIs were not implemented; GF130-R1 now
supplies them with acceptance and merge confirmed. Shell file workflows and
trust-anchor-authenticated remote sessions remain open.

## Ordinary-file planning update, 2026-12-07

OF128-R1 is laptop accepted and merged by developer confirmation. The
[priority roadmap](ORDINARY_FILES_ROADMAP.md) records newly discussed work:
multiple handles, snapshot readers, serialized writers, pins/reclamation, guest C
helpers/tools, thread-aware I/O lifetimes, append/follow, scaling and transactions.
Priority 0 now has the [FS129 formal packet](FILE_SNAPSHOTS.md): delivery Kleis
checks passed on the laptop. [Priority 1, FS129-R1](FILE_SNAPSHOTS_RUNTIME.md), now
has a laptop-accepted local Rust multi-handle implementation: 23 FS129, 18 OF128,
16 D110 and four subprocess checks; the full release library suite passed
2,291/0/24. [GF130](GUEST_FILE_INTERFACE.md) now supplies priority 2
contracts with laptop formal acceptance confirmed. [GF130-R1](GUEST_FILE_RUNTIME.md)
now delivers the accepted and merged minimal guest runtime API and lifecycle.
FT131 cat/wc are accepted and merged; DR132 directory runtime acceptance passed.
Shell navigation/redirection remain open. Thread runtime, ordinary-file network protocol
and database acceptance are not claimed. Historical pending entries
above retain their checkpoint scope.
