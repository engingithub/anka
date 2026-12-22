# SM149 — protocol-independent session authority and lifecycle

**Subsequent checkpoint:** developer-laptop formal verification passed (373 positive / 373 hostile). See [SM149 runtime implementation](SESSION_AUTHORITY_RUNTIME.md) for current reference implementation and [selected laptop acceptance](SESSION_AUTHORITY_ACCEPTANCE.md). The full ordinary regression remains separate.


**Formal checkpoint, 2026-12-22.** A separate compositional Kleis model to be
accepted before completing SA148 trusted terminal integration. NE147's
existing contracts and syscall/runtime semantics remain unchanged. This
packet contains no session service, kernel changes, compiler changes,
network protocol or Rust implementation.

## Motivation and boundaries

A session is a logical relationship, not a transport connection, process,
process group, authenticated principal or unrestricted authority. A generic
session may have multiple participants, and a participant can have multiple
membership records in independent sessions. An attachment lane is scoped to
one exact membership; different lanes can coexist. A replacement transport
does not inherit the previous attachment's rights. The common model has
no terminal labels, HTTP methods, GUI objects, POSIX dispositions, concrete
protocol encoding, browser identity assumptions, or allocated ABI rights.

```mermaid
flowchart TD
    T[Terminal service] --> S[SM149 common session contract]
    H[HTTP service] --> S
    W[wlandd] --> S
    S --> N[NE147 exact events, waits and operation custody]
    S --> A[Protected authenticated grant registry]
    N --> K[Anka64 process control and scheduler]
    A --> F[Fabric and resource accounting]
```

SM149 defines semantic contracts that a trusted service can implement; it
does **not** require a universal kernel session manager. Reuse protected
Anka authority, event and operation primitives. Sessions cannot mint native
control authority, confer arbitrary access to endpoint memory, or bypass
restricted application syscall admission. Do not assign new syscalls based
on this theory.

## 1. Separate identities

- `SMId(slot,generation)` names an exact protected record incarnation.
  Session, grant, membership, lane, transport, binding, receipt, operation
  and allocation record types have distinct registry kinds even if their
  abstract numerical identities coincide. Equality is never authentication.
- `SMActor(subject,incarnation)` distinguishes stable authenticated
  principal from exact process, protected service or peer incarnation.
  Mapping credentials and registry entries to that actor is a trusted
  subsystem obligation, not a boolean supplied by an untrusted caller.
- Allocation requires a free exact identity, independent creation authority
  and actual reserve; session provisioning must also reserve initial
  authority and teardown control capacity. Logical retirement does not
  reclaim storage. Reuse only after quiescence and actual reclaim advances
  the generation; exhaustion permanently retires instead of wrapping.
- `SMMember` binds one session identity to one stable subject; explicit
  admission requires current session-scoped permission, verified subject and
  fresh reserved record. Removing that record disables its membership and
  attachment uses; a new admission needs a fresh record. It neither ends the
  principal's process nor changes other memberships.

## 2. Authority is independent, scoped, attenuating

The selected abstract scope types are a specific whole session, a specific
membership in that session, or a specific attachment route with exact
session/member/lane/epoch/transport/actor. The abstract set of rights is:

| Scope | Selected operational rights |
|---|---|
| Whole session | Admit member, remove member, close session |
| Particular membership | Attach, bind routing, receive |
| Particular attached route | Detach, emit |
| Each exact scope | Delegate, revoke, collect |

The masks in Kleis are finite encoding choices for these eleven rights,
not native or C ABI values, and not capacity limits. Every actual use
must resolve exact grant ID, current caller incarnation, scope, rights,
record state and live delegation ancestry. Scope-current is registry
existence/incarnation; open/active guards belong to each data operation.
A closed record can still have a separately authorized collector.

Creation authority is supplied by protected provisioning; root issuance
for any scope explicitly checks independent provisioning, allowed rights,
recipient and reservation. Selected delegation stays on the exact same scope,
links child to parent, changes holder only to an independently eligible
recipient, and can only narrow the right set. Creation of a grant for a new
member/attachment scope is a distinct provisioning operation, not retargeted
delegation. A grant from the previous execution never works for a new
incarnation of the same subject.

A revoke operation is exact-target and exact-scope. Its protected lineage
check invalidates descendant uses in the **SM149** grant registry, not
unrelated grants in NE147. No recursive graph implementation or proof of a
registry walk is claimed. The resolver must ensure an acyclic, authenticated,
bounded lineage and check ancestor revocation at each admission cut.
Removal does not revoke an independently provisioned session-wide grant by
name; such authority has its own grant and revocation. A session right
cannot imply arbitrary process control, endpoint rights or operation grants.

## 3. Attachment and exact provenance

