# Ordinary files: concurrency, guest tools and development priorities

> **TC135 acceptance, 2026-12-12:** the structures baseline is merged. The integration/current-request follow-up passed 157 native checks, 14 watchdog checks, 73 positive and 73 hostile integration witnesses, the full release library (2,400 passed, zero failed, 29 ignored), and all ten explicitly selected guest tests. The developer confirmed this follow-up merged into `main`. [Correction and verification](STRUCTURES_INTEGRATION_IMPLEMENTATION.md).

Recorded 2026-12-07 after the developer confirmed OF128 merged to main.
This document records the discussion and orders future work. FS129 now supplies
[priority-0 Kleis contracts](FILE_SNAPSHOTS.md) with confirmed laptop acceptance.
[Priority 1 implementation](FILE_SNAPSHOTS_RUNTIME.md) passed laptop runtime
acceptance, including the full release library suite (2,291/0/24).
[GF130](GUEST_FILE_INTERFACE.md) supplies priority 2 contracts; its
formal gate passed on the laptop. [GF130-R1](GUEST_FILE_RUNTIME.md) delivers the
minimal guest implementation, now laptop accepted and merged by developer
confirmation (2,304/0/24 full release suite). [FT131](FILE_TOOLS.md) now supplies
priority-3 `cat`/byte-newline `wc` contracts with laptop formal acceptance.
[FT131-R1](FILE_TOOLS_RUNTIME.md) implements both guest tools; its focused laptop
runtime gate passed and the developer confirmed merge to main. Broader priority 2
integration and remaining tools are outstanding. DR132 closes the bounded directory
part of priority 4; editing/append integration and priorities 5 through 7 remain open. Existing OF128
stores and installed authority/boot state remain unchanged.

## Current decision: directory adapters accepted, nano as the compiler target

**TC139, 2026-12-15:** protected path resolution and independent directory
streams now reuse DR132/GF130/FS129 and passed both dedicated guest paths. The
corrected P107 continuation also passed. [Acceptance by run](NANO_ADAPTERS_ACCEPTANCE.md)
records the evidence. File streams, seek/metadata integration and editing
workflow remain; truncation, atomic append and replacement rename are distinct
backend gaps.

The developer confirmed FT131 cat/wc merged to main after its focused runtime
gate passed: 14 native/compiler checks, two FT131 Rust tests, 13 GF130 regressions,
a release binary build and five subprocess tests. This does not claim a new full
library-suite run.

The directory prerequisite has passed formal and focused runtime acceptance.
The concrete next compiler target is the supplied GNU nano 9.3 source,
with individually justified protection exceptions; see
[NANO_COMPILER_TARGET.md](NANO_COMPILER_TARGET.md) and the
[ordered milestone/exit criteria](NANO_MILESTONE_ROADMAP.md).

