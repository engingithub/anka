# Nano 9.3: concrete Anka gaps

**TC137 formalization update, 2026-12-13:** [contracts](TYPES_INTEGERS.md) now cover G02, G04 and the compiler source-admission part of G12. The rows below still describe current implementation gaps. Declaration/linkage classification is included; G06 per-instance storage and lifetime are not yet formalized or implemented by TC137.

Audit baseline: Anka main `8e6fc92ab93bad5f7e475e3d458678ecd67410fa`, 2026-12-13.
[Target configuration](NANO_TARGET_CONFIGURATION.md) pins the archive and feature
selection. Full nano preprocessing currently stops at `definitions.h:62`, missing
`dirent.h`, in all 16 editor units. The compiler results below are separate small
native probes of the actual two compilers, not full nano or guest acceptance.

**Next implementation: apply the TC137 type/declaration and integer contracts,
reusing the typedef, enum and structure support that already exists. Implement
configurable compiler input admission across the audited path alongside it.**
The audit and formal package change neither compiler nor runtime behavior.

## Existing support to preserve

The paired probes accept scalar typedefs, named enums with simple enumerators,
a separate `struct` definition followed by its typedef, local protected
structures, declarations following statements, `(void)` parameter lists,
hexadecimal integer literals, ordinary `void *` conversions and an `argc/argv`
entry declaration. Status zero establishes parsing/emission of these probes,
not general conformance or launcher delivery of nano arguments.

TC133 checked division/remainder, TC134 string literals and byte library, TC135
local/nested aggregates and typed copies, GF130 file operations/saving and DR132
directory trees are accepted foundations. They should not be implemented again.
In particular, "typedefs missing", "enums missing", "structures missing" and
"we need a file save operation" are inaccurate descriptions of the current work.

## Gaps and acceptance targets

All nano locations refer to the pinned, unmodified archive. Probe status pairs
are Stage-3 / ABI-2. A refusal alone does not establish a protection conflict.

