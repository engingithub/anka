# TC151 — Checked fixed-array count

Formal checkpoint, 2026-12-22. Baseline: accepted FM150 on Anka main
`b1c0b0960b8675c2728938b4ea2dfa175a15183f`. This is a compiler type
query, not a new runtime operation or a POSIX feature.

## Source-derived scope

The [FM150 pinned audit](FILE_METADATA_DEPENDENCY_AUDIT.md) stops at
`lib/regex_internal.h:31: #include <stdcountof.h>` while processing
`lib/regex.c` in nano 9.3. The lock names nano's gnulib snapshot by exact
archive SHA-256, not an invented gnulib commit. It identifies
`lib/stdcountof.in.h` as a template, not a usable generated header.
The pinned gettext 1.0 archive was available and its two gnulib
`stdcountof.in.h` templates were checked: the portability macro yields a
`size_t` count and attempts to reject pointer operands on supporting
compilers. The exact template hashes and inventory are recorded in
[ARRAY_COUNT_SOURCE_INVENTORY.json](ARRAY_COUNT_SOURCE_INVENTORY.json).
Nano's archive was not available in this workspace for a fresh lexical
scan; that JSON distinguishes inherited FM150 header evidence from the
fresh gettext scan. Before implementation, run the local inventory against
the exact nano archive (command below) and review all actual call forms.
Curses, libiconv's generated header, and gettext's configuration remain
independent blockers. This is not a new full dependency audit.

`stdcountof.h` is a GNU portability interface, **not a C23 standard
header**. WG14 N3369 (2024) proposed an array-length operator for C2Y;
later work uses other spellings including `_Countof`. See
<https://www.open-std.org/jtc1/sc22/wg14/www/docs/n3369.pdf>.
AnkaCC remains a C23 compiler under development with documented
protection-related restrictions; this selected compatibility extension
does not claim C2Y conformance. Do not advertise a fictitious C23 header
version macro or enable unreviewed host configure features.

## Existing Anka knowledge

Array size is already part of the language/compiler type, not information
that needs to be obtained from the kernel:
- Both `userspace/system/compiler/ankacc2_stage3.c` and
  `ankacc2_abi2.c` implement `qaarray`, `qaelem`, `qacount`,
  and `qamake`. The type record retains the element descriptor, outer
  count, complete byte size and nesting. `qacount` reads the 30-bit count
  field. `qamake` checks the selected element-count, byte and depth
  policies. Omitted bounds are completed through existing declaration and
  initializer paths.
- TC139 already models the canonical `TDArray(element,count)`,
  `NAType`, `na_array`, `na_decay`, `na_parameter`, `na_type_alias`,
  `na_array_completion` and `na_sizeof` contracts. TC137 defines the
  target's `td_size_type() = TDULong` (64-bit unsigned long).
- Protected allocation extent is an independent runtime access bound.
  It is not a C array type, does not preserve the original outer
  dimension after decay, and may span a different object or subobject.
  A pointer value never becomes an eligible array operand by having a
  particular protected extent. No change to pointer authentication,
  bounds, layout, AOM, CPU, native events or the kernel is needed.

## Selected contract

For a complete fixed-bound, well-typed array `T[N]`, the result is the
stored **outer** dimension N, with type `size_t`. It is a C integer
constant expression, not a function call or a quotient at runtime.
The existing checked canonical element/type graph is an input to the
model; TC151 checks the outer descriptor agrees with TC139 reconstruction
including exact bytes, alignment, depth, and selected limits. It does not
re-prove the compiler or all recursive descriptor construction.

| Operand | Result or refusal |
|---|---|
| `int a[7]`; `countof(a)` | 7, not 56 bytes |
| `int a[3][4]`; `countof(a)` | 3, not 12 or 96 |
| `countof(a[0])` | 4 |
| `int (*p)[4]`; `countof(*p)` | 4, independent of pointer value, with no pointer read/check/dereference at runtime |
| `countof(p)`, `countof(&a)`, `countof(a+0)` | Reject: pointer, not array |
| `void f(int a[7])` then `countof(a)` | Reject: parameter adjusted to pointer |
| `typedef int Row[4]`; array declared via alias | 4 |
| `countof("abc")` | 4, including terminating NUL |
| Array of protected pointers or padded structures | Outer element count, not width or padding |
| Completed inferred array or array member | The selected checked array type's bound |
| Incomplete, flexible, zero-bound or invalid element type | Reject |
| Variably modified/VLA operand | Explicitly outside the selected TC151 profile; no speculative evaluation or guessed bounds |

Only the top-level conversion to pointer is suppressed; normal C type
rules inside the expression still apply. Syntax, type and constraint
checking is mandatory even when the operand has no runtime evaluation.
For example, `countof(*(p++))` can select four for a correctly typed
pointer-to-row operand; it does not increment p. A malformed operand,
unknown symbol or invalid index type must still be rejected. This is a
type query, not authorization to access a live object. A fixed-bound
type-name operand is also modeled; the eventual reserved intrinsic must
distinguish type names from expressions via existing grammar, with no
unreviewed new public keyword. More general C2Y VLA rules are not being
implemented (including a VM inner type under fixed outer type).

