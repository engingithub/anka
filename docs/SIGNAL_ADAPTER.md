# SA148 — cooperative user-space signal compatibility over NE147

**Formal contract, 2026-12-22.** The developer confirmed 213 positive and
213 hostile witnesses and all eight formal Python checks. This deliberately
restricted C-library/port contract is not POSIX compliance. The first
implementation slice is tracked separately in [SIGNAL_ADAPTER_RUNTIME.md](SIGNAL_ADAPTER_RUNTIME.md);
this document retains the original proof scope and obligations. SA148 is a separate milestone label; it does not assign the
next C compiler task number. The accepted NE147 runtime is the native
foundation. The older `anka110_signals*.kleis` draft is historical and is not
an implementation basis or part of this new gate.

## Source evidence and scope

The source inventory reads the exact archive pins and recipe hashes in
`third_party/dependencies.lock.json`. It scans 212 distinct files: the 16
nano editor translation units and the release's src headers, selected regex
and included implementation files, selected gettext and libiconv units, and
the existing 16 ported Unicode units. The [machine-readable inventory](SIGNAL_ADAPTER_SOURCE_INVENTORY.json)
records source SHA-256s, line locations and lexical tokens. It verifies
nano 9.3 archive SHA-256
`a9affc52c9596ee0682bcdd4ceb3c0b235eb221d83d733dfd9b0dff45897cb0d`.
This is a **lexical source inventory**, not a preprocessed feature decision;
unselected units and transitive headers are not exhaustively scanned.

| Source and lines | Actual purpose | Proposed disposition |
| --- | --- | --- |
| `src/definitions.h:64` | Includes signal.h in all editor units | Define the reviewed subset only after implementation. |
| `src/global.c:33,35`, `src/prototypes.h:26,27` | volatile sig_atomic_t resize flags | Single-context flags; no asynchronous memory-model promise. |
| `src/nano.c:814–835`, `src/files.c:699–705` | Ctrl+C note and interruptible I/O | Scoped interrupt plan, exact cancellation and ordinary callback at a safe point. |
| `src/nano.c:898–902,1023–1041` | SIGWINCH installation, block/unblock, two flags | Native latest geometry; deferred pending resize. |
| `src/nano.c:910–924,952–954` | Ignore INT/QUIT; save and exit on HUP/TERM | INT ignore; TERM from actual native shutdown request. Do not expose SIGQUIT/SIGHUP yet. |
| `src/nano.c:926–936,967–1018` | Suspend/continue; kill(0,SIGSTOP), fg, tty and curses restoration | Explicit native port branch required; no zero/group PID semantics, no silent successful suspend. |
| `src/nano.c:938–961` | Crash handlers with SA_RESETHAND for SIGSEGV/SIGABRT | Port out this non-DEBUG branch explicitly. Architectural fault remains terminal; do not rely on NANO_NOCATCH environment or dummy macros. |
| `src/files.c:938–944,978,1099,1135` | Cancel separately forked command and pipe sender | External-command branch needs native spawn/pipe/wait and exact granted child/operation control; deferred; do not fake fork/kill/wait or weaken features. |
| gettext `gettext-runtime/intl/gnulib-lib/stdio-write.c:25,33,36,81–100` | Windows replacement branch with SIGPIPE/raise, gated by GNULIB_SIGPIPE | Review generated portability selections; no Windows emulation, pipe signals or fake raise. Actual native stream failure remains a separate error contract. |

No signal-shaped tokens were found in the selected regex, libiconv and
ported Unicode C units in this lexical scan. That does not establish closure
of their generated/transitive headers. No source was patched or configuration
selection changed. Real preprocessing under the pinned target decisions is
still required.

## Architecture

```mermaid
flowchart TD
    T[Trusted native terminal adapter] -->|Exact session epoch and geometry receipt| R[User-space resize pending state]
    T -->|Exact interrupt window and operation| C[Trusted cancellation bridge]
    C -->|NE147 exact cancellation grant| O[Owning service]
    O -->|Actual settled result| D[Ordinary service point]
    R --> D
    K[Native cooperative shutdown latch] -->|Exact query| D
    D -->|Current disposition and local mask| H[Typed ordinary C call]
    H --> A[Normal application effects]
    F[Native administrative force or architectural fault] --> Z[Native lifecycle transition]
```

