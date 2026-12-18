# TC142: unions and character classification / locale

Implementation update, 2026-12-17. The compiler, fabric, library and configuration
changes now accompany this contract. [Runtime scope and acceptance commands](UNIONS_LOCALE_RUNTIME.md)
separate the passing native checks from pending Rust and guest execution.
The preceding checked-addressing integration is merged and its ordinary regression
passed 2,476 tests with zero failures and 42 ignored.

**Previously verified formal contract: 311 positive witnesses, 311 explicit hostile disproofs, 89 gate checks
and 9 fixture/runner checks.** No Rust build or test was run here.

Run `bash scripts/check-anka110-unions-locale.sh`. Ten positive/hostile pairs
cover layout, protected member access, copying/publication, byte classes, locale
selection, multibyte state, wide characters, Unicode table geometry and resources.
[Verification](UNIONS_LOCALE_VERIFICATION.json) pins the tool and exact files;
[gate output](UNIONS_LOCALE_KLEIS.log) records the results. Unknown results,
missing witnesses, parse/import failures and timeouts remain failures.

| Theory suffix | Positive / hostile |
|---|---:|
| `union_layout` | 25 / 25 |
| `union_access` | 28 / 28 |
| `union_copy` | 25 / 25 |
| `character_classes` | 69 / 69 |
| `locale_selection` | 29 / 29 |
| `multibyte_state` | 42 / 42 |
| `wide_character` | 32 / 32 |
| `union_locale_resources` | 21 / 21 |
| `unicode_tables` | 16 / 16 |
| `locale_handles` | 24 / 24 |

## Evidence and scope

The [36-file inventory](UNIONS_LOCALE_SOURCE_INVENTORY.json) verifies the already
pinned nano 9.3, gettext 1.0 and libiconv 1.19.1 archives. It records source hashes,
lexical occurrences and Unicode table dimensions. It does not rerun the library
build or claim that inactive conditional branches are active dependencies.
The [preceding compiler audit](DEPENDENCY_HEADERS_AUDIT.md) recorded the union,
ctype and locale blockers that motivated this work. The
[TC142 audit](UNIONS_LOCALE_DEPENDENCY_AUDIT.md) supersedes those first-blocker
results: the ported Unicode units compile, regex reaches `stdio.h`, and nano
continues to reach `signal.h`.

| Source | Requirement addressed |
|---|---|
| gettext `intl/plural-exp.h:64` | Union of an unsigned number and an array of three expression pointers |
| gettext `intl/plural.c:512` | `union yyalloc` alignment and parser-stack storage; later stack relocation must preserve protected values |
| nano `lib/regex_internal.h:354,711` | Anonymous union types with named `opr` members, containing bytes, indices and pointers |
| nano `src/chars.c` | Byte and wide classes, `towlower`, UTF-8 decoding, `wcwidth` |
| nano `src/nano.c` | `setlocale`, `nl_langinfo(CODESET)` and byte case conversion |
| nano bundled `unictype`, `unicase`, `uniwidth` | Unicode **17.0.0**, identified by the existing archive and individual file hashes |
| libiconv `include/iconv.h.in` | `wchar_t`, `mbstate_t`, `iconv_allocation_t` and callback-bearing declarations |

No new upstream version or fabricated gnulib commit is introduced. The typed-table adaptation is now Anka port revision 1, with upstream and
generated hashes, generator identity and native AnkaCC build evidence.
Upstream archives remain unchanged; the port is explicitly identified.

## Union contract

A union shares storage across alternatives. Each member begins at offset zero;
the union size is the largest member size rounded up to the largest alignment.
Its arrays use that padded stride. Member views retain the individual member's
extent. Nested structures, arrays, forward pointers, named unions and anonymous
union types with named objects/members reuse TC135/TC139 declarations. Empty,
incomplete by-value, recursive by-value and overflowing layouts are refused.
Bitfields, flexible members and promoted anonymous members remain separate gaps.

The compiler derives active-member shadow information; a guest-written tag beside
the union is ordinary data. Default/static zero initialization selects the first
member. Explicit designators select exactly one validated alternative. Its pointer
leaves become typed nulls or checked relocations, never untyped zero-filled grants.
Automatic storage without initialization remains indeterminate.

