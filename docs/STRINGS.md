# TC134: strings toward nano 9.3 — one integrated PR

2026-12-09 (America/Chicago). TC133 division/remainder is accepted and merged by
developer confirmation. The reported full release library result was **2,339
passed, zero failed, 25 ignored, 513.04s**. TC134 was the next work on that baseline and is now accepted and merged as recorded below.

**Formal stage, both string guest suites, compiler regressions and full release suite accepted.** The developer confirmed the initial
113/113 foundation checks on the laptop. The [literal/library semantics](STRINGS_SEMANTICS.md)
now add ten proof pairs covering decoding, lowering and 28 named functions.
The combined delivery gate passed **536 positive witnesses and 536 explicit
hostile disproofs**, plus 48 runner and six inventory tests, on the laptop.
The [runtime implementation](STRINGS_RUNTIME.md) adds both protected compiler
paths and all 28 guest functions. Native diagnostics pass. No Rust build/test was
run here. The sixth laptop run passes both complete guest suites, then fails
P107 at the direct compiler's undersized registry. The seventh run accepts its
configurable compiler profile and every remaining focused regression. The eighth
run passes the full release suite: 2,364 passed, zero failed, 27 ignored, 586.26s.
TC134 is accepted and merged into `main` through
[PR #80](https://github.com/engingithub/anka/pull/80), confirmed on 2026-12-12.

## Scope and delivery

Keep the formalization, compiler support, library implementation, regression
coverage and documentation on **one strings branch and one PR**. The rows below
are internal tasks, not requests for separate merges. Split proof contexts by
semantics to control solver cost; retain a single acceptance entry point when
the implementation is ready.

| Area | Work in the strings campaign | Current state |
|---|---|---|
| Existing foundation | Retain Phase 7 literal/UTF-8/output tests, read-only literal authority, linker geometry and protected byte access | Existing implementation; mapped in [CPU review](STRINGS_CPU_REVIEW.md) |
| Representation and lifetime | Decoded literal/array layout, terminator capacity, overflow, authenticated views, lifetime and plain-byte boundaries | TC134-A/B formal checks passed on the laptop |
| C literal integration | Escapes and diagnostics, adjacent tokens, embedded NUL/high bytes, C payload pointers, inferred/fixed arrays, `sizeof`/extent, read-only static literal storage, relocation and protected construction in both compiler paths | Native diagnostics and focused Stage-3/ABI-2 guest acceptance passed |
| Length and comparison | `strlen`, `strnlen`, `strcmp`, `strncmp`; byte ordering and first-NUL versus full object extent | Native diagnostics and focused Stage-3/ABI-2 guest acceptance passed |
| Copy and concatenation | `strcpy`, `strncpy`, `strcat`, `strncat`; exact return pointer, required capacity, padding, termination and overlap rules | Native diagnostics and focused Stage-3/ABI-2 guest acceptance passed |
| Search and tokenization | `strchr`, `strrchr`, `strstr`, `strspn`, `strcspn`, `strpbrk`, `strtok`, `strtok_r`; interior-pointer provenance and per-instance tokenizer state | Native diagnostics and focused Stage-3/ABI-2 guest acceptance passed |
| Byte memory | `memcpy`, `memmove`, `memset`, `memcmp`, `memchr`; include C23 `memccpy` and `memset_explicit` in the library coverage ledger | Focused guest acceptance passed; protected-cell rejection and large-buffer coverage retained |
| Owned strings | `strdup`, `strndup`; allocation failure, overflow and independent ownership | Protected malloc/free implementation passed focused guest acceptance |
| Nano case-insensitive calls | `strcasecmp`, `strncasecmp`, `strcasestr` | C/POSIX byte-folding passed focused guest acceptance; broader locale support remains a nano dependency |
| Acceptance | Native compiler checks, retained Phase 7 regressions, Stage-3/fixed point, protected ABI-2 guests, module/linking, cleanup/quota regressions and full laptop suite | Both guest suites pass in run six; compiler regressions pass in run seven; full release suite passes in run eight (2,364/0/27). Runtime acceptance complete; PR #80 merged into main on 2026-12-12. |

This is the named byte-string/memory scope, not a claim to implement all of libc.
The [nano inventory](NANO_STRING_INVENTORY.md) separately tracks locale/error
messages (`strerror`, `strcoll`, `strxfrm` and locale services), wide/multibyte
text, character classification, formatted I/O, numeric conversion and allocation.
These remain dependencies for full nano acceptance. Do not silently disable them,
substitute stubs, or label an ASCII-only/reduced editor build the completed nano
target. Other extensions with no observed direct call are visible in the JSON
catalog; their absence from this named scope is not evidence of C23 conformance.

Keep nano-owned helpers such as `copy_of`, `measured_copy`, `mallocstrcpy` and
`mbstrlen` as upstream code where possible. Supply their dependencies rather than
creating another Anka helper library with duplicate behavior. The inventory does
not remove the separate compiler gaps for types, globals, structs, callbacks,
variadics and preprocessing.

## TC134-A: decoded C byte layout

The existing Phase 7 representation has a byte-length header and no appended
terminator. Preserve that text profile. A new C `char *` addresses payload bytes,
not its length header. The abstract model does not choose a serialized ABI or
alter existing literal artifacts.

| Example | Decoded payload bytes | Object extent / initialization |
|---|---:|---|
| `""` | 0 | Literal array contains one zero byte |
| `"abc"` | 3 | Literal array has four bytes, including final zero |
| `"a\0b"` | 3 | Literal array has four bytes; the `b` after the embedded zero is retained; first-NUL string length is one |
| `char a[3] = "abc"` | 3 | Three payload bytes fit; no implicit terminating zero is stored |
| `char a[6] = "abc"` | 3 | Payload followed by three zero bytes |
| Adjacent `"ab" "cd"` | 4 | Combined payload followed by one final zero |
| UTF-8 `"İzmir"` in the selected encoding | 6 | Seven-byte literal extent; no character-count claim |

This foundation operates **after escape/encoding decoding** and checks capacity
and pointwise byte placement. The added [semantic models](STRINGS_SEMANTICS.md)
cover decoding, adjacent payload concatenation, first-NUL scans and library
relations. Generated code remains a refinement obligation. High bytes and embedded
NUL are byte data; ordinary C byte strings need not be valid UTF-8.

Layout admits a positive configured limit at most `INT64_MAX`, matching the
current compiler's count profile. It checks remaining capacity before addition;
payload plus terminator and concatenated extents cannot wrap. Zero-sized explicit
arrays are refused. `char[N]` may omit the implicit terminator only when the
decoded payload exactly fills it. Out-of-range or rejected pointwise writes retain
the old byte. This count model **does not select a future `size_t` ABI**; library
signatures and conversions need their explicit compiler/CF119 refinement.

## TC134-B: lifetime, bounds and protected bytes

A view contains object, generation, process and context identity, a half-open
range, a current position and read-only state. These are abstract labels over
the existing protection rules, not a replacement for authenticated pointer cells.
The runtime must supply and revalidate authenticity, liveness, permission and
plain-byte-span facts; a guest cannot assert those facts to gain access.

- Every nonempty access fits within the view and backing extent, has current
  authority, and touches only plain byte storage. Writes also require writable
  storage. A page-safe word load is insufficient if it crosses an object bound.
- Plain-byte certification checks the entire span against metadata, including
  partial overlap with a protected cell and stale tags. Matching integer bits
  neither duplicate nor manufacture a pointer. Tagged-object copying remains
  governed by CF119, not by these string routines.
- A zero-count operation observes no bytes. The Anka profile still requires an
  authentic, current, in-view pointer, including a valid one-past position; it
  does not bless null/forged/expired inputs. It needs no byte read/write permission
  when no access occurs.
- Forward derivation preserves identity, bounds and read-only status and cannot
  wrap or exceed the view. Signed/backward pointer arithmetic retains its existing
  contract. Revocation or an identity/generation change invalidates later uses.
- Literal publication requires checked geometry, owner binding, authenticated
  read-only construction, admitted storage and sealing before exposure.

The model makes **per-access** statements. It does not promise atomic rollback of
an entire `strcpy`/`memmove` if a later access faults. The added semantic contracts
specify overlap direction, progress, revalidation and completed prefixes/suffixes. Shared mutable buffers
require the existing custody/synchronization rules; neither this model nor C data
races provide a new concurrent mutation guarantee. Read-only literal pooling must
never cross owner/lifetime boundaries or imply that distinct literal addresses
are promised to be different.

## Files, validation and next internal task

| Files | Role |
|---|---|
| `anka110_strings_core.kleis`, `anka110_strings_bytes_core.kleis` | Safe span arithmetic and arbitrary-extent byte observations |
| Representation and lifetime pairs | 46/46 and 67/67 foundation checks; laptop confirmed |
| Ten added literal/library pairs | 423/423 semantic checks; see [coverage ledger](STRINGS_SEMANTICS.md#function-coverage-ledger) |
| `scripts/inventory-anka110-strings.py`, `docs/NANO_STRING_INVENTORY.json` | Reproducible lexical inventory of the supplied nano source |
| `scripts/check-anka110-strings.sh` | 48 runner tests, six inventory tests and all 12 real Kleis pairs |
| `scripts/check-anka110-string-foundations.sh` | Retained foundation-only proof selector |

No axioms were added. Positive checks include universal laws and concrete cases;
all hostile assertions require explicit Z3 disproof. Unknown, timeout, import
failure, missing witnesses and partial positive success fail acceptance.
`--only-string-semantics` selects the ten added pairs; `--only-strings` selects
all twelve. The default sweep registers each pair once. Each whole Kleis test
process retains the 180-second timeout. See the semantics document for the
nested-expression cost issue and the equivalent per-transition fixtures.

```bash
bash scripts/check-anka110-strings.sh
python3 scripts/inventory-anka110-strings.py \
  --nano "$HOME/Downloads/nano-9.3" --check docs/NANO_STRING_INVENTORY.json
```

Delivery validation used the supplied prebuilt Kleis 1.0.0/Z3 executable:
536 positive checks, 536 explicit hostile disproofs and 54 Python checks passed.
The developer subsequently confirmed the complete formal gate on the laptop.
The runtime packet now includes compiler, linker, library and protected service
changes. No CPU opcode was added. Focused guest acceptance now passes in both
compiler paths, and the compiler regression continuation passes; see the
[latest laptop record](STRINGS_RUNTIME.md#eighth-laptop-run-full-release-suite-accepted).
The full release suite also passes. The complete focused gate can be repeated
with `bash scripts/check-anka110-strings-runtime.sh --rust`. Keep all work
in the same strings PR.

## References

- [Existing tests and Apple/Arm/x86/RISC-V review](STRINGS_CPU_REVIEW.md).
- [WG14 N1570](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf):
  6.4.5 (literal concatenation, zero byte, storage), 6.7.9 paragraph 14
  (character-array initialization), 7.24 (string functions).
- [WG14 N3096](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3096.pdf):
  C23 draft reference; the broader [C23 convergence target](C_COMPILER_CONVERGENCE.md)
  remains in force.
- [WG14 DR 054](https://www.open-std.org/Jtc1/sc22/wg14/issues/c90/issue0054.html):
  zero-length library operations do not generally make invalid pointer arguments
  valid. Anka's explicit rejection policy is stated above.

## Userspace modernization checkpoint

Decision, 2026-12-09: keep compiler improvements moving without rewriting all
userspace after each feature. Use new capabilities in new code and in code that
already needs a substantive change. Adapt representative real programs for
acceptance as each feature lands.

The first broad userspace cleanup follows a coherent language checkpoint:
strings, the core type model, structs/aggregates and globals/static storage work
together, with a stable protected calling and storage ABI. That checkpoint does
not require complete C or a running nano. Review readiness against the actual
compiler and protected guest tests before scheduling the cleanup.

Preserve bootstrap dependency order: a compiler must remain expressible in the
subset supported by its preceding producer. Keep primitive regression fixtures
when their low-level form is what the test exercises. Later cleanups follow
concrete maintenance or usability gains, rather than every added C construct.

The strings implementation, formal contracts and acceptance were completed
on one strings branch and merged through PR #80. Broad userspace modernization
remains a subsequent change after the capability checkpoint above.
