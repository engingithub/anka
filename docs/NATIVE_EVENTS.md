# NE147 — native events and process control (Kleis architecture contract)

**Scope:** native Anka64 semantics, independently of the C library and nano.
This is a formal architecture checkpoint, not a runtime implementation or an
allocated ABI. NE147 is a separate native-events milestone, not the number
of the upcoming array-count compiler task. The kernel must not adopt POSIX
signal semantics merely to make a third-party application compile.

## Foundation and architectural separation

Anka64 already has protected architectural events and interrupt delivery.
The protected event frame and ERET behavior in `src/anka64/core.rs` and
[anka107_pointer_events](../theories/anka107_pointer_events.kleis) remain
foundations. The process table (`ProcessKey` in `src/anka64/state.rs`,
`ProcessState` and `finish_process` in `src/anka64/os.rs`) has
Running, Zombie, Free and Retired phases. Device-event wait already has a
capability and cursor contract. These are **not** application signals.

The new architecture distinguishes four kinds of action:

| Plane | Authority and meaning |
| --- | --- |
| Architectural fault or interrupt | Existing protected supervisor path; not a guest notification or arbitrary guest recovery from protection failure. |
| Application notification | An authenticated post to a particular owned endpoint; delivery occurs through an explicitly authorized receive, wait or optional upcall. |
| Process control | Separate exact-process grants for request shutdown, force end, pause and resume. Does not require a notification channel. |
| Service operation | Exact operation identity and owning service decide commit, cancellation and result publication. Neither process identity nor an event implies operation authority. |

```mermaid
flowchart TD
    D[Device or terminal service] -->|Scoped post grant| E[Typed event channel]
    P[Application] -->|Receive or atomic wait| E
    E -->|Optional safe upcall| P
    A[Authorized controller] -->|Exact process control grant| S[Scheduler lifecycle]
    F[Architectural fault] --> S
    P -->|Operation capability| O[Owning service]
    O -->|Authenticated completion| E
    S -->|Quiesce then reclaim| R[Protected resource accounting]
```

Process keys identify incarnations, not authority. Slots and process
generations follow the current u64-index/u32-generation abstract model;
endpoint, cap, wait, operation, frame and session epochs use conceptual
64-bit words. The protected registry must resolve actual table membership and
generations. Abstract rights bit sets and constructors are neither guest
representations nor wire/ABI numbers. No raw callback addresses, anonymous
broadcast, numeric PID authorization, global registration, implicit parent
rights, process group, default signal dispositions or signal masks are added.

## 1. Authority and lifecycle of endpoints

Create explicitly typed endpoints, with a protected owner and generation.
Post, receive, and delegate are different rights, and control is a different
capability type. Delegation attenuates rights, changes only the authorized
holder and requires a fresh cap registry entry. It cannot retarget or enlarge
rights. Every admission binds exact grant identity, current caller,
target incarnation, and registry validity. Source identity on an occurrence
comes from the admitting boundary; receiver admission is checked again.
Revocation prevents future admitted posts; already accepted records remain
under their original immutable receipts unless the channel is closed.

Close immediately removes the right to route or deliver. Outstanding
resources remain charged until actual reclaim/quiescence. Reopen only a
free new incarnation; generation exhaustion retires the slot instead of
wrapping. The registry must bind receipt identity to exact source,
channel, sequence, payload and accounting scope.

## 2. Ordered occurrences and latest state

Two explicit channel types:
- **Ordered:** every admitted occurrence has a distinct monotonic sequence,
  even for identical payloads. Receive consumes the exact ledger head.
  Repeated/forged/stale acknowledgments cannot consume a different head.
- **Latest state:** explicitly selected state updates (for example geometry)
  replace a pending version with a newer one. Acknowledge only the current
  exact version; an old receipt cannot erase new data. Reserve replacement
  custody before publication; old retained memory remains charged.

Full queues, insufficient charge budget, wrong channel types and exhausted
sequence counters fail explicitly without changing the logical ledger.
No universal coalescing or numeric event namespace. The queue proof models
the summary (head, next, bytes) and validates the prospective state before
publication, not the unbounded payload list. Runtime refinement must supply
the authenticated association between each head receipt and actual size.

## 3. Resource and work accounting

Admission atomically checks configurable local, owner and global ceilings
for concurrent records, charged bytes and cumulative work. No wrap or
partial reservation. An admitted attempt may charge work before a later
semantic denial; work is never refunded. Logical dequeue, cancellation,
detach and process death are not sufficient to refund retained allocations.
A protected retirement token binds scope and charges; consuming the token
and refunding actual resources is one transaction. Replays, mismatches
and underflow change neither account nor token. The ledger must retain the
consumed marker itself; a copied guest token is not reclaim evidence.

