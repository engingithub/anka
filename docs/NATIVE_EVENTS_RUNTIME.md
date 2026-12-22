# NE147 — native events and process control runtime checkpoint

**Wait-first implementation built and focused laptop acceptance passed.** Full regression reported 2,557 passed, 1 failed and 48 ignored; the sole failure was the TC145 compiler-storage preflight; the developer’s exact corrected-profile rerun passed 1/1. A uniform full regression remains unrerun. See the [runner correction](NATIVE_EVENTS_REGRESSION_FIX.md). The developer
confirmed the seven NE147 Kleis families (251 positive and 251 hostile
explicit disproofs), plus six Python formal tests, in
[NATIVE_EVENTS_LAPTOP_KLEIS.log](NATIVE_EVENTS_LAPTOP_KLEIS.log).
The Rust code in this packet realizes the wait-first native profile.
It does **not** implement a POSIX header, POSIX signals, signal masks,
process groups, an asynchronous callback entry/return ABI, or a browser
terminal transport. The optional-upcall contract remains a future
refinement; there is no enable/register/return opcode for an upcall.

## Integration

- `src/anka64/os/native_events.rs` owns the pre-reserved registry,
  ordinary event endpoints and attenuating event/control grants, resource
  accounting, process shutdown/pause/resume/force, orphan readiness and exact
  wait installation/wake. The existing `Process::is_schedulable` predicate
  also checks native pause and wait state. Existing device events and
  architectural timer/device interrupts retain their meanings.
- `src/anka64/core.rs` exposes an internal exact syscall-context identity
  (context, domain, nonzero event identity) only when the private and public
  frame headers agree. The suspended wait marker includes this identity and
  the unique registry token. A pre-existing native event can return ready;
  otherwise a fresh wait is installed in the same exclusive Kernel
  transition. Posting checks the exact receiver/endpoint/token/cursor and
  saved syscall frame before clearing the wait and using the existing
  protected return. Paused completion restores the pending trap but does
  not make the process schedulable. Mismatched private frame identity
  terminates with the existing protection-fault result; it never resumes
  a replacement context.
- `finish_process` preserves the first terminal reason. ForceEnd uses
  `ProcessResult::Forced`, clears native delivery/control authority and
  enters Zombie independently of data attempts. Wait result tag **3**
  is added, retaining tags 0/1/2 and invalid sentinel, and the developer
  runner/monitor decode the extra outcome. Legacy EXEC still returns
  0xDEAD for non-normal termination. Orphan cleanup retains the existing
  depth-first policy and defers incarnation reuse while NE147 operation
  custody remains; collector waits remain blocked until quiescence.
- `operation.rs` implements exact-operation cancellation grants,
  pending/requested/committed/done/cancelled/failed arbitration and collection.
  An accepted record can settle without additional data quota. On requester
  or service death the pending record gets a cancellation request, not a
  fabricated no-effect acknowledgment. A live or Zombie exact service
  incarnation can be reconciled by the **trusted service adapter**;
  the slot cannot be recycled while the operation remains unsettled.
  A trusted adapter must provide real commit/no-effect/quiescence evidence
  before calling the respective settlement API; the guest cannot supply
  those facts. This is a scalar custody ledger; existing block/NIC/file
  backends are not retrofitted and no new guest pointer lease is attached.
- `session.rs` implements native typed geometry/attention/close bindings,
  exact attachment epochs, detach, reattach, explicit close and collection.
  Trusted terminal binding validates three actual scoped post grants;
  endpoints become session-bound, so ordinary posts cannot masquerade as
  the transport's events. Once an endpoint is bound it cannot be reused for
  a different session; create a fresh endpoint instead. Explicit close
  returns a boolean indicating whether its optional notice was admitted.
  A full/failed notice channel does not roll back close or terminate an app.
  Transport detach preserves the application and logical session. Death of
  the controlling service removes its session authority; transport
  replacement across a *service process death* needs an independently
  authorized binding. The HTTP/browser adapter has not been rewired yet.

