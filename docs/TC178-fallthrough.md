# TC178 — GNU FALLTHROUGH in the diagnostic configuration

## Cause verified on 2ff9849

The pinned nano 9.3 lib/attribute.h defines FALLTHROUGH as
`_GL_ATTRIBUTE_FALLTHROUGH`. GNU config.h.in supplies that macro,
with `((void) 0)` as the portable fallback. The partial Anka regex
configuration omitted it. PP136 successfully expanded the first alias,
leaving six unresolved identifiers in lib/regex.c.

Before any compiler changes, Stage3 and ABI2 both rejected the first
use at lib/regcomp.c line 2054 with status 9 and cursor 671331. Defining
a similarly spelled but unused macro left both the effective input hash
and failure unchanged. Supplying the GNU fallback in the probe predefines
removed all six unresolved identifiers and advanced both to line 2614.
In a reduced switch both compilers rejected the undeclared identifier
and accepted the portable expression and an empty statement.

## Semantics and implementation

The TC178 Kleis model imports TC167 void discard. An absent binding
receives the fallback only in the selected configuration. An existing
definition remains under its provider's control. Evaluating the portable
statement discards integer zero, preserves the effect trace, storage
and protected packet, and continues at the lexical successor. It cannot
supply a condition, address, size operand or return value. A resource
refusal cannot advance execution. All 16 assertions passed and all 16
negations were disproved before implementation.

The shared diagnostic config.h appends config/gnulib-fallthrough.h.
Its guard preserves an explicit provider. The assembled configuration
digest covers the fragment. Explicitly supplied configurations keep their
own contents. Both AnkaCC paths use ordinary PP136 macro expansion and
their existing void-discard lowering. This adds no compiler keyword,
attribute syntax, host capability claim or general GNU configuration.
The pinned archive, both compiler sources and scoped_pointers.rs are
unchanged.

## Evidence and limits

The native and guest harnesses share 35 cases, including switch dispatch,
break, continue, nested switches, scope across translation units, existing
definitions, invalid value uses, abort and a protected pointer fault.
Native checks compare both compilers, link accepted modules and verify
that the case fixture emits the same AOM as an explicit void cast.
The laptop gate checks actual outcomes and the exact CC2 fixed point.

Select PP136 limits through ANKA_PREPROCESSING_CONFIG or ANKA_PP_*
overrides. ANKA_COMPILER_RUN_CONFIG and ANKA_STRUCTURES_CONFIG control
compiler and structure budgets. The runner honors the storage and service
memory profile overrides. No new resource cap is required. The case
fixture used 180 output bytes, expression_depth 3 and control_work 4.
The exact settings passed. One below each requirement produced PP136
status 7 or compiler status 34 with no output. The alternate policy used
384 bootstrap functions, expression depth 128, object size 524288,
131072 array elements and structure nesting 32.

The GNU gate compiles the actual selected input first. It independently
preprocesses the previous configuration to check all historical hashes
and compares nonblank lines after exactly six marker substitutions.
The new effective SHA-256 is
`5141f834a43cc106561112f117c43a180f161606cb40dee1df05203820df138a`.
Both compilers now stop at cursor 688480 with status 9 on
`uintptr_t subidx = elem->token.opr.idx;` at lib/regcomp.c line 2614.
The predefines-only probe reached cursor 688407 because adding the
fragment to config.h also changes whitespace. Full regex compilation
and the cause of the new diagnostic remain open.

Run the focused acceptance suite and the separate pinned diagnostic
from the repository root.

```sh
bash scripts/check-anka110-fallthrough-runtime.sh --all
bash scripts/check-anka110-fallthrough-runtime.sh --gnu
```

## Laptop acceptance

`TC178 --all` passed on the laptop. The exact CC2 fixed point matched,
and Stage3 and ABI2 each passed all 35 cases. The two-path run took
722.868408166 seconds. The focused Rust test finished in 722.88 seconds
with 1 passed, 0 failed and 2,741 filtered out.
