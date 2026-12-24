# BA155 — direct protected byte access without weakening TC134

2026-12-23. Historical formal checkpoint; see [BA155 runtime](BYTE_ACCESS_RUNTIME.md) for the selected implementation and separate acceptance status. Nano remains the immediate milestone.
BA155 is the byte-access performance investigation requested while testing
TC153. It does not replace the next source-derived GNU dependency task:
the [TC153 pinned audit](NLS_DEPENDENCY_AUDIT.md) reaches `uchar.h` in GNU
regex, with the remaining gettext/libiconv and curses work still open.

## Why this matters

`userspace/lib/string.c` uses `anka_sread(p)` =
`anka_byte_check(p,1,2)`, and `anka_swrite(p,b)` calls
`anka_byte_check(p,b&255,3)`. The protected syscall (SYS_BYTE_CHECK)
authenticates and accesses one byte in a single exclusive Fabric borrow.
The algorithms are guest C, not kernel string functions. Thus for a
successful N-byte string excluding its NUL, strlen performs N+2 byte-service
TRAPs: one empty-span authentication and N+1 byte reads. Other examples:

| Existing guest routine | Byte-service TRAPs on normal complete path |
| --- | ---: |
| strlen length N | N+2 |
| strnlen ending at bound N, no NUL seen | N+1 |
| memset writing N bytes | N+1 |
| memmove copying N bytes | 2N+1 |
| memcmp comparing N equal bytes | 2N+2 |

These are source-derived counts, not measured runtime latencies. They exclude
independent function setup, process scheduling and other services.
`memcpy` additionally checks non-overlap before calling memmove.
Early exits/faults inspect fewer bytes. Removing eligible per-byte traps
does not remove the entry checks, remaining pointer arithmetic,
instruction dispatch, or a pending event.

The existing ISA already supplies byte-width PREAD and PWRITE. No new
instruction, syscall number, pointer layout, general permission, or POSIX
kernel feature is selected here. The ordinary scalar instructions already
authenticate pairs and check bounds, current backing, union access and
Fabric authorization. PREAD zero-extends a byte; PWRITE stores its low byte.
The TC134 handler in `src/anka64/os/strings.rs` requires exactly 1 for mode
2, a scalar 0..255 for mode 3, and returns 0 for a successful write.
Do not implicitly accept mode 3 with out-of-range input simply because
PWRITE would truncate it. The library's existing mask is evaluated once.

## The crucial protection distinction

The existing generic PREAD/PWRITE contract is **not** identical to TC134.
The regular scalar path can observe a scalar payload overlapping a
protected pointer cell, or invalidate a tag on an ordinary scalar write.
TC134's string span contract refuses all overlap with protected pointer
cells, including partial overlaps and stale tags. Read-only access through
a `char *` is not sufficient evidence of physical plainness; another
authorized alias could write a pointer cell. `string_span` also verifies
domain/context ownership, backing identity and the union state; the
nonheap byte path explicitly uses user privilege. Heap access involves
the heap owner and shadow metadata. These are independent obligations
even when the byte addresses appear equal.

The direct path is permitted only when both the *existing* scalar
instruction requirements and TC134's stronger requirements are established
at the access. A compiler must not globally change generic PREAD/PWRITE
or PLOAD/PSTORE semantics in order to optimize string access. In particular
normal PWRITE's tag-invalidation semantics remain intact for normal
scalar stores; BA155 permits direct TC134 writes only when there are no
overlapping tags to invalidate. Union write metadata must still receive
the same commit as TC134.

## Formal contract

The core models are definitions with no axioms or assumptions. They reuse
the exact existing STIdentity, STView, st_current, st_access, sm_allowed,
sm_pair, sm_step_safe, sm_prefix, SSScan and other TC134 relations. A proof
kind and anchor are **abstract observations** of trusted evidence;
they are not a new serialized pointer, certificate wire format, guest flag,
or currently implemented runtime metadata.

