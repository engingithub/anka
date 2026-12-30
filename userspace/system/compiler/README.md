# AnkaCC, AnkaPP and AnkaLD

[TC156 protected scalar bit-fields](../../../docs/BIT_FIELDS_RUNTIME.md) extends both producers with checked width, allocation-unit layout, promoted field expressions and typed masked aggregate leaves. Complete exported bit-field types use ATY1 v7 (ordinary descriptors retain v6). Native checks and [corrected laptop acceptance](../../../docs/BIT_FIELDS_CORRECTED_LAPTOP_VERIFICATION.json) passed: exact guest fixed point, both protected execution paths, and the formerly failing TC144 mutation test. A new full regression is deferred to the next integration checkpoint; a fresh pinned dependency audit remains pending.

[TC152 integer header](../../../docs/INTEGER_HEADER_RUNTIME.md) adds target
`stdint.h` and checked constant expansion in the shared PP136 preprocessor,
without changing the two compiler emitters or integer/pointer ABI. Native
checks and [laptop exact fixed point, protected guest acceptance and full
regression](../../../docs/INTEGER_HEADER_ACCEPTANCE.md) passed.

[TC151 checked array count](../../../docs/ARRAY_COUNT_RUNTIME.md) provides the GNU
portability header `stdcountof.h` through both compiler paths (native diagnostics
passed; exact [laptop fixed point, guest acceptance, full regression and corrected-Kleis revalidation](../../../docs/ARRAY_COUNT_ACCEPTANCE.md) passed).

**AnkaCC is a self-hosting C23 compiler under development for Anka64, with
documented protection-related restrictions.** The language target is ISO/IEC
9899:2024. AnkaCC2 is its second-generation implementation. The compiler
and its tools construct protected artifacts, not unrestricted native addresses
or host object files.

The [C23 convergence roadmap](../../../docs/C_COMPILER_CONVERGENCE.md) defines
the protection-first compatibility policy and tracks remaining language,
library and environment requirements. Neither full freestanding nor full
hosted ISO C23 conformance is claimed at present.

## Toolchain sources and construction paths

| Source | Responsibility |
| --- | --- |
| [ankapp.c](ankapp.c) | Preprocessor with explicitly authorized source/header bindings |
| [ankacc2_stage1.c](ankacc2_stage1.c), [ankacc2_stage2.c](ankacc2_stage2.c) | Earlier bootstrap checkpoints |
| [ankacc2_stage3.c](ankacc2_stage3.c) | Active self-hosted compiler lineage and protected Stage-3 construction |
| [ankacc2_abi2.c](ankacc2_abi2.c) | ABI-2 compiler-service path |
| [ankald.c](ankald.c) | Protected module linker |

The Rust reference bootstrap constructs the active CC_B lineage; the
self-hosted compiler rebuilds itself. Stage-3 and ABI-2 are both tested by
actual protected guest construction, linking, publication and fresh launch.
The exact fixed point compares the complete compiler AOM and linked image
bytes; matching only output sizes or a normalized digest is insufficient.
The protected service must preserve the same source identity, compiler
semantics, resource and admission boundaries. Host compilation used for
isolated diagnostics is not a substitute for guest construction.

## Supported language and library work

| Area | Current accepted scope |
| --- | --- |
| Translation | Authorized source bundles, object/function/variadic macros, conditionals, continuation, stringizing, paste and bound include resolution |
| Integer data model | Documented widths and ranks, promotions, signed and unsigned arithmetic, checked division/remainder, casts, shifts and comparisons; C23 checked add/subtract/multiply |
| Expressions and control | Short-circuit evaluation, typed subscripts, scalar casts and comparisons, conditional expressions, compound assignments, increments, loops, switch, break and continue |
| Objects and storage | Structures and unions, typed metadata-preserving copies in supported forms, arrays including multidimensional declarations and pointer-to-array forms, static locals, globals, and linkage |
| Calls | Protected function pointers, extended fixed arguments and typed variadics |
| Target libraries | Strings, selected locale/Unicode, protected file/directory adapters, stdio and checked formatting, ordinary local signal adapter |

Individual scopes and evidence are documented in the
[C23 inventory](../../../docs/C_COMPILER_CONVERGENCE.md),
[TC144 calls acceptance](../../../docs/CALLS_ACCEPTANCE.md),
[TC145 stdio acceptance](../../../docs/STDIO_FORMATTING_ACCEPTANCE.md),
[TC146 checked integer acceptance](../../../docs/CHECKED_INTEGER_ACCEPTANCE.md)
and [SA148 signal adapter acceptance](../../../docs/SIGNAL_ADAPTER_ACCEPTANCE.md).