Typed access accepts the active alternative. A compatible common initial sequence
of structure alternatives may be inspected when the complete union declaration is
visible. The prefix fold compares canonical field types, alignment and offset and
stops at the first mismatch. A pointer in this prefix still requires an actual
protected cell. Matching byte offsets or equal `sizeof` alone do not authorize it.

Plain integer representation punning is admitted over initialized, nonpadding,
plain bytes with a valid target representation. It cannot reinterpret pointer
cells as integers, or scalars as pointers. Reading unwritten tail bytes or a pointer
through an inactive incompatible member is refused. These are explicit protection
refinements; ordinary upstream union syntax is not itself a security violation.
The pointwise model covers each validated leaf; it is not a complete C parser or
a byte-by-byte proof of every integer representation.

Switching alternatives clears all obsolete overlapping pointer metadata, including
inactive tails beyond a smaller new member. Any ordinary write invalidates each
overlapping protected cell. A typed write establishes only the new member's
validated leaves. Previously captured pointers keep their original pointee
identity, generation, bounds and rights; overwriting their union container does
not revoke the pointee. Pointers *to* a union member recheck the active view and
backing lifetime on use. Freed, escaped-local and revoked targets stay invalid.

Compatible union assignment copies the active shape and its initialized semantic
leaves, preserving pointer provenance without cloning ownership. Exact
self-assignment is permitted; partial overlap is refused. Preflight all leaves,
shadow changes, staging and resources before commit. Denial leaves the destination
unchanged. The model requires stable source custody, destination serialization and
current authority; it does not make a C union assignment a concurrent atomic type.
Generic `memcpy`/`memmove` are not a pointer-authority transport.

Public type identity includes struct-versus-union kind, member order/name/type,
alignment, alternatives and pointer maps. Reuse the recursive public-type validator;
allocate a new format/feature version when the representation changes. The producer,
AOM parser, capture, guest linker, loader and receipt must agree exactly. Static
images carry initialization/relocation recipes, never serialized live pointers.
Aggregate-by-value calls and function pointers remain their own ABI work.

## Character and locale contract

All twelve `ctype.h` classes and `tolower`/`toupper` have exact C/POSIX ASCII
semantics. The proof checks every byte through four independent 64-bit membership
masks per class, plus EOF and invalid-input cases. The valid input domain is
unsigned-byte values or EOF=-1. Other values are rejected before table lookup.
EOF is never an array index. Successful calls preserve errno; macro forms must
evaluate their argument once and retain callable function definitions.

`C.UTF-8` uses the same byte classes: an individual high UTF-8 byte is not a
Unicode letter. Wide functions operate on decoded scalars. `iswdigit` and
`iswxdigit` retain the standard ASCII digit/hex sets; they are not general Unicode
numeric-property queries. Other wide properties use the exact pinned bundled
Unicode tables. Case conversion is the one-character simple mapping, distinct
from full case folding, normalization or language-specific multi-character rules.

The selected initial profiles are `C`, its alias `POSIX`, and `C.UTF-8`. Startup
is `C`. The UTF-8 profile uses Unicode character handling and C conventions for
the other categories; it does not claim Turkish or other national tailoring.
`setlocale(..., "")` consults only explicitly supplied instance configuration.
It never reads the host's locale, environment, filesystem or dynamic libraries.
Unknown names are refused. A later locale provider requires a separately pinned,
verified descriptor and conformance evidence before it can be advertised.

The selection has six category slots: CTYPE, COLLATE, NUMERIC, MONETARY, TIME,
and the POSIX MESSAGES extension. A CTYPE change preserves other categories.
LC_ALL commits a complete selection atomically; a missing profile, stale owner or
epoch, unavailable data or resource denial preserves the whole old selection.
Queries do not change it. Saved mixed-category names must round-trip to the exact
selection, using a bounded canonical encoding, not sequential visible commits.

