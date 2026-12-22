# TC146 — checked integer arithmetic (contract)

**Scope:** `stdckdint.h`, `ckd_add`, `ckd_sub`, `ckd_mul` for the selected
Anka C integer profile. The formal packet introduced definitions, positive and hostile contracts,
deterministic generation and the formal gate. The subsequent
[implementation and native evidence](CHECKED_INTEGER_RUNTIME.md) install
the header and both compiler lowerings, without ISA/ABI changes. The
[refreshed pinned audit](CHECKED_INTEGER_DEPENDENCY_AUDIT.md) is diagnostic;
[exact protected guest execution is accepted](CHECKED_INTEGER_ACCEPTANCE.md);
full ordinary Rust regression evidence is still outstanding.

## Source-derived blocker

The developer supplied `Archive(20261222-130050).zip` after TC145 acceptance
and merge. Its SHA-256 is
`33ade1b0d42f0f30452e19d75f9f877d8f3cbe328db33b9ab338348db8bcd131`.
The ZIP does not contain Git metadata; it is the exact working-tree source
baseline, not evidence of a particular new Git commit.

The [TC145 audit](STDIO_FORMATTING_DEPENDENCY_AUDIT.md) reaches
`lib/regex_internal.h:30` (`#include <stdckdint.h>`) in the **nano 9.3**
bundled GNU regex snapshot. Its detailed results also name
`lib/malloc/dynarray_emplace_enlarge.c:25`,
`lib/malloc/dynarray_resize.c:25` and gettext's
`gettext-runtime/intl/gnulib-lib/stdio-consolesafe.c:22`.
These are recorded source origins, not assertions about the next diagnostic.

The supplied gettext-1.0 archive matches the lockfile SHA-256
`71132a3fb71e68245b8f2ac4e9e97137d3e5c02f415636eb508ae607bc01add7`.
Its `gettext-tools/gnulib-lib/stdckdint.in.h` documents low-bit writeback
and a boolean overflow result, with a fallback that restricts side effects.
The TC146 contract deliberately requires the C23 single-evaluation semantics,
not that fallback's restriction or host compiler macros. The separate nano
archive was not in the supplied ZIP. It was subsequently recovered from the
developer’s Library, SHA-256 verified, and used with the unchanged gettext
and libiconv pins in the [TC146 dependency audit](CHECKED_INTEGER_DEPENDENCY_AUDIT.md).

## Semantic contract

For each admitted invocation, let a and b be mathematical integer values
decoded independently according to their original expression types. Let D
be the standard integer kind of the object designated by the first argument,
with width w and closed bounds [L, H]. The operation's exact value is
N = a + b, a - b, or a × b, respectively.

1. **No usual arithmetic conversions between a and b.** Preserve both original
   signedness and values; an earlier, explicit conversion inside an operand
   expression has already taken effect. The destination's kind alone selects
   the representability test. Rank or host integer widths cannot select it.
2. Compute `overflow = N < L || N > H`. Compute the low w bits of N modulo
   2^w and interpret them in D's selected two's-complement representation.
3. In a valid invocation, store those bits into the destination **whether or
   not overflow is true**. Return a boolean rvalue: false on representability,
   true otherwise. Overflow is neither UB nor a protection fault.
4. Each of r, a, b is evaluated exactly once. Cache the actual destination
   protected pointer and both typed operand snapshots. No additional
   evaluation of an argument, implicit read of `*r`, imposed left-to-right
   evaluation order, or rollback of earlier operand effects. A valid
   invocation can initialize an uninitialized result object. Conflicting
   unsequenced side effects are not made legal; use the established C rules.
5. The result pointer must designate an appropriately typed and modifiable
   integer object. A const-qualified pointer value to mutable storage is
   allowed; a pointer to const storage is not. Volatile scalar objects still
   receive one observable store. A write-only capability is sufficient;
   authentication, current generation, scalar layout, write rights and full
   extent are required at the point of the store, including after any calls
   during argument evaluation. No raw integer/pointer cast, pointer-cell
   modification or ambient authority. A failed protected store is a fault,
   not a true overflow result; it preserves the destination and does not undo
   earlier operand effects. No atomic RMW/concurrency extension is implied.

| Kinds | Width | Minimum | Maximum |
|---|---:|---:|---:|
| signed char | 8 | -128 | 127 |
| unsigned char | 8 | 0 | 255 |
| short | 16 | -32,768 | 32,767 |
| unsigned short | 16 | 0 | 65,535 |
| int, long, long long | 64 | -2^63 | 2^63-1 |
| unsigned int, unsigned long, unsigned long long | 64 | 0 | 2^64-1 |

