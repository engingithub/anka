# FS129-R1: local multi-handle snapshot service

Implementation delivered 2026-12-07 (America/Chicago); **laptop runtime acceptance
is confirmed** by the supplied test log and developer report. The gate passed
33 runner tests, 207 positive witnesses, 207 explicit hostile disproofs, 23 FS129
Rust tests, 18 OF128 tests, 16 D110 tests and four real-binary subprocess checks.
The full release library suite passed: **2,291 passed, zero failed, 24 ignored**.
That log alone did not establish a merge. The implementation is now verified
in the inspected merged main revision; see [the current audit](STATUS_AUDIT_2026-12-13.md)
and [original acceptance](ACCEPTANCE.md#file-snapshots-runtime).

The new `ordinary_file::snapshots::Store` manages one ordinary byte file with
configurable independent handles, admitted read operations and retained versions.
It uses the existing D110 filesystem barriers, checksums and backend lock helpers.
The accepted OF128-R1 store and its `ANKAOF01` format remain intact. This service
uses `ANKAFS02` and exclusively provisions a new directory; neither API silently
converts an existing store, replaces installed selections or resets identities.

## Clients, versions and buffer custody

One custodian owns the private backend directory. Methods require `&mut Store`,
serializing admission, head publication and reclamation. Different `Actor` values
identify owning process/incarnation and delegated executor/incarnation. An opaque
handle binds a service instance, persisted session, slot and nonwrapping epoch.
The trusted `Evidence` adapter checks current namespace/policy, exact actor,
selected content version/revision, rights, operation and range. An unknown verdict
denies. Numeric IDs and pathnames are not access grants.

Independent opens select the current immutable version and start at cursor zero.
Writes advance only the writer's handle; existing readers continue to select their
original version. A stale writer receives a conflict instead of overwriting a
newer head. Refresh currently means close and authorized reopen. There is no
implicit sharing or duplication of a handle between executors.

`begin_read` accepts a protected-by-Rust `&mut [u8]` destination and returns an
opaque `ReadTicket` that keeps that exact buffer exclusively borrowed. `None`
offset selects sequential I/O; `Some(offset)` selects positioned I/O without moving
the handle cursor. Each handle admits at most one read operation at a time; seek
and write refuse while it is busy. Completion validates the captured version's
checksum into private storage and obtains fresh disclosure authority before copying
any bytes to the destination or advancing the cursor. EOF and zero-length requests
remain distinct. Denial leaves the output and cursor unchanged.

Close prevents new admissions but does not clear admitted reads. A closed slot
cannot be reused until its read completes or is cancelled. Completion after close
requires current authority and never reopens the handle. `cancel_read` uses the
exact ticket and actor; it can release the pin after revocation. It is safe to
cancel because this implementation has no background I/O using the buffer. The
one-call `read` convenience method cancels its ticket on failure. Dropping an
unfinished ticket alone conservatively leaves the service pin; service restart
fences abandoned tickets. Automatic process-death notification is not implemented.

Writes use synchronous immutable Rust slices within the serialized call. They
reserve the candidate's full charge durably, copy the previous payload, apply the
bounded overwrite, synchronize bytes, recheck current authority and durably publish
one new head. The write source is borrowed for the call. Other handles may retain
admitted reads across it, but the API does not expose a suspended asynchronous
write ticket or implement a thread scheduler. An error after reservation poisons
the store until explicit reopen/recovery. A lost reply never authorizes replay;
`outcome` observes only the latest exact actor-bound request under current authority.

These host Rust borrows are not themselves a guest Fabric ABI. GF130 now
provides the [minimal protected C bridge](GUEST_FILE_RUNTIME.md), validating
pointer metadata, plain-byte cells, bounds, generations and custody before
transfer. Its one-open-handle synchronous envelope does not expose the full
multi-handle/asynchronous host API. The demo's lab authority is not the
production trust-anchor adapter.

## Configurable, immutable resource profile

[config/ordinary-file-snapshots.conf](../config/ordinary-file-snapshots.conf) supplies
an example, parsed by `Profile::parse`. Unknown/duplicate/missing keys, arithmetic
overflow and invalid geometry are refused. Provisioning persists the exact profile;
reopen must supply the same one. Editing the file is not an online resize or a quota
increase for an existing store.

| Field | Meaning |
|---|---|
| `handles` | Number of independent handle slots |
| `operations` | Maximum admitted reads plus the active synchronous writer; at most `handles` |
| `versions` | Maximum simultaneously charged published/staged/deletion-pending payloads |
| `max_payload` | Maximum file length in bytes |
| `window` | Maximum transfer size and bounded I/O scratch window |
| `owner_bytes` | Custodian account ceiling for service bookkeeping and payload charges |
| `total_bytes`, `other_bytes` | Global ceiling and fixed charge belonging to other accounts |
| `work` | Initial durable operation allowance; reopening does not refill it |

Service bookkeeping is prepaid from checked record/handle/operation/window geometry.
Each payload is page-rounded with metadata overhead and charged once irrespective
of pin count. This is a conservative accounting model, not host RSS measurement or
per-caller scheduling fairness. All allocation/counter arithmetic is checked at the
resource boundary. Allocation failure is refused where fallible buffers/tables are
reserved; as elsewhere in this host backend, Rust allocator failure during ordinary
state cloning is not converted into a guest-level error.

The version capacity measures current occupancy, **not lifetime write count**.
Reclaiming an old version frees capacity. Mutation IDs and read-operation IDs have
separate persisted nonwrapping high-water marks; reclamation never resets them.
The implementation has no two-client production ceiling. The bounded two-slot Kleis
witnesses are not a general proof of this larger dynamic Rust implementation.

## Durable catalog and reclamation

`snapshots.record` is a canonical checksummed record whose bounded size is derived
from `versions`. It holds the exact profile, namespace and name, current head,
version catalog, charged bytes, work, session, request watermarks, pending mutation
and latest outcome. It contains no live handles, borrowed memory or pointer bits.
`snapshots.pending` is the temporary atomic replacement record. Payloads remain
plain files named by monotone content ID. Private permissions, ownership, no-follow
opens and rejection of symlinks/hard links protect the trusted local backend.

Pins are derived from live handles, captured read operations and the active
mutation source; callers cannot assert that a version is unpinned. `reclaim` is a
trusted custodian maintenance operation, not a guest unlink command. It refuses
the selected head, any pinned version and private candidates.

1. Commit a deletion intent while retaining the exact charge and consuming work.
2. Delete the unselected payload and synchronize the parent directory.
3. Commit removal from the catalog and the exact owner/global charge refund.

If interrupted after physical deletion, the intent still carries the charge.
Reopen accepts an absent payload only for a private reservation/deletion intent;
an absent published payload is corruption. Recovery settles the selected catalog,
fences old handles/tickets, aborts an unselected private mutation, and resumes
recorded deletions before refunding. Refund recovery uses the selected whole old
or new catalog, so repeated reopen cannot refund twice. A later write gets a new
ID; old reclaim requests cannot target the replacement.

The physical-deletion confirmation is a synchronous internal barrier result.
It is not a boolean accepted from a client, nor a separate guest receipt format.
The abstract FS129 deletion-confirmed phase corresponds to the interval after this
barrier and before the refund commit; its durable predecessor is the deletion intent.

No background collector silently evicts snapshots. Slow readers can cause version
or byte exhaustion. Initiating reclamation consumes work; finishing an already
recorded deletion does not require fresh work. There is no guarantee of eventual
cleanup with indefinite readers or exhausted admission budget.

## Laptop acceptance

The following commands passed on the laptop; they are retained for reproduction:

```bash
cd /Users/enginatik/git/cee/anka &&
bash scripts/check-anka110-file-snapshots-runtime.sh --rust &&
CARGO_TARGET_DIR="$PWD/target/file-snapshots-build" \
  cargo test --release --lib -- --test-threads=1
```

The gate runs the accepted formal checks, 23 new `fs129_` Rust tests, existing
OF128 and D110 regressions, a production binary build and four real subprocess
checks. All passed in the supplied laptop log; no Rust was run for GF130 delivery.
Fault injection covers reservation, partial bytes, payload synchronization,
publication rename/durability, deletion intent, physical deletion and refund
rename/durability. These are controlled interruptions, not physical power-loss tests.

For a retained witness, select a **new** directory:

```bash
target/file-snapshots-build/release/anka file-snapshots-demo exercise \
  --directory target/file-snapshots-lab-01 \
  --profile config/ordinary-file-snapshots.conf --lab-authority

target/file-snapshots-build/release/anka file-snapshots-demo read \
  --directory target/file-snapshots-lab-01 \
  --profile config/ordinary-file-snapshots.conf --lab-authority
```

The exercise admits a reader on version 2, closes its handle, publishes version 3,
refuses premature reclamation, reads version 3 through a new handle, completes the
old read from version 2, then deletes/refunds version 2. The separate `read` process
checks retained version 3 and accounting. These are deterministic host-client
interleavings, not concurrent guest processes or IPC transport tests. Do not repeat
an uncertain `exercise`; preserve the directory for inspection.

## Directory boundary and follow-up

Within FS129, `Namespace.directory` remains a scope identifier and the service
binds one validated component name to one file. The separate
[DR132-R1 custodian](DIRECTORIES_RUNTIME.md) composes these stores into durable
directory trees with capability-relative lookup/create, bounded enumeration,
atomic no-replace subtree moves and unlink/rmdir. Its focused laptop runtime gate
passed; no existing FS129 store is automatically migrated. A pathname alone never
establishes authority.

[GF130-R1](GUEST_FILE_RUNTIME.md) supplies accepted and merged protected C bindings.
[FT131-R1](FILE_TOOLS_RUNTIME.md) supplies accepted and merged bounded cat/wc clients;
DR132 also exercises them on a resolved nested file. Explicit truncation, atomic
save replacement, append/follow, efficient extents/caching, database transactions,
remote ordinary-file access and thread scheduling remain separate milestones.