## Native ABI (ordinary kernel only)

New scalar multiplexer `SYS_NATIVE_EVENT = 38`. R0 is syscall, R1
operation, arguments R2–R5, results R0–R5. No new instruction, AOM,
frame format, pointer representation or compiler lowering. This is
**not** yet a C wrapper/header or a nano integration. Both legacy and
protected guest dispatch paths are covered by the supplied real trap
fixture, which passed in the developer’s focused laptop runs. Restricted receipt-authorized
application-run and compiler construction paths retain their existing
allowlists and cannot access this service yet. New actual application
admissions must explicitly authorize it; do not widen the allowlists
simply to reach nano.

| R1 operation | Inputs | Success |
| --- | --- | --- |
| 0 create | R2 kind (0 ordered, 1 latest) | R1 root event grant |
| 1 post | R2 grant, R3 scalar payload | R1 sequence |
| 2 peek | R2 receive grant | R1 current cursor; R2 head/version sequence (0 empty), R3 value, R4 source slot, R5 source generation |
| 3 take | R2 receive grant, R3 exact head/version sequence | R1/R2 consumed sequence, R3 value, R4/R5 source |
| 4 wait | R2 receive grant, R3 observed cursor, R4 block (0/1) | R1 current cursor; blocks only if empty and observed equals cursor |
| 5 delegate | R2 grant, R3 recipient slot, R4 u32 generation, R5 subset | R1 fresh recipient-held grant |
| 6 drop | R2 caller-held grant | R1 zero |
| 7 close channel | R2 owner-held receive grant | R1 zero |
| 8 process control | R2 control grant, R3 right (8 shutdown,16 force,32 pause,64 resume) | R1 zero (no return if self force) |
| 9 shutdown query | none | R1 latched boolean |
| 10 request cancel | R2 exact cancellation grant | R1 zero |
| 11 operation result | R2 operation identity; requester only | R1 phase, R2 value, R3 cancellation requested |
| 12 collect operation | R2 operation identity; terminal requester only | same as result, consumed |

R0 statuses: 0 success, 1 denied, 2 capacity, 3 work, 4 stale, 5 empty,
6 would-block, 7 identity exhaustion, 8 policy, 9 closed, 10 busy. Error
result lanes are zero. Operation result phase 0 in flight (including
committed/unpublished with value hidden), 1 done, 2 cancelled, 3 failed.
The payload is one architectural 64-bit scalar; larger payloads need a
separate protected storage/receipt contract. Protected callers cannot pass
pointer-pair kinds in scalar argument lanes. R2 sequence zero means no
occurrence, never an admitted version. The syscall does not accept service
settlement, session control or control grant provisioning from guests.
Trusted provisioning returns a grant ID; guest delegation returns the ID
to the delegator, who must convey it through a pre-existing authorized
communication route. Naming alone never confers authority.

The registry uses **nonrepeating monotonic u64 identifiers** instead of
reusing guest-visible channel/cap slots. Internally, dense entries may move
or reuse physical storage while the identity remains unique; exhaustion
refuses before wrap. All grant resolution accepts only the exact live
caller incarnation and exact target; process incarnations continue to use
the existing slot/u32-generation representation. An event occurrence
contains an admitted source incarnation, not a caller-supplied identity.

## Configurable resources and preflight

Policy is `config/native-events.conf`, selected by
`ANKA_NATIVE_EVENTS_CONFIG` (explicit invalid selection fails, no fallback).
Trusted `configure_native_events(Policy)` can choose an already validated
profile before first use; ordinary native use selects the policy lazily.
No NE147 dynamic registry is allocated by an unrelated compiler run.

