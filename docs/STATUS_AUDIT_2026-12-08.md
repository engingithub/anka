# Documentation status audit — 2026-12-08

**Historical audit:** findings and test counts below describe that dated
revision. The [2026-12-13 audit](STATUS_AUDIT_2026-12-13.md) supersedes its current-work
labels after TC134–TC137 and PP136 acceptance and merge. Historical evidence is
retained; an old “pending” label is not a present implementation claim.

Reviewed all **39 Markdown documents** in `Archive(20261209-025257).zip`.
The initial case-insensitive whole-word search found **324 matching lines** for
`pending` or `unimplemented`. The review also checked nearby claims such as
“next”, “not implemented”, “no guest API” and “directories first”, against the
source, acceptance scripts and supplied laptop results. Date: America/Chicago.
This is a status/documentation audit, not an exhaustive proof of every design claim.

## Completed work that had stale labels

| Previous claim | Current evidence and corrected boundary |
|---|---|
| Protected guest file API still pending; concrete handle ABI still to be designed | GF130-R1 implements opaque protected carriers and the C interface. Final laptop acceptance and merge are confirmed; its historical full suite was 2,304 passed / zero failed / 24 ignored. [Evidence](ACCEPTANCE.md#guest-files-runtime-accepted). |
| cat/wc runtime pending | FT131 focused acceptance passed: 14 native/compiler checks, 2 FT131 Rust tests, 13 GF130 regressions, release build and 5 subprocess tests. Merge confirmed. [Evidence](ACCEPTANCE.md#file-tools-runtime-accepted). |
| Directory implementation/acceptance is next | DR132 formal 197 positive / 197 hostile and the complete focused runtime gate passed. The runtime log records 47 Python/compiler checks, 25 DR132 Rust tests, 13 GF130, 23 FS129, 2 FT131, release build and 3 subprocess methods. [Evidence](ACCEPTANCE.md#directories-runtime-accepted). |
| Unlink, named files and directory trees missing | DR132 implements bounded capability-relative trees, lookup/create/stat/enumeration, atomic no-replace subtree moves, cycle prevention and unlink/rmdir. Old single-file layouts are not migrated. |
| Published-version reclamation missing everywhere | The original OF128 backend retains that limitation. FS129 implements version reclamation; DR132 composes FS129 and adds charged whole-object retirement. |
| All six original TC language tasks open; hosted live acceptance not reported | Those were historical delivery claims. The original six TC items and SU116/HB117 later passed and were merged; the records now state the checkpoint boundary explicitly. |

DR132 evidence comes from `test-output-anka110-fdirectories-runtime-1.txt.zip`;
FT131 evidence comes from `test-output-anka110-file-tools-test-fix.txt.zip` and the
developer's merge confirmation. A focused gate is not a full-library run, filtered
tests are not passes, and overlapping runs are not additive. **No new full-library
pass or DR132 merge is established by the supplied directory log.**

## Implementation cross-checks

- [Directory custodian](../src/anka64/authority_persistence/ordinary_file/directories.rs):
  Create/Rename/Unlink/Rmdir, expected-revision checks, ancestry and candidate-tree
  validation, bounded scans, FS129 file operations and pin-aware reclamation.
  [Codec](../src/anka64/authority_persistence/ordinary_file/directories/codec.rs) and
  [backend](../src/anka64/authority_persistence/ordinary_file/directories/backend.rs)
  supply durable namespace validation/recovery.
- [Guest bridge](../src/anka64/os/guest_directories.rs) and
  [C header](../userspace/include/anka/directory.h): protected directory operations;
  [guest lifecycle](../userspace/bin/directory_lifecycle.c) exercises the interface.
- [Snapshot custodian](../src/anka64/authority_persistence/ordinary_file/snapshots.rs),
  [guest-file bridge](../src/anka64/os/guest_files.rs),
  [cat](../userspace/bin/cat.c), [wc](../userspace/bin/wc.c) and
  [bounded helper](../userspace/include/anka/file_tools.h) substantiate the earlier
  completed file/tool milestones.
- [Directory subprocess acceptance](../scripts/test_anka110_directories_runtime.py)
  checks real guest execution, fresh-process cat/wc, owner exclusion/corruption,
  missing store/authority and preservation of an existing single-file layout.
- [Provider acceptance](../scripts/enrollment_provider/acceptance.py) explicitly
  reports `independent_retention=False` and `production_registered=False`.
  [Backup helper](../scripts/setup/backup_keycloak.py) records
  `restore_drill_passed=False`; hash/dump-structure verification is not a restore.

## Work still open or not yet evidenced

| Work | Why it remains open |
|---|---|
| C division/remainder, C string literals, local struct objects and global objects in the audited Stage-3/ABI-2 profiles | At this audit checkpoint, five minimal programs were rejected in each profile's native adapter. This did not audit or negate the earlier Phase 7 literal implementation/tests. [String scope clarification](STRINGS_CPU_REVIEW.md); subsequent [TC133 implementation and acceptance status](DIVISION_REMAINDER_RUNTIME.md). These ordinary compiler gaps are not established protection conflicts. |
| Nano 9.3 compilation, broader C data model and libc | Directory acceptance removes the first prerequisite; it does not compile nano or provide its preprocessing, aggregate/global/callback, formatting and library dependencies. [Target](NANO_COMPILER_TARGET.md), [C roadmap](C_COMPILER_CONVERGENCE.md). |
| Explicit truncation, atomic editor save replacement, atomic append and bounded follow/change observation | Existing write/sync already save file data. DR132 rename is no-replace; it does not implement replacement of an existing destination. These additional semantics remain distinct. |
| General paths, shell navigation/redirection, broader tools and browser/HTTP terminal | Component-relative directory calls and supplied-capability tools exist. A session UI, shell workflow and the previously proposed terminal are not implemented by those calls. GPU rendering is not a prerequisite. |
| Production file/directory delegation and multiple guest clients | Current acceptance uses explicit synthetic lab authority. Serialized reference-service contention tests are not a production authority adapter or a thread/SMP scheduler. |
| Existing-store migration | DR132 intentionally provisions a separate namespace layout; acceptance verifies existing single-file layouts are preserved, not converted. |
| Page/extent scaling, database transactions and remote ordinary-file protocol | Snapshot publication and one namespace mutation do not establish multi-file transactions, measured storage scaling or distributed consistency. |
| Coherent stack/call-depth/local resource profiles and artifact retirement/build-cache lifecycle | TC126 configures accounted storage; it does not close every execution-resource or retained-artifact lifecycle requirement. |
| Separate EP110 three-holder existing-Keycloak/compiled-Rust gate | No passing evidence for this named gate was supplied; accepted SU116/HB117 is a different composition. |
| Production provider registration, independent rollback/epoch retention and deployment recovery | The reference provider explicitly does not claim these properties. Hosted boot acceptance remains valid within its recorded trust assumptions. |
| Full PostgreSQL/Keycloak restore drill | Backup completion and file-integrity checks passed; restoration was not demonstrated. |
| Binary/service distribution, native/FPGA boot and threads/SMP | These are separate implementation/acceptance boundaries, not implied by hosted process restart. |
| Unmeasured profiling | Historical timings retain their original scope. No performance figures are inferred from functional test duration or filled into templates. |

The native compiler probes were:

| Probe | Protected profile result | ABI-2 result |
|---|---:|---:|
| `int main(){int a=9;int b=2;return a/b;}` | Rejected (1) | Rejected (1) |
| `int main(){int a=9;int b=2;return a%b;}` | Rejected (1) | Rejected (1) |
| `int main(){char *p="x";return p[0];}` | Rejected (1) | Rejected (1) |
| `struct S{int x;};int main(){struct S s;s.x=1;return s.x;}` | Rejected (9) | Rejected (9) |
| `int global=1;int main(){return global;}` | Rejected (14) | Rejected (14) |

A declaration-only control, `struct S{int x;};int main(){return 0;}`, was accepted
in both profiles. Declaring the local object without member access was rejected
with code 9 in both. The observed gap is local struct-object support; this does
not justify saying all struct syntax is absent.

These use the existing native adapters in
[test_anka110_subscript.py](../scripts/test_anka110_subscript.py). Diagnostic codes
are observations, not new language contracts. Native adapters do not establish
Fabric execution. No Rust build/test or Kleis gate was rerun for this docs-only
update; runtime results above are from the supplied laptop logs.

## Why some keyword matches remain

`pending` legitimately describes interrupt delivery, admitted I/O, uncommitted
journals, reservations, asynchronous cleanup and uncertain outcomes. Removing those
states would change the documented protocol. Historical failures and their test
counts remain, with later acceptance identified; stable anchors retain their names.
Profiling templates intentionally leave results pending until measurements exist.

No source, tests, configuration, installed selections, identities, journals or
boot permissions were changed. The accepted hosted run's revocation remains an
operational fact; documentation changes do not authorize another live operation.

## Complete document inventory

Counts below are matching **lines in the input archive**, before editing; a line
containing both keywords counts once. Files with zero hits were also reviewed.

| Document | Keyword lines | Review disposition |
|---|---:|---|
| [ARCHITECTURE.md](../ARCHITECTURE.md) | 27 | Updated current GF130/FT131/DR132 status; preserved interrupt, reservation and historical states. |
| [DESIGN_NOTES.md](../DESIGN_NOTES.md) | 157 | Updated current summary and late repair checkpoints; retained dated decisions and protocol states. |
| [ENROLLMENT_PROVIDER.md](../ENROLLMENT_PROVIDER.md) | 8 | Retained separate three-holder gate, production/independent-retention gaps and pending protocol states. |
| [INSTALLATION_ENROLLMENT.md](../INSTALLATION_ENROLLMENT.md) | 5 | Retained production enrollment/deployment limitations; hosted SU116/HB117 acceptance is already distinguished. |
| [KEYCLOAK_DEPLOYMENT.md](../KEYCLOAK_DEPLOYMENT.md) | 0 | Retained accepted deployment evidence and incomplete full restore drill; no new administration performed. |
| [PERFORMANCE.md](../PERFORMANCE.md) | 3 | Retained actual measurements, unmeasured profiling and separate production/three-holder gaps. |
| [README.md](../README.md) | 2 | Updated directory acceptance, file-tool status, next work and audit entry point. |
| [SETUP.md](../SETUP.md) | 15 | Retained accepted hosted runbook, packaging/native gaps, recovery boundaries and pending markers. |
| [docs/ACCEPTANCE.md](ACCEPTANCE.md) | 38 | Updated current statuses and historical qualifiers; added explicit FT131 and DR132 accepted evidence anchors. |
| [docs/Anka64-next-session-compiler-shell-ssh.md](Anka64-next-session-compiler-shell-ssh.md) | 1 | Updated file/directory prerequisites; preserved deferred HTTP-terminal proposal and shell/session work. |
| [docs/COMPILER_STORAGE_PROFILES.md](COMPILER_STORAGE_PROFILES.md) | 0 | Retained accepted TC126 bounds; storage budgets do not configure every stack/local resource. |
| [docs/C_COMPILER_CONVERGENCE.md](C_COMPILER_CONVERGENCE.md) | 2 | Corrected obsolete guest-API and runtime gaps; retained broader C and library gaps. |
| [docs/DIRECTORIES.md](DIRECTORIES.md) | 2 | Linked accepted runtime; retained finite formal-model scope and separate migration obligations. |
| [docs/DIRECTORIES_RUNTIME.md](DIRECTORIES_RUNTIME.md) | 1 | Recorded passing laptop gate; retained first-run failure as history and current limits. |
| [docs/FILE_SNAPSHOTS.md](FILE_SNAPSHOTS.md) | 3 | Corrected GF130 acceptance; retained deletion-pending accounting and formal-model bounds. |
| [docs/FILE_SNAPSHOTS_RUNTIME.md](FILE_SNAPSHOTS_RUNTIME.md) | 4 | Distinguished single-file FS129 scope from accepted DR132 composition; corrected guest/tool status. |
| [docs/FILE_TOOLS.md](FILE_TOOLS.md) | 2 | Corrected runtime acceptance and subsequent directory status; retained output-progress protocol. |
| [docs/FILE_TOOLS_RUNTIME.md](FILE_TOOLS_RUNTIME.md) | 1 | Recorded focused acceptance/merge and later nested-file use; retained Stage-3/ABI-2 distinction. |
| [docs/GUEST_FILE_INTERFACE.md](GUEST_FILE_INTERFACE.md) | 1 | Corrected runtime acceptance; formal packet remains distinct from concrete ABI. |
| [docs/GUEST_FILE_RUNTIME.md](GUEST_FILE_RUNTIME.md) | 5 | Updated directory handoff; historical GF130 repair attempts remain superseded by final acceptance. |
| [docs/NANO_COMPILER_TARGET.md](NANO_COMPILER_TARGET.md) | 0 | Marked directory prerequisite accepted; nano compilation and terminal/library integration remain open. |
| [docs/ORDINARY_FILES.md](ORDINARY_FILES.md) | 5 | Corrected guest ABI, reclamation and unlink claims; qualified original OF128 backend limitations. |
| [docs/ORDINARY_FILES_ROADMAP.md](ORDINARY_FILES_ROADMAP.md) | 2 | Closed completed cat/wc and directory items; retained editing, scaling, database and remote work. |
| [docs/STATUS_AUDIT_2026-12-06.md](STATUS_AUDIT_2026-12-06.md) | 10 | Marked historical and updated follow-ups; preserved original audit scope and evidence counts. |
| [docs/assessments/ANKA64_BOOT_ASSESSMENT_2026-12-05.md](assessments/ANKA64_BOOT_ASSESSMENT_2026-12-05.md) | 0 | Retained dated assessment and unimplemented optimization proposals; no new performance claim. |
| [scripts/boot/README.md](../scripts/boot/README.md) | 3 | Retained hosted acceptance versus separate three-holder, production and native gaps. |
| [scripts/enrollment_provider/README.md](../scripts/enrollment_provider/README.md) | 5 | Retained provider protocol states and separate deployment/three-holder acceptance gaps. |
| [scripts/keycloak/README.md](../scripts/keycloak/README.md) | 4 | Retained historical failed/accepted runs and production/rollback limitations. |
| [scripts/profiling/RESULTS_TEMPLATE.md](../scripts/profiling/RESULTS_TEMPLATE.md) | 1 | Retained pending measurement placeholder; it is a template, not a failed milestone. |
| [scripts/setup/README.md](../scripts/setup/README.md) | 0 | Retained accepted hosted setup and backup verification versus full restore distinction. |
| [userspace/README.md](../userspace/README.md) | 4 | Corrected guest files, cat/wc and directory runtime status. |
| [userspace/bin/README.md](../userspace/bin/README.md) | 2 | Corrected cat/wc and directory runtime status; probe scopes remain explicit. |
| [userspace/etc/README.md](../userspace/etc/README.md) | 0 | Clarified reserved configuration space versus already implemented file/directory services. |
| [userspace/include/anka/README.md](../userspace/include/anka/README.md) | 4 | Corrected protected file/tool/directory header acceptance. |
| [userspace/lib/README.md](../userspace/lib/README.md) | 4 | Corrected file/tool/directory integration status; broader library work remains open. |
| [userspace/system/README.md](../userspace/system/README.md) | 0 | Retained source-layout and hosted system-service boundaries. |
| [userspace/system/compiler/README.md](../userspace/system/compiler/README.md) | 3 | Corrected guest-file handoff and later tool/directory status; retained CF119 refinement gap. |
| [userspace/system/services/README.md](../userspace/system/services/README.md) | 0 | Retained service ownership/layout and accepted hosted-boot boundaries. |
| [userspace/system/services/net/README.md](../userspace/system/services/net/README.md) | 0 | Retained accepted network milestones and distinctions between Rust services and guest C clients. |