Future implementation policy must configure and validate endpoint counts,
mailbox/record/payload capacities, retained/completion/wait/frame slots,
per-owner/global charges, work and scheduling quotas, teardown budget and
reserved scheduler/control capacity. It must account for allocations
including rejected semantic attempts, temporary replacement custody,
in-flight callbacks and retired resources until reclaim. Control/fault
transitions must use reserved protected metadata rather than notification
queue space; exhaustion must never silently drop a recognized control
operation. No numeric runtime capacity defaults are selected by this packet.
The u32/u64 maxima are representation bounds, not operator quotas.

## 4. Process control

Running is the durable live lifecycle phase. Paused, blocked, active upcall
and shutdown-requested are independent flags, not new durable slot states.
An ordinary process is schedulable only when running and neither paused
nor blocked. RequestShutdown latches a cooperative request. It need not
terminate the program and carries no time guarantee. Pause preserves the
accepted wait and private callback context; resume does not unblock an
uncompleted wait. Completion while paused clears only the matching wait.

ForceEnd is non-cooperative at the next serialized safe scheduler boundary:
it cannot be masked, handled, ignored, or delayed by a full ordinary
mailbox or an active callback. An authorized force end produces a terminal
Zombie with an immutable reason. Exit/fault are separate observed kernel
transitions; no return to the old execution context is allowed. Revocation
and cleanup of outstanding operation/frame/endpoint authority must be
coordinated with terminal transition; late completions cannot revive it
or affect a replacement incarnation. Reaping needs separate collector
authority, actual cleanup and quiescence; only then can the generation
advance and a fresh slot be spawned. Exhaustion retires, never wraps.
Existing orphan-subtree cleanup rules are not changed by these contracts.

This is a safety model at a serialized boundary, **not a global liveness
or real-time proof**. Refinement must ensure boundaries are reachable without
guest cooperation (including continuously executing, paused or blocked
guests). It must reserve the control and retirement budget independently
of the ordinary event mailbox and prove fair/bounded service under the
selected scheduler policy. A denial or deferral before that cut is not a
successful force end. No asynchronous execution-context mutation is assumed.

## 5. Native delivery: wait first, optional bounded upcall

The primary application interface is poll/receive or atomic check-and-install
wait. Ready returns without creating a wait; would-block is explicit.
If empty at the observed current cursor, install an exact freshly allocated
wait token at the **same serialized cut**. A future cursor is denied; an
empty ledger with a stale cursor requires resynchronization by authorized
poll, not an unqualified sleep. Wake only an active exact receiver,
endpoint incarnation and token on authenticated ready evidence with an
advanced cursor. Wake, wait-marker update and token retirement must be
one serialized transaction. Concurrent ready-before-wait and post-after-wait
must both be covered by the runtime integration tests.

Optional upcalls are not needed for native delivery or for control. They
are separately enabled, bounded, non-nested notifications on a validated
live typed entry in the exact image and process context. Deliver only at
a native safe point, outside critical regions and with reserved private
frame capacity. The runtime must atomically consume the admitted occurrence,
save the actual complete protected context and set the active marker. The
handler may only perform bounded authorized flag stores, acknowledgments
and nonblocking posts in this proposed profile; ordinary file mutation,
allocation, blocking and lock acquisition are deferred to regular dispatch.
No arbitrary reentrant C path is promised.

Return validates the active marker, private snapshot identity, process,
context/domain/image identity, exact frame token, liveness and unwind.
A successful return consumes the marker; a duplicate or forged return
cannot restore the context. Existing protected register values/kinds,
PC, flags, call/return frames, privilege and protection metadata must be
bound to the private snapshot. The model checks **snapshot identity**,
not each saved word, and requires actual restored accesses to respect live
authority, not to resurrect revoked rights. This is a refinement obligation
against P107, not a new hardware event or ERET implementation.

## 6. Cancellation and completion

A live operation is named by exact requester incarnation, owning service and
operation generation. Cancel grants are scoped to that operation. Request
cancellation only latches a request; it is not proof that any external
effect was prevented. Owning service may acknowledge cancellation only at
the precommit boundary after quiescence and evidence of no effect. If
commit wins the race, the immutable outcome (including partial effects)
must be published as such, never replaced with cancellation. A precommit
failure requires no-effect and quiescence evidence. A committed but not yet
published operation is still in flight to its observer. No publish can
overwrite a different result, and no reclaim before terminal outcome,
quiescence and actual retirement. Notification delivery is not itself
the commit; a full event channel cannot rewrite a committed operation.

