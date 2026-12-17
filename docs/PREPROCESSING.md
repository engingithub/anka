# PP136 — preprocessing contracts for nano

**TH141 implementation follow-up, 2026-12-16:** [line control](TARGET_HEADERS_RUNTIME.md)
adds `#line`, `__LINE__`/`__FILE__`, physical/logical token maps and selected map/name
budgets. Current manifest version 141 and `TH141B1` bundle identity replace the
previous transport. Native checks pass; the updated guest path awaits laptop
acceptance. The historical PP136 results below retain their original scope.

**2026-12-13: accepted formal contracts; implementation supplied.** The guest C
engine and immutable transport implement this selected profile. The original
142 native checks and the added fixture check pass. The reported library
regression is closed by the passing P107 guest rerun. The two dedicated PP136
guest witnesses retain separate acceptance requirements.
[Implementation, resources and commands](PREPROCESSING_RUNTIME.md).
The native nano baseline passes `#ifdef HAVE_CONFIG_H` and now stops at the
missing authorized Anka `config.h`; nano compilation has not been reached.

## Model and proof boundary

The seven positive/hostile pairs contain **235 positive assertions and 235 matched
negative assertions**. Every negative must be explicitly disproved. No axioms are
added. Assertions include concrete boundary cases, symbolic preservation laws and
cross-feature include-guard traces. [Recorded verification](PREPROCESSING_KLEIS.log).

| Pair (`anka110_preprocessing_…`) | Assertions each | What is modeled |
|---|---:|---|
| `continuations` | 29 | Newline normalization, splice cursor/line accounting, exact byte emission/frame, comment composition, source EOF, directive origin |
| `conditionals` | 29 | Branch-frame transitions, presence tests, skipped effects, nesting admission and file-local balance |
| `expressions` | 42 | Typed 64-bit preprocessing integers, logical selection, signed/unsigned comparisons, checked arithmetic and syntax admission |
| `macros` | 39 | Definitions/undefinitions, environment updates, invocation/arity, argument separation, substitution mode and rescan suppression |
| `operators` | 23 | Stringizing whitespace/escape steps, exact paste bytes, placemarkers, operator origin and token validation obligations |
| `headers` | 33 | Exact authorized bindings, delimiter/requester context, current bundle/member, guards, conditional inclusion and recursion budgets |
| `resources` | 40 | Configurable policy propagation, overflow-safe reservations, live versus cumulative work, exact lineage and publication failure atomicity |

These are semantic interfaces over decoded tokens and immutable observations,
not a verified complete lexer/parser, macro expansion engine or C implementation.
In particular, replacement-sequence identities stand for exact interned tokens;
full arbitrary-length substitution/rescanning is an implementation obligation.
Argument prescan, hide-set construction, token validity after paste, and complete
macro processing must be validated by that implementation. A caller-provided
boolean cannot substitute for such a check.

The byte relation supports arbitrary snapshots. `PPWord` is an eight-byte witness
fixture; it places no eight-byte limit on production strings or source files.
Snapshot indices are abstract 64-bit observations; bundle/profile lineage uses
256-bit identities. Neither representation grants authority or proves hash
collision resistance. The model does not prove termination of every arbitrary
macro expansion; admitted operations spend a finite selected work budget.

