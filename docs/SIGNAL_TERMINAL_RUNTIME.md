# SA148 — trusted terminal and SM149 integration

**Accepted reference terminal runtime.** See [integrated laptop evidence](SIGNAL_TERMINAL_ACCEPTANCE.md). This
extends the accepted [ordinary adapter](SIGNAL_ADAPTER_RUNTIME.md)
with a trusted reference terminal service, not a POSIX kernel or a physical
terminal driver. The [SA148](SIGNAL_ADAPTER.md), [SM149](SESSION_AUTHORITY.md)
and [NE147](NATIVE_EVENTS.md) formal contracts are unchanged.

## Authority and delivery

The trusted host admits a current SM149 route, exact emitting actor and EMIT
grant, exact receiving member/actor/RECEIVE grant, and three current-only
sealed bindings for geometry, attention and scalar input byte. No session
right implies shutdown, pause or force-end authority.

Geometry is latest-only and ordinary attention is ordered. Ingress consumes
the exact sealed SM receipt before ordinary publication. Receive-only
projected NE endpoints revalidate the current SM route and receive grant on
peek, take and wait. The guest cannot post to or delegate those endpoints.
The ordinary native syscall 38 encoding and dispatcher remain unchanged.

The service supplies five native grants, not sealed receipts or SM identities.
Detach, revocation and exact actor loss invalidate the route; reattachment
requires fresh grants. There is no automatic route rebinding, session closure
or process control. The host invokes service cuts before/after each selected
scheduler quantum. A common native wake mailbox combines readiness, settled
read completion and the independently authorized shutdown latch. The guest
drains its wake cursor, checks sources, then installs an atomic native
ready-or-wait on that cursor. No asynchronous C upcall or POSIX kernel
interruption. Failed notification closes the wake endpoint rather than
claiming delivery. This is a serviced-loop contract, not a wall-clock
guarantee for unserviced applications.

## Exact synchronous scalar read

A guest POST requests a scalar-byte read on its provisioned lane. The actual
native sequence, SM operation identity and route form the immutable read
ticket. The owning service holds an exact cancel grant and pre-reserves
completion and wake records. One synchronous read per attachment is protocol
shape, not a global concurrency limit. Additional attachments consume
selected capacity.

At an ordinary C safe point the library captures the mask and typed handler.
Opt-in is effective only with an unmasked, nondefault, nonignored INT handler
and no previously pending attention. The backend captures the immutable
ticket at attention ingress; ordinary attention cannot be retargeted to a
later request. Only a matching pending read may request cancellation.
Cancellation alone never wakes with an interrupted result or calls the
handler. The service must settle no-effect cancellation first. A real commit
wins the race; the byte or service failure stays authoritative and ordinary
attention remains pending. Independent cancellation is not fabricated INT
interruption.

The guest invokes a typed callback only at its ordinary safe point, after
exact cancellation settlement and a matching action/mask snapshot. Selected
results are VALUE, INTERRUPTED, CANCELLED and FAILED rather than fabricated
POSIX errno; no automatic restart. The outstanding request is retained across
recoverable refusals. Native shutdown returns orderly-exit intent, not forced
termination. A lost link settles an actually uncommitted scalar read as
failed (or requested cancellation as cancelled); committed results are
preserved. Terminal settlement transfers to prepaid outcome custody; exact
receiver death or explicit loss of its result grant permits retirement.

This is intentionally a trusted **scalar byte input service**, not
general cancellation for ordinary files, DMA, sockets or arbitrary protected
application runs. Physical terminal and curses frontend wiring, nano safe
points, upstream library builds and interactive nano acceptance remain
separate.

## Configurable resources

Admission charges selected NE147 owner/global record, byte and work budgets
and SM149 session/owner/global record, byte, work and cleanup budgets. The
bounded adapter object is accounted in its relay reservation; each relay
retains exact bindings, route and receiver. Ordinary publication preflights
backing receipt and eventual native records. Read settlement uses reserved
native records and SM149 prepaid operation cuts without fresh ordinary work
or record admission. No new unbounded queue or global quota. Existing
native-events.conf, session-authority.conf, application-run.conf, compiler
profiles, structures.conf and other environment-selected policies remain
authoritative. The C library uses the existing selected SA148 local work
limit. Scheduler rounds, tracing, storage and watchdogs use selected profiles.

## Evidence and laptop acceptance

**Laptop checkpoint:** the library test build and all nine focused terminal tests passed. The separate protected C fixture was refused at launch because its spawn descriptor repeated the nonzero linked entry. See the [fixture-only correction and evidence](SIGNAL_TERMINAL_FIX.md); the corrected protected execution, predecessor checks, exact fixed point and full ordinary regression subsequently passed.

Actual PP136 preprocessing, both unchanged native AnkaCC emitters and ankald
were run for signal.c, terminal.c, errno.c and terminal_adapter_probe.c.
All four AOMs were byte-identical across the emitters and linked successfully.
All 91 predecessor pins passed. See
[SIGNAL_TERMINAL_NATIVE.log](SIGNAL_TERMINAL_NATIVE.log) and
[SIGNAL_TERMINAL_NATIVE_VERIFICATION.json](SIGNAL_TERMINAL_NATIVE_VERIFICATION.json).
This is not guest execution. No Rust compile, type-check or tests were
performed remotely.

Run on the developer laptop from the repository root:

    bash scripts/check-anka110-terminal-runtime.sh --focused
    bash scripts/check-anka110-terminal-runtime.sh --guest-only
    bash scripts/check-anka110-terminal-runtime.sh --full-regression

The focused selection runs native diagnostics, nine exact terminal tests,
a separate native-compiled protected C fixture exercising actual POST,
wait, settlement, typed callback and exit 42, the 15 SM149 and 14 NE147
focused tests, and both storage preflights. Guest-only reruns the unchanged
exact self-host fixed point (AOM 770,520 bytes, image 500,208 bytes) and
both guest paths returning 42. It does not build the new terminal module
inside the guest; this is separate from the native-compiled protected
callback fixture. Full regression runs the predecessor uniform regression.
Evidence is in target/terminal-acceptance/result-*.json and predecessor
reports. Configured limits and the exact comparator are not loosened.
The developer supplied passing results for all three selections. The next
step is the pinned dependency audit. See [acceptance](SIGNAL_TERMINAL_ACCEPTANCE.md).