An attachment route records exact session, membership, lane, epoch,
transport incarnation and actor. New lane creation starts at epoch one
(a representation choice). In the selected profile, explicit authorized
detach or authenticated whole-link loss changes attached to detached.
Receive EOF/half-close is not automatically whole-link loss. No direct
takeover of an active lane. Reattach needs the exact detached route,
verified current membership/actor (the actor may have a new incarnation),
new independently provisioned transport, selected resource reservation,
and strictly advanced non-wrapping epoch. An older transport cannot detach
or post for the replacement. Session-level administrative permission and
transport failure evidence are distinct.

Routing binds the exact source and target memberships, receiver actor,
endpoint incarnation and an opaque kind identity. Binding needs explicit
source permission, authenticated target consent, actual endpoint grant and
fresh reserved binding. The emitter is the authenticated route actor
with its exact route grant. The receiver has a separate exact member
receive grant. NE147 post/take admission is separate protected evidence;
a guessed route or a binding descriptor alone authorizes nothing.

An accepted occurrence retains an immutable receipt with identity, originating
route, binding, sequence and opaque payload identity. The protected ledger
authenticates it and records queued/delivered/discarded state. Strict order,
sequence allocation, actual payload storage and exactly-once receipt
resolution are refinement obligations against the real event registry.
The contract selects one of two explicit delivery profiles:

- **CurrentOnly:** admit only while exact origin attachment is current.
- **RetainOriginal:** allow historical origin without relabeling it, only
  when the original binding and receiver still match, both memberships
  remain active, session remains open, native exact take succeeds, and
  current receive authority is independently checked.

A stale queued receipt that must not be delivered can be explicitly
discarded using exact protected native retirement. Discard is not a
delivery and not itself a storage refund. Already delivered/discarded
receipts cannot be consumed a second time. The selected delivery profile is stored in the immutable binding and
receipt; the presented policy must match it. A caller cannot upgrade
CurrentOnly into RetainOriginal at take time. Protected storage and
publication of the policy remain runtime refinement obligations.

## 4. Distinct lifetimes and operational custody

Session closure is irreversible for that session identity, disables
data admissions/delivery, and authorizes neither pause nor termination
of participants. It is distinct from per-membership removal and transport
detach. It uses an independently reserved control cut. Duplicate close is
not a second transition. Queued data and ongoing operations remain in
custody until resolved. Collection requires exact collector authority,
actual retirement evidence, quiescence and no retained child records,
attachments, receipts or unsettled operations. Closing is not an assertion
that those predicates already hold.

An operation has its own identity, original requester incarnation,
owning service incarnation, session/member scope, and either session-bound
or route-bound extent. Admission needs explicit operation authority,
current authorized scope and independently reserved custody. A session-bound
operation may begin with the transport detached; a route-bound operation
requires the exact live route. Neither kind can silently be retargeted.
Cancellation is a separate exact operation grant; legitimate requests are
not evidence of no effect. Owning service alone can acknowledge a
quiescent no-effect cancellation/precommit failure. Commit can win before
cancellation acknowledgment and preserves its actual (possibly partial)
outcome. Publish changes status only, preserving value. A session may
close before service settlement; that fact does not erase the operation or
make its committed effects disappear. Actual recovery if an owning service
dies is outside the selected profile and must be separately authorized.
Result read requires an independent exact grant and original live requester;
a reconnect may be permitted only for the same exact requester, not
automatically for a replacement process. Collection needs actual terminal
outcome and quiescent retirement. No POSIX restart or interrupt policy.

## 5. Configurable resource model

All policy capacities are explicit arguments, no numerical runtime limits
selected by these theories. BitVec64 is the modeled identity/accounting
representation and overflow boundary, not an operator-selected quota.
SM149 uses checked unsigned addition for session, owner and global
aggregate retained-record counts, retained bytes and cumulative work.
Session and owner scopes may overlap; neither is assumed a subset of the
other, and each must fit within global usage. Both are charged atomically
with the global scope. Work is positive and attempted work stays charged
when semantic publication or allocation refuses. No partial allocation,
overflow or work refund. Logical detach/revoke/close cannot refund storage.
Refund takes exact token, allocation identity and charged-scope identity,
with authentic actual quiescent reclaim and sufficient balances. Token
consumption and refund are a single protected ledger transition.

Control/retirement requires independently selected record/byte/work budgets
and an exact pre-reserved control token. The close cut can use this precharged
reservation despite exhausted ordinary data/work allowance. It consumes
the reserve once after exact administrative grant admission. It cannot
exceed the selected reserved amount. Reservation admission is independently
checked for feasible bounds; any runtime must reserve at creation and
include real metadata, retained allocations, lineage walks, queue storage
and cleanup work (including control reservations) in overall accounting.
No hidden data quota can gate already-admitted control cuts. Cleanup
progress and scheduling fairness are future proofs under explicit selected
policies, not consequences of an SMT reservation check.

