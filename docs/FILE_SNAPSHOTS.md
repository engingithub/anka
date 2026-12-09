# FS129: multiple handles, snapshot readers and safe reclamation

Formal packet, 2026-12-07 (America/Chicago). This implements priority 0 of the
[ordinary-file roadmap](ORDINARY_FILES_ROADMAP.md). It adds Kleis definitions,
positive/hostile witnesses and a formal gate. The accepted OF128-R1 Rust runtime
remains single-file, single-handle and host-local. No Rust code, concrete format,
guest C interface, threads, network service or installed state changes in the formal packet.

Laptop formal acceptance is now confirmed: 33 runner tests, 207 positive witnesses
and 207 explicit hostile disproofs. The subsequent [FS129-R1 local Rust service](FILE_SNAPSHOTS_RUNTIME.md)
is delivered separately with configurable capacities; its laptop runtime gate and
full release library suite passed (2,291 passed, zero failed, 24 ignored). OF128-R1 remains unchanged and uses its original format.

## Contract and bounded scope

Two independent handle slots refer to one file. Two version slots can hold a
selected head plus a candidate/retired version; a maximum of two admitted I/O
operations is modeled. Profile fields select smaller capacities within this
geometry. These are finite proof-model bounds, not a proposed production limit.
A configurable larger implementation needs a corresponding refinement or model
generalization; these witnesses do not establish safety for arbitrary capacities.

A handle binds its owner/process incarnation, delegated executor/incarnation,
service session, nonwrapping handle epoch, attenuated read/write rights, cursor
and immutable version. File/namespace identity is fixed by the service state and
OF128's current scoped evidence. Explicit execution-context delegation is required;
being in the same address space does not grant use of someone else's handle.
Shared-handle duplication is not introduced. One operation per handle serializes
sequential cursor updates; positioned reads leave that cursor unchanged.

The profile is fixed during a service lifetime. Handle/operation bookkeeping is
prepaid in the service charge; each retained or staged payload is charged once,
regardless of how many handles pin it. The `used` ledger must equal the service
charge plus all allocated version charges, including deletion-pending and
physically deleted but not yet refunded versions. `total` also includes a framed
other-account charge. This is one custodian account, not a new multi-owner quota
arbitrator or a measurement of host RSS.

## Records and their roles

| Record | Purpose |
|---|---|
| `FSActor` | Current OF128 context plus exact executor identity/incarnation and trusted delegation observation |
| `FSVersion` | Monotone content ID, logical revision, length, charged allocation and lifecycle phase |
| `FSHandle` / `FSToken` | Service-held open state versus presented selector; token fields still require authentic custody |
| `FSFlight` | Exact read operation serial, captured handle/snapshot, protected destination, range and cursor mode |
| `FSWrite` | Single admitted writer: source snapshot, expected head, target version, protected source, range and retained outcome |
| `FSProfile` | Immutable OF128 storage limits, handle/operation/version capacities and prepaid service charge |
| `FSState` | File head, two slots of each kind, write lane, service epoch, request/content watermarks, work/byte accounting, poison and unaffected peer |
| `FSRead` | State plus successful snapshot identity/count/EOF, or a denied result without disclosure |
| `FSDeletion` | Trusted physical-deletion receipt bound to namespace, object incarnation, content ID, exact charge and current service session |

`sf_well_formed` validates the ledger, selected head, version identities, handle
bindings, captured operations, candidate ownership and bounded occupancy. Public
state-changing operations require it. Internal construction helpers are not
independently admissible operations. IDs, names, CRCs or selectors never establish
authority by themselves. Existing OF128/CF119 checks establish buffer kind, live
allocation identity, bounds, byte-region classification and access rights.

## Opening, reading and closing

`sf_open` selects the current published head. It requires namespace lookup and
requested read/write rights, exact validated name, current delegated context,
a free handle slot, fresh nonwrapping epoch and work allowance. Existing handles
are never silently replaced or retargeted.

`sf_read_begin` captures the selected version and protected destination. It clips
count to the remaining file bytes. A positioned read takes an explicit offset;
a sequential read must start at that handle's cursor. Zero-byte transfers need
no buffer dereference. A positive request at EOF is distinct from a zero request.
Admission consumes a unique operation serial and work; exhaustion preserves state.