Canonical aliases (including size_t, ptrdiff_t, and the applicable stdint
typedefs once available) inherit their actual integer kinds. Plain char,
bool, enums, bit-precise integers, pointers, floats and aggregates are not
admitted operands or destination integer kinds. Bool is the return kind.
The contract uses the existing TC137 domain, which has no bit-precise or
floating integer kind. Qualifiers do not change an operand's value kind.
The type checker must preserve enum identity before integer promotion.

Examples:
- signed 64-bit destination, UINT64_MAX + INT64_MIN: INT64_MAX, false.
- unsigned 64-bit destination, -1 + 1U: 0, false (not an unsigned-add overflow).
- signed char destination, 127 + 1: -128, true.
- unsigned 64-bit destination, 0 - 1: UINT64_MAX, true.
- signed 64-bit destination, INT64_MIN × -1: INT64_MIN, true.
- unsigned 64-bit destination, (2^32) × (2^32): 0, true.

## Word-level model

No new integer width or host integer type is required for these semantics.
Use the existing canonical word and bound functions in TC137/TH141:
`td_value`, `td_repr`, `td_unsigned`, `td_signbit`, `td_width`,
`td_bytes`, `th_limit_max`.

Represent each value by a sign bit and an unsigned 64-bit magnitude, so the
magnitude of INT64_MIN is 2^63 and UINT64_MAX remains positive. The destination
magnitude limit C is H for a positive result, 2^(w-1) for a negative signed
result, and zero for a negative unsigned result.

- Addition of like signs: overflow iff m > C or (after m <= C) n > C - m.
  The condition is equivalent to m + n > C without overflowing the word.
- Addition of opposite signs: subtract the smaller magnitude from the larger
  and compare the difference to the limit for the sign of the larger. Equal
  magnitudes cancel; zero fits all admitted destinations.
- Subtraction: reverse the sign of the right magnitude except for zero and
  use the same test. Never perform a signed negation of INT64_MIN.
- Multiplication: if either magnitude is zero, no overflow; otherwise compare
  m > floor(C/n), choosing C by the XOR of the signs. n is nonzero and the
  division is unsigned. The equivalence to the exact m × n > C does not
  require a 128-bit physical register or a signed divide.
- Compute low bits separately using the modular word operation, then use
  destination normalization; since w <= 64, reducing modulo 2^64 and then
  modulo 2^w is exactly reduction modulo 2^w. Do not infer overflow from
  low bits, use checked ordinary signed add/sub/mul for the intermediate
  word operation, or suppress the store on overflow.

Kleis families (each imports definition-only cores; no new axioms):
`anka110_checked_integer_types`, `anka110_checked_integer_add`,
`anka110_checked_integer_subtract`, `anka110_checked_integer_multiply`,
`anka110_checked_integer_effects`, plus their independently required
`_false_witnesses` companions. Arithmetic rows are generated from an exact
unbounded Python integer oracle, not from the magnitude algorithm. Their
paired negations must be **explicitly disproved**, including the quantified
identity laws. The effects family connects the computed result, validation,
single-evaluation evidence and commit boundary; it does not purport to prove
an arbitrary C expression's actual compiler lowering or alias analysis.

## Implementation preflight (next step, not implemented here)

The authoritative C compiler paths are
`userspace/system/compiler/ankacc2_stage3.c` and `ankacc2_abi2.c`.
In both, `q47` resolves expressions, `qtbare/qtint/qtunsigned/qtbits`
describe canonical scalar kinds, `qtwidth/qtconvert` implement the target
storage conversion, and `qtarith` implements usual arithmetic conversion
and checked signed or raw unsigned arithmetic. TC146 must retain each
argument's original kind instead of reusing `qtcommon` for the actual
checked operation. The existing code already selects unsigned division for
unsigned expression kinds. Use the existing raw modular ISA operations for
the low word and unsigned magnitude comparison/division for the bounds.
No new ISA or AOM/frame format is proposed; an actual encoding obstacle
would require a separate trace and contract, not a silent ABI change.

