# TH141 — target headers, generated configuration and line control

**Continuation, 2026-12-17:** [integer limits and pinned dependency headers](DEPENDENCY_HEADERS.md)
extend `target_types` to 56 positive/56 hostile witnesses. All seven current
pairs pass **235 positive/235 explicit hostile disproofs**. Native checks pass;
the subsequent [guest continuation](DEPENDENCY_HEADERS_LAPTOP_ACCEPTANCE.md)
passes in 498.57 seconds with both compiler profiles. The original 210/210 result below
is retained as historical evidence.

Recorded **2026-12-16** against merged main
`3e3c619005d5dbedb3c8b16af3f8eb0926da90d0`. The supplied
`Archive(20261217-013250).zip` matches all 1,430 comparable repository files.
The archive also carries cached upstream gettext/libiconv archives and Finder
metadata; these are not part of this patch.

**Implementation now supplied:** [runtime scope and laptop commands](TARGET_HEADERS_RUNTIME.md)
record 101 passing native checks and the refreshed pinned dependency audit.
[Laptop acceptance](TARGET_HEADERS_ACCEPTANCE.md) now records the Rust
build, 37 focused tests, exact fixed point and ABI-2 continuation; Stage-3 passed
in the preceding run. Full ordinary regression passed on 2026-12-17:
2,468 passed, zero failed, 42 ignored. The original formal result remains
**210 positive witnesses and 210 matched hostile negations**, split into seven
pairs. [Transcript](TARGET_HEADERS_KLEIS.log) and [identities](TARGET_HEADERS_VERIFICATION.json)
record that formal run independently of later implementation evidence.

## Why this slice

The [accepted regex audit](REGEX_AUDIT_LAPTOP_ACCEPTANCE.md) establishes three
specific blockers: bundled regex reaches `<errno.h>` in `libc-config.h`; all
sixteen nano units reach `<sys/types.h>` through the actual bundled `regex.h`;
gettext's distributed `plural.c` stops at `#line 1 "plural.y"`. Missing generated
configuration also prevents resolving `_GL_GNUC_PREREQ` and real generated
gettext/iconv/gnulib headers. These are independent of resource exhaustion.

Reuse TC137's integer ABI, TC134 ordinary literals, PP136's preprocessing and
immutable authorized source bundles, TC139 public types/header bindings, and
TC140 instance lifetimes. Existing DR132/GF130/FS129 operations remain the file
backend. Truncation, atomic append and replacement rename remain separate gaps.

## Proof groups and boundary

| Pair (`anka110_…`) | Positive / hostile | Contract |
|---|---:|---|
| `target_types` | 56 / 56 | Canonical aliases, exact ABI identity, target sizes, checked signed counts, integer bounds and promoted limit-macro types |
| `target_errno` | 32 / 32 | Context/epoch isolation, writes, retirement, error namespace, int lvalue |
| `target_configuration` | 29 / 29 | Unknown/absent/present facts, evidence kinds, macro style, required slots |
| `line_syntax` | 34 / 34 | Decimal decoding, overflow, expanded operand shape, selected filename profile |
| `line_locations` | 24 / 24 | Next-line semantics, builtins, physical provenance, include return |
| `target_header_resources` | 25 / 25 | Independent selected budgets, propagation, atomic reservation, cleanup |
| `target_header_publication` | 35 / 35 | Exact recipe/cache identity, authorized generated members, text/map commit |

The [case manifest](TARGET_HEADERS_CASES.json) is the source of the witness files.
`generate-anka110-target-header-cases.py --check` checks their exact spelling;
it does not prove them. The gate requires every positive assertion to pass and
every hostile assertion to be explicitly disproved by Z3. Unknown, timeout,
missing witnesses, parser/import errors and generic assertion failure fail closed.

There are no added axioms. The models include concrete boundary cases and
quantified preservation/injectivity properties. They are contracts over decoded
tokens and trusted observations, not a verified complete parser, generator,
scheduler or byte-level source-map implementation. In particular, `checked`,
`generation_verified`, `map_verified`, authority and currentness parameters must
come from actual validators; guest-supplied booleans cannot supply that evidence.
The identities stand for exact input comparisons, not a hash-collision proof.
Publication models one atomic checked transition; implementations must keep the
revalidation and commit indivisible relative to conflicting changes.

## First target type exports

