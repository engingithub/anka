# TC193 — nano 9.3 protected signal port

Base revision `61f405e`. Both MCPUR2 and standalone QEMU need this source
port. Interactive acceptance on either machine remains open.

## Inventory

[Exact stock inventory](../scripts/fixtures/signals/nano.json) records the
archive, member and configuration digests, PP136 switches, guards, inactive
references and editor helpers. The projection counts each shared header once
and all 16 selected translation units. It excludes literals, comments and
the parameter named `signal`. The shared include is definitions.h line 64.
The projection can inspect branches even in units that still lack headers.

| Stock nano.c lines | Selected calls | Purpose |
| --- | --- | --- |
| 828, 834 | sigaction × 2 | Temporarily install and restore Ctrl-C |
| 902 | sigaction | Resize notification |
| 914, 924 | sigaction × 2 | Ignore ordinary attention and handle orderly shutdown |
| 945, 946 | sigaction × 2 | Attempt crash recovery with SA_RESETHAND at 944 |
| 1028–1030 | sigemptyset, sigaddset, sigprocmask | Block or unblock resize |

Ten active calls in four APIs. The remaining six sigaction, two sigfillset
and three kill calls are inactive. The target leaves SIGQUIT, SIGHUP,
SIGTSTP, SIGCONT, SIGKILL and SIGSTOP undefined. There are four active
sig_atomic_t references across global.c and prototypes.h. The flags record
resize state in a single execution context.

## Port and authority

`scripts/anka_nano_signal_port.py` derives a separate nano.c in memory from
the pinned source, preserving physical line numbers. The stock sweep remains
independent. In line with [SA148](SIGNAL_ADAPTER.md), the variant removes
the crash registration and handler definition. NANO_NOCATCH no longer
controls that path. A protection fault terminates the application and abort
yields Aborted. No guest crash recovery or emergency save is promised.
The remaining SIGTERM handler can still request an orderly save.

The variant checks installation and mask errors. A single temporary Ctrl-C
scope retains the original typed action in process-local storage. Nested
installation, spurious restoration and default/ignore callbacks are refused.
A failed restore retains the saved action. Resize changes only the WINCH
mask bit via SA148. No async callback, host PID, host signal, guest kill,
or change to kernel permissions is involved.

After option parsing, the terminal port starts SA148 once. The diagnostic
policy in config/nano-signals.conf selects 1,000,000 adapter attempts.
ANKA_NANO_SIGNALS_CONFIG can select another positive signed 64-bit count.
The count is a cumulative work allowance. It does not increase kernel limits.
A terminal launcher must provide the 64-byte little-endian descriptor from
the trusted SA148 fixture on a reserved input lane. The words are epoch,
source slot, source generation, geometry, attention, wake, request and result.
The descriptor conveys no authority by itself. The existing terminal adapter
checks grants and live projections. The main loop calls anka_terminal_service
at an ordinary safe point. A failed start, service refusal or unhandled
orderly-exit intent stops the port. No restricted application gains syscall 38.

## Verification

Run `bash scripts/check-anka110-nano-signals-runtime.sh --probe` then
`bash scripts/check-anka110-nano-signals-runtime.sh --all` on the laptop.

* --native checks host algorithms with a transport double, SA148 and terminal
  regressions, both C emitters, negative compile cases and two links.
* --formal checks 132 Kleis examples and their negations for scope state,
  masking, descriptor acceptance, delivery and terminal outcomes. These
  model cases are independent of the C execution tests.
* --gnu recomputes the fixture, runs the stock sweep and compiles the port
  through the signal sites. Stock stops at nano.c line 944. The variant
  reaches line 1607 on both paths, where a conditional chooses between a
  typed shortcut function pointer and NULL. The later startup and loop
  edits are preprocessed but the full editor has yet to compile.
* --probe adds the existing trusted terminal Rust fixture with a fresh TC193
  image. It requires a real guest read wait, exact attention ticket,
  cancellation settlement, one callback and restoration of SIG_IGN.
  A separate guest link exercises four fresh restricted applications.
  Expected outcomes are Exited(42), ProtectionFault, Aborted and Exited(42).
  Local observations in this second test are test inputs only.
* --all combines the checks. The terminal test uses a native AnkaCC link.
  The restricted test compares guest ankald output to its native reference.

The external command and suspend paths, full file I/O cancellation,
terminal launch integration with nano arguments and stdin, and an interactive
editor run remain outside this checkpoint.
