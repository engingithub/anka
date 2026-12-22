# TC145 — protected stdio and checked formatting

**Implementation accepted, 2026-12-22:** [runtime scope, limits and commands](STDIO_FORMATTING_RUNTIME.md)
records the guest C libraries, existing-file adapters and typed snapshot bridge.
[Acceptance](STDIO_FORMATTING_ACCEPTANCE.md) covers all 27 focused tests, the exact
compiler fixed point, both guest compiler paths and fresh file-backed launches.
The full ordinary suite passed 2,543 tests, zero failed, with 47 ignored.
The formal packet below remains its own evidence scope. `intmax_t` is now
reviewed as target `long`; runtime selections are in `config/stdio.conf`.

Original formal-packet status: **Kleis contracts and paired witnesses.**
Implementation is now accepted; see the current runtime status above.
Base: `engingithub/anka` main `796765f53f39982bf286288305ea723692c2d913`.
Nano 9.3 remains the immediate milestone. The original packet established model
contracts; the later acceptance above covers the implemented stdio library.
Complete dependency builds remain open; no ISA/AOM/ABI version changes here.

The pre-implementation dependency audit reached `stdio.h` in GNU regex. Supplying only
declarations would hide the missing behavior. The runtime implementation now supplies a real protected stream library and checked formatter using the existing
TC139 adapters, GF130 guest file operations, FS129 snapshot/receipt contracts,
DR132 path authority, TC142 character conversion and TC144 typed variadics.

## Reuse and authority

| Existing component | TC145 use | Required implementation evidence |
| --- | --- | --- |
| DR132 and TC139 paths | Resolve names within an authorized directory scope | Exact requesting owner, delimiter/path policy, current rights; no host-path fallback |
| GF130 file handle | Stream's internal file reference | Authenticate owner, slot and epoch; a fabricated `FILE *` or integer descriptor cannot supply authority |
| FS129/TC139 `NAFile` | Object/revision, position, pending request, EOF/error | Validate the complete carrier before adapting its count/status |
| TC139 `na_transfer` | Byte prefixes and complete-item `fread` result | Overflow-safe size × count, short reads, authenticated EOF, plain-byte destinations |
| TC139 `na_element_write`, `na_write`, `na_observe` | Bounded `fwrite`/flush windows and exact effect receipts | Retain the original request and payload; observation cannot issue a new write |
| TC140 static storage | Per-launch standard stream bindings | Fresh process-owned objects; no host `FILE`, ambient descriptor, or cross-launch mutable stream reuse |
| TC144 `CAVa`, `ca_va_ok`, copy/end | Typed formatting arguments | Current call/epoch, exact canonical promoted type and live view |
| TC142 multibyte state | `%lc`/`%ls` encoding | Frozen selected C/UTF-8 profile, valid scalar, no partial output encoding |

`FILE` is an opaque protected object. A library lookup must bind it to the
owning process and current stream generation before any transition below.
Its byte buffers cannot carry protected pointer cells. `stdin`, `stdout` and
`stderr` must be installed from explicitly granted terminal/file capabilities;
the spelling `/dev/stdin` does not grant access to the host's filesystem.
`fdopen` attaches an existing authorized Anka handle. An adapter for source-level
integer descriptors, if needed by the port, must be a checked per-owner registry.

## Contracts

| Family | Coverage |
| --- | --- |
| `stdio_resources` | Selected budgets, overflow-safe reservations, charged metadata and snapshots, exact-once release obligation, monotone work |
| `stdio_streams` | Owner/epoch checks, rights, mode admission, update-stream sequencing, recursive owner locks, positioning |
| `stdio_transfers` | TC139 read/EOF/error behavior, item counts, `getc`, line input, pushback capacity, signed seeking, line-growth admission |
| `stdio_buffers` | Dirty bytes, exact receipts, uncertain effects, private close cleanup, accounting retirement, `setvbuf` lease |
| `format_syntax` | Normalized conversions, modifiers, flags, checked width/precision accumulation, stars, literal percent and argument-reference rules |
| `format_arguments` | Promotions, rank-sensitive types, narrowing after retrieval, bounded strings, staged `%n`, immutable format/locale snapshots |
| `format_output` | Integer magnitude/digit steps, padding rules, output extent, truncation/NUL/return value, opaque `%p`, stream error return |
| `format_unicode` | Scalar validity, C/UTF-8 output, byte precision and complete code points |
| `format_plans` | Private plan accounting, positional argument coverage, checked finish, validation before effects |
| `stdio_publication` | Exact identity binding, unchanged prior publication on refusal, provider availability requiring implementation and guest evidence |

All new cores are definition-only. Uninterpreted byte/argument-view operations
describe arbitrary immutable contents; they supply no success axiom. Witnesses
include rejection boundaries and their exact logical negations. Every hostile
assertion must be explicitly disproved; a crash, unknown or timeout is failure.

