# TC182 — Protected struct values and GNU regex providers

The developer laptop passed `TC182 --all`, including the exact CC2 fixed
point and all 28 cases on each compiler path. The separate native linker
audit found compatible providers for **33 of 37** imports in the
[protected-index regex unit](TC181-postfix-chain.md#link-boundary).
Four missing symbols still prevent linking and running GNU regex.

## Why GNU finalize failed

On `544e8d5`, both compilers stopped with status 4 at cursor 26536 in
the preprocessed nano 9.3 file `lib/malloc/dynarray_finalize.c`. After
the parenthesized type, the cast parser expected an operand and encountered
the opening brace of a compound literal. Replacing just that literal
with a named local in a diagnostic copy moved the error to the designated
literal at cursor 27023. Replacing both let both compilers finish.

Stage3 and ABI2 now recognize a brace after a parenthesized struct type
in protected applications. They build a private frame value using the
existing aggregate activation, zeroing, initializer and typed copy
operations. An assignment can read the old destination while evaluating
the initializer. Omitted pointer and integer fields receive null and
zero respectively. Protected pointer cells retain allocation identity,
permissions, bounds and lifetime checks.

This subset covers complete flat structs with integer or pointer fields.
It supports positional and designated initialization, member reads and
by-value arguments. Taking the address of the temporary or its fields
is unsupported, as are union, nested aggregate and array-field literals.
The ISA, Fabric, runtime, relocation format and `scoped_pointers.rs` are
unchanged. Both paths compiled the original GNU finalize source into
identical 20,416-byte modules.

## Provider audit

The [audit](../scripts/test_anka110_regex_providers.py) follows required
external symbols recursively, excludes local symbols and unused declarations,
and checks each group with `ankald` in both module orders. It tests the
Anka and GNU C32 lookup and application helpers as alternative selections.
The Anka selection reaches 31 provider modules and the GNU selection 30.
Each set links with a minimal entry. Adding regex returns linker status 4
with no output in both orders.

| Result per selection | Before TC182 | After TC182 |
| --- | ---: | ---: |
| Direct imports with compatible providers | 32 | 33 |
| Compatible direct and transitive references | 101 | 103 |
| Missing direct imports | 5 | 4 |
| Missing imports from selected providers | 0 | 0 |

The two new references connect regex to `_gl_dynarray_finalize` and
finalize to `memcpy`. A separate caller linked with the genuine provider.
Changing the result layout failed with status 9. Omitting the string
provider failed with status 4. Neither failure produced an image.

### Remaining imports

- **`case_folded_counterparts`** comes from nano's `lib/localeinfo.c`,
  outside the selected recipe. Both compilers stop in an expanded
  `verify` declaration at cursor 18231 with status 10. The file also uses
  array compound literals and `strcoll`. An isolated function and table
  matched the import ABI and linked against existing `btoc32`,
  `c32toupper`, `c32tolower` and `__anka_mb_cur_max` providers.
- **`libintl_gettext`, `libintl_dcgettext` and `libintl_dcngettext`**
  require GNU gettext. Under the partial target configuration, PP136
  stops for all three units and their shared `dcigettext` dependency in
  generated `libgnuintl.h` near the `varargs.h` include, status 2 at
  offset 18141. The runtime dependency chain remains unverified beyond
  that point.

A diagnostic link combining the isolated function and the test-only NLS
sentinels succeeded with both C32 selections. This checks interfaces and
relocations only. Neither diagnostic substitute counts toward the 33.
The audit does not establish GNU regex execution or gettext behavior.

## Verification and resource limits

Before compiler changes, Z3 verified all 28 [Kleis assertions](../theories/anka110_struct_values.kleis)
and disproved their 28 negations. The [shared cases](../src/anka64/userspace_rebuild/struct_values_tests.rs)
cover 13 exits with 42, four protection faults and 11 compile refusals.
The native suite compared and linked the admitted modules and checked
refusal without output. It also checked exact and one-short PP output,
expression depth and control work limits. Field traversal charges the
configured control work budget.

The laptop reported 663.912262375 seconds for both paths. The focused
Rust test finished in 663.93 seconds with one passed, zero failed, zero
ignored and 2,749 filtered out.

Stock nano 9.3 still stops at `lib/regcomp.c:2614` with status 9 at
cursor 688480. The explicit [protected-index variant](../third_party/gnu-regex/index-port.json)
retains TC181's 5,519,296-byte AOM and SHA-256. The separate
[GNU audit policy](pp136-workspace/regex-providers-compiler-run.conf)
sets `large_application_output_bytes` to 8 MiB because linker profile 3
also applies this limit to input modules. The compiler output arena
defaults to 12 MiB through `ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES`.
Ordinary compiler limits are unchanged.

## Reproducing the checks

The focused laptop suite uses Kleis and its stdlib. GNU archive probes
run separately. Supply both dependency archives to include the gettext
source probes. The GNU run writes `providers.json` in its results directory
with module hashes, provider selections and individual group results.

```sh
bash scripts/check-anka110-struct-values-runtime.sh --all

ANKA_NANO_ARCHIVE=/path/to/nano-9.3.tar.xz \
ANKA_GETTEXT_ARCHIVE=/path/to/gettext-1.0.tar.xz \
ANKA_LIBICONV_ARCHIVE=/path/to/libiconv-1.19.1.tar.gz \
bash scripts/check-anka110-struct-values-runtime.sh --gnu
```