| Family | Obligation |
| --- | --- |
| routing | Canonically bound byte intrinsic; correct scalar argument, compile-time mode, evaluation exactly once, direct width one. Other shapes remain with their original handlers. |
| authority | Same scope, bounds, process/context/generation, physical backing/mapping and tag epoch; trusted issuer, alias-invariant enforcement, equivalent owner and user privilege, union and Fabric checks, atomic validation and use. |
| effects | Unsigned byte result, exact byte store/zero scalar reply, no neighbor or pointer-tag mutation, identical union effects, refusal without a byte/result commit; universal direct admission and result refinement. |
| scan | Empty-span authentication, exact derived cursor, first NUL/bound, no extra reads, checked accounting and fault position. |
| copy | Whole-span and pair admission retained, overlap direction and exact next source/destination, completed prefix/suffix survives faults, explicit stores cannot disappear. |
| resources | Configurable dispatch budget, quantum, round budget, metadata bytes/entries; no counter wrap, instruction fault does not retire, modeled boundary yields/events precede byte work. |

`ba_direct_ok(p,a,w)` implies `ba_legacy_ok(a,w)` for arbitrary proof,
current observation and write flag. `ba_refines(r,p,a,old)` states that
an admitted direct read/write has exactly the same result as the modeled
TC134 numeric byte operation for arbitrary request, proof, access and
old payload. Both universally quantified claims have explicitly false
opposites. The fallback of a byte request evaluates the original checked
operation; modes 0/1/4, the pair service, tokenizer state and unrelated
symbols are not modeled as byte operations and are not rewritten.

The current anchor binds full object identity, backing generation, mapping
epoch, tag epoch, physical base offset and extent. Bounds, positions,
readonly and full STIdentity are checked against the current view; a
derived cursor within the exact same scope may reuse the scope evidence.
A zero/overflowed or mismatched anchor refuses the optimization. These are
conservative fast-path criteria, not restrictions added to the legacy path.
A proof cannot authenticate a forged pointer, widen the bounds or provide
new permissions. Positional admission still checks one byte, not the
remainder of an object. Physical aliases (including other mappings,
heap/local shadow, pointer-cell writes, trusted devices/DMA, and concurrent
contexts if supported) must participate in the plainness invariant.
A clean numeric byte is not a clean metadata cell.

The reference view of a protected write uses pointwise byte effects;
the tag snapshot remains unchanged and the union commit must match the
reference. A direct scalar result conveys no pointer authority. A failed
byte operation does not publish a success or change byte contents,
pointer tags, or union state. A failed later byte does not roll back
earlier committed bytes; this is not whole-call atomicity. The exact
architectural fault record, process teardown, register/PC state and
event delivery are additional runtime refinement obligations; the model
does not establish identical trap timing or retired instruction counts.

## Implementation options considered at the formal checkpoint

1. Start with immutable, published and sealed read-only literal storage,
   **if** its actual mapping, ownership and no-overlapping-kind invariant
   can be established for every physical alias. A literal pointer cannot
   become a write candidate.
2. Consider a statically proven nonescaping, byte-only local array, or
   an enforceably plain allocation/custody class, for writes or mutable
   reads. Merely allocating bytes, observing a clean span once, or passing
   a char pointer to a generic library function does not establish this
   invariant. Prove how all tag-producing operations and aliasing paths
   preserve it, or decline the optimization.
3. A statically chosen direct sequence is safe only if the protection
   invariant holds for its lifetime, including across a scheduler turn.
   Normal pointer instructions must still validate current identity and
   rights. A revocation must refuse the access through the same protection
   boundary, or select TC134's original checked path *before* any effect.
   If a runtime guard is necessary, it must not race a tag or backing
   change between its check and the instruction commit. A per-byte
   preauthorization TRAP would defeat the intended optimization.
   Unprovable calls retain the legacy service. Do not introduce new
   instructions just to force a fast path.

This intentionally excludes blanket replacement of anka_sread/anka_swrite
with ordinary dereferences. Generic strlen/memmove arguments may be
unproved. The performance benefit depends on the coverage of real call
sites; there is no promised no-TRAP generic strlen here. A later
implementation can first establish a small sound candidate and measure
it; absence of sufficient safe candidates is a valid outcome.

