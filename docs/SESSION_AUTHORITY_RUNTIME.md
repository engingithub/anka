# SM149 — trusted protocol-independent session runtime

**Related implementation:** [SA148 trusted terminal integration](SIGNAL_TERMINAL_RUNTIME.md) builds on this accepted checkpoint; its separate [laptop acceptance](SIGNAL_TERMINAL_ACCEPTANCE.md) has passed.

**Selected runtime acceptance, 2026-12-22.** The [developer laptop runtime output](SESSION_AUTHORITY_ACCEPTANCE.md) confirms the focused tests, both storage preflights and exact compiler/guest regression. The full ordinary regression is not supplied. The developer's [formal output](SESSION_AUTHORITY_LAPTOP_KLEIS.log)
confirms all 373 positive and 373 hostile witnesses and eight structural
tests. The original [SM149 theory](SESSION_AUTHORITY.md) remains unchanged.
This packet implements its in-memory reference runtime. It adds no POSIX
semantics, transport, terminal protocol, guest ABI, or compiler feature.
No Rust build, type-check or tests were performed in the work environment.

## Boundary and source selection

The canonical baseline is the developer's Archive(20261222-162711).zip with
the accepted SM149 Kleis overlay. Both compiler implementations, their
effective source, the fixed-point comparator, the SA148 guest witness and
NE147/SA148/SM149 theories remain unchanged byte-for-byte. The new
[pin manifest](../config/session-authority-runtime-pins.json) checks 91
selected predecessor/compilation files, including ordinary NE147
session/syscall/policy/test paths and restricted application admission.
Changes to prior Rust sources are optional Kernel state, NE147 sealed
record variants and death/reap bridge, and extraction of the unchanged
operation outcome transition into a shared helper.

