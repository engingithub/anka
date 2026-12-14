# TC134: C literal and byte-library semantic contracts

2026-12-09 (America/Chicago). This completes the formal specification stage of the
[named strings scope](STRINGS.md), within the same strings PR. The new models
cover literal decoding/lowering and 28 named byte-string/memory functions.
They specify required behavior; they do not establish that either guest compiler
or a library implementation already implements that behavior.

The foundation packet passed on the developer's laptop: 46 representation and
67 lifetime witnesses, all 113 hostile disproofs, 45 runner tests and six inventory
tests. This packet adds ten independently checked positive/hostile pairs. See
[acceptance](ACCEPTANCE.md#string-semantics) for delivery versus laptop evidence.

## Literal decoding and lowering

The profile uses ordinary, unprefixed C literals with UTF-8 source/execution text.
It preserves Phase 7's separate length-header text representation. C pointers
address the payload and cannot accidentally expose that historical header.

| Rule | Contract |
|---|---|
| Simple escapes | Decode `\'`, `\"`, `\?`, `\\`, `\a`, `\b`, `\f`, `\n`, `\r`, `\t`, `\v` to their exact bytes. |
| Octal | Consume one to three octal digits; reject a value above 255. A non-octal lookahead is reprocessed, not lost. |
| Hexadecimal | `\x` requires at least one hex digit and consumes greedily. Reject overflow above 255. `"\x41" "f"` yields `Af`; `"\x41f"` overflows. Leading zeros do not exhaust an artificial digit counter. |
| Universal names | `\u` consumes exactly four hex digits and `\U` exactly eight. Check the selected C UCN restrictions and Unicode scalar range, then emit one to four UTF-8 bytes. |
| Source validity | Validate raw UTF-8 before escape decoding. Reject overlong encodings, isolated continuations, surrogates, out-of-range values and incomplete sequences. |
| Arbitrary output bytes | A numeric escape such as `\xFF` may produce a byte that is not valid UTF-8. Do not run the raw-source validator over decoded C byte data. |
| Lexical errors | Reject unknown escapes, missing digits, raw newline/NUL, incomplete UCNs and EOF before the closing quote. A physical backslash-newline splice precedes decoding; it differs from `\n`. |
| Adjacent literals | Concatenate decoded payloads, retaining embedded zeros; append one final zero. Repeated application handles a sequence of adjacent tokens. |
| Array initialization | Infer payload-plus-one for an unspecified bound; reject insufficient capacity; exact-fit arrays omit the implicit zero; larger arrays zero-fill their remainder. Bytes outside the array remain unchanged. |
| Expression context | Ordinary expression use decays to a character pointer. `sizeof`, address-of and array initialization suppress decay. `sizeof` includes the final zero; pointer-to-array stepping uses the entire array extent. |
| Protected lowering | Both Stage-3 and ABI-2 require checked object-relative relocation, current owner/lifetime, read-only sealed backing and a view narrowed to the particular literal. Code/literal overlap is refused. |
| Publication | Syntax, decoding, types, relocation, capacity and sealing all pass before publication, including syntax in a short-circuited operand. |

The UCN subset rejects values below U+00A0 except `$`, `@` and the grave accent,
surrogates and values above U+10FFFF. Wide and `u8` prefixed literal types are
explicitly outside this ordinary-literal profile and must receive a diagnostic.
This is a declared profile, not a claim to complete every C23 literal form.
Preprocessor token formation and the actual generated machine code remain
implementation/refinement work.

## Function coverage ledger

The byte observer `SBBytes` has two forms: `SBWord` is an eight-byte fixture for
readable examples; `SBStore` is an arbitrary-extent immutable observation. The
library is **not limited to eight bytes**. Universal pointwise relations describe
all bytes in an admitted extent. Counts use the existing ceiling `INT64_MAX`;
this model does not choose a future `size_t` ABI.

| Functions | Content contract | Admission / returned result |
|---|---|---|
| `strlen`, `strnlen` | `sb_length`, `sb_bounded_length`, `ss_scan` | `sg_length_ready`; first zero or bound, no speculative read after termination |
| `strcmp`, `strncmp` | `ss_compare` | `sg_compare_ready`; first mismatch/zero/bound and unsigned-byte ordering |
| `strcasecmp`, `strncasecmp` | `ss_case_compare` | Same binding, explicitly C/POSIX locale only |
| `memcmp` | `ss_memcmp` | `sg_memcmp_ready`; exactly the admitted byte arrays, including bytes after NUL |
| `memchr` | `sx_memchr` | `sg_find_result`; first match or null, no read after an early match |
| `strchr`, `strrchr` | `sx_strchr`, `sx_strrchr` | `sg_find_result`; first/last occurrence, including the terminating zero |
| `strstr`, `strcasestr` | `sx_substring` | `sg_substring_result`; first match; empty needle returns the original view with no haystack read |
| `strspn`, `strcspn` | `sx_span` | `sg_span_ready`; maximal accepted/rejected prefix |
| `strpbrk` | `sx_pbrk` | `sg_pbrk_result`; first matching set member or null |
| `strcpy`, `strncpy` | `sy_strcpy`, `sy_strncpy` | `sg_copy_result`; exact destination return, zero padding/nontermination for `strncpy` |
| `strcat`, `strncat` | `sy_strcat`, `sy_strncat` | `sg_copy_result`; preserve old prefix, include the new terminator, require read and write rights on the destination |
| `memcpy`, `memmove` | `sm_copy`, `sm_prefix`, `sm_step_safe` | `sg_memory_result`; exact pre-state byte effect and original destination return |
| `memset`, `memset_explicit` | `sm_set`, `sm_explicit_complete` | `sg_set_result`; byte conversion, exact effect, actual ordered writes for explicit erasure |
| `memccpy` | `sy_memccpy` | `sg_memccpy_result`; copy through delimiter, return just after it, or null if absent |
| `strtok`, `strtok_r` | `tk_token`, `tk_effect`, `tk_resume`, `tk_update` | `sg_token_result`; authenticated state, exact delimiter mutation and original-source token view |
| `strdup`, `strndup` | `sd_bytes`, `sd_result`, `sd_refund` | `sg_duplicate_result`; fresh mutable owned allocation, checked source, terminator, charge and cleanup |

Comparison results are normalized to -1/0/+1; C requires the corresponding sign,
not a particular magnitude. `strncpy` does not append a zero when the count stops
first. `strncat` reserves an extra terminating byte beyond its copied count.
`memccpy` can return a valid one-past pointer, which still cannot be dereferenced.

The span/set contracts use validated complete strings; they do not promise an
optimized early-read schedule. Search contracts that admit an early result state
their exact read horizon. Case-insensitive routines reject a request for a locale
outside the specified C/POSIX profile. Unicode case mapping, collation, display
width, wide/multibyte services, error messages and formatted I/O remain visible
dependencies in the [nano inventory](NANO_STRING_INVENTORY.md). They must not be
silently replaced by ASCII-only behavior in final nano acceptance.

## `memmove`, overlap and protection

`memmove` copies plain bytes between existing objects/views. It does not relocate
a memory object, update placement or transfer authority. For aliases, source and
destination observations describe the same pre-operation backing. The result is
as if the original source bytes were copied through a temporary buffer; this is
a mathematical specification, not a requirement to allocate such a buffer.

For overlapping views of the same object incarnation, copy backwards when the
destination begins after the source and forwards otherwise. The scalar direction
laws cover arbitrary checked 64-bit ranges and establish that completed writes
cannot overwrite the next unread source byte. Disjoint backing has no aliasing
order requirement. `memcpy` and the non-overlap string-copy operations reject
overlap. Equality of integer address-looking values cannot establish aliasing:
use authenticated object/generation identity and checked offsets. Different
authority views of the same backing can still alias.

Both accessed spans must exclude protected pointer cells, including partial
overlap and stale metadata. Read and write grants are separate. A write-only
plain destination is sufficient for `memcpy`/`memset`; concatenation also reads
the destination's old string. Typed pointer-bearing object copy remains CF119
work, not an extension of these byte operations.

Entry validation checks the required spans before mutation. Each architectural
read/write revalidates current authority, metadata and custody. `sm_prefix`
records completed forward prefixes or backward suffixes if a later access faults;
there is no whole-call rollback promise. It takes the original admission facts,
while `sg_next_byte` takes fresh facts. Shared mutation still requires the
existing synchronization/custody mechanism; a C data race gains no guarantee.

## Returned pointers, tokenizer state and owned copies

Search and token results derive from the original view with the same object,
generation, process/context, bounds and read-only state. Offsets are semantic
indexes, never integer-encoded pointers. Every later dereference checks current
lifetime and rights again. Returning a pointer does not extend its lifetime.

Tokenizer state contains an authenticated source view, cursor and owning
process/context/slot. The implicit `strtok` slot is per execution context;
`strtok_r` uses separately authorized caller state. Delimiters may change between
calls. Leading/repeated separators do not create empty tokens. Only the separator
ending the token is replaced with zero. Protected typed storage carries the
saved cursor. An exhausted authenticated state repeatedly returns null without
touching the old source and cannot revive a cursor. A new input starts new state.

Owned duplicates instead publish a fresh, independently owned mutable view.
The selected allocation size is the copied length plus one. Allocation failure
returns null, while invalid source/authority/content evidence faults. A failed
private allocation can be refunded only after retirement and quiescence; a live
or already published allocation cannot be reclaimed through that failure path.

## Unicode boundary

Byte routines preserve bytes. For UTF-8 `İzmir`, `strlen` is six, not five.
Copying a complete valid sequence preserves its encoding; arbitrary byte slicing
can split a character. The editor's upstream multibyte helpers choose text
boundaries. `sx_utf8_boundary` is meaningful only after independent UTF-8
validation; it is not a validator, grapheme segmenter or display-width function.
No CPU string instruction supplies those higher-level text semantics.

## Proof partitioning and evidence

| Pair after `anka110_strings_` | Positive / explicitly disproved hostile |
|---|---:|
| `representation` (foundation) | 46 / 46 |
| `lifetime` (foundation) | 67 / 67 |
| `literals` | 116 / 116 |
| `lowering` | 39 / 39 |
| `scanning` | 34 / 34 |
| `search` | 37 / 37 |
| `memory` | 46 / 46 |
| `copy` | 26 / 26 |
| `tokenize` | 28 / 28 |
| `duplicate` | 23 / 23 |
| `returns` | 18 / 18 |
| `calls` | 56 / 56 |
| **Combined** | **536 / 536** |

Each family has a `_core.kleis`, positive file and `_false_witnesses.kleis`.
`anka110_strings_bytes_core.kleis` supplies shared observations. No axioms were
added. Authenticity, current permissions, whole-span plainness, stable byte
observations and custody are trusted inputs that the implementation must obtain
from the existing protected machinery; they are not booleans supplied by guests.
The `calls` family binds exact read/write counts to the same function-specific
content witnesses so a forged shorter length cannot shrink admission.

The positive files include concrete boundary fixtures and universal laws. Hostile
files negate those claims, except that the length-uniqueness hostile explicitly
claims two different lengths for one embedded-NUL fixture. The universal positive
uniqueness theorem remains checked. Every hostile must be explicitly disproved
by Z3; a native evaluator error is not evidence. Unknown, timeout, import failure,
missing witnesses and partial positive success fail the gate.

The timeout is 180 seconds per whole `kleis test` process. Nested UTF-8 transition
expressions exceeded this limit during development. Exact per-byte transition
checks avoid repeated nested state expansion and retain the same source cases.
The developer subsequently reported an independent Kleis investigation: repeated
unevaluated argument substitution and translation cause approximately 18-fold
expansion per nested transition, before the final Z3 check. Sequential symbolic
`let` bindings preserved sharing and completed the six-byte proof in 0.13 seconds.
This diagnoses translation scalability in that case, not incorrect logical
results. A general Kleis fix must preserve binding, scope and symbolic semantics;
it is separate work. No timeout was raised to obtain an Anka pass.

```bash
bash scripts/check-anka110-strings.sh
```

This runs 48 gate-runner tests, six inventory tests and all 12 real Kleis pairs.
`--only-string-semantics` selects only the ten new pairs; `--only-strings` adds
the two foundation pairs. Both selectors are exclusive; the default sweep
registers each actual pair once. The older foundation-only wrapper remains valid.
No Rust builds/tests are run by this formal wrapper.

Both guest compiler paths and the library subsequently implemented this scope
in the same PR. Retained regressions, fixed points, protected guests and the
full laptop suite passed; TC134 merged through PR #80. See
[runtime acceptance](STRINGS_RUNTIME.md). Those execution results are separate
from the formal checks here; neither establishes full nano compilation.

## References

- [WG14 N3096](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3096.pdf):
  literal/escape rules and the C23 draft string-library specification.
- [WG14 N1570](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf):
  character-array initialization and established byte-string contracts.
- [Existing implementation and Apple/CPU review](STRINGS_CPU_REVIEW.md):
  retained evidence and the hardware boundary.

Developer laptop confirmation: all 48 runner tests, six inventory tests, 536
positive witnesses and 536 explicit hostile disproofs passed before implementation.