| Gap | Concrete evidence | Required work / acceptance | Kleis |
|---|---|---|---|
| G01 — Target headers and configuration | All 16 full units stop at `definitions.h:62` `<dirent.h>` (PP status 2). The same header unconditionally includes regex, signal, stdlib, stat and curses headers. | Bind real headers to implemented adapters; preserve full UTF-8/NLS/editor intent. Track config/gnulib unknowns. Advance every full unit and record the next actual blocker. | Reuse PP136 header lookup. New library authority/lifetime behavior needs its own contracts. |
| G02 — Types, qualifiers and declaration forms | `definitions.h:280` uses `typedef enum {...} name`; `:472` uses inline `typedef struct`. Both isolated forms reject 10/10. `const` parameter rejects 10/10; `volatile`, `unsigned`, `short`, `long`, `_Bool` probes reject 9/9; multiple declarators reject 10/10. | Extend existing aliases/enums/TC135 layouts. Define widths, ranks, promotions, conversions, compatible declarations, qualifiers, enum constant expressions and standard typedefs. No textual erasure of `const`/`volatile` or signed-int stand-in for `size_t`. | TC137 formalized; compiler implementation and guest acceptance remain open. |
| G03 — Remaining expressions and control flow | Nano uses `for` (`chars.c:306`), `do` macro (`definitions.h:100`), switch, break/continue, `?:` (`nano.c:77`), `++` (`nano.c:193`), compound assignment (`definitions.h:105`), casts. Probes reject in both paths; unary `!`/`~` reject 1/1. | Group the ordinary operator/control-flow work; prove evaluation order, single evaluation of compound-assignment lvalues, control transfer and checked arithmetic. Retain existing logical/comparison/division/subscript behavior. | Yes; use current short-circuit/arithmetic/array contracts as foundations. |
| G04 — Integer literal correctness | Additional grammar controls: `0644` compiles but raw scalar diagnostic returns 644 instead of 420; invalid `09` compiles as 9. `42U` rejects 4/4. Hex `0x2a` works. These controls are **not claimed as direct octal/suffix uses in the 16 editor units**. | Correct token bases, invalid digits, suffix/type selection and boundary values as part of the integer model. PP136's `#if` evaluator is separate from the C lexer. | TC137 literal/conversion/arithmetic pairs formalized; lexer/lowering fixes remain open. |
| G05 — Same-object pointer operations | `chars.c:613,624` subtracts pointers; `:492` orders pointers while scanning backward. Minimal subtraction/ordering probes reject 9/9. | Define difference and ordering for compatible views of the same live object, bounds/one-past cases and representable differences; refuse unauthorized/unrelated/stale pointers. No conversion to fabricated integer addresses. | Yes; extend existing pointer/view/lifetime contracts. |
| G06 — Global/static objects and linkage | `global.c:33` onward and `prototypes.h` externs; `nano.c:352` static local, `rcfile.c:41` static table. Global probe rejects 14/14; extern 10/10; static local 9/9; static function 10/10. | Per-instance initialized storage, cross-module identity, internal/external linkage, zero/null and typed pointer initialization, lifetime, isolation and failure-atomic publication. | Yes; reuse TC135 layout/initialization/typed-copy evidence. |
| G07 — Calls, callbacks and argument transport | `definitions.h:628,643` function fields; `browser.c:100` qsort comparator; `prototypes.h:456` do_prompt; `:626` statusline varargs. Callback/variadic probes reject 10/10. Four fixed arguments compile; five reject 12/12. | Authentic code capabilities/signatures, indirect calls, extended fixed-argument calling convention and typed variadics. Four-argument limit is a current ABI/parser boundary, not a knob to raise in isolation. | Yes; call/return authority, signature and transport contracts across compiler/linker/loader/runtime. |
| G08 — Allocation and pointer-bearing algorithms | `utils.c:294` nrealloc; `files.c` grows pointer collections; `browser.c:100` sorts `char *` entries with qsort. | Reuse malloc/free. Add failure-preserving realloc, correct aliases/lifetime and pointer-aware moves/sorts. Distinguish byte buffers from arrays containing protected pointers. | Yes for new relocation/generic typed-copy semantics; TC134/TC135 are existing foundations. |
| G09 — libc/gnulib services | Current stdlib has only malloc/free; nano needs formatted I/O/stdio, errno, getopt, regex, glob, paths, locale, clocks, etc. src Makefile links libgnu.a and configured dependencies. | Specify actual needed APIs and target signatures; select gnulib replacements/wrappers against that ABI. Extend standard headers alongside real implementations. No host or no-op replacements counted as acceptance. | New semantics as needed; pure source/dependency inventory itself needs no proof. |
| G10 — File/directory and process adapters | `browser.c:56,84,401` readdir/opendir; `files.c` file streams/stat/temp/rename; `text.c` tool execution; getenv/pwd calls and NLS data lookup. | Adapt existing GF130/DR132 operations to explicit delegated authority, bounded directory iteration and contention; map metadata and error behavior. Define authorized tool launch/pipes/wait, identity/environment and resource paths. Saving already exists; stream/POSIX integration is the gap. | Reuse file/directory contracts; add contracts for genuinely new adapter behavior. |
| G11 — Unicode and interactive terminal | `chars.c` uses wide character classification/width; `nano.c:1863` locale/codeset; curses APIs are used throughout winio. | UTF-8 decoding, multibyte conversion, character width/case/locale and real curses behavior over authenticated browser sessions; input, resize, rendering, disconnect/reconnect and cleanup. Byte strings alone do not provide this. | Yes for new runtime/session semantics; preserve previously documented browser-terminal requirements. |
| G12 — Source/resources and complete build | Stage-3 and service paths have separate downstream bounds; details below. Full nano includes libraries beyond the 16 editor units. | Trace one immutable resource selection through preprocessing, compiler, linker, publication and execution. Measure effective source, tables, artifacts and live usage after headers work. Finish real guest build and interactive save/reopen acceptance. | TC137 source-policy/transport pairs formalized; complete-path implementation and measurements remain open. |

## Resource path: known limits, not guesses

