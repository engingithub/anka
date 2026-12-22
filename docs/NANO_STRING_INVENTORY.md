# Nano 9.3 string dependency inventory

TC134 first task, 2026-12-09 (America/Chicago). This inventory was generated from
Engin's supplied `nano-9.3.tar.xz`, not an editor rewritten for AnkaCC's then-supported language features.
Archive SHA-256:
`a9affc52c9596ee0682bcdd4ceb3c0b235eb221d83d733dfd9b0dff45897cb0d`.

The [machine-readable inventory](NANO_STRING_INVENTORY.json) records every matching
site with file, line and column, separates declarations/definitions from calls,
and pins each of the 18 `src/*.c`/`src/*.h` files. Its aggregate source hash is
`d3e98cb5c23e9db7f2f3513077253d61e1ae203e27307f3bcf14b284f3369d41`.

This is a **lexical inventory across all conditional branches**, not a configured
build, preprocessed call graph, runtime frequency measurement or proof of complete
library coverage. Comments, quoted text and preprocessing directives are masked.
Macro bodies/expansion and indirect calls are not enumerated; bundled `lib/`
selection and external dependencies need a later configured-build audit. Thus,
for example, translation macros are not counted as direct `gettext` calls.
A zero count means no direct call found by this catalog scan, not that nano can
never depend on that function.

## Direct byte-string and memory calls

These 17 names account for 532 lexical call sites. Counts guide regression
coverage; they do not establish compiler support. The complete single-PR scope
also includes related functions absent from this particular source scan; see
[TC134 scope and contracts](STRINGS.md).

| Function | Direct sites | Example in the supplied source |
|---|---:|---|
| `strcat` | 13 | `src/cut.c:91` |
| `strchr` | 14 | `src/chars.c:587` |
| `strcmp` | 202 | `src/browser.c:86` |
| `strcpy` | 12 | `src/cut.c:307` |
| `strlen` | 172 | `src/browser.c:50` |
| `strncmp` | 15 | `src/chars.c:493` |
| `strncpy` | 28 | `src/cut.c:397` |
| `strpbrk` | 1 | `src/utils.c:139` |
| `strrchr` | 5 | `src/browser.c:373` |
| `strstr` | 13 | `src/chars.c:126` |
| `strtok` | 7 | `src/text.c:2047` |
| `memcpy` | 7 | `src/help.c:411` |
| `memmove` | 26 | `src/chars.c:654` |
| `memset` | 3 | `src/files.c:190` |
| `strcasecmp` | 10 | `src/global.c:380` |
| `strcasestr` | 1 | `src/chars.c:478` |
| `strncasecmp` | 3 | `src/chars.c:457` |

