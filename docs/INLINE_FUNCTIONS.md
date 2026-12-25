# TC157 — C23 inline function specifiers and linkage

2026-12-24. **Formal gate, not compiler or runtime acceptance.** Nano is the
immediate milestone. The source basis is the accepted TC156 reconstructed
snapshot and the post-TC156 diagnostic overlay; the latter observed Anka main
`b6cd2dab8d24041c29aa500c12d6acc95a7e803a`. The [source inventory](INLINE_FUNCTIONS_SOURCE_INVENTORY.json)
rechecked all three complete archive SHA-256 identities and the two physical
source sites under the existing configurable archive policy. The
[post-TC156 audit](POST_TC156_DEPENDENCY_AUDIT.md) reached the same first
diagnostic in six regex and one gettext translation units.

## Scope and language contract

The immediate source witness is `lib/malloc/dynarray.h:109`, where
`static inline size_t __dynarray_error_marker (void)` returns `-1`.
The 1,111,669-byte effective regex source passes PP136 using the already
selected diagnostic profile; both compilers report status 10 at byte 50,323.
The source-derived ordinary-static control passes; both specifier orders
and external inline refuse. The work is not a preprocessor substitution.

C23 reference: [WG14 N3096](https://www9.open-std.org/JTC1/SC22/WG14/www/docs/n3096.pdf),
sections 6.2.2 (linkage), 6.7.4 (function specifiers) and 6.9 (external
definitions). The model covers the selected supported function declarators,
not all of C23 parsing or GNU inline dialect extensions.

* `inline` is a function specifier, not a storage class, calling convention,
  optimization mandate, or grant. Accept repeated inline and valid
  declaration-specifier orders; reject incompatible or repeated storage
  classes, inline on object/function-pointer object/member/parameter/typedef,
  and inline on the selected application main entry. Existing C grammar,
  entry and type checks are independent; do not relax them.
* Static functions bind to a translation-unit-local identity. A visible
  prior internal linkage is inherited by extern or an ordinary function
  declaration. A prior external declaration followed by static is conflicting.
  A block-scope function declaration cannot be static or a definition.
  Resolve scope and declaration groups before this fold; name spelling alone
  is not sufficient. Definitions are file-scope and unique per group.
* External linkage plus any inline declaration requires a same-TU body.
  When every file-scope declaration contains inline and none contains
  extern, that body is inline-only. It is not an external definition.
  A file-scope ordinary or extern declaration (including one after the body)
  changes the final classification; a block-scope extern declaration alone
  does not. Restrictions on the inline-only external body exclude defining
  a modifiable static/thread-duration object or referencing an internal
  linkage identifier. Internal functions and external definitions do not
  inherit these inline-only restrictions. Other protection restrictions
  on storage and calls still apply.
* An external name used in an expression requires exactly one external
  definition; an unused name permits zero or one, not two. An inline-only
  definition may coexist in multiple TUs without providing an external
  definition. This gate deliberately chooses **always call the canonical
  external provider** rather than machine-code inlining or the optional
  local alternative. No GNU89 inline semantics, weak-symbol fallback,
  invented provider, or arbitrary duplicate elimination.
* The external program fold uses canonical sorted unique admitted TU IDs.
  This is an internal deterministic representation, **not a requirement on
  source or linker argument order**: normalize the authorized complete
  inventory first. Noncanonical or duplicated groups refuse. Validate exact
  compatible types, complete symbol use/definition evidence and provider
  inventory. For the existing type surface, TC144 structural signatures
  are reused unchanged; broader C compatible-type composition is separate.
* The same header can supply distinct static functions in multiple TUs;
  each retains its own static objects and ordinary address lifetime.
  Declarations and definition of one internal function share one identity.
  An external function has one canonical provider/address even when other
  TUs contain inline-only bodies. Private direct name lookup cannot cross
  TU boundaries; an authorized protected function pointer may cross a TU
  boundary under the existing call and domain rules. A symbol key is not a
  pointer, an execute grant, or a code capability.

## Kleis families

| Family | Positive | Hostile | Contract |
|---|---:|---:|---|
| specifiers | 105 | 105 | Specifier fold, permitted declaration surface, linkage inheritance |
| declarations | 68 | 68 | TU grouping, exact types, duplicate/body rules, file/block distinction, final classification |
| linkage | 43 | 43 | Unique normalized input groups, external provider cardinality and use |
| identity | 65 | 65 | Local/global keys and canonical binding; textual lookup |
| calls | 25 | 25 | TC144 target refinement; no bypass of typed protected invocation |
| resources | 45 | 45 | Prospective quota counters, nonwrapping reservation, authorized release, inherited publication/fixed point |
| **Total** | **351** | **351** | Exact positive/opposite pairs |

The new cores contain definitions, not axioms or assumptions. The witnesses
exercise the named transitions and exact outputs; they are not a proof of
a complete C parser, linker implementation, or an unbounded source program.
The trusted evidence parameters (grammar, declaration groups and visible
linkage, complete resolution, code metadata, packet checks, policy binding
and exact reservation/release authentication) must be established by the
existing protected paths, never taken from guest claims. The sorted fold is
explicit rather than a recursive membership predicate; this avoids solver
expansion and does not impose a fixed TU count.

[Predecessors](INLINE_FUNCTIONS_PREDECESSORS.json) pins the exact transitive
imports, including TC144 call contracts and TC143 complete-byte publication
contracts. The historical compiler source observations are recorded distinctly
from immutable theory inputs. Future implementation changes must have separate
source/refinement evidence; historical audit evidence is not regenerated
to bless changed compiler sources.

## Protected execution, metadata, and resources

Both compiler paths must classify the entire declaration group before code
or external symbol publication. Retain existing ATY1/AOM records and ordinary
TC144 signatures, including exact parameter kinds, promoted variadic packets,
frame reservation, target entry validation and private returns; no new ISA
instruction or privilege. The formal call wrapper delegates to `ca_invoke`;
it cannot make a scalar, data pointer, null, stale or foreign callable,
or mismatched binding into a call. Direct calls check resolved lexical
visibility; indirect calls rely on the existing protected pointer checks.
Do not equate an inline-only body with a provider or synthesize authority
merely because a definition was present in a header. Use authorized metadata
and existing TC144 typed argument validation to establish packet evidence.

Resource ceilings for declaration groups, symbols, definitions, live bytes
and cumulative semantic/linking work are all selected policy inputs.
Prospective reservations must precede mutation; all dimensions fit or
none is committed. Work already spent cannot be refunded on retirement.
Use existing independent PP136, TH141, compiler source, output, call frame,
table, storage and watchdog limits; no hidden fixed cap or silently increased
defaults. Representation bounds remain authoritative. Exact retirement must
be authenticated against the actual owned reservation. Preserve the original
TC144 policy chain, source transport, publication and exact fixed-point
requirements. The proof's numeric selections are witnesses only, not runtime
configuration values.

The first implementation should work with the existing local-symbol emission
and linker paths; investigate whether an additional internal classification
is needed to represent inline-only bodies without exporting them. Do not
prescribe an AOM format bump in advance. If evidence must be extended,
preserve the canonical ordinary format and exact complete-byte comparison.

## Acceptance plan (separate runtime task)

1. Implement identical specifier/declaration semantics in Stage-3 and ABI-2.
   Accept the pinned helper and valid declaration permutations. Diagnose
   invalid object specifiers, unsupported declarators, conflicting types,
   illegal blocks, repeated storage, missing inline definition, duplicate
   external providers and invalid external inline-only bodies before publication.
2. Link multi-TU header fixtures in both link orders. Show distinct protected
   static identities and independent static state, same-function address
   equality, canonical external provider selection with ordinary/extern before
   and after body, and indirect protected invocation through authorized pointers.
   Check unresolved/duplicate provider refusals and exact TC144 call metadata.
3. Confirm exact compiler AOM and linked-image fixed point, not hash-only or
   normalized equivalence; use the existing TC144 and TC156 predecessor
   regressions and focused change-impact acceptance. Check quota boundaries,
   nondefault profiles, rejection without publication, teardown and refunds.
4. Rerun the complete pinned GNU dependency audit with the explicit PP136
   diagnostic resource profile. The next reached diagnostic, not the next
   guessed header or language feature, controls the nano docket.

No compiler, runtime, kernel, ISA, configuration, or pinned GNU source is changed
in this formal packet. Native compiler/linker validation, protected guest
execution, exact fixed point, and full Rust regression remain unrun.

## Reproduce

```bash
bash scripts/check-anka110-inline-functions.sh
```

Set `KLEIS_BIN`, `KLEIS_ROOT`, or `KLEIS_TIMEOUT_SECS` to select the
installed corrected CLI, stdlib and per-file timeout. Default gate includes
TC157; `--only-inline-functions` is exclusive. To revalidate source bytes,
provide the same three archives explicitly to
`scripts/audit-anka110-inline-sources.py` (optional `--policy`; inherits
existing `ANKA_REGEX_AUDIT_*` overrides). No fetching or native compilation
is performed by this script. Supporting tests use the historical immutable
audit record, so the formal gate itself needs no archives or network.