| Stage / consumer | Observed bound or selection | Classification and consequence |
|---|---|---|
| PP136 bundle → ankapp | `config/preprocessing.conf`: 8 MiB source/output, 32 MiB workspace; all 19 settings transported and validated; selected native output 1 MiB | Configurable operator budgets already implemented. Does not enlarge downstream compiler input. |
| CC_A → extended bootstrap C compiler | `config/compiler-run.conf` version 2, `bootstrap_source_bytes=131072`, including 8-byte envelope | Configurable **bootstrap** admission only. It is not Stage-3 application's source policy. |
| Stage-3 source loader | `dev_compiler.rs:45` `DEVELOPMENT_COMPILER_SOURCE_SIZE=0x10000`; `:403` allows only named fixed source sizes; strict adapter requires this one | Incidental/operator size restriction still hardcoded. Usable source is 65,528 bytes; must become a validated selection across callers and geometry. |
| Stage-3 preprocess and publication | `compiler_adapter.rs:238` passes 65,528 as PP output reservation; `:327` validates the same bound | Hidden earlier and later enforcement of the same ceiling. Changing the parser's buffer alone is ineffective. |
| ABI-2 compiler-construction source | `dev_compiler.rs:46` `BOOTSTRAP_PRODUCER_SOURCE_SIZE=0x20000` | Separate fixed 131,072-byte construction envelope. Audit the full self-build path before changing it. |
| ABI-2 ordinary service input | `resources/growth/workspace.rs:8` `DIRECTORY_SOURCE_LIMIT=1024*1024-8`; loader and input custody enforce it | Current fixed 1,048,568-byte payload policy, not a guarantee that expanded nano/gnulib fits. Existing source-growth/page arithmetic and charged storage should be reused. |
| Compiler tables, output and metadata | Existing bootstrap-table/workspace directories, output growth and protected module evidence | Measure configured source and emitted artifacts. Don't invent a successful nano size from the early include failure. |
| Application and protected structures | `config/application-run.conf`, `config/structures.conf`: stacks, rounds/dispatch, frame/object/shape tracking, live locals | Existing configurable budgets plus representation bounds. Counts must include live and retained allocations; preserve custody/quota checks. |
| Fixed argument count | Both compilers' `q48` reject a fifth fixed parameter; paired controls verify it | Calling-convention boundary needing ABI work, not a source/output budget or arbitrary environment override. |

Four raw source files alone exceed 65,528 bytes: `files.c` 76,650, `nano.c` 73,494,
`text.c` 95,354 and `winio.c` 114,000. This establishes workload scale, **not** a
claim that their final preprocessed sizes are identical: excluded branches,
included headers and macro expansion change effective input. Those final sizes
are not yet measurable because preprocessing stops at the missing header.

For resource implementation, extend a selected policy through PP output
reservation → immutable effective-source custody → compiler source backing and
table geometry → artifact validation/publication, in both profiles. Test exact
selected boundaries, refusal before copying/allocation, unchanged spent-work and
retained-capacity accounting, and real sources larger than 64 KiB. No clipping,
source rewriting, silent clamping, or fixed higher literal as the final repair.

## Work order and proof boundary

1. Formalize the G02 type/declaration additions and G04 numeric tokens/conversions.
   Keep supported typedef/enum/TC135 paths as regression controls. Record type
   choices before producing limits/stdint/stddef/other target declarations.
2. Complete the resource preflight and make application/compiler input policy
   coherent across the enforcing layers above. Extend existing accounting
   contracts only where behavior changes. This can proceed alongside type work.
3. Add ordinary expressions/control flow and same-object pointer operations;
   then globals/static storage and the wider call/variadic path, retaining the
   roadmap's dependency order. Nano-derived headers and functions should determine
   grouping, not one PR per small operator.
4. Implement truthful library/header adapters, select the gnulib/curses/NLS
   dependency builds, and rerun all units as blockers move. Keep runtime/terminal
   integration and interactive durability acceptance visible throughout.

There is **no Kleis change in this audit**: configuration selection, source
inspection and native diagnostics do not introduce new Anka semantics. The next
implementation slices do. Use the appropriate existing contracts as their base.

Unsupported C has not been declared intrinsically unsafe. Pointer operations,
callbacks, realloc and qsort require concrete protected implementations; any
necessary upstream adaptation must name the actual invariant and preserve the
editor function. No upstream source change is made here, so the adaptation ledger
for this checkpoint is empty.
