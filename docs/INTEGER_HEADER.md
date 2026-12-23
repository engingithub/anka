# TC152 — truthful C23 integer header contracts

2026-12-23. Formal checkpoint based on merged main
`10fc2d49808b5d142134bf22d43bb9dcfabef5ef` (TC151). The
[post-TC151 native dependency audit](POST_TC151_DEPENDENCY_AUDIT.md)
reaches `lib/regex_internal.h:32: #include <stdint.h>` in the actual
selected GNU regex translation unit. Gettext printf-support candidates
also reach this header. At that checkpoint no target stdint.h existed. This was the next
small compiler/library interface, not an invitation to replace the ABI.

The selected surface follows the C23 integer header model (see
[WG14 N3096, sections 7.22.1–7.22.5](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3096.pdf)).
It refines the accepted TC137 integer profile, TH141 target facts, TC146
checked arithmetic, TC151 resource accounting and the existing CF119
protected-pointer authority rules. The scope is stdint.h, including its
canonical shared maximum-width aliases with inttypes.h; it does not
claim a complete inttypes.h formatting/scanning library or complete
C23 conformance.

## 1. Selected aliases — preserve the target ABI

All rows give the signed/unsigned pair. Exact-width availability means
an actual padding-free representation, not a typedef to a wider object.
Least means the smallest available storage width that covers the requested
integer width; the choice within a tied width retains the canonical rank.
Fast is the selected register-sized pair, not a measured performance claim.

| N | Exact intN_t / uintN_t | Least int_leastN_t / uint_leastN_t | Fast int_fastN_t / uint_fastN_t |
|---|---|---|---|
| 8 | signed / unsigned char | signed / unsigned char | int / unsigned int (64 bits) |
| 16 | short / unsigned short | short / unsigned short | int / unsigned int (64 bits) |
| 32 | **Not exported** | int / unsigned int (64 bits) | int / unsigned int (64 bits) |
| 64 | long / unsigned long | long / unsigned long | int / unsigned int (64 bits) |

Plain char is distinct from either signed or unsigned char; int, long
and long long remain distinct ranks even though all three occupy eight
bytes. Unsupported exact-width names (including 32) and their associated
limit/width macros are absent. No new extended or bit-precise integer
representation is introduced in TC152. A future representation change
would require a separate ABI decision and complete producer/consumer audits.

`intmax_t` and `uintmax_t` retain the existing TC145 canonical
`long` / `unsigned long` aliases, respectively. `size_t` is unsigned long;
`ptrdiff_t` is long; `sig_atomic_t`, `wchar_t` and `wint_t` are int in the
current headers. Repeated includes and cross-module declarations refer
to the same canonical types, not just the same byte size. The formal
checked-add projection uses the existing TC146 implementation: e.g.
uint8_t destination wraps and reports overflow for 255+1, while
uint_least32_t can represent 2^32 on this profile without overflow.

## 2. Limits, widths and constants

Each provided alias has truthful width/max and, for signed aliases, min
macros. Other integer-type macros use the existing canonical providers
(SIZE, PTRDIFF, SIG_ATOMIC, WCHAR, WINT). The limit expressions use the
promoted type of their underlying integer type, retaining the TC137
sign-extended word for signed minima. Width macros are selected int
constant expressions and all required macros are usable by PP136 in #if.

Examples:

| Macro | Value | C expression type |
|---|---:|---|
| INT8_MIN | -128 | int |
| UINT8_MAX | 255 | int |
| INT16_MAX | 32767 | int |
| INT_LEAST32_MAX | 9223372036854775807 | int |
| UINT_LEAST32_MAX | 18446744073709551615 | unsigned int |
| INT_LEAST32_WIDTH | 64 | int |
| UINT_FAST8_WIDTH | 64 | int |
| INT64_MIN | -9223372036854775808 | long |
| UINT64_MAX | 18446744073709551615 | unsigned long |
| SIZE_MAX | 18446744073709551615 | unsigned long |