Recommended lowering: a small target header exposing the three function-like
macros backed by dedicated typed compiler intrinsics (names internal until
the implementation chooses them). Do not implement a naïve macro that
reevaluates arguments, depends on unavailable _Generic/typeof/statement
expressions, silently promotes mixed signed operands, performs unchecked
signed arithmetic, or delegates to a host builtin unavailable in guest code.
Both compilers must reserve and authenticate a cached protected destination
across operand calls, use the existing spill/frame/type paths, and emit the
same exact operations and checked store. Validate the bootstrap predecessor's
ability to compile the actual new compiler source; do not add syntax to
self-source that the predecessor cannot compile.

| Affected boundary | Current authority/consumer | Required TC146 check |
|---|---|---|
| Header selection | PP136 `ankapp.c`, `userspace/include`, `scripts/anka_regex_audit.py:make_bundle`, TH141/target metadata | Actual authorized include binding, guarded repeated include, complete byte-exact PP output and no host fallback. Do not mark a generated working feature present just because a header exists. |
| Type checking and evaluation | Both C expression parsers and current type records, TC138 access/call paths | Exact three arguments; allowed kind, qualifiers and pointer depth; preserve actual operand kind before promotion; once-only expression snapshots, including operands with distinct side effects and nested calls. Reject invalid forms before emission. |
| Low bits and overflow | Existing arithmetic and unsigned compare/divide instructions, canonical integer conversion | Test all widths, signedness permutations, extrema, cancellation, zero, signed minimum × -1, unsigned product wider than one word. True and false both commit the exact result; volatile store once, uninitialized write allowed. |
| Protected store | Existing pointer-frame/compiler access, AOM metadata, loader/fabric | Width 1/2/8, correct scalar view, exact tail, sentinel neighbors unchanged; reject stale, wrong-kind, const, read-only, one-past and insufficient extent. Earlier effects survive an actual refusal. |
| Compiler construction | `src/anka64/dev_compiler.rs`, `src/anka64/cc2_fixed_point.rs`, prepared producer, publication, linker and service retry | Real native PP136/Stage-3/ABI-2 admission probes before slow guest runs. Complete current self-source through the seed, no host byte repair. Both generations must use identical effective source, exact AOMs and linked bytes, code size, literal start, entry, publication and lineage. |
| Dependency sweep | Pinned lockfile + current header/recipe identities | Re-run the full 207-unit/20-probe style audit with the same archive pins after implementation. Retain per-unit origin diagnostics, both native output identities, resource refusals and selected policies. Only then choose the next actual blocker; this is not a complete guest library build. |

### Resource preflight

No new resource limits, allocations or table fields are introduced by the
formal packet. Arithmetic widths are representation bounds, not policy
ceilings. The existing profiles below were inspected in the supplied archive
and must remain configurable throughout implementation. Do not reuse baseline
peak usage as a guarantee of TC146 capacity.

| Resource | Current selected baseline | Next implementation measurement |
|---|---|---|
| Bootstrap and producer source | `compiler-run.conf`: 262,144 bytes each including 8-byte envelope; observed raw files Stage-3 118,361, ABI-2 183,524 bytes | Complete effective self-source with includes, both envelopes, actual backing and construction profile. |
| Compiler source/output | Application input 1 MiB, service 4 MiB; bootstrap output 2 MiB, producer 8 MiB, application 1 MiB; large application 2 MiB | Both native adapters, capacity requests, charged backing, exact artifact geometry at alternate explicit policies. |
| PP136/TH141 | 8 MiB source/output, PP workspace 32 MiB, 100M work steps, 16,384 bindings; own TH141 generation policy | Real new header expansion/output and complete bindings. No clipping or guessed header availability. |
| Parser/temporaries | Control/expression depth 256, bootstrap tables 1 MiB, 256 functions, 4096 fixups, service workspace 1 MiB; selected from compiler-run | Temporary type/code/fixup and protected pointer slots through all profiles; retry within selected fuel, reject without publishing on real refusal. |
| Protected objects/frames | `structures.conf`: frame limit 131,056, compiler stack 1 MiB, call depth 128, application/compiler live locals 4096/16384 | Actual simultaneous nested calls and live pointer snapshots; preserve ABI frame layout; test selected smaller and larger valid limits. |
| Machine/realm and storage | `compiler-memory.conf`: application RAM 16 MiB, producer RAM 64 MiB; `compiler-service-memory.conf`, `compiler-storage-large.conf`, `application-run.conf` select service backing, charged capacity, dispatch policy | Actual effective geometry, work and live/retained/transient charges, fault cleanup and both construction/application routes. |