`memmove` occurs in editing paths as well as character helpers. Its overlap
semantics are now [formalized](STRINGS_SEMANTICS.md), with plain-byte and protected
lifetime restrictions; TC134 implementation is accepted and merged. `strncpy`
has specified padding/nontermination rules. Search results retain the original
view's authority and lifetime. Reuse this inventory in the
[configured nano build baseline](NANO_MILESTONE_ROADMAP.md#build-manifest-and-blocker-ledger);
byte-library acceptance does not close the remaining dependencies below.

## Dependencies that must remain visible

The following calls are separate from basic byte-string algorithms. They remain
requirements of the nano target; an unimplemented function or reduced locale
profile must stay visible in acceptance rather than being hidden by a stub.

| Family | Observed direct calls (site counts) | Required follow-through |
|---|---|---|
| locale errors | `bindtextdomain` (1), `nl_langinfo` (1), `setlocale` (2), `strerror` (56), `textdomain` (1) | Error text, locale selection and translations; no silent ambient host locale dependency. |
| multibyte wide | `iswalnum` (1), `iswalpha` (1), `iswblank` (1), `iswpunct` (1), `mbstowcs` (1), `towlower` (2), `wctomb` (1), `wcwidth` (4) | Encoding, decoding, case mapping and display width; byte count is not character or column count. |
| character classification | `isalnum` (1), `isalpha` (2), `isblank` (7), `ispunct` (1), `isxdigit` (1), `tolower` (1), `toupper` (1) | Explicit accepted argument range and locale semantics. |
| formatting conversion | `atoi` (4), `fprintf` (15), `printf` (65), `snprintf` (6), `sprintf` (45), `sscanf` (1), `strtol` (4), `vfprintf` (1), `vsnprintf` (3) | Format parsing, bounded output and typed variadic transport; preserve required nano features. |
| allocation dependency | `free` (205), `malloc` (1), `nmalloc` (79), `nrealloc` (49), `realloc` (1) | Distinguish plain byte buffers from pointer-bearing allocations and preserve lifetime on failure. |

## Existing nano helpers

Retain upstream implementations where possible. `src/utils.c` already defines
`nmalloc`, `nrealloc`, `mallocstrcpy`, `measured_copy`, `copy_of` and
`free_and_assign`; character and multibyte helpers live in `src/chars.c` and
`src/utils.c`. Their compiler/library dependencies are the work, not replacement
Anka-specific versions of every helper. The JSON also records their definitions
and declarations so a definition is not counted as a call.

| Helper | Direct sites | Example caller |
|---|---:|---|
| `advance_over` | 8 | `src/text.c:1408` |
| `char_length` | 37 | `src/chars.c:293` |
| `collect_char` | 4 | `src/chars.c:123` |
| `copy_of` | 92 | `src/browser.c:183` |
| `free_and_assign` | 4 | `src/browser.c:398` |
| `has_blank_char` | 3 | `src/rcfile.c:1624` |
| `is_alnum_char` | 1 | `src/chars.c:115` |
| `is_alpha_char` | 2 | `src/utils.c:207` |
| `is_blank_char` | 19 | `src/chars.c:633` |
| `is_cntrl_char` | 2 | `src/winio.c:1812` |
| `is_doublewidth` | 2 | `src/winio.c:1820` |
| `is_punct_char` | 1 | `src/chars.c:118` |
| `is_word_char` | 12 | `src/move.c:351` |
| `is_zerowidth` | 15 | `src/cut.c:130` |
| `mallocstrcpy` | 51 | `src/browser.c:220` |
| `mbrevstrcasestr` | 1 | `src/utils.c:277` |
| `mbrevstrpbrk` | 1 | `src/search.c:905` |
| `mbstrcasecmp` | 1 | `src/files.c:2347` |
| `mbstrcasestr` | 2 | `src/browser.c:279` |
| `mbstrchr` | 5 | `src/chars.c:597` |
| `mbstrlen` | 12 | `src/chars.c:465` |
| `mbstrncasecmp` | 3 | `src/chars.c:405` |
| `mbstrpbrk` | 1 | `src/search.c:914` |
| `mbtowide` | 15 | `src/chars.c:38` |
| `measured_copy` | 10 | `src/cut.c:275` |
| `revstrcasestr` | 1 | `src/chars.c:549` |
| `revstrstr` | 4 | `src/files.c:2520` |
| `step_left` | 24 | `src/chars.c:544` |
| `step_right` | 16 | `src/color.c:340` |
| `strip_leading_blanks_from` | 3 | `src/nano.c:2264` |
| `white_string` | 5 | `src/move.c:299` |

## Reproduce

```bash
python3 scripts/inventory-anka110-strings.py \
  --nano "$HOME/Downloads/nano-9.3" --check docs/NANO_STRING_INVENTORY.json
```

To intentionally review a different source/configuration, generate a new inventory
with `--output PATH` and compare it. Do not overwrite this baseline to make an
unexpected source mismatch disappear. Six scanner regressions check masking,
declarations, nested calls, conditional branches, malformed input and source-hash
sensitivity. No nano compilation or string implementation is claimed by this scan.