C-language reference: WG14 [N1570](https://www.open-std.org/jtc1/sc22/wg14/www/docs/n1570.pdf),
5.1.1.2 and 6.10.1–6.10.3. The contracts follow its separation of translation
phases, conditional processing and macro substitution. Anka's explicit source
bindings, publication checks and operational budgets are additional design
obligations. This is a selected C preprocessing profile, not an ISO conformance
claim. Implementation-defined choices and exclusions below must be diagnosed or
recorded rather than inherited from the host.

## Phase and state contracts

### Physical bytes to preprocessing tokens

Normalize LF/CRLF; this profile rejects bare CR. Remove backslash-LF pairs from
the normalized stream before calling the existing comment DFA. Splicing applies
inside comments and quoted tokens too. Do not insert whitespace for a splice,
and do not revisit an already emitted backslash against later input. Preserve
physical/logical line accounting and source-member identity for diagnostics.

NUL, incomplete lexical states and a nonempty source without its required final
newline are errors. A final spliced newline is not a valid terminal newline.
Each included file must finish its own comment state. Comment-to-whitespace
handling must preserve token boundaries. The existing TC120 DFA supplies lexical
shielding; the previous rejection of raw splices is appropriate only before this
new phase exists. Existing include-only historical proofs remain unchanged.

Recognize directives from the original phase-3 token stream. Expanding a macro
to `#`, `include` or `##` does not create a new directive or paste operator.

### Conditional frames and expressions

A branch frame records parent activity, whether an arm has been taken, current
activity, whether `else` occurred and sticky error. Restore the parent on `endif`.
Reject unmatched/duplicate structural directives and a header which changes its
caller's conditional depth. Skipped groups still undergo lexical processing and
conditional balancing, but do not expand/evaluate ordinary contents, define or
undefine macros, resolve headers or execute `#error`.

The expression model separates syntax validity from evaluated arithmetic validity.
An unchosen logical/conditional operand cannot introduce an arithmetic fault; a
malformed expression is not repaired by short-circuiting. Already-taken `elif`
and nested conditions inside inactive parents are not evaluated. `defined`
examines macro presence, including empty and zero-valued replacements. Remaining
identifiers become zero only in the controlling expression, not ordinary C text.
A `defined` token generated by macro expansion is diagnosed in this profile.

The selected preprocessing arithmetic uses signed/unsigned 64-bit intmax values.
The model records common signed/unsigned conversion, decimal versus nondecimal
literal classification, addition/subtraction/multiplication overflow, division
and remainder faults, bitwise operations, shifts, comparisons, logical operators
and conditional-arm type conversion. Signed negative right shift is arithmetic.
`>`, `<=`, `>=`, `!=` derive from the modeled comparison/equality operations.
Parsing precedence, literal suffixes and character-literal decoding must conform;
C runtime integer-expression behavior alone is not sufficient evidence.

### Macro environment and expansion

Object-like and function-like definitions are distinct. Definition adjacency
matters; invocation uses the next preprocessing token, not byte adjacency.
Definitions carry parameters, variadic status and exact replacement identity.
Reject incompatible redefinitions, duplicate parameters, malformed replacement
operators and changes to protected predefined names. `undef` removes presence;
inactive directives cannot mutate the environment. Updates preserve unrelated
names and state is scoped to one preprocessing translation unit.

Collect arguments using parenthesis depth over tokens. A comma in a string token
is not a separator; a comma inside nested parentheses is shielded. Braces and
brackets do not independently shield commas. Handle empty arguments and empty
replacements. The C11 variadic profile requires a trailing argument beyond fixed
parameters, which may be empty; an ellipsis-only macro invoked with `()` receives
one empty variadic argument. GNU missing-tail/comma-swallowing and C23 `__VA_OPT__`
are not silently substituted for these rules.

Prescan ordinary substituted arguments. Stringizing and paste operands use raw
argument tokens instead. Prescan precedes disabling the newly invoked macro for
replacement rescan, while retaining any outer suppression state. Rescan replacement
output together with subsequent input tokens. Self/indirectly self-referential
occurrences become token-locally unavailable; they do not loop or become an
arbitrary expansion-count error. A fresh later occurrence remains eligible.
Empty replacements and suppressed occurrences still consume traversal/work steps.

For `#`, trim outer whitespace, collapse interior runs, escape quote/backslash
spelling where required, and produce one string token. Empty stringizing produces
`""`. Do not decode the argument as a C string and then re-encode it. The model
covers the local spelling transitions, not a complete whole-sequence printer.
For `##`, concatenate exact operand spelling and require one re-lexed token;
invalid pastes fail. Placemarker operands behave as identities; two placemarkers
produce a placemarker removed before rescan. Reject `##` at definition edges.
Implementation must retain token boundaries when serializing effective source;
printing adjacent tokens must not accidentally fuse them.

### Authorized headers and guards

Keep Phase 10.5's immutable source bundle and guest-language processing. An
explicit binding maps **requester + delimiter + exact spelling** to one member
of the selected bundle/generation. Both quoted and angle operands require an
authorized binding; neither provides host filesystem search. Relative spellings
can be supplied as explicit aliases. No cwd, `-I` host-directory fallback, case
folding, slash normalization or `..` traversal is inferred from text.

Bindings must be unique for their complete key and transported as part of the
selected request/receipt. Recheck current read-only membership and identity.
Direct header-name operands are handled first; otherwise macro-expand the operand
and require exactly one complete header name with no trailing tokens or NUL.
Adjacent string literals are not an include-name concatenation mechanism.
Macro-produced spelling confers no additional authority. Inactive `include` does
not perform lookup, I/O or include-depth reservation.

**Profile change:** the old include-only implementation rejects every active-file
cycle. The new profile must permit guarded reentry: after the guard is defined,
its inactive body does not recurse again. An unguarded cycle consumes depth/work
and is refused at the selected budget. Repeated inclusion is not silently deduped.
Do not replace this with an unconditional `active(file)` rejection or an
implicit `pragma once` cache. Actual guard processing is required.

### Selected policy and publication

Source bytes, effective output, token/spelling storage, macro count, parameter
count, include depth, conditional depth, expansion depth and cumulative work are
explicit nonzero policy fields. Reservation checks subtract used capacity before
adding demand, avoiding wraparound. Live workspace may be released; spent work
cannot be refunded. A failed reservation records error without spending or
publishing the failed result. No hidden clamp, automatic retry or workload reduction.

The same selected descriptor must reach producer, preprocessor, consumer and
receipt. The future transport must encode/validate the complete descriptor; this
packet does not assign new wire offsets. Budget figures in witnesses are examples,
not proposed runtime defaults or architectural restrictions.

Publication binds source bundle/root, predefined macros, header bindings,
preprocessor image and language profile. Require complete lexical/conditional/
macro/header processing, valid policy/accounting and still-current sources before
exposing an effective translation unit. Failed processing preserves the prior
publication. Diagnostic prefixes must not enter either compiler profile.

## Implementation preflight and outstanding work

| Existing path | Required implementation work |
|---|---|
| `source_bundle.rs`: exact immutable members, `SOURCE_BUNDLE_NAME_MAX=127`, `INCLUDE_DEPTH_LIMIT=32` | Carry selected name/depth/storage policy through validated transport; explicit requester/delimiter bindings; do not merely raise one literal |
| `source_bundle.rs`: manifest/output/workspace allocation and guest runner | Size complete normalized source, token/macro tables, include/conditional stacks and output; audit `EFFECTIVE_SOURCE_CAPACITY`, virtual/RAM/stack/work budgets and checked geometry |
| `ankapp.c`: quoted include/comment expansion, literal 127/32 checks | Add the ordered phases and token engine; replace incidental fixed bounds with validated policy; allow guarded reentry without weakening bundle checks |
| TC120 native adapter / nano baseline | Continue using configurable diagnostic ceilings; these do not configure the guest transport |
| Compiler build, fixed-point/rebuild and service consumers | Bind exact preprocessing profile, definitions, headers and policy through producer/consumer/publication; run both Stage-3 and ABI-2 |
| Guest acceptance | Execute positive and denial fixtures with real bundle authority, then rerun all 16 unchanged nano units and record their next blockers |

Predefined target/configuration macros must be explicit and deterministic.
Do not define host OS macros, fabricate feature-availability probes, or manufacture
`config.h` to conceal missing target dependencies. Context-sensitive predefined
names, `_Pragma`/pragmas, trigraphs, digraph spelling, implementation
extensions and complete generated gnulib headers are not earned by these proofs.
Active unsupported constructs need explicit diagnostics; needed nano dependencies
must remain visible in the baseline rather than being removed from the target.
No compiler/ISA/fabric changes are included in this formalization packet.

## Run

```bash
bash scripts/check-anka110-preprocessing.sh
```

Overrides follow the existing gate convention: `KLEIS_BIN`, `KLEIS_ROOT` and
`KLEIS_TIMEOUT_SECS` (positive seconds per theory file, default 120). The wrapper
runs gate-runner tests and the seven exact pairs, without Rust builds. The default
gate sweep also includes each pair once. Unknown results, imports/parse errors,
missing witnesses, duplicate names, absent solver and timeouts fail closed.

[Source-level implementation fixtures](PREPROCESSING_CASES.json) are a handoff
specification, **not executed compiler tests**. Semantic model tests do not prove
that a tokenizer or guest runtime conforms to those fixtures. Implementation and
laptop guest acceptance remain separate work.