TC133 division/remainder subsequently passed focused and full regression
(2,339 passed, zero failed, 25 ignored; 513.04s) and merged by developer
confirmation. [TC134 strings](STRINGS.md) subsequently passed focused and full
runtime acceptance and merged as [PR #80](https://github.com/engingithub/anka/pull/80).
[TC135 structures](STRUCTURES_RUNTIME.md) and the integration/current-request
follow-up, PP136 preprocessing and TC137 types/integers are accepted and merged.
The nano baseline and partial target configuration are recorded: 26/45 paired
probes pass, while all 16 editor units stop at missing `dirent.h`. Next are real
target headers, remaining language forms, protected global/static state,
callbacks/variadics and runtime/terminal integration. Nano
file adapters reuse accepted saving and directory operations; actual API gaps
remain visible. Broad userspace cleanup waits for the documented capability
checkpoint rather than each C feature.

[DR132](DIRECTORIES.md) now supplies the formal directory-tree packet and
`check-anka110-directories.sh`; laptop formal acceptance passed.
[DR132-R1](DIRECTORIES_RUNTIME.md) now delivers the namespace service and protected
guest operations, with the complete focused Rust/runtime laptop gate passed.
It includes competing mutations and revision-bound enumeration. No new full-library
pass is inferred; see [evidence](ACCEPTANCE.md#directories-runtime-accepted).
The implementation is verified in merged main by the [current audit](STATUS_AUDIT_2026-12-13.md).

DR132 implements durable directory objects and named entries under explicit
capabilities: lookup/create, metadata, bounded enumeration, hierarchy, atomic
no-replace subtree moves and unlink/rmdir. It composes FS129 snapshots and GF130
protected buffers rather than reinterpreting the old numeric scope as a tree.
Open snapshots retain their authority and accounting obligations after unlink.
Existing OF128/FS129 stores remain unchanged; migration is a separate operation.

The accepted guest creates named files in nested directories, enumerates bounded
records, resolves a selected file and runs unchanged cat/wc. Focused tests cover
stale cursors, competing changes, denied disclosure, namespace escape, cycles,
quotas, recovery and retained snapshots. General path syntax, shell navigation,
editor save replacement and production authority integration remain open; their
spelling cannot grant access.

## Accepted starting point

[OF128-R1](ORDINARY_FILES.md) is a host-local Rust ordinary-byte service with one
backend owner, one file and one open handle. A second backend opener receives
`BackendBusy`; a second handle receives `Conflict`. The lifecycle and fresh-process
read were sequential, not concurrent. Ordinary-file networking is not implemented. GF130-R1 adds the minimal guest
C binding over FS129 separately; it does not change the OF128 backend. The demo uses explicit synthetic lab authority.

Laptop evidence: 177 positive / 177 hostile Kleis checks, 31 gate-runner tests,
18 R1 unit tests, 16 D110 backend regressions, four subprocess checks, and a full
release suite with 2,268 passed, zero failed and 24 ignored. The retained lifecycle
and fresh-process read returned the same identity, revision 2, 36 bytes and 53,248
charged owner bytes. These overlapping counts are not additive. See
[acceptance](ACCEPTANCE.md#ordinary-files).

R1 copies the previous payload for each write, scans the selected payload for
checksum verification on reads, durably updates work accounting, and retains old
published versions. It is a correctness foundation, not a database-throughput
result. Increasing an allowance does not solve repeated copying or reclamation.

## Priority order and completion gates

Priority numbers identify the order of work in this roadmap, not new accepted
phase numbers. Extend Kleis first, then implement and obtain laptop evidence.
Performance baselines begin with the early milestones; optimization follows
measurements and does not defer correctness requirements.

| Priority | Deliverable | Why now / completion gate |
|---|---|---|
| 0 — laptop formal accepted | Kleis contracts for multiple handles, execution contexts, snapshot pins, position-independent reads, serialized publication, close/in-flight I/O and reclamation | [FS129](FILE_SNAPSHOTS.md): bounded state transitions, snapshot pins, protected I/O custody, recovery and exact refunds. 207 positive / 207 hostile checks and 33 runner tests passed on the laptop; see [acceptance](ACCEPTANCE.md#file-snapshots). No runtime or threads in this packet. |
| 1 — laptop runtime accepted | Bounded local service implementing those contracts: independent handles, snapshot readers, one publication lane and safe retired-version reclamation | Two clients can read while a writer publishes; stale writes conflict; old bytes remain available only to authorized pinned readers; reclamation waits for pins and I/O. Show exact recovery and accounting. The service retains exclusive ownership of backend files. [FS129-R1](FILE_SNAPSHOTS_RUNTIME.md) supplies the implementation and tests; laptop runtime acceptance passed. |
| 2 — minimal GF130-R1 runtime accepted and merged | Protected guest file interface, shared reader/writer helpers and integration with current scoped authority | [GF130](GUEST_FILE_INTERFACE.md) covers opaque handles, protected buffers, exact completion effects and cleanup. [GF130-R1](GUEST_FILE_RUNTIME.md) implements the single-guest lifecycle. FT131 bounded helpers are accepted; multiple guest clients and production authority remain open. Enforce Fabric pointer/cell rules and exact request correlation. A host lab verifier cannot count as production trust-anchor integration. |
| 3 — cat/wc formal/runtime accepted and merged; other tools open | Small guest tools: `cat`, `wc`, literal-search `grep`, then `head` and `tail` | Exercise real file capabilities, bounded scanning, EOF, cancellation and output backpressure. [FT131](FILE_TOOLS.md) selects single-file exact-byte `cat` and `<newlines> <bytes>\n` `wc`, with bounded buffers, checked counts, output progress and cleanup. No implicit POSIX or full regular-expression claim. |
| 4 — DR132 directory baseline runtime accepted; editing integration open | Useful namespace/editing workflow: multiple files, scoped lookup/create/stat/enumeration, explicit truncation/unlink, atomic append, change observation and source-revision freezing | DR132 supplies named files, scoped lookup/create/stat/enumeration, atomic no-replace moves and unlink/rmdir. Truncation, save replacement, append, observation and compiler/shell integration remain open. `tail -f` requires append/rewrite/replacement semantics and bounded observation. Freezing source must preserve the identity of earlier compiled artifacts. Split into smaller contract-led slices. |
| 5 | Measured storage scaling: page/extent versions, integrity-aware caching, bounded batching and durable accounting reservations | Small operations should not require whole-file copies/scans or an unbounded queue. Demonstrate crash safety, revocation and quota preservation before reporting performance gains. Revisit format migration explicitly. |
| 6 | Database prerequisites: multi-page atomic transactions, recovery log or equivalent publication, isolation and conflict policy | Individual file writes are not a transaction. Demonstrate atomic data/index updates, rollback/recovery and conflicting transactions before claiming database readiness. No database port is selected. |
| 7 | Remote file/session integration and distributed policy freshness | Choose storage placement and protocol only after local semantics are stable. Require trust-anchor identity, authenticated scoped requests, replay/uncertain-result handling, consistency and network backpressure. SSH is a separate transport/session integration. |

Thread-aware semantics are a priority-0 requirement. A thread scheduler, memory
model and runtime thread implementation remain separate system work. Local guest
requests can first be processed through a serialized service loop. No milestone
requires introducing unsynchronized access to the backend files.

The first tool wave can operate on explicitly supplied single-file capabilities;
multiple directories, recursive search and sophisticated shell syntax are not
prerequisites. Implement only compiler/library prerequisites shown to be necessary
by those small programs. The broader C data-model/conformance roadmap remains open.

## Agreed immediate sequence

1. **GF130 Kleis guest boundary contracts** (laptop accepted): opaque handles,
   protected buffers, completion/error effects and cleanup.
2. **Minimal C bindings and a real guest lifecycle** (GF130-R1 laptop accepted
   and merged): create → write → close →
   reopen → read, using an explicitly supplied scoped grant and protected results.
3. **Small `cat` and `wc`** using supplied file capabilities and bounded buffers.
   [FT131 formal contracts](FILE_TOOLS.md) are laptop accepted.
   [FT131-R1](FILE_TOOLS_RUNTIME.md) supplies the shared helper and guest clients;
   the focused runtime gate passed and merge to main is confirmed.
4. **General directories** (DR132 formal and focused runtime accepted): capability-relative lookup/create, bounded enumeration
   and atomic name updates. A directory is a distinct authorized namespace object;
   the existing numeric scope ID is not an implementation of one.
5. **Shell navigation, broader tools and redirection**, with explicit capability
   delegation to each child and no ambient host path fallback.

A browser-based development console is also recorded as a future path after
files and general directories. Its frontend, transport and detailed security
analysis remain deferred; it does not change the immediate sequence above.
See [the discussion note](Anka64-next-session-compiler-shell-ssh.md#future-browser-console--discussion-recorded-analysis-deferred).
Trust-anchor login and explicit session/capability delegation remain required.

Performance work will follow measured costs: lookup steps, bytes copied, integrity
checks, durable barriers, reclaimed bytes and latency under contention. Establish
correctness and workload baselines before changing indexes, caching or storage
layout; every optimization must preserve authority, snapshots and exact accounting.

## Concurrency semantics to specify first

The following requirements guide the roadmap. [FS129](FILE_SNAPSHOTS.md) now
formalizes the initial bounded subset: independent handles, positioned reads,
serialized writes, close/cancellation, recovery and reclamation. Refresh uses
close/reopen; shared-handle duplication remains unsupported. None changes R1 behavior.

| Operation or race | Proposed contract |
|---|---|
| Independent opens | Each handle has its own rights, cursor and pinned content version. |
| Reader versus publication | Existing reader retains a consistent snapshot; a later open selects the new head. Refresh/reopen is explicit. |
| Two writers starting at revision 10 | At most one publishes revision 11 under the expected-head check. The other receives a conflict; no silent merge, automatic overwrite or blind retry. |
| Position-independent read | Read an explicit bounded range of the selected version without modifying a shared cursor. `read_at` is an interface concept, not a frozen C signature. |
| Shared sequential cursor | If explicit handle sharing is supported, serialize each sequential operation through its progress commit; advance by actual successful transfer. Otherwise reject unsupported sharing. |
| Close versus admitted I/O | Closing invalidates that handle for new admissions. Previously admitted work retains its pins/buffer obligations until completed or cancelled under explicit authority rules. Close is not evidence of payload deletion or a quota refund. |
| Revocation versus read/commit | Specify check, publication and disclosure ordering. A snapshot does not freeze authorization. Already disclosed bytes cannot be recalled. |
| Refresh versus an operation | Change the handle's selected version only at a defined boundary; never splice bytes from two revisions into one read. |
| Crash/restart | Invalidate old live handles/operation tokens, preserve committed heads and charged obligations, and recover uncertain writes by exact outcome observation. |
| Retired-version deletion | Require an unselected retired version with no snapshot pins, admitted I/O or other retained references; refund once, only after confirmed physical deletion. |

A read of one file revision is not a snapshot transaction across several files.
Similarly, `write_at` would remove a cursor race but would not resolve overlapping
writes or expected-revision conflicts. Disjoint writes do not automatically merge.

Keep one authoritative backend owner. Multiple clients should call that service;
they must not bypass it by opening the physical payload files independently. A host
advisory lock is an implementation aid under the existing trusted-host assumptions,
not the guest's access-control mechanism or a distributed locking protocol.

## Threads: authority, synchronization and lifetime

A process may eventually host several execution contexts issuing operations at
once. Shared address space does not establish identical delegated rights. Model
these identities and lifetimes separately before choosing concrete ABI fields:

- Trust-anchor principal and owning process incarnation.
- Issuing execution context, including a future thread incarnation.
- Service session, live handle generation and any explicitly shared open state.
- Selected object incarnation, content revision and retained snapshot pin.
- Admitted operation identity, buffer custody and cancellation/completion state.

Fat pointers and generation epochs enforce important access and lifetime rules;
they do not alone serialize updates, prevent lost updates or provide transaction
isolation. The file service must also define operation ordering and publication.

Prefer independent handles or explicit-offset I/O initially. If duplication or
sharing is later supported, specify whether cursors are shared, which rights may
be attenuated, who can close each handle, and which final reference triggers
cleanup. Do not infer these answers from a Unix descriptor analogy.

Every outstanding I/O operation needs protected buffer custody. Prevent conflicting
mutation/reclamation of source bytes during a write and conflicting use of a read
destination during transfer. A generation check at admission alone is insufficient
if another execution context can mutate or free memory before completion. The
contract must define borrowing, pinning or an equivalent enforced exclusion rule.

The proposed close policy does not grant admitted operations unconditional
permission to disclose or commit. They remain subject to the chosen revocation
ordering. Cancellation must distinguish no effect, committed effect and uncertain
outcome. A cancelled or lost reply does not authorize resubmitting a write. Process
exit must retain cleanup obligations until operations and pins are actually settled.

## Tools as file-API clients

Tools receive explicit input-file capabilities, output capabilities and resource
allowances. A pathname is a name-resolution request within an authorized namespace,
not access authority. Standard input/output, redirection and pipes need explicit
bindings; none should become an ambient filesystem or execution grant.

| Tool | Initial behavior to implement | Boundary cases for acceptance |
|---|---|---|
| `cat` | Stream a stable version in bounded chunks | Empty/binary files, short reads, partial output, denied read, cancellation and downstream blockage |
| `wc` | Initially report byte and newline counts over a stable version; define any later word/text mode separately | Embedded NUL, chunk boundaries, missing final newline and large inputs without whole-file allocation |
| `grep` | Literal byte-pattern search over a stable version, with explicit bounded pattern/output policy | Matches spanning chunks, long lines, final unterminated line, binary bytes, no matches and output errors |
| `head` | Stop after the selected byte/line prefix and release the handle | Zero count, early EOF, very long lines and prompt cleanup |
| `tail` | Pin a version, obtain its length and read its final bytes/lines | Empty/short files, backward chunk boundaries and no implicit change to another reader's cursor |
| `tail -f` | Later: observe changes with a bounded wait/subscription and explicit follow policy | Append, rewrite, truncation, rebinding, missed events, disconnect, revocation and slow consumers |

Provide reusable protected byte-reader, byte-writer and incremental line-scanner
helpers. A line may exceed the I/O window; do not assume one read equals one line
or that a file is NUL-terminated text. Long-line reporting must have a bounded,
documented streaming/spooling/error policy. Storage bytes have no mandatory
encoding; Unicode, locale behavior and full regex syntax are separate features.

`grep` should search one revision by default and may report that revision with
results. It must not accidentally combine old and new content. A `tail` interface
may support positioned reads before the backend can make them efficient: today's
whole-payload checksum scan would still cost O(file length). State this limitation
until page integrity and caching are implemented and measured.

### Following a changing file

EOF is an observation about a particular version, not a permanent end of a stream.
A follower needs a way to observe new publications without an unbounded polling
loop. Notifications are hints unless the protocol guarantees otherwise; correlate
with durable revision information and detect gaps.

Following the object keeps the original identity. Following the name can encounter
a different object after replacement and requires fresh name-resolution and access
authorization. These are different modes, not interchangeable implementation details.
On truncation or rewrite, select and document whether to restart, notify or stop.
Do not claim append merely because the new file is longer: old prefix bytes might
have changed. Explicit atomic append can provide provenance for that decision;
otherwise validate the prefix or conservatively report a rewrite/gap.

Atomic append must select EOF and publish under the same serialization contract;
`seek(EOF)` followed by `write` is not sufficient. Specify all-or-fail behavior for
a bounded append record and how exact outcomes are observed after lost replies.
A slow follower cannot pin every old version forever. Charge retained versions and
buffers, bound its backlog, and provide explicit gap/backpressure/termination
behavior rather than silently dropping bytes or exhausting another owner's quota.

## Performance, databases and network placement

Measure bytes read/copied/written, bytes scanned for integrity, metadata commits,
durability barriers, retained/staged bytes, cache hit rate, queue depth and operation
latency. Measure these across file sizes, update sizes, reader counts, long-lived
snapshots and revocation/recovery cases. Remote stages additionally measure round
trips and wire bytes. No throughput figures have been established by R1 acceptance.

An eventual extent/page design can share unchanged content across versions. That
requires exact reference accounting, integrity bindings and recovery; it is not
merely replacing a copy loop. Reclamation must respect snapshots and in-flight I/O.
Caching must bind file incarnation and revision and still enforce current access
on new disclosure. No raw protected-pointer values belong in persisted payloads.

Batching/group commit may amortize persistence costs, but durable success remains
conditional on the required barriers. Work-accounting optimizations may pre-reserve
bounded batches durably; restart must conservatively retain or account for their
consumption rather than refill a budget. Do not remove durable accounting simply
to make reads faster. Queue, cache, pin and I/O allowances need explicit admission
and fair backpressure; larger static limits alone do not prevent saturation.

Keep database transaction semantics above the byte-file contract. Updating an index
and its data must be atomic at the chosen transaction level, not merely a sequence
of separately durable file writes. Later contracts must address isolation, write
conflicts, logging/checkpointing or an equivalent commit mechanism, and recovery.

Networking is a placement decision, not a requirement that each byte operation
becomes a remote call. A database service near its storage could receive queries
or transactions instead of exporting every page access. Remote file access remains
a distinct useful interface with its own consistency and failure contracts. Neither
is implemented by R1, and neither permits unlimited buffering or automatic retries.

Distributed authorization freshness, service/storage placement and login remain
separate concerns. A Zanzibar-style provider could support policy decisions, but
must not replace Fabric enforcement. Any cached authority or lease needs an explicit
revocation/partition contract; immediate revocation cannot simply be assumed during
loss of communication. Remote sessions authenticate through the configured trust
anchor. Independent SSH keys, paths or relation tuples do not establish Anka identity.

## Priority-0 formal packet and runtime handoff

[FS129](FILE_SNAPSHOTS.md) delivers definitions, positive/hostile witnesses, gate
registration and documentation. Its bounded model has one file, two handles and
two execution contexts, at most two admitted operations and one publication lane.
These are proof-model bounds, not production capacity limits. The packet covers
concrete interleavings and selected quantified laws; it does not claim induction
over all reachable states or a concurrent multi-file implementation. The witness
requirements carried forward into runtime acceptance are:

1. Independent handles/cursors and consistent snapshots across a head publication.
2. Exact owner, execution-context delegation, service epoch and generation binding.
3. Conflicting writers: one publication wins, the losing request cannot overwrite.
4. Bounded positioned reads and protected plain-byte buffer custody through completion.
5. Close, cancellation, process exit and revocation at admission/commit/disclosure cuts.
6. Snapshot pin accounting; exhaustion from slow readers; no reclamation while pinned.
7. Deletion/refund interruption, restart fencing and no budget/identifier reuse.
8. No authority from names, content versions, cached bytes or guessed handle selectors.
9. Framing of unrelated file/owner state and bounded admission/backpressure.

Use the accepted R1 contracts as a baseline. Do not silently reinterpret their
single-handle proof as a multi-client proof. Define explicit linearization points
and the supported ordering model; select fairness/liveness claims only with their
necessary scheduler assumptions. Future thread memory-ordering requirements need
their own refinement beyond an abstract interleaving model.

Rust builds and runtime tests remain laptop-run. FS129 and DR132 now supply
adversarial interleaving/recovery tests, and GF130/FT131/DR132 have actual protected
guest evidence within their bounded scopes. Thread/SMP execution and production
concurrency need separate refinement and acceptance. Existing
identities, installation selections, provider journals and accepted boot state
remain preserved. This roadmap authorizes no live enrollment, boot or Keycloak
administration operation.