INT32_MIN, INT32_MAX, UINT32_MAX and exact-width INT32_WIDTH /
UINT32_WIDTH are absent. INT32_C and UINT32_C are nevertheless supplied:
the constant macros refer to the corresponding **least-width** types.
INT8_C/UINT8_C and INT16_C/UINT16_C produce promoted int, including
unsigned values through 255/65535. INT32_C produces int, UINT32_C produces
unsigned int; INT64_C/UINT64_C and INTMAX_C/UINTMAX_C produce long /
unsigned long. This does not add suffixes to unexpanded expressions or
permit out-of-range constants.

Each macro argument is a single, complete unsuffixed integer constant
token, checked by the TC137 lexer before applying the selected limit.
Decimal, octal, hexadecimal and C23 binary token forms are handled by
the existing lexer. Invalid, multi-token, suffixed, negative expression,
overflowing or out-of-range input is refused. The valid result is an
integer constant expression of the promoted corresponding type, with
the same mathematical value. In #if, signed/unsigned values use PP136's
maximum-width signed/unsigned evaluation model; the C expression's
actual rank is not changed. Implementation must exercise actual macro
expansion and suffix spelling in PP136 as well as both compiler paths;
the Kleis contract is not evidence that those header tokens already exist.

## 3. Protected pointers and the pinned regex source

TH141 deliberately omits intptr_t and uintptr_t. Protected pointers are
sixteen bytes with live authority, not integers. Do not define their
typedefs, limits or width macros. Null-pointer constant handling remains
the existing TC137 contract.

The pinned regex source actually uses an integer as the callback cookie
(`lib/regcomp.c:2614–2615`, converts back at physical line 3742;
the earlier audit prose used splitlines numbering, which also counted
form feeds). This source-level port requirement is beyond the current
first preprocessing failure; the whole regex unit has not yet compiled.

A future port replaces the index-as-pointer transport with a protected
pointer to a typed scalar context, or a precisely checked typed callback.
The formal model selects the scalar context approach: upstream Idx is
regoff_t (selected int or long, both signed 64 bits). Preserve the exact
index, callback signature and synchronous tree traversal. Admit only a
genuine current protected pointer to the expected object and generation,
with the exact allowed offset, readable extent, canonical type, alignment,
current call and checked typed-load evidence. A numeric zero index is
represented as data, not a null pointer. Reject stale leases, mismatched
rank, forged bytes and non-readable/short pointers. Do not permit cookie
escape, integer round trips or fabricated pointer authority. The callback
sets opt_subexp only for the matching subexpression and never clears its
previous value. Rejection has no flag mutation. A concrete upstream patch
and callback/lifetime acceptance remain separate work.

## 4. Gettext 32-bit wire format

`gettext-runtime/intl/gmo.h:55–66` expects one of unsigned int, short or long
to be exactly 32 bits. None of the current Anka types does so. This is a
source-derived future catalog-port issue, not the measured first error of
loadmsgcat.c (which currently stops earlier at assert.h).

The portable alternative modeled here is to read/write exactly four
octets in the specified little- or big-endian order into an existing
unsigned scalar. Byte order must be selected from the checked file format;
the scalar carrying the decoded field is unsigned int (64 bits), not an
invented uint32_t. Range-check every octet and the four-byte authorized
span before decoding. Encoding requires 0 through 2^32−1, checks the
whole writable span before returning the four bytes, and refuses out-of-range
values without narrowing. No pointer cast or wider in-memory struct may
be substituted for the file geometry. The model returns a complete byte
tuple or refusal; an eventual writer must stage the entire tuple before
mutation and validate the actual object lifetime/bounds using existing file
and Fabric contracts. Actual MO layout, offset/count validation, catalog
hashing/lookup, full gettext integration and source adaptation are separate.

## 5. Target configuration and resources

The target header must be owned/authorized by the selected profile and
match its independently checked identity, canonical aliases, limits,
constants, PP semantics, optional-name omissions and repeated-include/
cross-header consistency. Host headers and host configure facts cannot
provide these claims. TH141 unknown, absent and present observations
remain distinct: HAVE_STDINT_H can be defined to 1 only for checked current
target header evidence. Do not advertise the C23 header version macro
202311L before separate complete-header review. This formal-only checkpoint
does not change target-headers.json, dependency generation or feature flags.

