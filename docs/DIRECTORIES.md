# DR132: protected directory trees and namespace publication

**Laptop formal acceptance passed:** 39 runner checks, 197 positive witnesses,
197/197 hostile assertions explicitly disproved. [DR132-R1 runtime](DIRECTORIES_RUNTIME.md)
has passed laptop compilation/execution acceptance; see
[the focused results](ACCEPTANCE.md#directories-runtime-accepted). The rest of this
page records the accepted formal specification.

Formal packet following the accepted and merged FT131 guest tools. This specifies
real directory objects and parent/child entries, not a reinterpretation of the
existing numeric scope ID as a working directory service. This formal packet itself
contains no runtime; DR132-R1 separately implements the service and guest ABI.
Neither packet migrates existing stores or operates on installed state.

## Namespace and tree semantics

A namespace contains a distinguished root and bounded object slots. An object
has an immutable identity/generation, a kind (file or directory), and a linked
entry consisting of its parent directory identity and exact component bytes.
The name is not the object's identity. Object IDs increase monotonically and are
consumed even when an admitted creation aborts; reclaimed slots get fresh IDs.
The model never reuses generations/identities to revive an old capability.

Names are exact nonempty byte components. NUL, slash, `.` and `..` are refused;
unused bytes in the finite representation must be zero. There is no case folding,
Unicode normalization, ambient root, implicit parent traversal or host path join.
Backslash is an ordinary component byte in this abstract namespace. A production
encoding may be wider but must preserve exact equality and canonical padding.

Every linked non-root object has an existing linked directory parent. Linked
names are unique within a parent; object identities are globally unique. Cycles
are invalid. Moving a directory updates its own parent/name entry while preserving
all descendant parent identities, file identities and open-file snapshots.
Moving a directory under itself or any descendant is forbidden. Root removal is
not an operation. A removed directory refuses further namespace operations through
its old capability; a moved directory's explicit capability remains object-bound,
subject to current policy. Moving a name alone does not revoke an independently
delegated object capability.

The first interface resolves one component relative to an explicit directory
capability. Repeated authorized descent supports directory trees. Full pathname
parsing, symlinks, hard links, mount points and shell current-directory conventions
are separate work. No name, enumeration entry or scalar object ID grants access.

## Authority and operation contracts

Directory capabilities use the existing GF130 opaque-carrier and actor checks.
`GFEntry` is reused as a logical registry-record carrier, with a directory-kind
identity and directory rights; it is not passed to a file-data operation as a
file handle. A runtime must enforce that kind distinction. The directory rights
below are a separate semantic domain from file READ/WRITE, despite reusing a
bounded bit mask in the formal record.

| Operation | Directory rights | Result / refusal rule |
|---|---|---|
| Lookup | LOOKUP (1) | Resolve an exact component to entry identity/kind, or authorized absence. Denied lookup never reports successful absence. |
| Entry metadata | LOOKUP + STAT (1 + 4) | Return entry identity, kind, parent and component. File length/content revision still require the existing file-service authority. |
| Enumerate | ENUM (2) | Bounded entry page with revision-bound continuation. A listing does not grant access to listed objects. |
| Create file / mkdir | CREATE (8) on parent | Exclusive creation of a new identity; existing names and unretired slots are refused. |
| Rename / move subtree | RENAME (32) on source parent and CREATE (8) on destination parent | Atomic move of the selected existing entry; destination must be absent. Both current grants must belong to the same actor/executor. |
| Unlink file / rmdir | REMOVE (16) on parent | Unlink a file entry, or remove an empty directory. Unlink cannot substitute for rmdir; nonempty rmdir fails. |

This first rename is **no-replace**: replacing an existing destination and treating
same-name rename as a successful no-op are not silently supplied. Atomic replace
needs its own old-target identity, pin, quota and uncertain-outcome rules.

Capabilities bind anchor, installation, policy, directory identity/generation,
owner/incarnation, executor/execution, and service session. Every operation checks
current evidence and expiry. Descent checks the exact parent entry and fresh child
authority; attenuation cannot expand rights. The root is explicitly delegated.
The model permits separately scoped source/destination grant contexts while
requiring their actor/executor identity to agree for cross-directory moves.

## Concurrency and contention

The initial publication policy is one authoritative namespace owner and one
admitted mutation at a time. A mutation carries the exact expected namespace
revision and next request serial. Serial allocation is a service responsibility,
not a grant created by a guest-supplied integer. Slot indices in `DRRequest` are
internal resolved-entry references under that expected revision, not a public
path or descriptor ABI. The adapter must bind them to the requested source entry.

Competing creates cannot both claim one name. After rename/unlink wins, a competing
operation built against the previous revision is stale. Cross-directory rename
checks both parents and changes one serialized namespace state; it cannot publish
an intermediate missing name or two independently committed halves. An ancestor
move cannot race with a stale descendant check and create a cycle: the expected
revision covers the tree used for that check. Explicit witnesses cover opposing
sibling moves: either move may win, the other stale request is rejected, and
retrying with a fresh revision still fails the ancestry check. Recovered self,
two-directory and three-directory cycles are rejected; a grandchild cannot become
its ancestor's new parent.

All mutations initially share one namespace revision. Consequently an unrelated
change can also invalidate a mutation or enumeration cursor. This is deliberately
coarse conflict detection, not a throughput claim. Later per-directory revisions,
locks or concurrent readers must preserve atomic cross-directory updates, cycle
checks, authorization and restart fencing. Two independent host writers are not
allowed to bypass this owner. The existing host lock/authority mechanisms need a
namespace binding in the runtime refinement; this theory is not a split-brain
consensus protocol.

Contention is bounded admission, not an unbounded queue: a pending mutation
refuses additional admission without adding a reservation. The client may retry
a known non-admitted conflict with fresh revision/authority, subject to runtime
scheduling limits. A pending/uncertain request cannot be retried as a fresh write.
The model charges admitted mutation work and each read/page attempt. It does not
prove scheduler fairness, starvation freedom, backoff, or denial-of-service limits
for an unlimited stream of refused mutation submissions.

## Enumeration under mutation

The cursor binds the exact capability, service session, namespace revision and
next slot. Each successful call returns at most one record in this finite model;
end-of-directory is a successful empty page, distinct from denial or stale-cursor
failure. An empty successful page is not returned for a revoked cursor. Denials
return no node data. A plain writable output buffer and exclusive custody are
required; pointer-containing storage and short buffers are refused.

An intervening namespace change makes the cursor stale, including rename and
unlink. Restart also fences the cursor. The caller must explicitly restart a
scan under fresh authority; a library must not silently splice two revisions.
Advancing one entry at a time bounds memory and work regardless of caller capacity.
`dr_page_step` carries both the result and work-decremented service state; likewise
`dr_lookup_step` is the state-carrying lookup entrypoint. The bare result functions
are internal predicates, not a way to bypass accounting.

A cursor's captured capability is logical trusted binding evidence, not a
serialized protected pointer in a guest byte buffer. A runtime codec must carry
only non-authoritative continuation information and recheck the supplied live
capability, or use an appropriate protected registry reference. The theory checks
page selection and buffer admission, not a completed binary codec.

## Mutation publication, uncertain outcomes and restart

`dr_begin` validates the namespace, both relevant grants, revision/serial, name,
shape, capacity and work. It creates a journal containing the old state, reserved
state and exact candidate. The reserved state consumes a request serial/work and,
for creation, a fresh identity and metadata reservation. It is blocked to new
namespace operations and does not expose the proposed entry.

`dr_publish_gate` rechecks current authority at the actual publication boundary;
revocation between preparation and commit refuses publication. Runtime receipts
must be produced only from this authorized publication procedure, not from a guest
Boolean. `dr_settle` then accepts only a verified committed/no-effect receipt bound
to the exact session, serial, request, actor and candidate. The whole candidate
appears on commit. A proved no-effect outcome releases only its reservation;
consumed request/object IDs and work remain consumed. Unknown/unverified outcomes
stay blocked and charged. A receipt cannot settle a different proposal or refund
an already settled journal twice.

Recovery may settle an already committed journal after caller revocation; it
reconciles durable facts rather than granting a new mutation. Giving those facts
to a caller remains an authorized observation in the adapter. After settlement,
verified recovery and quiescence increment the directory session, preserving the
namespace and fencing old capabilities/cursors. Session overflow refuses restart.
The underlying FS129 service retains its own restart and handle-fencing rules.

## Files, open snapshots and reclamation

DR132 changes name bindings. FS129 continues to own file bytes, versions, open
handles, I/O pins and payload accounting. `dr_retained_read` composes immutable
file identity matching with `sf_access`; it deliberately does not require the old
name to remain linked. Thus unlink/move does not revoke an independently held,
still-authorized file snapshot. A new lookup through the removed name fails.

Unlink/rmdir leaves charged tombstones. File metadata can retire only after exact
file identity, no live FS129 handles/flights/writer, no unsettled backend state,
and verified physical deletion are established. Directory retirement also needs
no directory references or admitted enumeration and verified teardown. Refund
happens once; the freed slot never resurrects its previous identity.

The deletion/refund observations are trusted adapter obligations, not a claim
that the current single-file service already exposes whole-file deletion. New
file creation must similarly provision and charge the exact backend object before
a name can be durably published. Runtime implementation must compose these steps
with existing durability/accounting, including interrupted preparation and orphans.
No name is published as success before its object is ready.

## Bounds, evidence and implementation obligations

The finite model has one root, three mutable object slots, eight-byte names,
one-record enumeration pages and 64 units of metadata charge per occupied or
reserved slot. It represents nested trees and subtree moves, not a flat namespace.
These values are proof geometry, **not proposed production depth/name/entry limits**.
Cycle checks cover all ancestors possible in this geometry. General runtime trees
need a bounded ancestor walk under the same revision/owner, using explicit profile
limits; these finite witnesses do not prove an arbitrary-depth algorithm.

The metadata limit is an already-admitted namespace sub-budget, separate from
pre-admitted FS129 payload/handle budgets. The parent ledger must prevent their
combined reservations from oversubscribing owner/global quotas. DR132 is not a
new allocator and does not prove that parent-ledger composition by itself.

Trusted observations include authentic opaque registry bindings, current scoped
evidence, custody, verified durable receipts, recovery/quiescence and physical
teardown. The adapter must derive them from the existing services. `dr_candidate`,
`dr_reserve`, `dr_abort` and other reducers are internal helpers; implementations
must enter through the checked admission/publication/settlement procedures.
Persisted state must pass `dr_shape` before use. No axioms are added.

Positive and explicitly false companion witnesses cover hierarchy, identities,
authority, name validation, creation, contention, subtree moves, stale enumeration,
uncertain outcomes, restart and snapshot retention/refunds. Selected quantified
word laws supplement the finite examples. They are not full trace induction,
disk-crash refinement, unbounded tree proofs or runtime acceptance.

## Formal gate and accepted implementation

```bash
bash scripts/check-anka110-directories.sh
```

The gate runs shared Python runner checks and only the DR132 positive/hostile
pair. Unknown, imports, missing witnesses and generic failures fail closed.
`KLEIS_BIN` and `KLEIS_ROOT` can select the existing installation. No Rust build,
provider operation, file-store migration or live identity change occurs.

The separate DR132-R1 runtime has passed laptop acceptance for the durable namespace
owner and guest binding: multiple named files, nested directories, bounded listing,
existing cat/wc on a looked-up file, competing name conflicts, subtree moves,
restart and retained open snapshots. Existing-store migration remains separate
work requiring an explicit preservation/recovery plan. Nano 9.3 remains the next
compiler target; see [roadmap](ORDINARY_FILES_ROADMAP.md) and
[nano target](NANO_COMPILER_TARGET.md).
