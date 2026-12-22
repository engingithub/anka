# TC145 implementation checkpoints

**Current checkpoint: accepted, 2026-12-22.** Implementation of items 1–4 and the
compiler/library integration is documented in [STDIO_FORMATTING_RUNTIME.md](STDIO_FORMATTING_RUNTIME.md).
All 27 focused tests, actual protected execution, both guest compiler paths,
the exact fixed point and fresh file-backed launches pass. The full ordinary
suite passed 2,543 tests, zero failed, with 47 ignored. [Acceptance evidence](STDIO_FORMATTING_ACCEPTANCE.md)
keeps the supplied guest log and the reported regression summary separate.
The implementation base is main `d311576a38933d12feac3b43d2faf12f953e7d4f`.

The following checklist retains the plan from the formal packet. It is not runtime
acceptance. Keep TC139/DR132/GF130/FS129 behavior, TC144 typed calls and the exact
compiler fixed point intact. Nano stays the priority.

## Trace the whole path before editing

| Path | Inspect/extend | Required evidence before slow guest tests |
| --- | --- | --- |
| Public headers | `userspace/include/stdio.h` supplied; existing `anka/file.h`, `anka/path.h`, `stdarg.h`, target types/errno | Opaque FILE representation; exact prototypes and canonical type keys through both AnkaCC paths; reviewed `intmax_t` kind |
| Library and startup | New guest C stdio/formatting units; existing file/path adapters, per-launch globals | Library is actually built by AnkaCC; standard streams derive from passed capabilities; fresh launch state |
| Variadic transport | TC144 call descriptors, promoted kinds, typed data/code views | More than eight arguments, repeated positional slots, stars, `va_copy/end`, stale-call and wrong-type refusal |
| Resource transport | Caller selection → allocation/backing → guest admission → lower file window → receipt/cleanup | Each limit survives exactly; checked products/offsets; no host wrapper clamp or hidden scratch maximum |
| File operations | `src/anka64/os/guest_files*`, `os/guest_directories*`, ordinary-file snapshots and TC139 library adapters | Reuse existing requests; exact owner/object/revision; no new ambient path or parallel file backend |
| Protected memory | Live bounded byte views, scalar count-store views, protected metadata | No byte-copying capability cells; no code-pointer formatting; immutable input snapshots or equivalent exclusion |
| Publication/configuration | Current compiler request, generated target headers, dependency recipes | New `HAVE_*` claims require compiled/linkable implementation and guest evidence; source/header/profile identity remains bound |

The applicable baseline is main `796765f53f39982bf286288305ea723692c2d913`.
Audit the current definitions again before implementation; this is not a request
to resurrect obsolete AOM, manifest, call-interface or fixed fixture conventions.

## Order of implementation

1. Add the typed stream object/registry and library header using existing
   authorized read/update handles. Implement lifecycle, input, error/EOF,
   locks and checked positioning. Keep unsupported open modes explicit.
2. Implement buffered output through existing admitted write windows. Separate
   accepted bytes from committed bytes; retain uncertain request and payload.
   Test observe, failed close, deferred retirement and accounting before adding
   formatter complexity. Backend mutation/durability gaps remain independent.
3. Build a bounded full format parser and immutable normalized plan. Reuse
   TC144 promoted arguments. Support nano's dynamic width/precision and NLS
   positional references without weakening canonical type checks.
4. Implement integer/string/character rendering, bounded destination writes and
   `%n` preflight. Keep narrow conversion, signed minimum, complete UTF-8,
   truncated return count and source alias rules separate and testable.
5. Add the real library/provider to both compiler paths, link and run the guest
   probes, verify the exact compiler fixed point, then refresh the pinned
   dependency audit. Do not replace a missing provider with dummy declarations.

## Resource preflight

Select explicit profiles for stream count, buffer bytes, format bytes, argument
count, plan entries, output count, work, lock recursion and retained storage.
Also carry actual lower transfer-window, storage/owner/global quotas, line and
pushback capacities, call depth, scheduler quantum and execution deadlines.

For every resource, record selected value, physical backing, representation
width, checked multiplication/alignment, owner charge, current/peak use and
the first consumer that can refuse it. Charge metadata and all live copies;
include old/new buffers during growth and payloads retained after public close.
Repeated reserve/release must not leak; observations must not refund consumed
work or release uncertain payloads. Failed growth preserves the old object.

Run exact-fit and one-over cases at small profiles, then prove larger profiles
reach the actual consumers. Distinguish exhaustion from unsupported syntax or
type mismatch. Never solve a resource failure by reducing a test input or
loosening a security predicate. Numeric format sizes may be large, but output
count and execution still need explicit admission and useful diagnostics.

## Acceptance matrix

| Area | Required positive and hostile checks |
| --- | --- |
| Header/parser | Both compiler paths; exact target types; normalized plan agrees with full source text; bad/trailing/unsupported conversions refused |
| Formats | `%0*lX`, `%zi`, `%zu`, `%3zi%%`, `%4ju %cB`; negative stars; signed minimum/unsigned maximum; `hh/h` narrowing; repeated/reordered slots; holes and mixed styles |
| Destinations | Null/n=0, n=1, exact fit and truncation; return length excludes NUL; one-past views, overlap, readonly/dead views, protected cells; `%n` exact kind and overflow |
| Unicode | C and UTF-8 selection, Turkish İ, supplementary scalar, invalid scalar, byte precision, no split sequence, zero precision without extra read |
| Files | Empty/short/block reads; partial final item; EOF versus error; update direction; live/stale owner; seek underflow/wrap; recursive and foreign-owner locks |
| Effects | Multiple write windows; no-effect, committed and uncertain receipts; no replay; close after failure; later observation; exactly one release |
| Process isolation | Separate standard streams, fresh stream epochs and independent buffers per launch; no reused mutable FILE state |
| Toolchain | Native checks before Rust no-run build; focused Rust before slow guest; Stage-3 and ABI-2 results; exact `CC2_1 == CC2_2` bytes |
| Dependency audit | Pinned source/configuration with actual guest-built library; first remaining blocker and resource usage per translation unit |

Record phase, input and profile identity, logical cursor/format offset,
argument index, file request/revision, used/selected resources and observed
progress. A moving PC is not sufficient proof of useful progress; a repeated PC
is not by itself proof of an infinite loop. Deadlines and work budgets must be
configurable, and a host timeout cannot reinterpret an unknown backend effect.

This packet's Python runner checks validate selector/schema/failure handling.
Its Kleis results validate model witnesses. Neither substitutes for the runtime
matrix above. Do not repeat the full Rust suite merely for these formal files;
run it once the relevant implementation and focused acceptance are ready.