`sf_read_finish` requires the exact operation and actor, current authority,
verified bytes for the captured version, and continued custody of the exact
protected buffer. A valid different buffer cannot be substituted. Denial exposes
no bytes and preserves the pending obligation for cleanup. Successful sequential
completion advances only the corresponding still-live handle by the actual count;
positioned completion does not advance it. Another client's publication does not
change the captured snapshot.

`sf_close` stops new admissions and drops the handle reference. It does not delete
content or clear an outstanding read. The slot cannot be reused until its operation
settles. An already admitted read may finish after close only if its fresh authority
and custody checks still pass. Completion never reopens a closed handle.

`sf_cancel` is a trusted service cleanup event for an exact operation serial, not
a guest assertion that I/O stopped. It releases the I/O reference only after
confirmed quiescence. Close and confirmed cancellation remain possible after
revocation; they disclose no file contents and grant no new authority. Process
exit composes owned-handle closure with this quiescence discipline. An uncertain
write cannot be discarded merely because its issuing process disappeared.

## Publishing and observing outcomes

A writer must hold the current head version and supply its expected revision.
`sf_write_begin` reserves the full new payload charge in a free version slot,
consumes work and fresh request/content IDs, and occupies the sole write lane.
The source snapshot remains pinned even if its handle is closed. A reader on the
other handle can remain in flight. Contention, stale heads, insufficient quota,
unsupported buffers and exhausted counters preserve the input state.

`sf_publish` requires the admitted source/target, current delegated write authority,
exact borrowed source buffer, verified candidate bytes and D110 durable completion.
It switches the selected head and advances the writer's still-live handle to the
new version. Other handles and admitted reads retain their old versions. The old
version remains charged. There is no automatic rebase, merge or blind write retry.

Publication and reply disclosure are separate boundaries. `sf_outcome` permits
observation of the latest exact caller-bound write result under current authority;
it does not execute the write again. A later revocation can deny this observation
without undoing the committed effect. Query observation is a predicate in this
packet, not a new transport or free unbounded RPC facility. A runtime must bound
its request work independently. Ownership transfer to a new process/executor
incarnation after process death is not authorized by this model.

## Pins, deletion and exact refunds

`sf_pins` derives references from both live handles, both admitted reads and the
active writer's source. It is not a caller-supplied counter or a trusted
"no readers" boolean. Handle and I/O references are distinct even when they refer
to the same version. The payload is charged once until all obligations are gone.

| Version phase | Meaning | Refund allowed? |
|---|---|---|
| 0 | Free slot; old identity is not live | No duplicate refund |
| 1 | Published payload; selected or retired | No |
| 2 | Admitted private candidate | No |
| 3 | Unselected, unpinned version admitted for deletion | No |
| 4 | Exact deletion and directory settlement confirmed | Only with a durable accounting commit |

`sf_delete_begin` requires a published, unselected version with zero derived pins
and available work. A selected head or private candidate cannot enter deletion.
`sf_delete_confirm` checks the complete trusted deletion receipt and retains the
charge. `sf_refund` frees the slot and subtracts the exact charge from both ledgers
only at the durable boundary. A repeated receipt/refund cannot free a new version
or refund twice. Reuse of the slot allocates a fresh monotone content ID.

Slow readers therefore retain charged versions and can exhaust the configured
version slots or byte allowance. The result is explicit backpressure/denial, not
eviction of a live snapshot. Initiating deletion requires budget; completing an
already admitted deletion/refund does not replenish or consume a new work unit.
This safety model does not promise eventual reclamation under exhausted work,
indefinite readers or an unfair scheduler.

## Recovery and linearization obligations

The abstract transitions are serialized service steps. This is an interleaving
model, not proof of CPU memory ordering or a lock-free implementation. A backend
implementation must establish these boundaries:

