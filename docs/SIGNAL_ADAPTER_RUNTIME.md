# SA148 — ordinary user-space adapter implementation checkpoint

**Related implementation:** [SA148 trusted terminal integration](SIGNAL_TERMINAL_RUNTIME.md) builds on this accepted checkpoint; its separate [laptop acceptance](SIGNAL_TERMINAL_ACCEPTANCE.md) has passed.

**2026-12-22: local ordinary adapter slice accepted on the developer laptop.** See [acceptance evidence](SIGNAL_ADAPTER_ACCEPTANCE.md). The developer's laptop
reported all eight formal Python checks passing and all five Kleis families:
surface 60, routing 42, dispatch 34, interrupt 48, boundary 29, i.e. 213
positive witnesses and 213 hostile witnesses explicitly disproved.
[SA148 contract](SIGNAL_ADAPTER.md) and NE147's native semantics are unchanged.
No Rust compile or tests were run remotely for this slice. A C native
diagnostic passing is not a guest acceptance or a proof of the implementation.

## What is supplied

- Target `signal.h`: only the three selected Anka labels INT=1, WINCH=2,
  TERM=3, and local mask operations BLOCK=1, UNBLOCK=2, SETMASK=3.
  These are library representation decisions, not POSIX numbers or native
  event identifiers. `sig_atomic_t` is target int (64-bit); `sigset_t` is
  target unsigned long. The protected callable and mask in `struct sigaction`
  use typed layout, not host struct layout.
- `userspace/lib/signal.c`: explicit per-context initialization, set edits,
  action query/replace, local mask query/update, pending latest geometry,
  ordinary attention and cooperative shutdown; default/ignore are distinct
  typed callable identities. An ordinary typed call validates each proposed
  nonnull handler without invoking it before publication. Action copies use
  the existing protected aggregate operation; aliased input/output snapshots
  precede publication. Invalid options use the existing EINVAL; work exhaustion
  uses existing E2BIG. A native protection fault remains terminal, not errno.
  Only zero flags are selected. There are no asynchronous handler frames,
  recursive dispatch, signal generation by PID, or hidden process control.
- `anka_signal_configure(work_attempts)`: explicit positive process-local
  budget, selected once by the application before using the adapter. Every
  admitted attempt (including a rejected input) consumes one token. A denied
  recursive attempt never enters the adapter. No heap allocation, dynamic
  queues, fallback budget, or independent default native resource policy.
  Three labels are representation, not a tunable queue limit. Normal
  protected static, stack, callable and control-work accounting still applies.
- `anka_signal_dispatch(label)` consumes at most one local observation at
  an ordinary application safe point. Returns 0 for deferred, 1 for consumed,
  2 for explicit orderly-exit intent, -1 for refusal. Native forced end or
  fault never becomes a callback. Handler active state rejects adapter
  reentry; a normal return restores the previous mask. SIGTERM consumption
  does not clear the native shutdown latch.
- Both AnkaCC producers accept neutral `anka_native_event_io(op,a,b,c,d,reply)`.
  It evaluates the five scalar inputs and output pointer once, preflights
  the entire writable 48-byte scalar reply using existing SYS_BYTE_CHECK,
  invokes existing NE147 syscall 38, saves R0..R5 into typed compiler
  scratch before publishing any reply lane, then returns R0. No native
  operation, syscall number, kernel admission, instruction, or wire layout
  changes. The Stage-3 qualifier fix admits dereference of const-qualified
  aggregate types, without granting write permission. Native diagnostics
  verify both paths generate identical output and reject a const destination.
- `userspace/lib/signal_native.c` is a **nonblocking bridge candidate**:
  exact NE147 receipt source and sequence checks, explicit receive grants,
  trusted session and attachment cursor inputs, distinct latest geometry and
  ordinary attention, and independent exact shutdown query. The private
  reply scratch stores the peek before the exact take; no application handler
  runs until the matching take commits. A stale or empty take publishes no
  local observation. This code does not authenticate the session or epoch
  from the C binding itself, mint grants, or validate a caller-supplied cursor
  as a physical terminal fact. NE147 scalar receipts do not carry an epoch.
  A trusted service must provision the actual grant/source/session/cursor cut
  and serialize attachment changes with polling; publishing an old binding
  after reattachment would not be safe. No terminal lifecycle integration is
  claimed. The restricted application/compiler allowlists still refuse
  syscall 38; ordinary authorized native admission is a separate refinement.

## Evidence and local checks

```bash
bash scripts/check-anka110-signal-adapter-runtime.sh --native
bash scripts/check-anka110-signal-adapter-runtime.sh --guest-only
```

The first passed all four actual PP136/both-C-emitter/ankald diagnostics
and all six complete-source native CC_B bootstrap checks (10 total). See
[SIGNAL_ADAPTER_NATIVE.log](SIGNAL_ADAPTER_NATIVE.log) and
[SIGNAL_ADAPTER_NATIVE_VERIFICATION.json](SIGNAL_ADAPTER_NATIVE_VERIFICATION.json). The second is developer-laptop
only (the selected developer run passed): exact Rust storage preflight, full byte equality of both successive
Stage-3 AOMs and linked compiler images, then both guest compiler paths build
signal.c, errno.c and the local signal probe, link, and run twice expecting
exit 42. The probe injects **local** observations, checks aliasing, default,
ignore, invalid options, mask deferral, latest resize, nested dispatch denial,
one-shot shutdown and explicit attempted work exhaustion. It does not use
native terminal receipts or claim terminal acceptance. The probe's 18-token
selection is a deliberate boundary-test input, not a runtime default.

`--guest` runs both stages; `--full-regression` is a separate laptop run.
The runner retains existing policy selection variables, including
ANKA_COMPILER_STORAGE_CONFIG (large profile only when unset), compiler
work/memory/structure, PP136, linker and application configuration. Select
ANKA_SA148_ACCEPTANCE_CONFIG to change the acceptance phase timeout; select
ANKA_DEBUG_TIMEOUT_SECS to override it. Native diagnostic worker limits use
the existing ANKA_REGEX_AUDIT_CONFIG settings. Reports/logs go under
`target/signal-adapter-acceptance`.

## Current integration and remaining work

The earlier local adapter is now complemented by the accepted trusted
reference-terminal integration; see [integrated acceptance](SIGNAL_TERMINAL_ACCEPTANCE.md).
The exact compiler fixed point, native wait/wake, exact provenance and
scalar input cancellation/settlement passed on the laptop. No POSIX
EINTR/restart, asynchronous upcall or suspend emulation is claimed.

1. Wire an actual terminal frontend and its selected application I/O path.
2. Keep physical terminal and curses acceptance separate from the reference
   scalar-byte read witness.
3. Review the pinned nano branches: suspend/resume, crash handler,
   external commands, shutdown, geometry and Ctrl+C behavior. No source
   branch or generated configure fact has been silently selected.
4. Rerun the pinned dependency audit only against the actual selected
   providers, headers and port decisions. In particular, do not enable
   HAVE_SIGNAL_H merely because the target subset now exists; unsupported
   nano references remain. Regex's stdcountof.h and generated libiconv
   configuration remain independent blockers.

The native-event registry, kernel policy, architectural event model,
process-control authority, and existing compiler/application syscall
allowlists are unchanged.
