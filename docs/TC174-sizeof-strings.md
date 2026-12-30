# TC174 — sizeof string literals in integer constant expressions

Stage3 and ABI2 fold an ordinary string literal operand of `sizeof` to
an unsigned long (`size_t`, type 12). The operand keeps its array type.
The result counts decoded bytes, including embedded zeros, plus one
implicit terminator for the entire adjacent literal sequence.

| Expression | Bytes |
| --- | ---: |
| `sizeof ""` | 1 |
| `sizeof ("Suc" "cess")` | 8 |
| `sizeof (("a\0b"))` | 4 |
| `sizeof "\u03a9"` | 3 |

## Semantics and implementation

The Kleis model in `theories/anka110_sizeof_strings_core.kleis` reuses
TC134 decoding and extent definitions. Grammar recognition and successful
decoding are premises. The model checks the ordinary prefix, whole operand,
balanced grouping, available depth and work, and space for the final zero
in both the element and byte budgets. Its result is a size or rejection.
All 37 checks in `theories/anka110_sizeof_strings.kleis` passed with Z3
before the compiler changes. These checks cover the model. The native
tests exercise the actual scanner and generated objects.

Both the constant evaluator and ordinary expression parser use `qszlit`.
It invokes the existing scanner in count-only mode, restores grouping
depth, and checks capacity before adding one. No backing object or
relocation is needed for the operand. Other forms return to the existing
parser, so a postfix subscript cannot silently become the whole array.
This change adds no wide literal support or general pointer constant
expressions. It leaves `scoped_pointers.rs` unchanged.

## Capacity

Set `ANKA_STRUCTURES_CONFIG` to select `array_elements` and `object_bytes`.
Set `ANKA_COMPILER_RUN_CONFIG` to select `expression_depth`, `control_work`,
`bootstrap_functions` and frame limits. No new fixed literal cap is needed.

| Setting | Default | Alternate native run |
| --- | ---: | ---: |
| array_elements | 65536 | 131072 |
| object_bytes | 1048576 | 524288 |
| expression_depth | 256 | 128 |
| bootstrap_functions | 512 | 384 |

Stage3 uses 250 functions and ABI2 uses 257. A separate preflight with
256 entries rejected ABI2 with status 28. With 257 entries both passed.
Producer checks now use selected function and live-local capacities.
A 65536-byte payload needs 65537 elements. At that capacity the folded
object matched the numeric constant `65537UL` byte for byte.

## Verification

Run `bash scripts/check-anka110-sizeof-strings-runtime.sh` with one mode.

- `--formal` passed all 37 Kleis checks.
- `--native` passed the 49-case inventory on both paths, including 22
  comparisons with numeric equivalents, and the selected regressions.
  The inventory also passed under the alternate profile. Native checks
  verify compilation and object properties. Guest execution is separate.
- `--gnu` passed the pinned diagnostic checkpoint. Both compilers advanced
  from the message offset expression in `lib/regcomp.c` at line 182 to
  `abort ()` at line 528, status 7, cursor 445282. The translation unit
  still fails there.
- `--all` runs formal, native, focused Rust checks, the exact CC2 fixed
  point and both guest compilers.
- After the harness correction, the laptop passed `--guest-only`. It
  verified the exact CC2 fixed point and all 49 cases on both Stage3 and
  ABI2 in 646.517118958 seconds. The focused Rust test finished in
  646.55 seconds with one pass, zero failures and 2732 filtered out.
  The 49 cases expect 35 exits with 42, one protected fault, 11 compiler
  rejections, one preprocessing rejection and one linker rejection.
  The unterminated string must fail preprocessing with status 9 before
  ABI2 can return a job. Both paths check that the publication epoch
  stays unchanged. Direct native compiler input still requires status 30.
  Run `--gnu` separately.