| Alias | Canonical Anka C type | Header ownership / purpose |
|---|---|---|
| `size_t` | `unsigned long`, 64 bits | Shared canonical definition across `stddef.h`, `sys/types.h` and later interfaces |
| `ptrdiff_t` | `long`, 64 bits | `stddef.h`; required to agree with TC137 |
| `ssize_t` | `long`, 64 bits | Initial partial `sys/types.h`; signed counts/error returns |
| `off_t` | `long`, 64 bits | Initial partial `sys/types.h`; signed file offsets |
| `ino_t` | `unsigned long`, 64 bits | Initial partial `sys/types.h`; agrees with TC139 `dirent.d_ino` representation |

Equal size does not erase rank/type identity: Anka `int`, `long` and `long long`
are each 64 bits and remain distinct. Generated `SIZEOF_*` values come from the
target descriptor: int/long are eight bytes; protected pointers are sixteen.
Repeated includes and cross-module declarations must reuse canonical aliases.
Backend counts above `INT64_MAX` must be refused before conversion to signed
offset/count types. An inode number is metadata, never directory/file authority.

This is a deliberately partial target header profile. It does not invent
`pthread_t`, user/group identities, timestamps or a complete POSIX ABI. Further
exports need actual selected source requirements and target decisions.
`regoff_t` remains owned by the pinned regex header and its large-offset choice;
do not silently redefine it in `sys/types.h`. The current profile omits
`intptr_t`/`uintptr_t` rather than advertising an unsupported integer round trip.

## errno interface and lifecycle

The `errno` macro must designate a modifiable protected **int** lvalue.
One cell is selected by **application instance + execution task + generation**,
shared by modules within that context and isolated from other contexts. New
Anka contexts start with zero. This is a selected zero-initialization policy for
all contexts, stronger than C's initial-thread requirement. A global host errno
or one process-global guest cell is not an implementation of this contract.

Caller writes, including zero and negative int values, work normally. Library
reports use positive values. Operations promising preservation leave the prior
value intact on success/EOF; other APIs must declare their effect. Do not infer
success from `errno==0`, clear it on every call, or translate every nonzero
library return into errno. Regex-domain `REG_*` results remain a separate API.
Existing directory-stream errors are retained until their adapter contract is
explicitly extended. Declaring `errno.h` alone does not extend those adapters.

The initial **Anka error namespace version 1** selects `EDOM=1`, `EILSEQ=2`,
`ERANGE=3`, `EINVAL=4`, `ENOMEM=5`, `E2BIG=6`. They are distinct positive int
constant expressions usable in `#if`, not host errno numbers or new backend wire
statuses. Additional names and status mappings must be explicit ABI extensions.
No declaration here claims that the corresponding libc service exists.

Access and completion both recheck the current context and epoch. Retirement
denies subsequent access; a delayed operation cannot update a reused task's
cell. `&errno`, accessor results, aliases and returned-pointer lifetime must use
the existing protected-reference machinery. The model establishes the context
transition contract; actual tag/epoch invalidation passed the original TH141 laptop acceptance.
No general C TLS implementation or threading API is claimed by this work.

## Generated target configuration

Treat each target fact as **unknown**, **known absent**, or **known present**.
The evidence kind matters: a checked header does not establish a checked runtime
service; host compiler results do not establish Anka compiler behavior. Keep
desired UTF-8/NLS features distinct from evidence that their providers work.

Every template slot required by the selected recipe must resolve before a
production configuration is published. For presence-tested macros, known false
means an undefined name; for explicitly numeric macros it means `0`. Defining a
presence-tested `HAVE_*` macro as zero would still make `#ifdef` true. Unknown
facts cannot silently choose either false representation. Existing diagnostic
profiles may retain unresolved facts, but cannot be accepted as production builds.

Generate compatibility helpers such as `_GL_GNUC_PREREQ(a,b)` from reviewed target
semantics. Do not import host `__GNUC__`, pretend AnkaCC is GCC, or blanket-erase
attributes to advance the parser. Header declaration availability, builtin syntax
support, runtime availability, replacement-provider selection and disabled
features require distinct schema facts where their consumers distinguish them.

Bind exact upstream bytes/version, Anka port revision, template, generator,
target ABI, feature selection, dependency/provider closure, AnkaCC image,
checked facts, header bindings and effective policy. Changing any invalidates
the old generated candidate/cache entry. Instantiate real templates completely;
reject duplicate/out-of-order schema entries, unresolved required slots and
conflicting provider definitions. Canonical schema order plus fixed templates
is the implementation's deterministic serialization requirement; these proofs
do not implement that serializer. Retain upstream versions/licenses/notices.

