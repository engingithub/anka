# TC200 — one GNU regex ABI and anonymous structures in sizeof

Based on main 74ef86d and the pinned nano 9.3 archive. The TC199
experiment is now the default for both native AnkaCC paths. The editor
and provider consume the same _GNU_SOURCE and _REGEX_LARGE_OFFSETS
definitions from [the shared header generator](../scripts/anka_regex_audit.py).
The [nano profile](../config/nano-target.json) pins both decisions.
The provider retains its private limits include selection. NANO_REG_EXTENDED
still resolves to REG_EXTENDED.

This selects the same re_pattern_buffer member names and ssize_t-based
regoff_t on both sides. All 12 editor dependencies on regcomp, regerror,
regexec and regfree pass ankald group validation without editing regex.h.
The new 1,349,016-byte nano.c object has a different digest from TC198,
matching TC199's aligned experiment. TC198's protected execution result
applies to its original inputs.

## Compiler change

TC197 routed parenthesized constant sizeof through qcountparse. Its
type guard rejected every structure definition at the opening brace.
This explains diagnostic 10 at expanded byte 18,526 in the GNU folding
provider. The ordinary layout code already understands the structure.

Stage3 and ABI2 now save and restore the innermost operand mode in
compiler slot 49576. Value 1 selects countof and 2 selects sizeof.
Only the latter permits an untagged struct definition in that parser.
The existing q28 layout and bit-field validation decide size and alignment.
A member width must be a valid constant even when the enclosing operand
is unevaluated. Both compilers temporarily clear unevaluated and inactive
state while computing that width and restore both afterward. The enclosing
transaction restores the temporary type and member tables.

The TC197 suite adds four positive cases for padding, GNU-style verification,
nested layout and two consecutive sizes. Their objects must match literal
bounds byte for byte. Five negative cases exercise invalid width, division
by zero, duplicate members, tag definitions and named operands. The same
25 cases feed the guest compiler suite.

## Native acceptance

TC185 uses the original two GNU verify expressions from the existing
TC183 folding-only selection. Reversing either predicate yields diagnostic
13 with no object from either compiler. The separate full localeinfo.c
candidate still stops at mbszero, diagnostic 7 at byte 18,716.
The provider tests repin both current regex object digests and retain the
symbol, signature, reverse-order and capacity checks. The TC185 consumer
resolves 37 of 37 regex imports and 118 compatible dependency edges in
both the target and GNU C32 selections.

| TC199 inputs | Edges | Compatible | Missing | ABI conflicts |
|---|---:|---:|---:|---:|
| Direct objects | 759 | 377 | 382 | 0 |
| Including diagnostic editor copies | 1,705 | 1,684 | 21 | 0 |

The direct set gains four imports from the real folding provider and
resolves case_folded_counterparts. Six editor units compile directly.
The ten blocked editor units still use TC199 diagnostic copies for the
projection. The 21 missing references span 16 symbols. Both links return
status 4 and publish no executable. No compiler or linker limits changed.

TC199 writes regex-abi.json with all twelve checked edges and the three
module receipts. This replaces the historical regex-experiment.json.
The projected graph SHA-256 is
`4da110eec5947579eea153b299753205e6df99e4fc497c14cc969602afbacd3a`.

## Reproduction

Set ANKA_NANO_ARCHIVE to the pinned tarball when needed. The following
commands exercise the native and Kleis checks.

```bash
python3 scripts/test_anka110_nano_target.py
bash scripts/check-anka110-array-bounds-runtime.sh --native
bash scripts/check-anka110-array-bounds-runtime.sh --formal
bash scripts/check-anka110-regex-execution-runtime.sh --formal
bash scripts/check-anka110-regex-execution-runtime.sh --native
bash scripts/check-anka110-regex-execution-runtime.sh --gnu
bash scripts/check-anka110-nano-main-runtime.sh --gnu
bash scripts/check-anka110-nano-inventory.sh --all
```

The existing Kleis suites cover their original contracts. The new parser
behavior is checked by differential compilation and GNU source tests.
Run the protected and fixed-point checks on the Rust-equipped laptop.

```bash
bash scripts/check-anka110-array-bounds-runtime.sh --all
bash scripts/check-anka110-regex-execution-runtime.sh --all
bash scripts/check-anka110-nano-inventory.sh --all
```