### Streams and file effects

* `fread` reports complete items; a partial final item still advances by the
  actual validated byte prefix. A zero-size/count request transfers nothing.
  EOF is separate from an I/O failure. Byte 255 is not the `EOF` sentinel.
* `fgets` retains newline, counts embedded NUL input, and reserves its final
  terminator. EOF before any character returns null; an EOF after a prefix can
  return that prefix. This checked profile defines `n=1` as an empty terminated
  result without reading; nonpositive `n` is refused before unsigned conversion.
  The model describes destination publication, not reversal of consumed input.
* `ungetc` refuses the EOF sentinel and clears the EOF flag on success. Its
  selected pushback capacity must provide at least one byte for a conforming
  stream. `clearerr` clears indicators, not a pending write obligation.
* Output followed by input on an update stream needs successful flush or
  positioning. Input followed by output needs positioning unless input reached
  EOF. Flushing input is not treated as a portable positioning operation.
* Positioning uses checked signed arithmetic and the admitted snapshot extent.
  Successful seek clears EOF, preserves the error indicator, and discards
  pushback in the implementation. A failed seek leaves the prior position.
  Seeking beyond the pinned extent is explicitly unsupported by this adapter.
* Buffered acceptance and backend publication are different events. Flush may
  commit a prefix of windows, then fail. `fprintf` returns negative on I/O
  failure; this does not undo earlier committed windows.
* An uncertain effect retains its request, bytes, capability and resource
  charge. Do not resend them under a fresh request. Resolve the exact original
  receipt through GF130 observe, including after public close.
* `fclose` invalidates the public stream even on failure. Internal cleanup may
  retain it while effect resolution or backend close is outstanding. Bytes
  known not to be in flight may be discarded after a reported close failure;
  pending effects prohibit discard. Retirement and release occur once.
* Recursive stream locks belong to the executing owner/task and have a selected
  recursion budget. Another task cannot unlock or use the locked stream.
  Scheduling/fairness and a concrete blocking-lock implementation are separate.

### Checked formatting profile

The first implementation target is `printf`, `fprintf`, `sprintf`, `snprintf`
and their `v` forms, with integer `d/i/u/o/x/X`, `c/s`, `p`, checked `n`, and
literal `%%`. Lengths are `hh/h/l/ll/j/z/t` as applicable; `%lc` and `%ls` reuse
TC142. Dynamic width and precision, flags and translated positional references
are part of the contract. Floating conversions, locale grouping flags and input
scanning are explicit gaps, not silently ignored directives.

The source cases include `%0*lX`, `%zi`, `%zu`, `%3zi%%`, `%4ju %cB` and
`vsnprintf`. [STDIO_FORMATTING_SOURCE_CASES.json](STDIO_FORMATTING_SOURCE_CASES.json)
records exact pinned-archive excerpts and file hashes. It is a selected inventory,
not an exhaustive dependency or configured-source analysis.

1. Pin the format bytes, locale and typed argument snapshot. Build and validate
   the entire plan, all destination views and all `%n` targets before effects.
   No partially parsed format can write a destination or publish a file window.
2. Fetch each argument through TC144 using its actual exact promoted type.
   `*` width/precision requires `int`. `hh/h` then perform the TC137 target
   conversion; they do not fetch unpromoted arguments from `va_list`.
3. This checked formatter additionally permits corresponding signed/unsigned
   promoted kinds of the **same rank** when the value fits both. This is an
   explicit formatting conversion, useful for nano's promoted byte and size
   cases. It does not change `va_arg`, permit arbitrary equal-width types, or
   reinterpret protected data/code pointers as integers.
4. `int`, `long` and `long long` have different canonical kinds even where all
   occupy 64 bits. `z` follows target `size_t` (`TDULong`); `t` follows target
   `ptrdiff_t` (`TDLong`). The `j` canonical kind is an explicit reviewed target
   choice (`TDLong` or `TDLongLong`), not the build host's `intmax_t`. Implementing
   the formatter requires resolving that choice in target headers and tests.
5. Negative dynamic width selects left adjustment. Negative precision means
   omitted precision. The minimum signed width is handled without signed
   negation overflow and refused if its magnitude exceeds the selected output
   policy. Decimal accumulation cannot wrap into a small accepted field.
6. `%s` reads only a live plain-byte view. A precision may stop before NUL;
   otherwise NUL must occur within the readable extent. Precision zero requires
   no byte read. Format/source/destination overlap is refused before copying.
7. `%ls` precision counts output bytes, never half a UTF-8 sequence. The frozen
   codec rejects surrogates/out-of-range scalars and unencodable C-locale values.
   `%lc` can emit U+0000; it does not terminate the format.
8. `%n` requires the exact signed scalar target kind, live writable extent,
   disjointness and representable count. Stores are staged until validation.
   A zero-sized `snprintf` destination does **not** cancel legitimate `%n` side
   effects; it cancels destination-byte writes only.