| Resource | Setting and enforcement | Meaning |
| --- | --- | --- |
| Ordinary records | records, owner_records | endpoints, grants, occurrences, waits, job/result/cancel and session records; exact prospective count before insertion |
| Control records | control_records, owner_control_records | separately reserved control partition; ordinary traffic cannot borrow it |
| Channel | channel_records, channel_bytes | per-channel count and actual record storage; includes ordered queue and latest-state cell |
| Retained arena | global_bytes | actual Vec capacity times Rust Entry size, validated before accepting policy and after fallible reservation |
| Owner ordinary bytes | owner_bytes | exact live charged record size; separately reserved control entries use their configured count and global arena allocation |
| Data work | global_work, owner_work | cumulative conservative arena-inspection units; never refunded; one attempt reserves both meters or neither |
| Control and teardown | separately reserved control records, existing scheduler quantum/round configuration | no ordinary work or mailbox reservation on an exact admitted control action or retirement/settlement |

Each admitted data attempt charges a conservative schedule of 32 full arena
passes plus one fixed unit, derived from the configured total record count.
This is an accounting schedule, not elapsed time or a proof of hardware
execution cycles. Fixed inline process/wait metadata are part of the
existing process table, not separate dynamically allocated payloads.
The arena is reserved once and remains globally charged until kernel
destruction. Removing an entry releases its logical owner/endpoint charge
only after actual removal; never refund arena storage or cumulative work.
Latest replacement overwrites an existing fully reserved fixed-size cell
under exclusive access, so no old payload allocation remains. All registry
record allocations are checks before insertion, with no hot-path vector
growth; control and cleanup also use bounded arena scans. Existing
process-tree teardown, heap/device cleanup and scheduler work retain their
own pre-existing policy and progress semantics. There is no new hardcoded
operational quota beyond the selected config; u64/u32 widths are
representation invariants. Selected defaults are proposals, not measured
interactive nano capacity requirements. This is one kernel's global
reservation, not a cross-kernel or distributed memory allocator.

Unsettled native service custody intentionally prevents slot reuse, even
if a controller has force-ended the execution context. The hosting service
must reconcile it before destroying a native-enabled Kernel; no external
service recovery or bounded-time quiescence guarantee is claimed. Existing
one-shot compiler/development flows do not accept trusted native operations.

## Verification and commands

No Rust compiler, Cargo or Rust test was run in the remote implementation
session. Source consistency, resource-policy text and synthetic runner
evidence checks are cheap diagnostics, not type checking or runtime proof.
The formal definitions are unchanged from the developer-accepted packet.

```sh
# structural preflight only (default)
bash scripts/check-anka110-native-events-runtime.sh

# on the laptop, build all library tests first, then execute the exact
# native-event test module (14 focused witnesses, fail closed on zero/missing)
bash scripts/check-anka110-native-events-runtime.sh --focused

# on the laptop, repeat focused evidence and perform ordinary full regression
bash scripts/check-anka110-native-events-runtime.sh --full-regression

# on the laptop, rerun precisely the previous failing ordinary regression test
bash scripts/check-anka110-native-events-runtime.sh --storage-preflight-only
```

The runner uses the existing host watchdog with configurable startup/silence/
cleanup deadlines and honors `CARGO_TARGET_DIR` (default reuse of
`target/checked-integer-build`). It defaults to the existing `config/compiler-storage-large.conf` via
`ANKA_COMPILER_STORAGE_CONFIG`, retains explicit operator selections (invalid
selections fail), and records exact source and both policy hashes,
phase commands, logs, and selection in `target/native-event-acceptance/`.
Tests cover forged grants, generation and sequence exhaustion, aggregate
and per-channel quota refusal, real legacy/protected assembly traps,
protected pointer-kind rejection, exact wait context corruption, pause/wake,
force under saturated data budget, cancellation/commit race orders, service
and requester death, deferred parent collection and orphan ordering,
session epoch/notice integrity and actual selected policy reaching dispatch.
The supplied laptop log confirms both focused runs (14/14 each), including
the trap fixtures. This is not acceptance of guest-built nano, the ignored
compiler fixed-point witnesses, or the full regression.
The optional upcall and external service/HTTP adapters are separate pending
runtime refinements. The pinned regex blocker remains `stdcountof.h`
and nano still stops at `signal.h`; no dependency rebuild or new audit was
performed.