The [wland session design](https://github.com/engingithub/anka-wland/blob/main/docs/session-design.md),
[peer closure](https://github.com/engingithub/anka-wland/blob/main/docs/peer-closure.md)
and display-boundary ADR were reviewed as independent consumer requirements.
The reference runtime has no browser, HTTP, display or terminal policy.
The common service boundary is embodied by trusted host methods on Kernel,
like existing native provisioning. It is **not** a universal syscall
manager and does not expose these methods to protected guest programs.
The later trusted adapter must authenticate callers, independently select
root provisioning and transport/operation acceptance, and establish
actual backend quiescence before invoking retirement/settlement. A guest
numeric ID or assertion of authorization is not that adapter.

## Protected state and admission cuts

- Opt-in fixed record arena, stable subject accounts and exact actor
  registrations, fallibly preallocated. Ordinary Kernels and compiler
  runs do not allocate SM state. Monotonic nonrepeating u64 record IDs
  project to fresh formal SMId identities; physical slots may be reused
  after actual retirement, never old logical IDs. Overflow refuses
  publication. Actor binds stable subject to validated ProcessKey (slot,
  generation); service and peer actors in this slice are process-backed,
  with independently provisioned transport IDs.
- Separate session and membership, exact whole/member/route scopes,
  checked rights sets, eligibility (authenticated current actor),
  bounded parent lineage, same-scope attenuation and revocation. Lineage
  is checked in the protected registry; independent root provisioning
  cannot be inferred from membership.
- Independently provisioned one-use transport record. Attach consumes
  Ready; detach or whole-link failure marks it Retired, not session
  closure. Reattach requires exact detached lane and a fresh Ready
  transport with checked epoch advance. Receive EOF is not detach.
  Process death removes the actor, revokes its grants and detaches
  routes; stable membership and other participants are unaffected.
- Bind requires separately authenticated source permission and receiver
  consent through BIND and RECEIVE grants plus actual native reservation.
  Binding policy, receiver and opaque kind cannot be changed. Receipts
  retain exact route, binding, sequence and scalar opaque payload.
  Consume verifies exact receipt, independent current receive grant,
  original binding, active membership and actual ordered native head.
  CurrentOnly rejects old routes; RetainOriginal never relabels an
  accepted event. The take-next operation selects and consumes the
  protected head without an external queue or pre-take disclosure.
- Explicit trusted discard retires the exact backing event; discard-head
  selects the exact pending head for cleanup. Delivered/discarded receipts
  remain charged until separately reclaimed. A binding cannot be collected
  with retained receipts. Grant, lane, transport, member and session
  collectors enforce dependency ordering. In this conservative selected
  profile a route-bound operation must be collected before its transport
  is physically reclaimed. Logical close/remove disable admissions,
  do not kill processes or pretend the backend is quiescent.

## Sealed NE147 backing

Separate discriminants for SM-owned endpoints/events/operations prevent
ordinary NE147 EventGrant and operation lookup from accessing backing
records, even when an identity is guessed. There is no ordinary native
grant for a sealed endpoint. SM uses actual NE147 arena reservation, owner
accounting, checked cursor and channel records/bytes. It validates the
exact native occurrence before consuming or retiring it. Admission
preflights both registries and identities, then commits without further
allocation. No normal NE147 endpoint, post, take, native wait, terminal or
control permission is widened.

Operations retain immutable membership, requester, owning service and
session- or route-bound extent. Independent cancel/result grants are
reserved at trusted acceptance. Backing native status is the single
source of truth; ordinary NE147 and SM149 share the same pure transition
for commit, publish, cancel-no-effect and fail-no-effect. Native process
death requests cancellation as in NE147 (trusted lifecycle cut), never
inventing no-effect acknowledgment; unresolved operations prevent
recycling either participant's exact process slot. The owning service can
settle after close and ordinary quota exhaustion. Result read requires
original requester and exact grant. Trusted backend can retire a terminal
orphan with original service identity after requester death. No replacement
identity or recovery handoff is inferred. Native death retains sealed
records for checked SM collection rather than deleting custody by name.

Ordinary NE147 atomic wait is unchanged; SM149 does not yet install an
SM delivery wait, guest safe-point frame or terminal cancellation adapter.
SA148 integration must select those using existing protected waits and
the sealed receipt path. No direct backing IDs or unbounded guest polling.
Persistent recovery, service failover and cross-boot identity are not
implemented. Exclusive Kernel access serializes cuts; no proof of every
concurrent scheduler or adapter state is claimed.

## Resource policy audit

Select [session-authority.conf](../config/session-authority.conf) or set
ANKA_SESSION_AUTHORITY_CONFIG to a complete alternative file. The trusted
configure_session_authority operator API accepts an explicit validated
profile; enable_session_authority loads the selected file. Existing
ANKA_NATIVE_EVENTS_CONFIG stays independently effective. Invalid policies,
overflow, quota refusal and allocation failure cannot publish a partial
SM configuration, event or operation. No silent enlargement or fallback.

| Quantity | Selection and accounting |
|---|---|
| Ordinary records, bytes, cumulative work | Global, stable owner and session triples; each sealed allocation charges SM metadata and NE entry weight; both policies must admit. |
| Control records, bytes, cumulative prepaid work | Separate global, owner and session triples; one exact close reserve per session; precharge successful teardown/settlement/actor-death cuts at creation. |
| Subject and actor records | Explicit subject count, total actor count, actors per subject; metadata included in ordinary bytes and physical arena. Subject accounts retained for registry lifetime so reconnect cannot reset work. |
| Physical arena | arena_bytes checks actual Vec capacities and metadata with checked size_of; existing NE arena separately selected. Logical credits reclaimed exactly once; fixed physical capacity remains reserved. |
| Ancestry and work | max_lineage bounds parent walk; selected full-arena sizes including native arena determine conservative scan charge (sum of selected arena bounds) * (4 * max_lineage + 64) + 1, checked for overflow. Factors are charging schedule, not numerical quotas or elapsed time. |
| Identity/epoch | Nonwrapping u64 identity, sequence and epoch; actual ProcessKey generation preserved. Representation, not capacity selection. |

Ordinary attempted admission after authenticated scope resolution charges
owner/global and session work before semantic publication; unrelated
callers charge their own/global account without draining another session.
Prepaid control cuts do no allocation and survive data exhaustion. No
work refund on failed admission or retirement. Exact records serve as
single-use release evidence; IDs never repeat. Native process accounting
follows NE147; SM conservatively charges backing weight through receipt
collection. Trusted cleanup refusal and identity preflight have bounded
scans, not newly guest-dispatchable requests. A future exposed adapter must
meter external authentication, ingress attempts, waits, payload storage
and transport work. The selected payload is opaque u64, not an arbitrary
buffer.

## Evidence and laptop acceptance

Executed with the preexisting Kleis binary: 373/373 SM149 positive/hostile,
251/251 NE147, 213/213 SA148; original SM149 and NE147 Python checks passed.
Six new runner tests and structural preflight passed. See
[runtime formal log](SESSION_AUTHORITY_RUNTIME_KLEIS.log),
[predecessor log](SESSION_AUTHORITY_RUNTIME_PREDECESSORS.log),
[runner/preflight log](SESSION_AUTHORITY_RUNTIME_PREFLIGHT.log) and
[verification manifest](SESSION_AUTHORITY_RUNTIME_VERIFICATION.json).
No Rust parse/type/build/test or new guest acceptance was performed in the work environment. Subsequently the developer laptop passed the selected focused and guest-only checks on this implementation; see [the acceptance record](SESSION_AUTHORITY_ACCEPTANCE.md).

On the developer laptop after applying the overlay:

    bash scripts/check-anka110-session-authority-runtime.sh --focused

Checks selected profiles and pins, compiles the library test binary, runs
15 SM149 and 14 NE147 named focused tests, then TC145 and SA148 storage
preflights under the established configurable large storage profile.
The runner rejects empty, partial, duplicate and unrelated test results.
Existing host watchdog honors configurable startup/silence/phase/cleanup
limits and CARGO_TARGET_DIR (default reuses target/signal-adapter-build).
For the unchanged exact complete-byte compiler fixed-point witness and
both ordinary local guest adapter paths after focused acceptance:

    bash scripts/check-anka110-session-authority-runtime.sh --guest-only

Alternatively --guest runs the focused prefix and guest witness.
--full-regression runs the ordinary Rust suite (ignored guest witness
separate). --native is structural-only, never invokes Cargo.
Results under target/session-authority-acceptance contain source SHA
and selected policy hashes. --guest-only requires the unchanged SA148
exact generation assertions and both fresh path launches plus the
accepted 770520 AOM / 500208 linked-byte geometry; equal sizes alone
do not pass. The developer supplied successful output for both --focused and --guest-only; the later [integrated acceptance](SIGNAL_TERMINAL_ACCEPTANCE.md) also passed the full ordinary Rust regression.

## Next

The trusted reference terminal now consumes sealed SM149 receipts at safe
points and integrates native waits and scalar input cancellation/settlement.
The integrated runtime and full ordinary regression passed. Return to the
pinned source audit; HTTP, wlandd and physical terminal frontend wiring
remain independent integrations.
