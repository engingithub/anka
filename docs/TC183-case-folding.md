# TC183 — GNU case folding and functions returning pointers to arrays

The developer laptop passed `TC183 --all`. Stage3 and ABI2 each passed
29 cases and the exact CC2 fixed point matched. In the separate native
GNU audit, the [case-folding-only variant](../third_party/gnu-regex/case-folding-port.json)
provides `case_folded_counterparts` for the protected-index regex unit.
Three gettext imports still prevent the full regex link.

## Why verify failed

On `d88cbbd`, both compilers stopped with status 10 at cursor 18231
after PP136 expanded the first `verify` in nano 9.3's `lib/localeinfo.c`.
GNU's fallback declaration encodes the assertion in an array bound.
Replacing that bound with 1 still reproduced the failure.

```c
extern int (*f(void))[1];
```

The parser expected the closing parenthesis of the grouped declarator
after `f`. It encountered the opening parenthesis of the parameter list.
An object pointer to an array, an ordinary function returning a pointer
and the original assertion bound on an array declaration all compiled
independently.

Both paths now parse the inner parameter list and apply the outer array
bound to the return type. Function registration retains the parameter
signature and the result points to a complete array. A caller and provider
that disagree on the returned row width fail linking with status 5.
The change reuses the existing protected call ABI and pointer checks.
The ISA, Fabric, runtime, relocation format and `scoped_pointers.rs`
remain unchanged.

## Source selection and remaining work

The complete upstream `lib/localeinfo.c` now reaches `mbszero` with
status 7 at cursor 18462. Its initialization code also uses array
compound literals and `strcoll`. The separate stock regex probe still
stops at `lib/regcomp.c:2614` with status 9 at cursor 688480.

The [opt-in adapter](../scripts/anka_regex_case_folding.py) checks the
archive, recipe, original member and derived source hashes. It removes
`init_localeinfo` and its two helpers in memory before preprocessing.
It retains the license, includes, both GNU verification expressions,
the conditional table and the folding function. Reversing either
comparison independently produced status 13 with no module on either
path. Both compilers emitted the same 23,072-byte module for the
selected variant.

The [provider audit](../scripts/test_anka110_regex_providers.py) checks
both module orders for each C32 selection. The new module imports
`btoc32`, `c32toupper`, `c32tolower` and `__anka_mb_cur_max`. All four
already have compatible providers.

| Native audit | [TC182 selection](TC182-regex-providers.md) | With folding |
| --- | ---: | ---: |
| Matched direct regex imports | 33 of 37 | 34 of 37 |
| Compatible direct and transitive references per selection | 103 | 108 |
| Provider modules with Anka C32 helpers | 31 | 32 |
| Provider modules with GNU C32 helpers | 30 | 31 |

Both provider sets link with a minimal entry. Adding regex returns
status 4 with no image. The missing symbols are `libintl_gettext`,
`libintl_dcgettext` and `libintl_dcngettext`. PP136 stops at offset
18141 in generated `libgnuintl.h` for all three units and their shared
`dcigettext` dependency under the current diagnostic configuration.

## Verification and acceptance

Before implementation, Z3 verified all 31 [Kleis assertions](../theories/anka110_case_folding.kleis)
and disproved their 31 negations. The native verify fixture passed at
268 bytes of PP output, expression depth 8 and control work 15. Reducing
each allowance independently by one caused refusal without output.
The compiler uses the existing configurable resource policies.

The [shared laptop suite](../src/anka64/userspace_rebuild/case_folding_tests.rs)
covers 12 exits with 42, three protection faults, 12 compiler refusals
and two linker refusals. Both paths completed in 684.6419545 seconds.
The focused Rust test finished in 684.66 seconds with one passed, zero
failed, zero ignored and 2,751 filtered out.

A separate host diagnostic exercised the folding source with Anka case
functions and Unicode tables under controlled locale profiles. It checked
1,112,194 inputs across ASCII, Unicode scalar values and WEOF, including
output bounds and duplicate exclusion. Guest execution of GNU regex
remains open.

## Reproducing the checks

The laptop suite uses Kleis and its stdlib. The separate GNU audit uses
the pinned nano archive. Supplying both dependency archives enables the
gettext probes.

```sh
bash scripts/check-anka110-case-folding-runtime.sh --all

ANKA_NANO_ARCHIVE=/path/to/nano-9.3.tar.xz \
ANKA_GETTEXT_ARCHIVE=/path/to/gettext-1.0.tar.xz \
ANKA_LIBICONV_ARCHIVE=/path/to/libiconv-1.19.1.tar.gz \
bash scripts/check-anka110-case-folding-runtime.sh --gnu
```
