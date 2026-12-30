# TC181 — Postfix chains and protected pointer cells

The developer laptop passed `TC181 --all`. Stage3 and ABI2 each passed
30 cases, and the exact CC2 fixed point matched. Separately, both native
compiler paths compiled the complete protected-index GNU regex unit to
identical AOM bytes. Linking and running GNU regex remain open.

## Why the parser stopped

On `eeb8e16`, both paths reported compiler status 4 at cursor 855449
in `lib/regexec.c:2011` of nano 9.3. The loop condition was
`while (ent++->more);`. Stage3’s `qcfbinary` and ABI2’s `q63` parsed
calls, subscripts and member access in a loop, then consumed a single
postfix update after leaving that loop. The parser had already consumed
`++` when it encountered the unhandled `->`.

Both paths accepted `(p++)->more` and rejected `p++->more`. Decrement
and subscript controls reproduced the same distinction. Grouping the
first occurrence in a diagnostic copy moved the error to another
`entry++->more`. The final probe uses the unchanged [TC179 variant](TC179-regex-index.md)
with all four original expressions.

Both parsers now process postfix updates inside the suffix loop.
For `p++->more`, the existing update operation evaluates the pointer
cell once, stores the advanced pointer and supplies the old protected
pair for member selection. The new position may be one past the array.
A read through an old one-past position still faults. Stage3 also retains
the base variable’s identity until the read is recorded, so both paths
reject `p++->n + p->n` as an unsequenced conflict with status 37.

## Why equal-size objects differed

After parsing succeeded, two bytes differed in the instruction at AOM
offset 1546364. The initializer `re_match_context_t mctx = { .dfa = dfa };`
writes a `const re_dfa_t *const` field. Stage3 tested a qualified type
identifier directly against the pointer encoding threshold and emitted
a scalar store. ABI2 emitted a protected pointer store.

Stage3’s `qsgput` now uses the same `q18` pointer classification as ABI2.
Both `qsgshape` implementations use it to describe each qualified pointer
cell separately during aggregate copies. Initialization preserves the
protected pair, and const still prevents reassignment. The existing ISA,
Fabric, relocation format, runtime and `scoped_pointers.rs` are unchanged.

## Verification and laptop acceptance

Before each corresponding implementation change, Z3 verified the assertions
and disproved their negations. The models cover [postfix steps](../theories/anka110_postfix_chain.kleis)
(23), [qualified cells](../theories/anka110_qualified_cells.kleis) (12)
and [suffix effects](../theories/anka110_suffix_effects.kleis) (4).

The [shared corpus](../src/anka64/userspace_rebuild/postfix_chain_tests.rs)
contains 20 programs that exit with 42, five expected protection faults
and five compile refusals. The native harness compared AOM bytes for all
25 admitted programs, linked each and checked refusal without output for
the other five. The comparison and subscript suites passed 12 and 15 tests
respectively. Older TC127 fixtures now reflect [TC168](TC168-pointer-order.md)
by retaining raw-mode rejection and accepting compatible pointer ordering
in protected mode. The shared negative list uses incompatible pointees.

The developer reported 676.417220208 seconds for both protected paths.
The focused Rust test finished in 676.43 seconds with one passed, zero
failed, zero ignored and 2,747 filtered out. The fixed-point check covers
both compiler generations and their complete AOM and linked image equality.

## GNU diagnostic and capacity

| nano 9.3 input | Stage3 and ABI2 native result |
| --- | --- |
| Stock GNU | Status 9 at cursor 688480, `lib/regcomp.c:2614`, `uintptr_t` |
| [Protected index, revision 1](../third_party/gnu-regex/index-port.json) | Status 0 at end of input, 1,109,582 bytes, 189 protected frames |

The 5,519,296-byte AOM has SHA-256
`14cc620d2fc5c299724324b18beaf10df5bde96d36853054756664d457243eac`.
The PP136 input to the compiler has SHA-256
`e4c4e9e87c86f024f48be53ee660b42f0437dad9efde4372b8ec4579750f5881`.

The emitted bytes and retained scratch share the output arena. The
protected-index probe defaults to 12 MiB through
`ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES`. Both paths passed at 9,248,768
bytes. One page lower, Stage3 reported status 8 and ABI2 requested more
capacity. Neither emitted a partial object. Stage3 used 275 type records
and failed at 274. The [diagnostic profile](pp136-workspace/diagnostic-compiler-run.conf)
selects 512 through `bootstrap_aliases`. Ordinary compiler budgets are unchanged.

## Link boundary

A separate native linker probe used an 8 MiB large-application limit.
A minimal entry module linked alone. Adding the regex object without
provider modules produced linker status 4 and no image in either module
order. The following 37 imports require providers under `ankald.checkgroup`.
This inventory does not establish which providers already exist in Anka.

```text
__anka_errno_location
isalnum
isalpha
iscntrl
isdigit
isgraph
islower
isprint
ispunct
isspace
isupper
isxdigit
toupper
strlen
strcmp
memcpy
memmove
memset
memcmp
nl_langinfo
__anka_mb_cur_max
_gl_dynarray_emplace_enlarge
_gl_dynarray_resize
_gl_dynarray_finalize
_gl_dynarray_at_failure
libintl_gettext
libintl_dcgettext
libintl_dcngettext
mbrtoc32
c32rtomb
mbsinit
c32isalnum
c32_get_type_test
c32_apply_type_test
btoc32
c32toupper
case_folded_counterparts
```

## Running the checks

The focused laptop suite requires Kleis and its stdlib. Only the separate
GNU probe needs the pinned archive.

```sh
bash scripts/check-anka110-postfix-chain-runtime.sh --all
ANKA_NANO_ARCHIVE=/path/to/nano-9.3.tar.xz bash scripts/check-anka110-postfix-chain-runtime.sh --gnu
```