The C compatibility names, dispositions, mask and pending observations belong
to the process's adapter, not the scheduler, architectural event frame, native
endpoint namespace or native process registry. No native syscall is added
or widened; no signal handler executes on an architectural fault/interrupt
frame. The adapter cannot generate process events by naming arbitrary numeric
PIDs, invoking a guessed scalar callback address, or reinterpreting an ordinary
event payload as privileged terminal provenance.

## 1. Selected surface and action snapshots

Only these logical labels are selected: `SIGINT` (explicit interrupt/attention),
`SIGWINCH` (geometry), and `SIGTERM` (cooperative shutdown). Their numeric C
values, layout of sigset_t, struct sigaction and error encodings are **not
allocated by Kleis**. Logical set bits are representation, not runtime quotas.

- `sigemptyset`, `sigfillset`, `sigaddset`: operate on a validated writable
  user object. Fill means precisely the selected labels. Unknown labels or
  invalid inputs fail without changing the output.
- `sigaction`: query, replace, and restore an exact per-label action snapshot
  containing disposition, action mask and flags. A null new-action pointer
  denotes query; a null old-action pointer is allowed. Validate ownership,
  all actual read/write spans, action mask, typed live entry and capacity
  before committing. Snapshot input before output if act/oldact overlap.
  Failed operations preserve both the old action and output, subject to
  charged attempted work. C protected copy and overlap behavior remains a
  refinement obligation. Only zero flags are selected; reject nonzero flags,
  including SA_RESETHAND, SA_RESTART, SA_SIGINFO and SA_NODEFER.
- SIG_IGN and SIG_DFL are distinct logical tags. For the later C representation,
  select typed, admitted function-pointer sentinel identities (not integer
  addresses or null-as-ignore); never invoke them as handlers. TC144 typed
  protected calls are the foundation. Actual C ABI and pointer equality
  must be tested through both compiler paths before making this claim.
- `sigprocmask`: local block, unblock, set, query. Unknown bits or operations
  fail; a query with no new input preserves the set. The action mask and the
  triggering label's logical bit are added during a handler's ordinary call;
  exact ordinary return restores the saved mask. Mutation/recursive dispatch
  while that call is active is refused in this profile.
- `sig_atomic_t`: nano's boolean-valued flags in one serialized ordinary
  guest context; no thread atomics or asynchronous access guarantee is
  introduced. Actual target C integer type, volatile access and storage
  validity require implementation and testing.

Default resize is discard. Default interrupt and shutdown produce an explicit
ordinary **orderly-exit intent**, not direct native forced end; the port
must define how its main loop handles that intent. Ignore discards only the
adapter notification, not a native authority or lifecycle action. Installation
of an action does not itself create a capability, terminal subscription or
cancel grant. This is not full C/POSIX signal compatibility.

## 2. Routing, exact receipts and masked pending state

NE147 authenticates ingress at the exact terminal session/attachment epoch,
bound endpoint, kind and actual post grant. Adapter receive additionally
checks exact native receipt, live owner, receiving grant and resource custody.
Only geometry and attention are translated. Native logical session close
and transport detach are not shutdown: even an authorized explicit close
notice is not SIGTERM or SIGHUP. Native shutdown request is an independently
queried per-incarnation latch; adapter consumption is one-shot and does not
clear the native latch. A repeated query after one dispatch/ignore must not
manufacture calls. Force end and architectural faults are never notifications.

Geometry is a **latest-state** observation, not a queue of SIGWINCH occurrences.
Store a new exact version before acknowledging its native receipt. The
adapter tracks the highest sequence on the endpoint and its pending bit;
a masked, deferred or unadmitted handler must not clear pending geometry.
A later version replaces old pending geometry; old consume/ack cannot erase
the newer version. Reattachment of the same endpoint with a new authenticated
epoch discards the old pending observation while retaining the high-water
sequence; require a fresh geometry snapshot before the next redraw. A newly
bound endpoint needs a new state initialized to its own native cursor.
The abstract scalar geometry is an owned snapshot reference/value; the
future adapter and curses must agree on actual geometry and safe copying.