## 7. Terminal session lifecycle

Terminal geometry, attention and explicit-close notifications bind to
specific typed event channels. A transport attach/detach is independent
of application lifecycle. Loss of browser/HTTP connection does **not**
terminate or pause the editor, erase a buffer, or grant control authority.
Authenticated reattach uses the exact logical session and new attachment
epoch; late actions of the old transport cannot close or notify the
replacement. Explicit session closure is terminal for that session,
not a force end of its application, and may emit a close notice only
at the protected authorized close cut. The runtime must consume the
authenticated close-cut receipt once and never purport to deliver a notice
from an arbitrary transport failure. Geometry may use latest-state delivery;
attention can use ordered records. No process group or foreground PID model.

## Formal evidence and boundary

The seven split families import a common native-only core. No axioms or
assumptions are introduced; witness complements must be explicitly
disproved, not merely fail or time out. The model is a set of compositional
transition contracts with finite-width identities, guards and concrete plus
symbolic witnesses, **not** a complete inductive proof of every reachable
kernel state or of concurrent interleavings. Boolean inputs named
`authentic`, `live`, `quiescent`, `reserved`, `exact`, `boundary`,
etc. are obligations for trusted subsystem evidence at the same serialized
cut, never guest-provided authorization facts. In particular, protected
record storage, authenticated resolver, receipt uniqueness, complete charge
functions, error/status mapping, actual context restoration, scheduler
progress, and race-free composition must be implemented and independently
validated before exposing an API.

| Family | Positive | Explicitly disproved hostile |
| --- | ---: | ---: |
| authority | 45 | 45 |
| resources | 24 | 24 |
| mailbox | 31 | 31 |
| control | 32 | 32 |
| delivery | 59 | 59 |
| cancellation | 33 | 33 |
| session | 27 | 27 |
| **Total** | **251** | **251** |

Run from repository root:

```sh
bash scripts/check-anka110-native-events.sh
```

Optional environment selections: `KLEIS_BIN`, `KLEIS_ROOT`,
`KLEIS_TIMEOUT_SECS`. The exclusive gate selection is
`--only-native-events`; the default gate set also includes these families.
The generator freshness, selector/default, evidence refusal, no-axiom and
configurable timeout tests are Python only. See
[NATIVE_EVENTS_KLEIS.log](NATIVE_EVENTS_KLEIS.log) and
[NATIVE_EVENTS_VERIFICATION.json](NATIVE_EVENTS_VERIFICATION.json).

## Implementation sequence and compatibility boundary

The subsequent [runtime checkpoint](NATIVE_EVENTS_RUNTIME.md) implements the
wait-first profile; the developer confirmed the formal checks locally.
The laptop built the Rust implementation and passed all 14 focused runtime
tests twice. The full regression had one TC145 storage-selection failure;
the exact corrected-profile rerun passed. See the [correction and acceptance boundary](NATIVE_EVENTS_REGRESSION_FIX.md) and subsequent [SA148 formal checkpoint](SIGNAL_ADAPTER.md).

1. Review this native contract and choose the protected registry/custody,
   serialized scheduler cuts, configurable policy, error/status and reserved
   teardown/control plan. Refine compose-and-replay obligations above.
2. Implement native notification/atomic wait, process control and cleanup,
   cancellation and session integration, with hostile runtime tests.
   Keep optional upcall support separate until the existing context path
   can be refined without creating reentrancy or authority problems.
3. Inventory actual pinned nano and library uses of `signal.h`. Write a
   separate user-space compatibility contract selecting only semantics
   that can be supported truthfully by native grants, events and control.
   Numeric signal names and signal masks if needed belong to that adapter,
   not to the kernel. Unsupported semantics must report failure or use an
   audited source portability branch; no pretend success or implicit
   process-group authority. A terminal attention event, for instance,
   need not mean process interruption; the adapter selects application
   behavior. The older `anka110_signals*.kleis` draft is not deleted but is
   not the native contract; its combined signal-shaped assumptions are
   deferred for review as part of the adapter.
4. Continue the pinned dependency docket independently: `stdcountof.h`
   remains the first actual regex blocker after checked integers.
   Generated gettext/libiconv configuration, remaining language/runtime
   gaps, actual target builds and nano acceptance remain open.

This historical formal-only packet makes no production source, compiler, ABI, runtime policy file, target header,
or dependency lock changes. No Rust compilation/tests, guest runs or
new pinned dependency audit for this formal-only packet.