Each call pins an immutable descriptor. Concurrent selection cannot splice old
and new tables into one operation. Retain and charge old data while calls use it.
`setlocale`, `localeconv` and `nl_langinfo` return protected read-only views owned
by the instance and invalidated at the documented query/selection epoch. A caller
can copy text before a change. Another instance's views never become authority.
The C lconv profile uses decimal '.', empty grouping/currency strings and
CHAR_MAX for unavailable monetary numeric values; its pointer fields use TC135.

`wctype`/`wctrans` return protected opaque descriptor pointers, typed null for
unknown names. Use checks the descriptor kind/name, locale identity, generation,
owner and current read authority. Descriptors are data, not function pointers.
Repeated queries reuse immutable entries under an explicit descriptor budget.

The pinned gettext portability sources also mention POSIX `locale_t` operations.
Their formal handle contract covers `newlocale`, `duplocale`, `uselocale` and
`freelocale`: protected owner/generation identity, six validated category mask bits
(including zero), independent duplicate identity, per-execution-context selection,
and refusal to destroy a bound or pinned descriptor. Successful `newlocale`
consumes/replaces an ordinary base; failure preserves it. A null base starts from
the C selection. `LC_GLOBAL_LOCALE` must be a typed library marker, never an
integer -1 cast into a pointer. Duplicating it snapshots the instance's current
global selection. Namespace/selection strings, `_l` variants and generated feature
macros must be wired to these same validated descriptors before being advertised.
National locales, catalog installation, collation algorithms, timezone data and
full gettext/libiconv service support are still required work. **Do not disable
nano UTF-8 or NLS to obtain a passing build.**

## Wide ABI and incremental conversion

The [machine-readable contract](../config/unions-locale-contract.json) is formal
configuration, not a runtime configuration file. With TC137's existing integer
model, choose signed `int` (64 bits, alignment 8) for `wchar_t` and `wint_t`,
WEOF=-1, and unsigned `int` for the char32 carrier. Valid Unicode scalars remain
0..0x10FFFF excluding surrogates. Storage width is not a Unicode range or a new
CPU arithmetic instruction. No host `sizeof(wchar_t)` is copied into the ABI.

Select a 64-byte, 8-aligned, pointer-free mbstate representation: four 64-bit words
for format, scalar prefix, remaining count and next-byte bounds; four more for
the immutable 256-bit LC_CTYPE profile identity. All-zero means initial. Partial
format 1 is range-validated before use. A copied state contains data, not authority.
On completion the ABI encoding resets to zero. Malformed sequences return -1 /
EILSEQ without publishing a character; the implementation profile resets the
state to zero on this error. The semantic decoder's bad marker is internal and
must not be published as a reusable partial ABI state.

The Kleis decoder reuses TC134 UTF-8 validation and adds scalar accumulation,
reachable-prefix validation and a bounded per-call transition. It rejects
surrogates, overlong forms, obsolete leads and values above U+10FFFF. Incomplete
input preserves the validated prefix and returns `(size_t)-2`. A resumed call
returns bytes consumed **in that call**. NUL returns zero. With n=0 no byte is
read; after a complete character no following byte is consumed. Unauthorized
input access remains a protection failure. Null `s` follows the standard reset
call semantics; implicit state for `ps==NULL` is private per execution context,
charged and never shared across independent processes.

`wcrtomb` uses the existing TC134 UTF-8 packer, checks scalar validity and the
whole destination extent before writing. C accepts ASCII only; UTF-8 needs at
most four bytes. MB_LEN_MAX=4 and MB_CUR_MAX=1 or 4 are codec facts, not buffer
budgets. Cross-LC_CTYPE partial state is rejected rather than resumed under a
new encoding. `mbsinit` accepts null or the canonical initial representation.

Width is separately bound to a pinned table and width policy: NUL=0, nonprintable
or invalid=-1, otherwise 0/1/2 columns. Use the bundled width tables and the
UTF-8 narrow-ambiguous policy. A multibyte length is never a column count.
Grapheme clusters, emoji sequences and terminal rendering are distinct follow-on
work; the scalar width contract does not claim their display is solved.

## Concrete resource and port traps