[TC168](../../../docs/TC168-pointer-order.md) adds relational comparison for
compatible data pointers in the same authenticated allocation and exact view.
Both guest paths passed the TC168 laptop suite.
[TC169](../../../docs/TC169-pointer-difference.md) adds signed pointer
difference in elements within that view. Formal and native checks passed.
The laptop verified the exact CC2 fixed point and all 29 TC169 cases on
both protected guest paths.

[TC170](../../../docs/TC170-aggregate-parameters.md) adds fixed by-value
struct and union parameters. Both compilers capture the value at argument
evaluation and copy it into an independent callee local. Formal and native
checks passed. The laptop verified the exact CC2 fixed point and all 34
cases on both Stage3 and ABI2.

[TC171](../../../docs/TC171-calloc.md) adds checked `calloc` using the
existing protected zeroing heap service. Select bootstrap counts and the
byte reservation with `ANKA_COMPILER_RUN_CONFIG`. The default function
capacity is 512. Native and formal checks passed. The laptop verified
the exact CC2 fixed point and all 34 cases on both Stage3 and ABI2.

[TC172](../../../docs/TC172-function-parameters.md) adjusts function
parameters such as `int (fn(int))` to the existing protected callback type.
Both paths use the selected expression depth and call budgets. Formal
and native checks passed. The laptop verified the exact CC2
fixed point and all 45 cases on both Stage3 and ABI2.

[TC173](../../../docs/TC173-braced-strings.md) supports braced string
initializers for automatic and static character arrays. Array dimensions
and byte budgets use the selected structures profile. Formal and native
checks passed. The laptop verified the exact CC2 fixed point and all 46
cases on both Stage3 and ABI2.

[TC174](../../../docs/TC174-sizeof-strings.md) folds `sizeof "text"` and
grouped or adjacent ordinary strings in integer constant expressions.
Both paths count decoded bytes plus one terminator without emitting the
literal. The selected structures and compiler-run profiles govern capacity.
ABI2 now needs at least 257 bootstrap function entries. The laptop
verified the exact CC2 fixed point and all 49 TC174 cases on Stage3
and ABI2 with `--guest-only`.

[TC175](../../../docs/TC175-abort.md) lowers direct `abort()` calls to
protected SYS_ABORT (41). The terminal result is `Aborted`, with WAIT
tag 4 and detail 0. A standalone call terminates its control-flow path.
Code space and parser work use the selected compiler-run policy.
Laptop acceptance verified the exact CC2 fixed point and all 43 cases
on both Stage3 and ABI2.

[TC176](../../../docs/TC176-btowc.md) uses ordinary signed scalar calls
for `btowc` and `btoc32` in Stage3 and ABI2. Link `userspace/lib/btowc.c`
once. Both symbols can be used as function pointers. Laptop acceptance
verified the exact CC2 fixed point and all 36 cases on both paths.

[TC177](../../../docs/TC177-loop-termination.md) lets a non-void function
end with a for loop whose condition is omitted and which has no break
targeting it. Both paths reuse the existing control-flow budgets. Switch
dispatch and goto edges conservatively restrict the new inference.
Laptop acceptance verified the exact CC2 fixed point and all 51 cases
on both Stage3 and ABI2.

[TC178](../../../docs/TC178-fallthrough.md) selects the guarded gnulib
fallback in the shared diagnostic config.h. Stage3 and ABI2 compile
the resulting `((void) 0)` using TC167. Ordinary source still needs
its own declarations or macros. The laptop verified the exact CC2
fixed point and all 35 cases on both Stage3 and ABI2.

[TC179](../../../docs/TC179-regex-index.md) uses an addressable Idx
snapshot for GNU regex callbacks. Both paths use ordinary protected
data pointers. The opt-in source port leaves integer-pointer conversions
unsupported. The laptop verified the exact CC2 fixed point and all
31 cases on both Stage3 and ABI2.

[TC180](../../../docs/TC180-callback-storage.md) lets a pointer to a
callback cell pass through `void *`, including the first argument to
`realloc`. A function pointer itself remains ineligible. The laptop
verified the exact CC2 fixed point and all 24 cases on both Stage3 and
ABI2. Run `bash scripts/check-anka110-callback-storage-runtime.sh --all`
from the repository root for focused acceptance.

[TC181](../../../docs/TC181-postfix-chain.md) accepts `p++->more` and
`p--[0]` using the original protected pointer value. Both compilers
preserve qualified pointer cells and reject unsequenced pointer updates
and reads. The laptop verified the exact CC2 fixed point and all 30 cases
on both paths. The separate GNU probe compiled the full protected-index
unit to byte-identical AOMs.