Type widths and four-byte wire geometry are representation invariants,
not configurable budgets. Compiler work, scratch and descriptor slots
reuse TC151 checked reservations; accepted work remains charged on a
failed transient allocation. Refusal cannot publish. Publication checks
counters against the actual selected producer profile, exact consumer
profile equality and separate validation. No fixed production limits are
introduced or raised. Source inventory uses the existing configurable
regex audit policy, archive length and SHA pins, expansion/member
limits without extraction. The gate uses KLEIS_BIN, KLEIS_ROOT and
KLEIS_TIMEOUT_SECS; the default per-theory deadline is 900s.

## 6. Verification scope and implementation

Six paired families (220 types, 161 limits, 122 constants, 31 configuration,
96 portability, 22 resources) passed **652 positive and 652 explicitly
disproved hostile witnesses**, together with ten Python checks.
[Verification log](INTEGER_HEADER_KLEIS.log) and
[verification record](INTEGER_HEADER_VERIFICATION.json) retain actual evidence.


All four selected predecessor gates also passed on the same binary and
verified prelude ([log](INTEGER_HEADER_PREDECESSOR_KLEIS.log)):

| Gate | Positive | Explicitly disproved |
|---|---:|---:|
| TH141 | 235 | 235 |
| TC151 | 188 | 188 |
| TC146 | 342 | 342 |
| TC137 | 338 | 338 |

The corrected precision reproducer passed two positives and rejected both
opposites ([log](INTEGER_HEADER_PRECISION.log)). The final gate included
all witnesses after a sharing-preserving let-bound lexer rewrite and
selection of the verified stdlib prelude. Initial incomplete attempts
were not counted as evidence.

The developer laptop independently confirmed all 652 positive and 652 hostile witnesses and ten supporting checks ([laptop log](INTEGER_HEADER_LAPTOP_KLEIS.log)).

The families specify selected model contracts. Generated positive and exact
negation witnesses must pass/disprove independently; unknown, parse
failures, missing results, duplicate witnesses and timeouts fail closed.
No axioms or assumed assertions. Validator observations, pointer identity,
typed load evidence and checked resource snapshots in these bounded
models are trusted inputs from actual validators, not user-supplied
authority or proofs of the implementation. Exact predecessor hashes are
in [INTEGER_HEADER_PREDECESSORS.json](INTEGER_HEADER_PREDECESSORS.json).

The [source inventory](INTEGER_HEADER_SOURCE_INVENTORY.json) is a lexical
scan of selected pinned nano/gettext/libiconv members, not a claim about
active preprocessor branches. All three archives are length/SHA verified
before scanning. For repetition, set ARCHIVES to your pinned distfiles and create target:

```bash
mkdir -p target
python3 scripts/audit-anka110-integer-header-sources.py \
  --nano-archive "$ARCHIVES/nano-9.3.tar.xz" \
  --gettext-archive "$ARCHIVES/gettext-1.0.tar.xz" \
  --libiconv-archive "$ARCHIVES/libiconv-1.19.1.tar.gz" \
  --output target/integer-header-source-inventory.json
bash scripts/check-anka110-integer-header.sh
```

The [runtime implementation](INTEGER_HEADER_RUNTIME.md) now supplies target
stdint.h, shared inttypes.h aliases, generated header facts and checked
constant-token expansion through the shared PP136 path. Both native AnkaCC
compiler paths pass the selected tests. The separate
[developer laptop acceptance](INTEGER_HEADER_ACCEPTANCE.md) confirms
the exact compiler fixed point, protected guest execution and full ordinary
Rust regression. The
[new pinned audit](INTEGER_HEADER_DEPENDENCY_AUDIT.md) advances past the
original header. Regex typed callback and gettext wire/source adaptations,
complete generated dependency configuration, curses and interactive nano
remain separate. No remote Rust compile/test.