Attention in the interruptible-I/O path is ordered at ingress. It is not
synthetically relabeled to a new operation when an old notification arrives
late. Every selected temporary cancellation binding has a nonrepeating
identity, exact requester/service/operation key, explicit opt-in and a
validated current interrupt action and mask. Snapshot the plan before the
wait; do not mutate/rebind it while the operation is held. Disabled, stale or
unrelated attention cannot affect a new operation, even for the same PID.
At ordinary unblocked terminal input, attention can be a local input event
or dispatch an admitted selected action; it is not always a cancellation.

## 3. Ordinary dispatch, not asynchronous upcalls

Delivery occurs only at a serialized ordinary guest service point, with live
exact process context and typed admitted entry, no native pause/blocked wait,
no recursive adapter dispatch and no application critical region. Use the
current action; invalid/stale handler admission fails explicitly, pending
state is not consumed by a rejection. Check handler-frame reservation,
nonrepeating private dispatch token and saved mask before calling. The
formal frame here is the user-space dispatch state, not a hardware event or
NE147 optional-upcall frame. The actual TC144 call/return and context checks
remain authoritative; an adapter receipt is not a callable capability.

Return must belong to that exact live context and dispatch token; restore
the old mask only once. A handler may make ordinary authorized calls at
this point (nano's orderly save/exit is not an async-signal-safe handler),
but must not recursively enter the adapter or wait on its own active
callback. If the process exits/faults/is forced, no old dispatch is resumed;
reclaim follows existing quiescence/retirement policy. The ordinary call
is not a promise of unlimited time or authority. Scope proof of termination
and cleanup separately.

Nano requires explicit safe cuts in keyboard/input waits, long read loops
and resize/redraw boundaries. Existing `winio.c:221–223`, `files.c:688–769`,
and `text.c:2159–2172` show why a header alone cannot deliver interactive
behavior. Audit real port call sites and check return status at all
install/mask/restore calls, including upstream sites that currently ignore
errors.

## 4. Ctrl+C while I/O is blocked and exact cancellation

Merely deferring every handler to the next editor loop is insufficient:
the editor may be blocked inside an I/O operation. NE147 wait-first provides
single-endpoint wait and operation cancellation primitives, not arbitrary
asynchronous guest execution. The proposed trusted service bridge uses
the validated, pre-bound interrupt plan and exact cancel grant to request
native cancellation while the guest is blocked. No guest handler runs
in the blocked syscall. Do not mint grants from a handler registration,
allow another operation to be cancelled, or use native force-end as an
I/O cancellation shortcut.

A cancellation request is not completion. The exact owning service must
settle with real no-effect/quiescence evidence; the adapter returns an
interrupted-operation result only when the exclusive binding actually caused
that cancellation and the matching terminal native outcome was published.
The bare native requested bit is not evidence of cause. A commit can win;
preserve the actual partial or complete result, and preserve actual native
failure. An unrelated native cancellation is distinct from this interrupt.
Execute the ordinary flag callback at a safe return cut before publishing
the interrupted read outcome to the application; retain actual partial
results and any pending ordinary attention. No automatic restart. The
`EINTR` spelling is a planned C outcome, not a claim that the current
target errno header already defines it. The current header lacks EINTR
and the needed unsupported-operation spelling; review the target errno
contract before allocation. No fake success or fabricated errno value.

A real service bridge must establish cause exclusivity/identity at ingress
and settlement, retain the operation/window until reconciliation and
collection, and retire the registration without retargeting later events.
NE147's current ledger is scalar, and its actual block/NIC/file backends
are not retrofitted; the Boolean facts in Kleis must be derived from actual
protected custody, not guest assertions.

**Progress boundary:** NE147 can wait on one endpoint, not all independent
geometry, attention, shutdown and operation-completion sources. Either
provide one actual complete wake route with an atomic ready-or-wait cut
covering all selected sources, or an enforced, configured bounded wake/
poll interval. If neither is available, refuse the blocking path rather than
promise indefinite waits are interruptible. The model chooses neither an
imaginary multiwait syscall nor a spin loop. Enforced timing, wake routing
and terminal service integration are separate runtime obligations. No
absolute responsiveness/liveness claim is made.

## 5. Explicitly unsupported or deferred

| Interface/behavior | Decision |
| --- | --- |
| Arbitrary `kill(pid, n)`, pid=0/negative/group, existence probes | No export as a supported compatibility function; controlled port branch with exact NE147 grants when actual process creation/child control is available. |
| SIGKILL/SIGSTOP/SIGTSTP/SIGCONT, shell foreground job control | No current compatibility promise. Native ForceEnd/Pause/Resume remain independently authorized. Port out fake fg/suspend UI until real session/control support. |
| SIGSEGV/SIGABRT and catch/reset of architectural faults | No catchable architectural protection faults. Explicitly port the crash-saving branch; save via ordinary lifecycle/file replacement paths, not fault-frame recovery. |
| SIGHUP/SIGQUIT, SIGPIPE, general raise/signal, sigwait and realtime signals | Not selected for this subset. No fabricated delivery or silent no-op success. |
| POSIX process-wide/thread-wide masks, asynchronous signals, SA_* restart/reset etc. | Not implemented; local serialized adapter masks only. |

No `HAVE_*` or GNULIB slot becomes true due to the formal gate.
Do not satisfy source preprocessing by inserting dummy constant/function
definitions. Where an upstream branch cannot be expressed honestly, use
an explicit reviewed port source transformation or a truthful dependency
configuration branch, preserve upstream identity and record the Anka
port revision. In particular removing SIGSTOP alone leaves nano's suspend
UI pretending to suspend, and removing SIGSEGV/SIGABRT alone fails to
compile the unconditional selected crash-handler installation. These need
real source decisions, not hidden feature removal. Preserve UTF-8/NLS and
normal editing scope. External commands, browser/terminal integration and
optional native upcalls remain independently open.

## 6. Resources and acceptance

Use existing NE147 checked accounting for event records, local/owner/global
bytes and cumulative work. Separately account user-space action slots,
snapshots/masks, per-incarnation observations, admitted interrupt bindings,
native receipts until acknowledged, outstanding cancellation custody,
dispatch frames and their cleanup. Pre-reserve before publication; rejected
operations preserve logical state but already-charged work stays charged.
Only actual retirement/one-use reclaim refunds storage, not logical
consumption. Explicit selected ceilings and polling/wake intervals are
operator policy, not numeric constants in the adapter, and must propagate
through service and guest paths; validate malformed/overflowed settings.
No fixed capacity defaults are introduced by this formal packet. Reserve
progress for existing native control/teardown; it cannot depend on whether
the user-space adapter's mask or queue is full.

The five Kleis families share accepted NE147 definitions, contain no axioms
or assumptions, and use exact paired negated witnesses. These are proofs of
the specified projections and selected cases (including symbolic mask
closure and mask-independent native force), not proofs of arbitrary C
programs, trusted adapters or runtime liveness. Booleans like receipt
authenticity, ordinary safe point, exact cause, actual reserved custody and
enforced deadline are obligations of future implementation, not new guest
authority. Full state composition, one-use receipt custody, atomic handler
snapshot/registration and actual pointer copy/alias checking require runtime
refinement and hostile integration tests.

Run the formal gate locally:
```sh
bash scripts/check-anka110-signal-adapter.sh
```
The existing Kleis executable/root and timeout selections are honored:
`KLEIS_BIN`, `KLEIS_ROOT`, `KLEIS_TIMEOUT_SECS`. The exact exclusive selector
is `--only-signal-adapter` in `scripts/check-anka109-gates.py`. No Rust or
Cargo runs.

Optional source-inventory reproduction, only with the exact pinned archives:
```sh
python3 scripts/audit-anka110-signal-sources.py \
  --nano-archive /path/to/nano-9.3.tar.xz --check
```
The other archive selectors are `--gettext-archive` and
`--libiconv-archive`; default distfiles are from the existing lock. Inventory
compares source/recipe/archive identities, never extracts or patches a
package or invokes a host preprocessor.

Next implementation gates: truthful target header and typed sentinel/action
representation; local adapter and resource profile; actual native terminal
and interruptible-service wiring with exact operation custody/wake proofs;
reviewed nano source adaptations; focused hostile guest tests on both
compiler paths; exact immutable compiler fixed point and pinned audit.
`stdcountof.h` remains the independent first regex blocker.
