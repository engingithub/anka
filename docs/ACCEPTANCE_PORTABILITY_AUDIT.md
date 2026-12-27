# Acceptance portability audit

**First source review · Open on both targets.** The [nano milestone](NANO_MILESTONE_ROADMAP.md#nano-milestone-acceptance)
requires a guest build and an interactive session on MCPUR2 and on
standalone QEMU. This review asks which existing Anka checks can establish
that result, which observations must move into the guest, and which
reference checks should stay on the developer machine.

**Start with the guest launch path and the compiler rejection path in
parallel.** A program that returns 42 can demonstrate execution. It cannot
demonstrate rejection of an invalid source, publication of the right
artifact, or recovery of resources after failure. Of 94 named compiler
cases inspected, 35 should never produce a runnable application.

No acceptance test was run for this audit. The source classifications
below are provisional. The only execution results quoted come from prior
project records or the supplied laptop log. No complete Anka test in this
inventory has been established here as a drop-in standalone test.

## Scope and provenance

| Input | Revision or evidence | Use |
| --- | --- | --- |
| [Anka](https://github.com/engingithub/anka/tree/7f4435f624a85f85fd4fc25e18319d7116bc0a34) | `7f4435f624a85f85fd4fc25e18319d7116bc0a34` | Reference test bodies, service dependencies and acceptance oracles |
| [Anka-Cranelift](https://github.com/engingithub/anka-cranelift/tree/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b) | `f5c1fe3c3aa37a8981ff7b5659770f521b81d59b` | MCPUR2 replay, common images and native OS research |
| [Anka-QEMU](https://github.com/engingithub/anka-qemu/tree/b4d2529e07b2e4a0a547e1f3847650871f1d5218) | `b4d2529e07b2e4a0a547e1f3847650871f1d5218` | Standalone TCG, board profiles and bridge checks |
| TC163 laptop archive | `20261227-131730-ynSR1T.zip`, HEAD `a484f54cd09105265e8560aa534f637babbff2b3` plus local changes | `manifest.json` identifies the two source files below. `guest.log` records the hosted guest-only run. |

The TC163 overlay is a separate source snapshot. Its files under
`src/anka64/userspace_rebuild/` have these SHA-256 values.

| File | SHA-256 |
| --- | --- |
| `c32_tests.rs` | `6342cfe99f7e04ac3f479267de7bc7ca25ff64fe1bd526f3786d17f1188c10c7` |
| `compiler_cases.rs` | `97a656a8bec33652ebafaec9c8ee323073b3eaf8503bff226b9a8ed4264b469d` |

### Rust test inventory

[tests.csv](acceptance-portability/tests.csv) lists 99 explicit `#[test]`
functions with source permalinks, line numbers, ignore attributes, primary
dependencies, proposed next evidence and separate machine status. The
sample covers 54 in `userspace_rebuild` and its reviewed modules, three
in `cc2_fixed_point.rs`, eight heap realloc tests, ten terminal tests,
13 guest file tests and 11 guest directory tests. It includes 31 with
an explicit ignore attribute. An ignore attribute says nothing about
whether a selected run has passed.

These are source counts. They exclude generated tests, other Rust modules,
Kleis assertions, native diagnostics and the later TC163 overlay. A single
test can call many helpers. For example, [P107](https://github.com/engingithub/anka/blob/7f4435f624a85f85fd4fc25e18319d7116bc0a34/src/anka64/userspace_rebuild.rs#L318-L342)
invokes the allocation, short-circuit, entry, indexing, unary, comparison
and division checks. Counting the outer function once hides that work.

| Primary route | Functions | Action |
| --- | ---: | --- |
| Reference | 21 | Keep capacity calculations, ordering and authority or equality unit checks in Rust. Independently exercise the corresponding boundary in the guest. |
| Observer | 13 | Retain checks that see internal state. Specify how to observe the same effect across execution engines without granting the application new rights. |
| Toolchain | 26 | Separate the producer, linker, admission and execution phases. Preserve ordered inputs, denied operations and publication evidence. |
| Service | 39 | Supply guest-owned operations for files, directories, terminal, signals and heap. Preserve the hosted tests as controls. |

The primary route identifies where to start. A service test can also need
the compiler and privileged state observation. These counts do not measure
percentage completion.

### Named compiler cases

[cases.csv](acceptance-portability/cases.csv) expands seven case arrays.
Each row is one source scenario before producer selection, reversed link
orders and repeated executions. These rows overlap the Rust tests above.
TC163 contributes its 19 cases only to this table. The source column uses
the Anka commit for the first six suites and the file digest for TC163.

| Suite | Exit 42 | Protection fault | Compile rejection | Link rejection | Total |
| --- | ---: | ---: | ---: | ---: | ---: |
| TC135 partial store | 1 | 1 | 0 | 0 | 2 |
| TC157 inline functions | 7 | 1 | 1 | 4 | 13 |
| TC158 Boolean keywords | 9 | 2 | 4 | 2 | 17 |
| TC159 const strings | 6 | 6 | 4 | 3 | 19 |
| TC160 object casts | 3 | 3 | 2 | 0 | 8 |
| TC162 realloc | 7 | 3 | 5 | 1 | 16 |
| TC163 C32 | 6 | 4 | 7 | 2 | 19 |
| **Total** | **39** | **20** | **23** | **12** | **94** |

The 59 execution cases still need image and service review. In the
[shared harness](https://github.com/engingithub/anka/blob/7f4435f624a85f85fd4fc25e18319d7116bc0a34/src/anka64/userspace_rebuild/compiler_cases.rs#L44-L151),
Stage-3 uses a publication store. ABI-2 submits jobs, polls the rebuild
service and links publication epochs. Keep the following observations.

- **Compile and link rejection.** Record which operation failed, the
  diagnostic, and the publication epoch before and after the failed
  operation. Preserve already accepted input modules. An unchanged epoch
  plus a generic error can also arise from exhausting a budget. Classify
  such a run as inconclusive for the intended language rejection until
  the failure cause is established.
- **Execution.** Check exit 42 or the expected protection fault and empty
  output. A board refusal, unsupported instruction, emulator crash or
  timeout cannot stand in for a guest fault. Record the first faulting
  operation and verify that forbidden effects did not occur.
- **Publication and reuse.** Reject duplicate input epochs. Preserve both
  link orders for multi-module cases. The reference runs each accepted
  order once on Stage-3 and twice on ABI-2. Check scoped reservations and
  the final storage checkpoint. TC163 also discards a linked receipt,
  drains cleanup, compares pre/post custody and checks retained modules
  in `compiler_cases.rs` lines 142–181.

TC163 also has local single-input and batch storage preflights in
`c32_tests.rs` lines 141–170. Keep these as reference checks. Test the
actual selected capacities separately on each target. The largest case
links 26 modules, so a one-module capacity check misses simultaneous
custody.

### TC163 follow-up from the development checkout

The later changes archive contains all seven replacements from the laptop
installation manifest and 17 of its 33 unchanged inputs. All 24 present
files match the recorded SHA-256 values. The 16 absent inputs remain
outside this comparison. The archive includes no new target execution
results. Keep the three TC163 functions below separate from the 99
functions counted at the earlier Anka revision.

| Function in `c32_tests.rs` | Existing check | Evidence needed on each standalone machine |
| --- | --- | --- |
| `tc163_storage_preflight` | Estimates charges for individual authorized source bundles | Report actual consumption, denial and recovery for the selected resource profile. |
| `tc163_batch_storage_preflight` | Simulates simultaneous publication custody and transient reservations | Retain all 26 module receipts while linking. Check the peak and return to baseline in each order. |
| `tc163_guest_fixed_point_and_both_compilers` | Hosted Rust provisions authority and drives two guest producers through 19 cases | Demonstrate guest-controlled compilation, publication, execution, rejection and cleanup for each producer. |

The uploaded `src/anka64/os/compiler_retry/service/storage_checks.rs`
lines 64–113 calculate a minimum of **109 provenance objects** for the
26-module case. Five objects cover tools, policy and dependencies, and
each module adds four. Retries may need more plans. This is a lower bound
for the observed workload, never a machine default. The preflight uses
synthetic retained charges. It cannot prove the actual peak.

For each machine, record the selected service-memory and storage profiles
and the owner, retained, transient and global byte counts at the same
boundaries. A zero transient count alone cannot detect leaked retained
storage. Keep the [four CPU profiles](CPU_EXECUTION_PROFILES.md) distinct
when reporting these results.

## What the standalone runners already cover

These are separate configurations. Evidence from different boards cannot
be combined to claim one booted system. The QEMU [standalone checker](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/qemu/check-standalone.py#L36-L50)
examines the build graph, link inputs and symbols for the Rust bridge.
Keep that evidence with the executable identity. A run on the hosted
`anka64-test` board belongs in a separate record.

| Workload | MCPUR2 evidence to reuse | Standalone QEMU evidence to reuse | Remaining gap |
| --- | --- | --- | --- |
| FP07 | [Replay loader](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/mcpur2/src/boot/entry/protected/replay.rs#L151-L184) checks fixed geometry and protected layouts | [TCG replay](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/qemu/standalone/target/anka64/fp-step.c.inc#L179-L226) handles direct calls and clears frames | No general image admission, indirect calls, packet arguments or supervisor in this profile |
| K3 | [Service tests](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/mcpur2/tests/service.rs#L24-L81) inspect return PC, tags, call depth, stack clearing and output | [K3 checker](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/qemu/check_k3.py#L43-L81) checks retired PCs, words, output and two corrupted ROM controls | Bounded protected write. General native syscall dispatch and a persistent terminal remain open. |
| RS03 | [Heap comparison](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/docs/RS03.md#L59-L95) observes identity, reuse, zeroing and tags | [Heap helper](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/qemu/standalone/target/anka64/heap.c.inc#L16-L55) models small allocations and release | TC162 needs realloc rollback, alias invalidation, accounting and retirement |
| K4L.2 and K4L.3b | [Two successive protected launches](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/docs/K4L.2-launch.md) and [scalar resources](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/docs/K4L.3b-resources.md#L124-L135) | [Launch controller](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/docs/K4L.2.md) and [resource board](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/docs/K4L.3b.md) | Integrate protected entry and resource allocation with guest-owned SPAWN, WAIT and cleanup |

### A concrete compiler blocker

The TC163 laptop log records a fixed-point AOM of 857,056 bytes and a
573,112-byte compiler image with 573,112 code bytes, literal boundary 0
and entry 339,864. The [FP07 profile](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/docs/FP07-parity.md#L49-L89)
accepts 32 KiB of code, a 64 KiB linked file, a 4 KiB stack and 16 frames.
Its [capture routine](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/compiler/fp07/capture.rs#L7-L12)
requires entry zero. The compiler exceeds both size limits and needs a
different entry. These are limits of the replay fixture.

Raising the size alone would still leave the loader, entry authorization,
protected calls and OS services unresolved. Preserve the actual entry and
image. Avoid rewriting the executable to fit the fixture. Select and
record configurable budgets for the toolchain, memory, stack, publication,
work and cleanup. Measure peaks and refusal behavior on each machine.

The [two-generation witness](https://github.com/engingithub/anka/blob/7f4435f624a85f85fd4fc25e18319d7116bc0a34/src/anka64/cc2_fixed_point.rs#L57-L165)
must still compare every AOM byte and every linked-image byte, entry,
code size and literal boundary within a lineage. Confirm distinct sealed
publications and execution of generation one to produce generation two.
Store digests for traceability. The [C03.15 QEMU witness](https://github.com/engingithub/anka-qemu/blob/b4d2529e07b2e4a0a547e1f3847650871f1d5218/docs/C03.15-cc2-fixed-point.md)
retains the hosted worker and cannot close this standalone requirement.

## Findings that change the test design

1. **TC135 needs a memory observation before cleanup.** The
   [copy watch](https://github.com/engingithub/anka/blob/7f4435f624a85f85fd4fc25e18319d7116bc0a34/src/anka64/userspace_rebuild/partial_store_tests.rs#L69-L145)
   inspects all 64 bytes. With 16 bytes remaining only the intended pair
   may change. With eight remaining the full backing must stay identical.
   A fault alone would miss a partial write. Capture a read-only observation
   at the copy boundary before frame scrubbing. Retain the Rust watch as an
   independent oracle until both machines expose equivalent evidence.
2. **TC144 and TC163 need callable authority.** The
   [TC144 corpus](https://github.com/engingithub/anka/blob/7f4435f624a85f85fd4fc25e18319d7116bc0a34/src/anka64/userspace_rebuild/calls_fixtures/mod.rs)
   supplies producer-specific AOMs. Link in recorded order and verify the
   complete image and admission. Pair TC163's record and array callback
   transport with the null-call fault. An indirect call must validate
   the signature and authority. Replacing it with a direct call loses
   the property being tested.
3. **Event semantics need an explicit scope.** Hosted MCPUR uses
   [event entry](https://github.com/engingithub/anka/blob/7f4435f624a85f85fd4fc25e18319d7116bc0a34/src/anka64/core.rs#L430)
   and [event return](https://github.com/engingithub/anka/blob/7f4435f624a85f85fd4fc25e18319d7116bc0a34/src/anka64/core.rs#L982).
   The [K3 reference adapter](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/docs/K3-service.md#L70-L84)
   snapshots a span while the standalone machines revalidate live storage.
   Compare shared observable commitments. Track supervisor stack and map
   selection, event identity, authenticated return, revocation and failed
   transitions against the [Kleis and hardware plan](HARDWARE_INTERFACE_COMPLETENESS.md).
   Preserve SH03/SH04 model evidence separately from runtime traces.
4. **A terminal transcript alone misses authority failures.** The
   [SA148 fixture](https://github.com/engingithub/anka/blob/7f4435f624a85f85fd4fc25e18319d7116bc0a34/src/anka64/os/native_events/session_authority/terminal/tests.rs#L105-L162)
   drives a hosted kernel. Feed bytes and resize events through the device,
   then check foreground ownership, interruption of a blocked read,
   detach and reattach, stale event denial and cleanup in the guest.
5. **A host file can hide missing guest storage.** [GF130](https://github.com/engingithub/anka/blob/7f4435f624a85f85fd4fc25e18319d7116bc0a34/src/anka64/os/guest_files/tests.rs#L15-L26)
   and [DR132/FM150](https://github.com/engingithub/anka/blob/7f4435f624a85f85fd4fc25e18319d7116bc0a34/src/anka64/os/guest_directories/tests.rs#L113-L136)
   arrange host stores, bindings and policy. The guest must resolve the
   file, enforce the delegated rights and commit the save. Test denied
   access, a stale version and a failed precommit save with original bytes
   intact. For an uncertain commit, resolve its recorded outcome before
   retrying. Close and reopen through a fresh guest handle.

## Next audit and implementation work

| Order | Work to assign | Exit evidence on each machine |
| --- | --- | --- |
| 1 | Anka exports the TC157 dynarray marker and TC158 header/conditional cases from both producers. Check actual geometry, opcodes, signature, stack and service dependencies first. | Classify each image as admissible or record the first unsupported feature. If admitted, compare the defined return word with 42. Keep this a replay result. |
| 2 | In parallel, trace TC163 integer rejection and the missing-provider link through guest compilation. Retain a known-good source and provider as controls. | Both producers reject at the intended phase with no new publication. Separate tool failures from budget denials. |
| 3 | Anka-Cranelift and Anka-QEMU exercise one [persistent session](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/docs/Interactive-QEMU.md). Start with hello, an authorized read, a denied read and hello again. | Guest-controlled launch, wait, fresh identity, restored prompt and cleanup. No host command dispatch or per-command image injection. |
| 4 | Close protected callbacks, copy atomicity, heap and failure paths. Run the guest toolchain, fixed point, pinned GNU builds and editor scenario. | Separate evidence bundles for MCPUR2 and standalone QEMU under the [same milestone criteria](NANO_MILESTONE_ROADMAP.md#nano-milestone-acceptance). |

For the first replay, reuse the [FP07 comparison protocol](https://github.com/engingithub/anka-cranelift/blob/f5c1fe3c3aa37a8981ff7b5659770f521b81d59b/scripts/check-fp07.py#L109-L166).
Use a separate corpus because the existing checker pins the suite.
Send each runner the identical image and input registers only. Compare
defined outputs, stop PC, retired count and path checksum outside the
machine. The root PUNFRAME stop precedes the outer RET. A matching
checksum aids diagnosis and leaves intermediate authority state unproven.

### Evidence to collect on the laptop

Use one record per machine, producer, workload, module order and attempt.
Attach the source and tool revisions, local changes, image and configuration
digests, bridge check, selected limits, ordered input digests, entry and
layout, expected phase, actual result, publication changes, fault or
commit observation, cleanup deltas and raw log location. Mark unsupported
profiles, harness failures, timeouts and unrun cases separately. Only a
matching observation at the required phase can close a case.

The next source pass should inventory compiler retry and publication
tests, persistent storage and device recovery, the remaining event and authority
suites, and the pinned GNU build scripts. Reconcile the two CSVs with
the selected laptop revision and feature set before scheduling execution.
Keep real target results separate from this source snapshot.