These are current defaults, not prescribed TC146 values or an estimate
of new peak use. Reuse the existing validated environment overrides,
including `ANKA_COMPILER_RUN_CONFIG`, `ANKA_COMPILER_MEMORY_CONFIG`,
`ANKA_STRUCTURES_CONFIG`, `ANKA_PREPROCESSING_CONFIG`,
`ANKA_COMPILER_SERVICE_MEMORY_CONFIG`, `ANKA_COMPILER_STORAGE_CONFIG`
and `ANKA_APPLICATION_RUN_CONFIG`. Native diagnostics use the separate
`ANKA_REGEX_AUDIT_*` reservations with recorded resource refusals.
No resource cap should be silently enlarged to obtain a pass.

## Formal verification result, 2026-12-22

The real selected Linux Kleis 1.0.0 executable supplied on December 22
(SHA-256 `f3080a3660050573f6379b9814b6fb0140c0cc60953b195b379e2d61611ced53`)
passed through the complete new runner. The reused stdlib prelude has SHA-256
`86014730d7bf2cc048632208d21c20aec6390f2c7ceaa8230cb2291976158432`.
This is a selected, observed executable and stdlib pair; it is not a claim
about an uninspected laptop binary or the current remote Kleis source.

| Family | Positive | Explicit hostile disproof |
|---|---:|---:|
| Types | 33 | 33 |
| Addition | 82 | 82 |
| Subtraction | 84 | 84 |
| Multiplication | 94 | 94 |
| Effects | 49 | 49 |
| **Total** | **342** | **342** |

All eight Python tests passed, including 1,572,864 exhaustive byte-width
signedness comparisons and 105,000 wider/rank-mixed boundary/random
comparisons against the unbounded oracle. The existing TC145 mocked-gate
runner test set also passed (10 tests). The [complete runner log](CHECKED_INTEGER_KLEIS.log)
and [verification record](CHECKED_INTEGER_VERIFICATION.json) distinguish
formal evidence from independent host diagnostics.

A previously retained November Linux executable failed on both TC146 and
an unchanged TH141 target-types control; its hashes and outcomes are recorded
as a failed tool diagnostic, not accepted proof. The December 22 executable
passes the unchanged TH141 control (56/56) and every required TC146 positive
and hostile witness. No theory or acceptance criterion was weakened to bypass
the earlier failure. No Rust build or test, compiler implementation,
new dependency sweep or guest fixed point was executed in this formal packet.

## Ordered verification

1. This formal packet: `bash scripts/check-anka110-checked-integer.sh`.
   `KLEIS_BIN`, `KLEIS_ROOT`, `KLEIS_TIMEOUT_SECS` select the current
   executable, stdlib and per-file timeout. Real Kleis is mandatory; the
   Python runner's mocked replies test refusal behavior, not the solver.
2. Implemented the header and both compiler paths in TC146; see the runtime record. Add source fixtures
   covering canonical ranks, same/mixed signs, exact and overflowing
   boundaries for each operator, single evaluation including calls,
   destination alias after snapshots, wrong type/authority, width sentinels,
   output-capacity and workspace refusal/growth. Compile exact PP output
   through both actual compiler paths, link both, validate metadata and
   execute real protected guest probes with fresh state.
3. Pending: run laptop build-first focused checks, the dedicated new guest witness
   with the unchanged exact CC2 fixed-point comparator, then full ordinary
   regression. The baseline TC145 test `tc145_guest_fixed_point_and_both_compilers`
   is the existing pattern, not proof of TC146 before new probes run.
4. The pinned dependency audit was rerun; to reproduce using a new output directory:
   ```sh
   python3 scripts/test_anka110_regex_audit.py &&
   python3 scripts/audit-anka110-regex.py \
     --archives-dir third_party/distfiles \
     --nano-archive "$HOME/Downloads/nano-9.3.tar.xz" \
     --output target/nano-post-tc146-audit
   ```
   Use `--fetch` only if explicitly needed and permitted; preserve pins.
   A successful audit exit reports diagnostics, not linked libraries.
   The actual next regex blocker is `stdcountof.h` at `lib/regex_internal.h:31`.
   The next line includes `stdint.h`; do not advance that blocker without
   another source-derived audit.

Keep TC146 in one feature PR; do not reopen TC145 or mix signal/events,
generated gettext/libiconv configuration, aggregate calls, pointer arithmetic,
realloc or interactive terminal work into this arithmetic scope. The
finished functional acceptance record will be distinct from this contract.
