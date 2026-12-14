# Documentation status audit — 2026-12-13

Reviewed all **67 tracked Markdown files** against the merged Anka64 snapshot.
The initial case-insensitive whole-word search found **313 matching lines** for
`pending` or `unimplemented`. The audit also checked “next”, “not implemented”,
old request profiles, source ceilings and acceptance claims. Date is America/Chicago;
the merge timestamp is December 14 in UTC.

The inspected main commit is
[`e7de939ef085e3f3a5a2b82ffddf8baebc55ba7f`](https://github.com/engingithub/anka/commit/e7de939ef085e3f3a5a2b82ffddf8baebc55ba7f),
“feat: implement TC137 C types and checked integer semantics”. Git blob hashes
confirm that all 67 input Markdown files and the supplied source/configuration/test
files match that revision. This is a documentation status/consistency audit,
not a new proof of every historical design claim or a new runtime acceptance run.

## Corrected stale claims

| Previous claim | Current evidence and corrected boundary |
|---|---|
| TC137 merge not recorded | Main contains TC137 at the commit above. Dedicated guests passed; all six full-sweep failures passed separate focused reruns. No fresh combined full-suite result is invented. |
| Nano baseline is the next task | The archive, partial target configuration, 16 per-unit diagnostics and 45 paired probes are already recorded. The refreshed audit accepts 26 probes in both paths; all full editor units stop at missing `dirent.h`. Complete production configuration/build remains open. |
| Macros, conditionals, continuations and angle includes missing | PP136 implements them, including exact authorized header bindings. Target headers and general delegated-directory search are distinct remaining work. |
| PP136 dedicated guest evidence needs confirmation | The developer supplied successful `guest.log` and `integration.log` tails: 23.57 s and 187.20 s, one test passed each, watchdog exit 0. Integration reports unchanged fixed point, Stage-3 = 42, ABI-2 = 42 and denied-header refusal. These are separate from P107. |
| Integer ranks/conversions, qualifiers and inline typedef forms missing | TC137 implements the documented type model, lexical declaration scopes, qualifiers, integer tokens/conversions and checked operations. Remaining declarators and global/static/call behavior stay explicit. |
| Protected request profile 2 is current; legacy profiles supported | Current Rust/C accepts only profile 3, 1,152 bytes, with selected source/execution policy. ATY1 is version 2. Bootstrap construction/table schemas are separate mechanisms, not old-request compatibility. |
| Fixed 64-KiB/one-MiB source limits describe current compilation | TC137 has four configurable source roles, propagated through the path. Historical resource tables are labelled; independent output, table, work, owner and representation constraints still apply. |
| Structures/string runtime acceptance pending | Earlier failures and handoffs are historical. TC134 and TC135 subsequently passed acceptance and merged; original failing logs and non-additive test counts remain intact. |
| Typed aggregate copy and pointer-array storage are only candidates | TC135 implements typed aggregate copying and fixed local pointer/structure arrays. General relocation, ownership transfer and aggregate call transport remain open. |
| Snapshot C binding is entirely future work | GF130 provides a protected synchronous one-open-handle bridge to FS129. It does not expose the full host multi-handle/asynchronous interface. |
| FS129/DR132 merge cannot be established | Their implementation is present in inspected main. Original focused logs alone did not prove a merge or an additional full-suite pass. |
| Hosted enrollment/boot acceptance should now be run for the first time | SU116/HB117 acceptance already passed. The preserved installation was left with boot permission revoked; subsequent operation follows the existing post-acceptance runbook. |
| C2 isolated-preprocessor accounting remains the next closure task | Later accounted transport/service and Phase 10.8 closure supersede that early checkpoint. This does not claim exact allocator RSS, complete external-ingress ownership or hardware/DMA closure. |

## Evidence and scope

- [TC137 runtime record](TYPES_INTEGERS_RUNTIME.md), [acceptance index](ACCEPTANCE.md)
  and [original final transcript excerpts](TYPES_INTEGERS_ACCEPTANCE.log): dedicated
  guest preprocessing, Stage-3 and real ABI-2 service passed. The full library
  sweep reported **2,409 passed, six failed, 34 ignored**; all six failures then
  passed focused reruns, ending with P107 in 329.04 seconds. Ignored tests were
  not all run. The historical transcript's pre-merge label is preserved as evidence.
- [Compiler policy](../config/compiler-run.conf) and
  [policy reader](../src/anka64/compiler_run_config.rs): source reservations are
  262,144 bytes for bootstrap, 262,144 for producer construction, 1,048,576 for
  applications and 4,194,304 for service source, each including the eight-byte
  envelope. These are configurable defaults, not maximum source-language sizes.
- [Request geometry](../src/anka64/compiler_adapter/resources/growth/workspace.rs),
  [ABI-2 producer](../userspace/system/compiler/ankacc2_abi2.c),
  [loader](../src/anka64/os/compiler_retry/loader.rs) and
  [publication](../src/anka64/os/compiler_retry/publication.rs) carry the current
  request and selected policy. The [BT121 initializer](../src/anka64/dev_compiler/bootstrap_tables.rs)
  retains construction-specific header versions; those are not protected request versions.
- [TC135 transport theory](../theories/anka110_structures_transport_core.kleis)
  still describes its original profile-2/1,088-byte contract. The newer
  [TC137 source transport theory](../theories/anka110_compiler_source_transport_core.kleis)
  models policy/lineage equality and admission across the path. Documentation now
  distinguishes these scopes: the old pair is not a proof of the new fixed wire size.
  No formal source was changed or new theorem claimed by this audit.
- [Refreshed nano results](NANO_TARGET_AUDIT_RESULTS.md) and
  [probe inputs](../config/nano-target-probes.json) support the current gap list.
  Global, extern, static-local and static-function probes all return 14/14.
  The original baseline and generated reports retain their pinned input identity;
  a diagnostic pass is not full nano compilation or guest execution.
- [Guest file bridge](../src/anka64/os/guest_files.rs),
  [snapshot store](../src/anka64/authority_persistence/ordinary_file/snapshots.rs)
  and [directory store](../src/anka64/authority_persistence/ordinary_file/directories.rs)
  confirm existing save, snapshot and tree functionality. These are foundations
  for nano adapters, not work to reimplement.

## Work that remains open

| Area | Remaining work / boundary |
|---|---|
| Nano configuration and libraries | Real target typedefs/headers, libc/gnulib selection, formatted I/O, errors, locale and related services; `dirent.h` is the first current full-unit blocker. [Measured gaps](NANO_GAPS.md). |
| C declarations and control flow | General nested/parenthesized array declarators, array typedefs, anonymous exported structure identity, globals/static/extern storage and linkage; `for`, `do`, `switch`, `break`, `continue`, `?:`, compound assignments and increments. |
| Calls and protected pointers | Same-object pointer subtraction/order, authenticated callbacks, extended fixed arguments, variadics and aggregate arguments/results. Four fixed arguments remain the current ABI boundary. |
| Containers and broader C | Failure-preserving realloc and typed pointer-bearing relocation/sorting; unions, bit-fields, floating point and broader standard-library coverage. Existing typed copies/byte operations do not close these items. |
| Interactive nano | Unicode width/case/locale and curses over the browser/HTTP terminal; input, resize, sessions, cleanup and protected open/edit/save/close/reopen using a real guest build. LLVM remains deferred until nano works. |
| File/directory integration | Stream/POSIX adapters, shell navigation/redirection/editor integration, broader handle exposure and automatic process-death wiring. Existing byte-file writes/save and bounded directory trees work. General truncate/whole-buffer atomic replacement, append/follow and remote ordinary-file protocol remain separate. [Roadmap](ORDINARY_FILES_ROADMAP.md). |
| Hosted production and recovery | Separate EP110 three-holder gate, production supplier registration, independent rollback/epoch retention, full backup restore drill, deployment packaging and native/FPGA trust suppliers. Accepted reference hosted boot does not close these gates. [Setup](../SETUP.md). |
| Hardware, concurrency and measurement | RTL/FPGA realization, GPU/accelerator execution, broader multicore/thread scheduling and unmeasured performance work. Existing serialization/interrupt primitives and correctness tests are not these acceptance results. |

## How remaining keyword matches are interpreted

1. **Protocol state:** pending interrupts, I/O, frames, reservations, durable
   outcomes and cleanup obligations are intentional state names, not missing code.
2. **Historical evidence:** dated failed runs, delivery checkpoints and older wire
   contracts remain reproducible. Current summaries and nearby notes identify
   later acceptance; no old failure is rewritten into a passing test.
3. **Actual gaps:** production-enrollment requirements, native boot, SSH and other
   explicitly scoped future work remain unimplemented/unverified where applicable.
4. **Templates and wording:** the profiling results template must retain unmeasured
   placeholders. Statements such as “an unimplemented function cannot count as
   nano acceptance” are requirements, not claims that every named function is absent.

Deleting all occurrences would erase useful protocol and acceptance information.
The audit therefore updates incorrect current claims and preserves those meanings.

## Coverage of all input Markdown files

Counts below refer to the input main revision, before this audit. “Retained” means
its status claims remain applicable within the document's stated scope; it does
not certify every historical implementation detail. Historical generated results
and templates are retained as such.

| File | Initial matching lines | Disposition |
|---|---:|---|
| [ARCHITECTURE.md](../ARCHITECTURE.md) | 26 | Updated current status and/or historical boundaries |
| [DESIGN_NOTES.md](../DESIGN_NOTES.md) | 157 | Updated current status and/or historical boundaries |
| [ENROLLMENT_PROVIDER.md](../ENROLLMENT_PROVIDER.md) | 8 | Updated current status and/or historical boundaries |
| [INSTALLATION_ENROLLMENT.md](../INSTALLATION_ENROLLMENT.md) | 5 | Updated current status and/or historical boundaries |
| [KEYCLOAK_DEPLOYMENT.md](../KEYCLOAK_DEPLOYMENT.md) | 0 | Retained; status reviewed within stated scope |
| [PERFORMANCE.md](../PERFORMANCE.md) | 3 | Updated current status and/or historical boundaries |
| [README.md](../README.md) | 0 | Updated current status and/or historical boundaries |
| [SETUP.md](../SETUP.md) | 15 | Updated current status and/or historical boundaries |
| [TODO.md](../TODO.md) | 0 | Updated current status and/or historical boundaries |
| [docs/ACCEPTANCE.md](../docs/ACCEPTANCE.md) | 38 | Updated current status and/or historical boundaries |
| [docs/Anka64-next-session-compiler-shell-ssh.md](../docs/Anka64-next-session-compiler-shell-ssh.md) | 0 | Updated current status and/or historical boundaries |
| [docs/COMPILER_REQUEST_CURRENT.md](../docs/COMPILER_REQUEST_CURRENT.md) | 1 | Updated current status and/or historical boundaries |
| [docs/COMPILER_STORAGE_PROFILES.md](../docs/COMPILER_STORAGE_PROFILES.md) | 0 | Retained; status reviewed within stated scope |
| [docs/C_COMPILER_CONVERGENCE.md](../docs/C_COMPILER_CONVERGENCE.md) | 0 | Updated current status and/or historical boundaries |
| [docs/DIRECTORIES.md](../docs/DIRECTORIES.md) | 2 | Retained; status reviewed within stated scope |
| [docs/DIRECTORIES_RUNTIME.md](../docs/DIRECTORIES_RUNTIME.md) | 1 | Updated current status and/or historical boundaries |
| [docs/DIVISION_REMAINDER.md](../docs/DIVISION_REMAINDER.md) | 0 | Updated current status and/or historical boundaries |
| [docs/DIVISION_REMAINDER_RUNTIME.md](../docs/DIVISION_REMAINDER_RUNTIME.md) | 1 | Updated current status and/or historical boundaries |
| [docs/FILE_SNAPSHOTS.md](../docs/FILE_SNAPSHOTS.md) | 2 | Retained; status reviewed within stated scope |
| [docs/FILE_SNAPSHOTS_RUNTIME.md](../docs/FILE_SNAPSHOTS_RUNTIME.md) | 3 | Updated current status and/or historical boundaries |
| [docs/FILE_TOOLS.md](../docs/FILE_TOOLS.md) | 1 | Retained; status reviewed within stated scope |
| [docs/FILE_TOOLS_RUNTIME.md](../docs/FILE_TOOLS_RUNTIME.md) | 0 | Retained; status reviewed within stated scope |
| [docs/GUEST_FILE_INTERFACE.md](../docs/GUEST_FILE_INTERFACE.md) | 0 | Retained; status reviewed within stated scope |
| [docs/GUEST_FILE_RUNTIME.md](../docs/GUEST_FILE_RUNTIME.md) | 4 | Retained; status reviewed within stated scope |
| [docs/LLVM_FUTURE_WORK.md](../docs/LLVM_FUTURE_WORK.md) | 0 | Retained; status reviewed within stated scope |
| [docs/NANO_BUILD_BASELINE.md](../docs/NANO_BUILD_BASELINE.md) | 0 | Retained; status reviewed within stated scope |
| [docs/NANO_BUILD_BASELINE_RESULTS.md](../docs/NANO_BUILD_BASELINE_RESULTS.md) | 0 | Retained generated/pinned evidence; current interpretation in linked roadmap |
| [docs/NANO_COMPILER_TARGET.md](../docs/NANO_COMPILER_TARGET.md) | 0 | Updated current status and/or historical boundaries |
| [docs/NANO_GAPS.md](../docs/NANO_GAPS.md) | 0 | Updated current status and/or historical boundaries |
| [docs/NANO_MILESTONE_ROADMAP.md](../docs/NANO_MILESTONE_ROADMAP.md) | 0 | Updated current status and/or historical boundaries |
| [docs/NANO_STRING_INVENTORY.md](../docs/NANO_STRING_INVENTORY.md) | 1 | Retained generated/pinned evidence; current interpretation in linked roadmap |
| [docs/NANO_TARGET_AUDIT_RESULTS.md](../docs/NANO_TARGET_AUDIT_RESULTS.md) | 0 | Retained generated/pinned evidence; current interpretation in linked roadmap |
| [docs/NANO_TARGET_CONFIGURATION.md](../docs/NANO_TARGET_CONFIGURATION.md) | 0 | Updated current status and/or historical boundaries |
| [docs/ORDINARY_FILES.md](../docs/ORDINARY_FILES.md) | 3 | Retained; status reviewed within stated scope |
| [docs/ORDINARY_FILES_ROADMAP.md](../docs/ORDINARY_FILES_ROADMAP.md) | 0 | Updated current status and/or historical boundaries |
| [docs/PREPROCESSING.md](../docs/PREPROCESSING.md) | 0 | Retained; status reviewed within stated scope |
| [docs/PREPROCESSING_RUNTIME.md](../docs/PREPROCESSING_RUNTIME.md) | 0 | Updated current status and/or historical boundaries |
| [docs/STATUS_AUDIT_2026-12-06.md](../docs/STATUS_AUDIT_2026-12-06.md) | 7 | Updated current status and/or historical boundaries |
| [docs/STATUS_AUDIT_2026-12-08.md](../docs/STATUS_AUDIT_2026-12-08.md) | 10 | Updated current status and/or historical boundaries |
| [docs/STRINGS.md](../docs/STRINGS.md) | 0 | Updated current status and/or historical boundaries |
| [docs/STRINGS_CPU_REVIEW.md](../docs/STRINGS_CPU_REVIEW.md) | 0 | Retained; status reviewed within stated scope |
| [docs/STRINGS_RUNTIME.md](../docs/STRINGS_RUNTIME.md) | 0 | Updated current status and/or historical boundaries |
| [docs/STRINGS_SEMANTICS.md](../docs/STRINGS_SEMANTICS.md) | 0 | Updated current status and/or historical boundaries |
| [docs/STRUCTURES.md](../docs/STRUCTURES.md) | 0 | Updated current status and/or historical boundaries |
| [docs/STRUCTURES_AUDIT_CHECKPOINT_2026-12-12.md](../docs/STRUCTURES_AUDIT_CHECKPOINT_2026-12-12.md) | 1 | Updated current status and/or historical boundaries |
| [docs/STRUCTURES_INTEGRATION.md](../docs/STRUCTURES_INTEGRATION.md) | 0 | Updated current status and/or historical boundaries |
| [docs/STRUCTURES_INTEGRATION_IMPLEMENTATION.md](../docs/STRUCTURES_INTEGRATION_IMPLEMENTATION.md) | 2 | Updated current status and/or historical boundaries |
| [docs/STRUCTURES_RUNTIME.md](../docs/STRUCTURES_RUNTIME.md) | 1 | Updated current status and/or historical boundaries |
| [docs/STRUCTURES_WORK_STATUS.md](../docs/STRUCTURES_WORK_STATUS.md) | 0 | Updated current status and/or historical boundaries |
| [docs/TYPES_INTEGERS.md](../docs/TYPES_INTEGERS.md) | 0 | Updated current status and/or historical boundaries |
| [docs/TYPES_INTEGERS_KLEIS_NOTES.md](../docs/TYPES_INTEGERS_KLEIS_NOTES.md) | 0 | Retained; status reviewed within stated scope |
| [docs/TYPES_INTEGERS_RUNTIME.md](../docs/TYPES_INTEGERS_RUNTIME.md) | 3 | Updated current status and/or historical boundaries |
| [docs/assessments/ANKA64_BOOT_ASSESSMENT_2026-12-05.md](../docs/assessments/ANKA64_BOOT_ASSESSMENT_2026-12-05.md) | 0 | Retained; status reviewed within stated scope |
| [scripts/boot/README.md](../scripts/boot/README.md) | 3 | Retained; status reviewed within stated scope |
| [scripts/enrollment_provider/README.md](../scripts/enrollment_provider/README.md) | 5 | Retained; status reviewed within stated scope |
| [scripts/keycloak/README.md](../scripts/keycloak/README.md) | 4 | Retained; status reviewed within stated scope |
| [scripts/profiling/RESULTS_TEMPLATE.md](../scripts/profiling/RESULTS_TEMPLATE.md) | 1 | Retained measurement template |
| [scripts/setup/README.md](../scripts/setup/README.md) | 0 | Retained; status reviewed within stated scope |
| [userspace/README.md](../userspace/README.md) | 1 | Updated current status and/or historical boundaries |
| [userspace/bin/README.md](../userspace/bin/README.md) | 0 | Updated current status and/or historical boundaries |
| [userspace/etc/README.md](../userspace/etc/README.md) | 0 | Retained; status reviewed within stated scope |
| [userspace/include/anka/README.md](../userspace/include/anka/README.md) | 1 | Retained; status reviewed within stated scope |
| [userspace/lib/README.md](../userspace/lib/README.md) | 1 | Retained; status reviewed within stated scope |
| [userspace/system/README.md](../userspace/system/README.md) | 0 | Retained; status reviewed within stated scope |
| [userspace/system/compiler/README.md](../userspace/system/compiler/README.md) | 2 | Updated current status and/or historical boundaries |
| [userspace/system/services/README.md](../userspace/system/services/README.md) | 0 | Retained; status reviewed within stated scope |
| [userspace/system/services/net/README.md](../userspace/system/services/net/README.md) | 0 | Retained; status reviewed within stated scope |

## Validation and reproducibility

This patch changes Markdown only. Source, scripts, configuration, Kleis theories,
generated JSON and original acceptance logs are byte-for-byte unchanged. Changed
files were checked for whitespace errors, local link/anchor regressions and ZIP
content integrity. No Rust, native compiler, guest or Kleis tests were run for
this documentation-only audit. Existing runtime results above are attributed
to their original runs.

To repeat the status search from the repository root:

```bash
rg --files -g '*.md'
rg -n -i '\bpending\b|\bunimplemented\b' --glob '*.md'
rg -n -i 'not yet implemented|not implemented|next task|next work|merge is not yet recorded' --glob '*.md'
git diff --check
```

Interpret new matches in context; this audit itself quotes the searched terms.
