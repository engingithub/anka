# TC175 — protected abort()

Stage3 and ABI2 implement the direct application intrinsic declared in
`userspace/include/stdlib.h`.

```c
#include "/include/stdlib.h"
int main(void) {
    abort();
}
```

The compiler accepts `void abort(void);`, the empty parameter spelling,
and external declarations. A direct call needs zero arguments and has
type void. A standalone `abort();` terminates its control-flow path.
An untaken branch does not terminate the process. The compiler still
checks invalid calls in unreachable source. The intrinsic has no library
symbol or function address. Raw Stage3 rejects it.

## Guest contract

Each call emits six scalar MOVI instructions and TRAP 0. R0 selects
SYS_ABORT (41) and R1 through R5 are zero. This is a 28-byte sequence.
The protected application gate admits it in ordinary and socket runs.
The kernel checks the saved event image for the issuing context. It
requires zero arguments and no pointer tags in the three register pairs
covering R0 through R5. It ignores unrelated registers. Malformed images
cause a protection fault. The caller cannot select another process.

The kernel calls `finish_process` for the current slot. This closes the
heap, retires pointer frames and records a terminal result. There is no
trap resume, normal return, socket-drain success or user cleanup callback.
Existing terminal results are immutable. Prior output is not rolled back.
This profile does not implement POSIX SIGABRT delivery, handler invocation,
core dumps or an implicit stdio flush. The cooperative signal adapter is
unchanged.

| Observation | Result |
| --- | --- |
| Process lifecycle | `ProcessResult::Aborted` |
| Structured WAIT | tag 4, detail 0 |
| Historical single-word EXEC | 0xDEAD |
| Developer monitor | aborted |

WAIT retains tags 0 through 3 for exit, supervisor fault, protection fault
and forced termination. In particular, returning 4 yields (0, 4).
External consumers of the protected syscall and WAIT interfaces need to
recognize the new values. No instruction encoding, AOM layout, pointer
representation or `scoped_pointers.rs` change is required.

## Semantics and limits

The first implementation step verified `theories/anka110_abort_core.kleis`
and `theories/anka110_abort.kleis`. The bounded model covers declarations,
calls, available code space without unsigned wrap, trap evidence, skipped
calls, terminal state and WAIT results. The parser and protected gate
supply evidence. The model does not prove their implementations or
resource reclamation. All 34 assertions passed and Z3 disproved all 34
negated assertions.

Use `ANKA_COMPILER_RUN_CONFIG` for the complete compiler-run policy.
The output emitter checks each word against the remaining code and
scratch space. Exhaustion cannot publish a partial object. The operation
adds no table, allocation or per-process quota. The syscall selector,
WAIT tag, register layout and word width are ABI constants.

| Policy | Default | Alternate native check |
| --- | ---: | ---: |
| bootstrap_functions | 512 | 384 |
| expression_depth | 256 | 128 |
| application_output_bytes | 1048576 | 1048576 |

The native checks exercise exact and one-step-short control work and
a one-page output refusal. Stage3 uses 250 bootstrap functions. ABI2
uses 257, leaving 255 entries by default. A 256-entry preflight failed
with status 28 and 257 passed. The alternate run also selects a different
`ANKA_STRUCTURES_CONFIG`. Native audit transport budgets are selected
through `ANKA_REGEX_AUDIT_CONFIG`.

## Acceptance

Run `bash scripts/check-anka110-abort-runtime.sh` with the desired mode.

- `--formal` checks Kleis assertions and negative controls.
- `--native` checks compilation, emitted trap packets, linker results,
  resource boundaries and selected regressions. The 43 cases include
  19 expected aborts, five normal exits, one prior protection fault
  and 18 compiler rejections. Native inspection does not execute the
  guest kernel.
- `--gnu` verifies the pinned GNU regex input including three new
  declarations. Both compilers advanced from `abort ()` at line 528 of
  `lib/regcomp.c` to `__btowc (ch)` at line 892, status 7, cursor 511612.
  The translation unit still fails at that call.
- `--all` runs formal, native and focused Rust checks including malformed
  register images, exact CC2 fixed point and both guest compiler paths.
  Run the GNU diagnostic separately.

The laptop passed `--all`, including the exact CC2 fixed point and all
43 cases on both Stage3 and ABI2. The guest test reported 668.251405541
seconds for both paths. The Rust harness reported one pass, zero failures
and 2735 filtered out in 668.27 seconds.