9. `%p` is implementation-defined opaque text: `(nil)` or `<protected>`.
   It exposes no address, tag, slot, epoch or capability bits and is not a
   pointer serialization/round-trip mechanism. Code pointers are not data `%p`.
10. `snprintf(n=0)` can use a null destination and returns the would-have-written
    length. For `n>0`, store at most `n-1` bytes and a NUL. `n=1` stores only NUL.
    The return excludes NUL and can exceed bytes stored. `sprintf` must fit the
    complete result plus NUL in the actual remaining protected extent.
    Output-count overflow or a selected resource refusal is an error, not
    truncation or success. Counting discarded output still consumes work.

Positional plans are one-based and cannot mix positional/sequential consuming
operands, including `*`. Every position through the highest reference must
exist; repeated references must agree on canonical promoted type. Literal `%%`
consumes no argument. Extra unreferenced arguments are permitted. A formatter
may use an internal `va_copy` and end that copy; retained descriptors cannot
outlive their call epoch or pointee leases.

## Configurable limits

`SIPolicy` is a parameter of admission and transition functions. Its small
`si_fixture_policy()` values are **witness inputs only**, not runtime defaults.
Nondefault and exact-limit cases include large widths, larger stream/argument
budgets and zero buffer/output budgets. The original formal packet installed no runtime configuration; the implementation
now supplies the complete `config/stdio.conf` profile.

| Policy input | Consumers and charge |
| --- | --- |
| `streams` | Stream registry admission, standard streams, retained closing entries |
| `buffer` | `setvbuf`, allocation/backing extent, enqueue, flush and cleanup |
| `format` | Snapshot copy, tokenizer, NUL read, positional-plan construction |
| `output` | Width/precision, rendered length, string bounds, byte windows, line capacities |
| `args` | TC144 variadic snapshot and both sequential/positional lookup |
| `fields` | Plan table allocation and conversion admission |
| `work` | Input scan, byte reads including NUL, argument lookup, padding/rendering and observation work |
| `retained` | Stream object, buffer, metadata, format/argument snapshots, copied strings and pending receipts |
| `locks` | Recursive owner-lock depth |

Pushback size, line-growth maximum, transfer window, scheduler quantum,
deadline and lower storage/owner quotas are separate selected parameters; they
must compose with these budgets. Incompatible selections fail preflight with
requested/selected/available values. No silent clamp, fixed scratch array,
unbudgeted metadata, hardcoded retry count or lowering of the requested input.

Finite target integers, signed return ranges and encoded metadata field widths
are representation constraints. Changing a resource limit cannot enlarge them.
The current profile checks resource arithmetic within the target signed 64-bit
admission range. Work spent is not refunded; retained bytes are released only
when their owning lifecycle consumes a release receipt once. A deadline is not
evidence that a file mutation did not happen.

## Deliberate boundaries and next implementation

Theories specify normalized-format semantics and guarded transitions, **not a
verified complete C parser or complete formatter implementation**. `SFScan`
only covers the literal/`%%` cursor route. The implementation must show that
its full tokenizer produces the checked normalized descriptors, resolves all
stars/positional references, computes the described digits and output, and
accounts every read/operation. Abstract `verified`, `authority`, `live` and
`once` inputs must come from existing validated records and owning lifecycles;
they are not acceptable unchecked success flags in runtime code.

Implement both AnkaCC paths, then actual guest-built library linking and
hostile tests. Preserve the exact CC2 fixed point: identical selected source,
headers, profile and options must produce byte-identical `CC2_1` and `CC2_2`.
Do not relax acceptance to matching exit status. No compiler/runtime byte or
fixed-point evidence is changed by this packet.

Remaining separate work includes `sscanf` (nano uses `%1hX`), actual `getline`
allocation/growth, descriptor/terminal binding, durability and `fsync`, and the
underlying truncation, atomic-append and replacement-rename operations. `w`/`w+`
and `a`/`a+` are refused when their required mutation operation is unavailable.
Attaching a writable handle does not implement truncation; seek-plus-write does
not implement atomic append; flush does not implement durability. Those gaps
must stay visible in the next pinned dependency audit.

Run `bash scripts/check-anka110-stdio.sh`. `KLEIS_BIN`, `KLEIS_ROOT` and
`KLEIS_TIMEOUT_SECS` select the executable, standard-library root and per-file
deadline. This runner performs no Rust compilation or guest execution.
See [STDIO_FORMATTING_INTEGRATION.md](STDIO_FORMATTING_INTEGRATION.md) for
implementation checkpoints and [STDIO_FORMATTING_VERIFICATION.json](STDIO_FORMATTING_VERIFICATION.json)
for exact evidence identities. The semantic reference is the C11 draft
[N1570, §7.21](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf);
the checked/Anka-specific choices above are explicitly additional constraints.