The target-owned header should use a guarded `countof` macro routed to
one compiler-reserved intrinsic (suggested `__anka_countof`, following
TC146). Preserve the complete original operand token sequence, including
nested commas where the supported grammar permits it; do not import the
host's `stdcountof.h`, GNU `typeof`/bit-field fallback or a pointer-permissive
`sizeof(a)/sizeof(a[0])` macro. A macro may pass the tokens once without
evaluating them. A fixed-bound operand is **evaluated zero times**.

## Lowering and resources

Both compiler paths must produce the same typed immediate or refuse
compilation. Operand lowering emits no loads, stores, runtime calls,
pointer checks, allocations, operand relocations or authority changes.
This does not ban instructions necessary to materialize or use the
result. The same value must flow through constant-expression contexts
(array bounds, enumerators, static initialization, supported static
assertions) and ordinary expressions. An unevaluated operand must not
publish temporary side effects, change diagnostics into valid code, or
leak compiler scratch/reservation state. No new artifact ABI or instruction
format is required.

Use the existing selected compiler/structures profiles for array element
count, object bytes, type depth, descriptor capacity, compiler work and
scratch, with checked arithmetic. The 30-bit representation ceiling
(2^30 - 1) is independent of the configurable policy. No extra TC151
array or recursion limit is introduced. Compile-time work remains charged
on a failed admission; temporary query reservations unwind exactly to the
compiler-owned prior snapshot, with sticky failure, no refund of work,
and no failed AOM publication. The resource model is an abstract
single-reservation transaction relying on trusted compiler snapshots and
existing module validation; it is not a new resource allocator.

## Kleis gates

| Family | Positive | Hostile |
|---|---:|---:|
| shape | 57 | 57 |
| operand | 41 | 41 |
| lowering | 45 | 45 |
| resources | 20 | 20 |
| surface | 25 | 25 |
| **Total** | **188** | **188** |

The surface model consumes the result of the separately checked operand query; it does not duplicate the C type checker or claim end-to-end PP/compiler correspondence.

The generated hostile examples are exact negations of their positive
partners. They must be explicitly disproved by Kleis/Z3. Unknown, parse
or import errors, partial results, missing/duplicate names, timeout and
generic failure do not count as proof. There are no new axioms or
assumptions. The eleven imported non-TC151 theories are pinned in
[ARRAY_COUNT_PREDECESSORS.json](ARRAY_COUNT_PREDECESSORS.json) and must
remain unchanged. Concrete checked-input witnesses establish the model's
behavior; implementation correspondence and the existing exact compiler
fixed point are separate acceptance obligations.

Run the formal-only selector:

```bash
bash scripts/check-anka110-array-count.sh
```

The existing `KLEIS_BIN`, `KLEIS_ROOT`, and `KLEIS_TIMEOUT_SECS`
select the solver and timeout; defaults follow the preceding gates. The
exclusive `--only-array-count` selector is also included exactly once
in the default gate.

Fresh lexical scan (local archive path, no network or compilation):

```bash
python3 scripts/audit-anka110-array-count-sources.py \
  --nano-archive "$HOME/Downloads/nano-9.3.tar.xz" \
  --gettext-archive third_party/distfiles/gettext-1.0.tar.xz \
  --output target/array-count-source-inventory.json
```

Create the output parent first if necessary, or use another accessible
path. Omit the gettext option if its archive is unavailable; the scanner
accepts either or both. The existing configurable archive limits apply,
and wrong archive length/hash is refused before scanning. The inventory
is lexical, not active configuration or successful compilation.

## Runtime acceptance docket

The formal checkpoint remains the contract. See [TC151 implementation](ARRAY_COUNT_RUNTIME.md) for the subsequent header/compiler changes and [completed developer acceptance](ARRAY_COUNT_ACCEPTANCE.md), including corrected-Kleis revalidation and full ordinary regression. The fresh pinned dependency audit remains pending.

1. Review the fresh pinned source inventory. Implement only the target
   header and necessary compiler type-query lowering in both AnkaCC paths.
2. Add native diagnostic and protected guest witnesses for all selected
   contexts, pointer refusal, inferred/multidimensional/qualified sizes,
   side-effect suppression, malformed operands and configured-limit
   refusal. Test the constant-expression path as well as ordinary use.
3. Require both compiler paths to agree, the exact complete-byte compiler
   fixed point, storage preflight, and laptop regression. No remote Rust
   compilation or Rust tests.
4. Rerun the actual pinned GNU dependency audit to find the next blocker.
   This formal checkpoint alone changes neither regex nor nano acceptance.