| Boundary | Required ordering/evidence |
|---|---|
| Open/read admission | Snapshot selection, handle/operation registration, custody and accounting are one controlled step. |
| Close | No later admission uses the closed handle; previously admitted operations retain their obligations. |
| Read disclosure | Current scoped authorization and exact buffer/snapshot verification are serialized with release of the bytes. |
| Publication | Source/expected-head validation and durable head selection obey D110; no early success. |
| Reclamation | Unselected/no-pin validation excludes new acquisitions while physical deletion is in progress. |
| Refund | Physical deletion precedes durable ledger release; errors preserve an old or new complete ledger, never partial counters. |

`sf_uncertain` poisons an admitted write at an observed D110 phase. A poisoned
operation cannot be reclassified to an earlier crash phase to erase its outcome.
Recovery before rename keeps the old head; at the rename/barrier uncertainty it
may select old or new; after durable completion it must select new. The chosen
head must be valid and settled and outstanding I/O must be fenced. All live
handles/flights are invalidated under a fresh nonwrapping service epoch. Work and
request/content watermarks are preserved. The private candidate becomes either
the new head or an unselected charged version; recovery itself never refunds it.

Restart after physical deletion also retains the charge until the separate refund
commit. `sf_refund_recovery` restricts an interrupted ledger update to the exact
charged or refunded successor, using D110's crash choices. No arbitrary balances
are accepted. Repeating recovery must not replay a refunded allocation.

The modeled state includes volatile capability/custody information to describe
pre-crash obligations. It is not a serialization format. A runtime must persist
only the required durable metadata, fence lost I/O and reconstruct trusted current
authority separately. Serialized pointer or handle bits cannot restore access.
Trusted-host/local-filesystem assumptions remain those of OF128/D110; rollback,
malicious storage, distributed revocation and split-brain writers are not solved.

## Defining witness and validation scope

The named fixtures walk through: reader A opens version 1; writer B also opens;
A admits a read; B reserves and durably publishes version 2; A completes from
version 1; A closes or closes before completion; its final I/O settles; reader C
reuses the handle slot with a fresh epoch and selects version 2; version 1 enters
deletion, gets a confirmed deletion receipt and is durably refunded. Another
write reuses its physical slot with content ID 3, so an old receipt cannot act on it.

Positive and hostile pairs also cover delegated contexts, independent cursors,
positioned short reads, zero/EOF, substituted/stale/protected-cell buffers,
conflicting writers, quota/slot/watermark exhaustion, revocation at completion,
close/cancel races, all D110 write crash choices and deletion/refund interruption.
Small quantified laws cover selected-head/pin exclusion from deletion and cursor/
closed-handle preservation. Concrete trace states check structural invariants.

This is not an inductive proof for every reachable state or arbitrary client count,
and a negated hostile witness is not an implementation fuzz test. Physical bytes
remain abstract immutable content identities; OF128's byte laws and the backend's
integrity/copy checks must be refined by actual code. Current authority, authentic
custody, execution delegation, exclusive buffer borrowing, byte verification,
physical deletion and quiescence are trusted implementation observations. They
must never be accepted as booleans supplied by untrusted guest code.

Run the formal gate on the laptop:

```bash
cd /Users/enginatik/git/cee/anka
bash scripts/check-anka110-file-snapshots.sh
```

It uses the existing `KLEIS_BIN`/`KLEIS_ROOT` overrides or laptop defaults. It runs
Python gate-wiring regressions and `--only-file-snapshots`, rejecting unknown,
missing, duplicated, failed, timed-out or improperly reported assertions. The
900-second per-file allowance accommodates complete nested-state checks; timeout
is a failure, never evidence of disproof. No Rust compilation or runtime command
is performed. See [the acceptance record](ACCEPTANCE.md#file-snapshots) for results.

The [FS129-R1 runtime packet](FILE_SNAPSHOTS_RUNTIME.md) now supplies the bounded
local service with configurable capacities and explicit recovery. Laptop host-client
interleaving and recovery acceptance passed. [GF130](GUEST_FILE_INTERFACE.md) adds
the guest boundary contracts, now laptop accepted. [GF130-R1](GUEST_FILE_RUNTIME.md)
delivers the minimal C binding and guest lifecycle, now laptop accepted and merged.
Neither packet implements threads or the larger filesystem roadmap.