Generated headers become immutable source-bundle members with verified bytes.
They require the same requester/delimiter/spelling authorization as other
headers. A generated filename, template or `HAVE_*` flag grants no authority.
No host include fallback or uninstantiated `.in.h` counts as success.

## #line and source provenance

Accept a decimal digit sequence, optionally followed by one ordinary character
string literal. If the direct form does not match, use PP136 macro expansion and
require exactly that final shape. Reject zero, values above 2,147,483,647, signs,
suffixes, hexadecimal syntax, arithmetic expressions, adjacent filename tokens
and trailing tokens. Leading zeroes still denote decimal. The numeric bound is
a C language constraint; it is not a tunable resource budget.

The number labels the **following** source line. A number-only directive retains
the presumed filename. `__LINE__`/`__FILE__` use the invocation token's presumed
location, including macro expansion. Included files start with their own label
and line one; return restores the saved parent continuation. Count phase-1
newlines, including splices/comments; CRLF counts as one newline. Counters use
checked 64-bit arithmetic, so an ordinary line after the maximum directive does
not wrap at 31 bits. An overflow is diagnosed before publication.

Reuse TC134's ordinary literal decoding for the selected UTF-8 filename profile.
Preserve empty names, quotes, backslashes and Unicode bytes. Embedded NUL is an
explicit Anka profile refusal. `__FILE__` must serialize as one properly escaped
ordinary string token, without token fusion or silent truncation. GNU numeric
linemarkers (`# 10 "file" flags`) are outside this initial profile. Inactive
`#line` does not expand or apply its operands; PP136 lexical/conditional checks
and ordinary location accounting still apply.

Presumed names are **diagnostic labels**. They cannot change physical member,
bundle, generation, original byte offset, include requester, source digest or
permissions. Even `../../etc/passwd` is only label text. Keep physical and logical
locations together in diagnostics and bind the effective-source bytes and map
to one immutable PP136 lineage. A failed active directive, stale source, wrong
map or incomplete prefix cannot reach either compiler as a successful input.

Language references: WG14 [N1570](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf),
6.10.4 and 6.10.8.1 for line control/builtins, 7.5 for errno, and 7.19/7.20.1.4
for shared types and optional pointer integers. Target ABI, isolation,
authorization, filename refusals and publication policies above are Anka choices.

## Resource preflight and implementation handoff

`THPolicy` extends the PP136 policy with separately selected logical-name bytes,
location records, generated bytes, schema entries and workspace bytes. It reuses
PP136 cumulative work. Preserve independent source, output, token, include,
execution, stack and compiler policies; raising one must not implicitly raise
another. Carry the effective selection through generation, source-bundle
construction, preprocessing, both compilers, retries and receipts.

Reservations check subtraction-based remaining capacity before addition. A
multi-dimensional refusal makes no partial charge and is sticky. Cleanup can
release resident scratch even after failure; it cannot refund spent work or
repair an incomplete result. Fixture values in `target_header_fixtures.kleis`
are not proposed defaults. Exact-limit, one-over, wraparound, larger-policy and
cross-consumer mismatch witnesses prevent a new hidden 4 KiB name or 64 KiB
source/output ceiling. Existing source limits remain TC137's responsibility.

The [51 concrete source/transport obligations](TARGET_HEADERS_SOURCE_CASES.json)
are **not executed implementation tests**. They include actual `plural.c` syntax,
macro-produced operands, malformed numbers, Unicode/escaped labels, forged
requesters, concurrent errno contexts, include restoration, generated ABI facts,
and each independent resource boundary. The implementation follows this sequence (see the runtime record for executed coverage):

1. Audit the existing scheduler/instance/accessor path, then implement the real
   errno lvalue and canonical target headers with public ABI checks.
2. Extend PP136 token locations, builtins and `#line`; carry a bound logical map
   alongside existing physical provenance through every output/retry path.
3. Implement reviewed template/schema generation and immutable publication,
   preserving unresolved target gaps and exact dependency/provider identities.
4. Run focused native and protection tests first, then guest conformance and
   fixed point using validated producer reuse with fresh isolation controls.
   Rerun the pinned full-source regex/NLS audit and record the next blockers.

Run only the new formal slice:

```sh
bash scripts/check-anka110-target-headers.sh
```

`KLEIS_BIN`, `KLEIS_ROOT` and `KLEIS_TIMEOUT_SECS` select the solver build/root and
per-file deadline. Default deadline is 120 seconds; no deadline increase was
needed here. The script runs Python integrity checks and Kleis only, with no
Rust build, guest bootstrap or network fetch.