## 6. NE147 compatibility, not a replacement

SM149's common core and eight general families import only SM149 files.
The ninth `ne147` family imports the immutable NE147 theories. It
projects the restricted original terminal session onto SM149 open/closed
session state, attached/detached state and exact NE identity/application/
epoch. Verify commuting detach, reattach and close cuts, including
symbolic identities, all lifecycle phases, old epochs, refused authority,
dead application and overflow. The ingress check preserves NE terminal kind,
dedicated endpoint and explicit close receipt predicates. There is also
an explicit no-amplification gate: a session policy ANDs with genuine NE
process-control admission, cannot create it. Scope-aligned concrete cases
compare common generic detach/reattach/close and operation request, commit,
cancel, failure and publish projections. Reservation projections compare
the original checked NE account operations at valid summaries. Common
SM149 additionally rejects inconsistent scope summaries.

This is a projection/refinement of the original **restricted** contract,
not a proof that every implementation state of the multi-participant model
is represented by NE147 or that the existing NE147 code implements SM149.
The native kernel's actual binding service currently fixes one controller
and app. NE147 scalar occurrence replies do not encode attachment epoch.
The common theory proves preservation of an abstract authenticated receipt,
but a real adapter still needs an epoch-bearing ledger or equivalent
protected cursor/binding cut. A caller-supplied epoch/floor is insufficient.
The old NE contract for already accepted general events is not changed;
SM149 selected delivery policy is an additional bound-session routing layer.
The existing contract pin manifest verifies byte-for-byte NE147 and SA148
theories and witness files. No existing NE theorem/hostile witness was edited.

## 7. Evidence and limits of the formal checkpoint

**Formal gate passed in the work environment on 2026-12-22** with a
preexisting Kleis executable (no Rust rebuild). Developer-laptop confirmation
remains pending. See [solver and structural-test log](SESSION_AUTHORITY_KLEIS.log),
[verification manifest](SESSION_AUTHORITY_VERIFICATION.json) and
[predecessor regression log](SESSION_AUTHORITY_PREDECESSORS.log).

| Family | Positive | Hostile explicitly disproved |
|---|---:|---:|
| Identity | 25 | 25 |
| Membership | 26 | 26 |
| Authority | 41 | 41 |
| Attachment | 37 | 37 |
| Receipts | 46 | 46 |
| Lifecycle | 21 | 21 |
| Operations | 54 | 54 |
| Resources | 36 | 36 |
| NE147 refinement | 87 | 87 |
| **Total** | **373** | **373** |

All eight SM149 Python checks passed. NE147's original 251 positive and 251
hostile witnesses and six structural tests passed again; all 213 positive and
213 hostile SA148 Kleis witnesses passed again (formal gate only; no new
pinned-source inventory or Rust acceptance). All 37 original theory files
match their pinned bytes.

Nine split families use positive assertions and exact paired hostile
complements, with explicit denial witnesses and symbolic checks. No axioms
or assumptions. The common contracts are definitional transition equations
over protected record projections; actual registry membership, authenticity,
ancestry, reservation, order, receipt identity and quiescence parameters
are **trusted evidence obligations** at the serialized cut. They are not
a way to accept guest claims. The model does not yet prove an inductive
invariant over every reachable multi-session concurrent registry state,
persistent recovery, fairness, a concrete kernel ABI, or service code.

Use:
```bash
bash scripts/check-anka110-session-authority.sh
```

The runner checks deterministic witness generation and exact predecessor
hashes, then Python structural/negative-selector tests, then the exclusive
Kleis gate. `KLEIS_BIN`, `KLEIS_ROOT`, `KLEIS_TIMEOUT_SECS` are selectable.
The default broad formal gate includes the new selector once. Unknown,
timeout, parse/import error, missing/duplicate or merely failed hostile
witnesses fail closed. A passing formal gate is not runtime acceptance.
No Rust builds or tests are part of this packet.

## 8. Integration order

1. Accept SM149 formal gates on the developer laptop.
2. Select the **minimal** general session registry/protected service boundary
   needed for SA148. Refine exact epoch receipt provenance, independently
   reserved control, and separately authorized operation custody into real
   tests. Preserve NE147 and the already accepted local SA148 compiler and
   adapter tests. Keep existing syscall allowlists closed unless an admission
   is proved and explicitly selected.
3. Complete SA148 trusted terminal provisioning, safe-point delivery and
   actual I/O interruption settlement under those contracts; then reevaluate
   the pinned source blockers for nano.
4. Persistent HTTP and [wlandd](https://github.com/engingithub/anka-wland)
   are independent future consumers. Do not implement either now, assume
   a lost connection always ends a session, or add them to the nano critical
   path. Their policy choices (e.g. whether compositor state survives a lost
   link) belong above the common contract.