[TC182](../../../docs/TC182-regex-providers.md) supports positional and
designated compound literals as protected flat struct values. Temporary
addresses remain unavailable. Both paths passed 28 laptop cases and the
exact CC2 fixed point. Run `bash scripts/check-anka110-struct-values-runtime.sh --all`
for focused acceptance. The separate `--gnu` audit reports 33 compatible
providers for 37 direct regex imports and records transitive dependencies.

[TC183](../../../docs/TC183-case-folding.md) accepts declarations such
as `extern int (*f(void))[1];` and preserves both GNU folding checks.
The laptop verified 29 cases per path and the exact CC2 fixed point with
`bash scripts/check-anka110-case-folding-runtime.sh --all`. The separate
`--gnu` mode selects the pinned folding-only variant and matches 34 of
37 direct regex imports. Full upstream localeinfo still stops at `mbszero`.

[TC184](../../../docs/TC184-gettext.md) links validated MO catalogs with
the native libc gettext provider. The laptop passed seven cases per path
and the exact CC2 fixed point with
`bash scripts/check-anka110-gettext-runtime.sh --all`. The separate
`--gnu` audit selects both case folding and native gettext. It resolves
all 37 protected-index regex imports with either C32 provider selection.
The guest cases exercise gettext with small catalogs. The full regex
unit was checked through linking only.

Remaining ordinary gaps include aggregate returns, unnamed aggregate
arguments in variadic calls, floating point, additional
declaration and initializer forms, broader standard headers,
language/library environment obligations and truthful dependency configuration.
Some C behavior may conflict with protection, but each such restriction must
be demonstrated rather than inferred merely from lack of implementation.
No POSIX kernel semantics are required for C23 development.

## Developer use

From the repository root, use a separate build directory rather than replacing
an existing selected runtime executable:

```bash
export CARGO_TARGET_DIR="$PWD/target/development-build"
cargo run --release --locked -- rebuild --run userspace/bin/protected_pointer_probe.c
```

The CLI accepts explicit `--include FILE` bindings by basename. It does not
fall back to a host C compiler, host libc or implicit host header search.
Multi-module reconstruction and preprocessing use authorized source identities
and dependencies; a local filename or object name is not launch authority.
Protected callable entry and raw process entry obey distinct ABIs.

## Resource profiles

The repository [config](../../../config) directory provides selected profiles
for compiler storage, compiler work and memory, linker and application
execution, preprocessing and feature-test policies. Select profiles
explicitly; changing a capacity does not change the protection contract or
make a failed admission successful without the required available authority
and storage. Use the `rebuild --storage-profile FILE` option for a reviewed
storage policy. See [compiler storage profiles](../../../docs/COMPILER_STORAGE_PROFILES.md).

<a id="compiler-trace-configuration"></a>
### Compiler trace configuration

The selected trace arena is charged before allocation and retired with its
owner. Transaction record capacity is selected by `CompilerTraceConfig::new`
through the resource-aware service configuration, or on the laptop trace gate
through `ANKA_SERVICE_TRACE_RECORDS`. The diagnosed provenance-read issue
was fixed by retiring the synchronous read's own record, not by increasing
the trace quota or dropping live/fault evidence. A different capacity requires
a fresh arena. See the [historical trace configuration and diagnostics](../../../docs/history/readme-2026-12-22/userspace__system__compiler.md#compiler-trace-configuration).

## Acceptance and next target

Keep formal checks, native diagnostics, storage preflights, the exact
fixed-point guest witness and the full ordinary regression distinct. The
selected SM149 runtime regression reran both compiler storage preflights and
the SA148 exact complete-byte fixed point; Stage-3 and ABI-2 each returned
42 on fresh local-adapter launches. See
[SM149 acceptance](../../../docs/SESSION_AUTHORITY_ACCEPTANCE.md) and the
[central acceptance records](../../../docs/ACCEPTANCE.md).

The active milestone is [nano 9.3](../../../docs/NANO_COMPILER_TARGET.md), not
a reduced demonstration application. The last [pinned audit](../../../docs/CHECKED_INTEGER_DEPENDENCY_AUDIT.md)
advances regex to `stdcountof.h`. With [trusted reference-terminal integration accepted](../../../docs/SIGNAL_TERMINAL_ACCEPTANCE.md), remeasure the dependency blockers before choosing the next C
or configuration work.

Earlier ABI-2 profiling, bootstrap and acceptance details remain in the
[previous compiler README](../../../docs/history/readme-2026-12-22/userspace__system__compiler.md).

### BA155 protected byte accesses

Both AnkaCC paths use existing PREAD/PWRITE at eligible TC134 byte-check
sites. Strict sealed-site admission and per-access checks retain the TC134
contract. Other intrinsic modes and ordinary protected scalar instructions
retain their original lowering. See [runtime acceptance](../../../docs/BYTE_ACCESS_RUNTIME.md).