## Resource policy and change-impact testing

The BA155 resource model is an abstract local admission/accounting
relation, not a replacement scheduler. Dispatch, quantum, rounds and
metadata capacities are supplied by the selected profile; no hardcoded
resource limit, hidden fixed buffer, epoch table, or budget increase.
The TC134 signed count ceiling is the existing representation boundary,
not an operator resource setting. The current application runner can
reserve a quantum of dispatch work at the turn boundary; the abstraction
must be implemented within, not substituted for, that charging scheme.
One syscall ends a turn under the existing profile. Direct execution
must still reach normal instruction-level pending native event checks,
quantum expiration, cancellation, teardown, and deadlines. An event
masked by existing policy remains pending. No promise of identical
scheduling/interleaving or wall-clock latency; a direct instruction is
not a replacement for a cancellation safe point.

Formal-only testing changes no Rust, C, target header, configuration,
compiler, opcode or predecessor theory. The exact compiler source
inputs are preserved, not recompiled here. Do not run Rust compile
or tests remotely. Following the [change-impact testing methodology](DEVELOPMENT_METHODOLOGY.md),
the next implementation must run focused native and guest comparisons
on both compiler paths, with actual emitted PREAD/PWRITE width and TRAP
counts, exact complete-byte compiler fixed point where compiler inputs
change, existing TC134 tests and protection-negative cases. If the
CPU/Fabric/protection or scheduler changes, run their impacted suites and
the broad integration regression before acceptance. Compare instruction,
trap and dispatch/work measures separately, using a configurable workload.
Do not lower protection or raise budgets to obtain a speedup.

## Evidence and reproducibility

The base is the supplied `Archive(20261223-203325).zip`. The predecessor
manifest pins the imported TC134 source closure and inspected runtime,
compiler source files as observed at the formal checkpoint; runtime source refinements are recorded in [the separate ledger](BYTE_ACCESS_RUNTIME_SOURCE_PINS.json). The observed resource policy
hash is historical evidence only and is not an admission pin: operators
can change the selected resource policy without changing the formal gate. The accompanying
TC153 laptop output reports both compiler paths, missing-provider refusal,
test-only linkage, full byte-equal convergence (777,896-byte AOM,
506,448-byte image), one guest test passed in 642.07s and successful
selected storage preflight. This is **TC153** interface/guest evidence,
not proof of BA155 runtime, actual NLS translations or full regression.

```sh
bash scripts/check-anka110-byte-access.sh
# configurable binary, stdlib root and solver timeout:
KLEIS_BIN="$HOME/.cargo/bin/kleis" KLEIS_ROOT="$HOME/git/cee/kleis" \
  KLEIS_TIMEOUT_SECS=900 bash scripts/check-anka110-byte-access.sh
# Direct predecessor replay:
python3 scripts/check-anka109-gates.py --kleis "$HOME/.cargo/bin/kleis" \
  --kleis-root "$HOME/git/cee/kleis" --only-strings
```

| Gate family | Positive | Hostile explicitly disproved |
| --- | ---: | ---: |
| Routing | 35 | 35 |
| Authority | 56 | 56 |
| Effects | 47 | 47 |
| Scan | 33 | 33 |
| Copy | 39 | 39 |
| Resources | 33 | 33 |
| **BA155 total** | **243** | **243** |
| Unchanged TC134 replay | 536 | 536 |

Nine supporting Python checks passed. No Rust commands were run.

The six generated families are included in the default gate pass as well
as the exclusive BA155 selector. Empty or duplicate witnesses, missing
verdicts, solver uncertainty, parser/import failure and timeouts refuse
the gate. See [verification](BYTE_ACCESS_VERIFICATION.json) and
[BA155 log](BYTE_ACCESS_KLEIS.log), plus the
[TC134 replay](BYTE_ACCESS_TC134_RECHECK.log).