`lib/unicase/tolower.h` declares `level3[37 << 7]`: **4,736 integers / 37,888
Anka bytes**. TC142 replaces the previous 12-bit count with a 30-bit count in
canonical array descriptors. Arrays no longer overlap expression identity bits.
`config/structures.conf` selects 65,536 elements; both compilers and runtime
validation accept a selected count up to 1,073,741,823. This is an encoding
ceiling, not an allocation promise. The object-size arithmetic guard now derives
from the selected count, so widening that count cannot silently overflow a
layout product or a following offset addition. Public type version 4 and static
manifest version 5 migrate producers and consumers together.

`lib/unictype/bitmap.h` uses 32 data bits per bitmap word. Its shift-by-five and
mask-31 are table format, while Anka's unsigned int storage is eight bytes.
Do not replace these constants with a guessed native bit width or allocate a
host-sized buffer. The formal table laws distinguish data geometry, target storage,
selected limits and representable counts. The old whole-struct pointer casts
must become typed component-array accesses or validated views; no raw-pointer
exception is justified. Preserve the source/generator/Unicode/ABI/output identities
and compare generated results before making a target header available.

The existing source/output/workspace limits remain authoritative. Extend selected
policy for union members/bytes/shadow records, locale tables, descriptors, query
strings, live/retained/staged bytes and work. The account model includes retained
snapshots and concurrent staging; it checks subtraction before addition and keeps
denials unchanged. Cleanup consumes owner-ledger tickets exactly once. Format
widths, 32 bitmap payload bits, 256-bit identities and four-byte UTF-8 are distinct
from configurable admission. The array default is raised explicitly for the measured Unicode tables;
other selected policies are never silently clamped. `config/locale.conf` supplies
locale admission/work/cleanup budgets and is bound into publication evidence.

`iconv_allocation_t` has 28 protected pointer elements plus optional mbstate_t.
Recompute actual target layout and private conversion-structure fit. This contract
provides the state direction; **USE_MBSTATE_T and generated iconv.h stay unresolved
until the real target layout and implementation pass**. Callback and wide-literal
compiler gaps also remain. Header presence alone cannot certify library support.

## Proof boundary and implementation validation

Theories remain definitions and paired witnesses, with no new axioms. Unicode
observations in the model do not prove the complete tables or the implementation.
The native library check now compares all 13 bitmap tables over every Unicode
scalar with the pinned upstream 32-bit lookup. The Anka port uses typed component
access and 64-bit integer storage. This check is distinct from protected execution.

[Source cases](UNIONS_LOCALE_SOURCE_CASES.json) drive the compiler obligations.
The implementation includes 32 native-emitted execution cases, static alias
recipes and fresh-instance isolation checks. These fixtures compile and link;
their Rust protected-machine execution remains pending. The guest suite rebuilds
all library modules through both real guest compiler paths after the exact
fixed-point witness. [Runtime documentation](UNIONS_LOCALE_RUNTIME.md) lists the
focused, guest and ordinary regression selections and current evidence.
Nano remains the priority; LLVM, RTL, optimization and post-quantum work remain
future work.

## References and Kleis diagnostics

The C baseline is [WG14 N1570](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf),
§§6.5.2.3, 6.7.2.1, 6.7.9, 7.4, 7.11, 7.29 and 7.30. The POSIX handle baseline
is [newlocale](https://pubs.opengroup.org/onlinepubs/9699919799/functions/newlocale.html)
([reviewed specification mirror](https://ktiml.mff.cuni.cz/~kucerap/unix/susv4tc2/functions/newlocale.html));
Anka adds protected ownership, current authority and explicit resource policy.
Unicode data selection is
versioned as required by [UAX #44](https://www.unicode.org/reports/tr44/), with the
[17.0.0 archive](https://www.unicode.org/Public/17.0.0/ucd/) matching the bundled
source comments. Prior [Apple/Arm CPU review](STRINGS_CPU_REVIEW.md) remains
applicable: these are compiler/library operations using checked accesses, not new
Unicode CPU instructions. [Separate Kleis diagnostics](UNIONS_LOCALE_KLEIS_NOTES.md)
retain two supplied-build translation/evaluation cases and their passing controls.
