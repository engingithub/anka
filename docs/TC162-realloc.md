# TC162 R2.1 · Protected replacement and deferred reclamation

Run `bash scripts/check-anka110-realloc.sh` at the Anka root. The gate checks
the core and the 111 named examples, then type-checks and tests a temporary
suite containing each whole assertion under negation. It requires a matching
Z3 disproof for every negative case. An error, timeout, or unknown answer
fails the gate. Configure the installed binary with `KLEIS_BIN`, its source
root with `KLEIS_ROOT`, and the timeout per invocation with
`KLEIS_TIMEOUT_SECS` (default 900). The checker needs Python 3.8+ and write
access to the theories directory for the temporary sibling file.

This is a standalone specification. It leaves TC161, the compiler, linker,
heap, libc and syscall table unchanged. The baseline for the model is Anka
`6ee9992ae1f94d660c8605dc5493e2c57ea0c7ed`.

## R2.1 proof of release idempotence

R2 produced an inconclusive solver result on the nested expression
`D(D(c,j),j) = D(c,j)`, where `D` is `ra_drop`. R2.1 retains the same core
and splits the proof into two universally quantified obligations.

1. For every commit state `c` and snapshot `j`, either `D(c,j) = c` or
   `ra_job(D(c,j)) = RAIdle`.
2. For every state `s` and snapshot `j`, if `ra_job(s) = RAIdle` then
   `D(s,j) = s`.

In the unchanged case substitute `c` for the inner result. In the consumed
case apply the second law at `s = D(c,j)`. Both yield the original equation
for the entire state, including every meter. Kleis checks both laws. The
case argument here explains their composition. The concrete two-call
regression still checks that a successful refund cannot be repeated.
The gate requires explicit disproof of both negations and rejects unknowns.

## Language bindings

* C supplies the base and requested byte count. A null base follows Anka
  malloc, including a null result for zero. The proposed Anka profile
  rejects non-null plus zero without freeing. This is a defensive choice
  for an operation with undefined behavior in C23. C alignment is at least
  16 bytes.
* Rust supplies an exact live base, original logical size, original
  alignment and positive new size. Both layouts must fit signed transport
  after alignment rounding. The model rejects invalid binding inputs.
* Invalid or refused replacement leaves the original live object,
  contents, tags and reservations intact, with an empty reply and no new
  cleanup job. Success publishes a fresh identity even at equal size.
  Identities abstract owner, slot and generation together.
* Preserve the shorter logical prefix. Keep shadow authority only for
  authenticated, complete, aligned 16-byte cells inside it. A partial cell
  keeps its in-range bytes without a tag. Self-references still carry the
  old identity and become stale. Zeroed growth conveys no Rust initialization
  guarantee. Byte and shadow observations are meaningful within the
  corresponding allocation bounds.

## Accounting

`RAUsage(owner,total,transient)` records current owner reservations, global
reservations including fixed infrastructure, and the owner's transient
subset. Retained usage is owner minus transient. The model validates the
subtraction before accepting growth. Classes share the owner ceiling.
Each class ceiling is independently configurable up to that ceiling.
The sum of the two ceilings need not equal the owner limit.

`RALimits` supplies owner, global, retained and transient ceilings and the
supported alignment cap. The 4096-byte placement page, one-page maximum
scrub chunk, 16-byte shadow cell and signed transport width mirror the
reviewed heap. Fixture budgets are examples. Owner and class ceilings are
positive page multiples. The global ceiling may include non-page metadata.
The model uses the signed transport profile and a power-of-two alignment cap
of at most one page. Production admission must also apply the actual
allocator and placement constraints.

`RABudget` adds the logical temporary scratch requirement to usage and
limits. Zero permits direct staging. A nonzero requirement models one private
transient reservation. For several scratch objects the caller must supply
their checked sum of separately rounded charges. At peak, check all four
limits with subtraction-based headroom before adding each increment.

| Phase | Owner and global delta | Retained delta | Transient delta |
| --- | --- | --- | --- |
| Staging | new + scratch | new | scratch |
| Publication through Clean | new | new | 0 |
| Final release | new − old | new − old | 0 |
| Abort after rollback | 0 | 0 | 0 |

Deltas are relative to the original ledger. Old, new and scratch here are
page-rounded sizes. Private scratch must be returned before publishing the
result. Existing transient charges survive. A fresh allocation has no old
job or subsequent refund. The 33-to-8192 example starts at 4096 owner and
8192 global bytes. Publication holds 12288 and 16384 respectively. Release
leaves 8192 and 12288. A second example shrinks 4097 bytes to 33 and must
scrub and refund both original pages.

## Old allocation lifecycle

1. Replacement makes all old application aliases inert and queues Closing
   with the old key and rounded extent. Ownership of the job, slot and
   physical placement persists.
2. An authorized worker retires Closing to Retired with scrub pending.
   Begin enters Scrubbing at zero. Neither step refunds capacity.
3. Each chunk requires the exact job snapshot, trusted authority, completed
   byte and shadow effects, a positive multiple of 16 up to 4096, remaining
   physical room and two nonwrapping counters. Only the final chunk reaches
   Clean. Clean remains charged.
4. Fenced recovery invalidates old snapshots by incrementing version,
   keeps sequence and resets the prefix even from Clean. Closing remains
   Closing. A retired object returns to pending. Resumption requires a new
   authenticated lease.
5. Release requires Clean, the entire rounded prefix, a current authorized
   snapshot and prepared manager returns. It consumes the job and returns
   the old charge exactly once. The replacement, unrelated reservations
   and transient usage survive. An inadmissible step returns unchanged
   state. This abstraction omits error codes.

The public model entry points are `ra_commit`, `ra_retire`, `ra_begin`,
`ra_chunk`, `ra_recover` and `ra_release`. Low-level constructors and
arithmetic helpers assume their callers' guards. `RAIdle` means this
operation has no outstanding job. Other jobs are framed out.

## Refinement boundary

The Boolean inputs stand for trusted checks. The runtime must authenticate
base, owner, exact old layout, slot, generation, lease, revision, snapshot
and worker state. It must reserve fresh nonoverlapping storage, a job and
cleanup capacity, handle identity exhaustion, verify source tags against
Fabric, stage privately, roll back private claims on every abort and publish
atomically. The byte and shadow completion flags require real scrub effects.
The model describes one serialized operation with no intervening ledger
changes. It does not prove scheduler progress, concurrent isolation, placement
search, physical scrubbing or the implementation of either language binding.

Reference paths under `src/anka64/scoped_pointers/` include `heap.rs`,
`heap/storage_profile.rs`, `heap/host_storage.rs` and
`heap/workers/{retirement,cleanup,recovery}.rs`.

`ra_publish` still requires both language evidence flags and the TC159
replay predicate, including protected calls and byte-exact object and
linked-image equality. The fixtures exercise this predicate. Runtime
acceptance still needs both compiler paths, real binding and cleanup
evidence, and the actual exact compiler fixed point.
