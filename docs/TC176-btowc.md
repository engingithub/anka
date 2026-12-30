# TC176 — protected single-byte conversion

Both AnkaCC paths compile and link the target module
[`userspace/lib/btowc.c`](../userspace/lib/btowc.c). Link it once with
the caller. Its two functions are ordinary addressable protected C
functions with a signed 64-bit argument and result.

| Header | Declaration | Use |
| --- | --- | --- |
| `<wchar.h>` | `wint_t btowc(int c);` | Wide character from one byte |
| `<uchar.h>` | `wint_t btoc32(int c);` | Selected gnulib C32 interface |

The pinned GNU regex build expands `__btowc(ch)` to `btoc32(ch)`.
The C32 wrapper calls `btowc` because both character sets use the same
scalar values for complete single-byte characters. The selected link plan
uses [the TC176 provider](../config/btowc-providers.json) in place of
the upstream implementations. The unmodified dependency recipe remains
available for audits. Header availability alone supplies no definition.
There is no new reserved keyword, compiler opcode, syscall or host fallback.

## Semantics

Conversion starts in the initial state on every call. In C, POSIX and
C.UTF-8, bytes 0 through 127 are complete characters with the same value,
including NUL. No high byte completes a UTF-8 character alone. EOF and
all other inputs yield `WEOF` (-1). Anka deliberately rejects out-of-range
integers before narrowing, so 321 never becomes 65. The functions do
not read or change `errno`, a pending decoder state or a locale handle.
Revisit the implementation and proof if a future locale accepts additional
standalone bytes.

The Kleis definitions in `theories/anka110_btowc_core.kleis` reuse TC142
and TC134 to check the C byte domain and a single UTF-8 transition from
the initial state. The 38 assertions include quantified equivalence for
all 64-bit arguments and checks for call signature evidence. All passed
before implementation. Z3 disproved the 38 negations. The model assumes
the current profiles and does not prove compiler or kernel correctness.

## Capacity and protection

The provider uses no allocation, table or mutable state. The ASCII
endpoint and the value of WEOF are encoding and ABI facts. Existing
policies select the resource limits. Set `ANKA_COMPILER_RUN_CONFIG`
for work, depth, output and bootstrap budgets, `ANKA_STRUCTURES_CONFIG`
for object and frame limits, and `ANKA_REGEX_AUDIT_CONFIG` for native
audit transport capacities. The native gate checks exact measured work
and refusal one step below it on both paths. A second run used 384
bootstrap function entries and expression depth 128 in place of 512
and 256, with alternate structure limits. The compiler sources and
`scoped_pointers.rs` are unchanged.

## Verification

Run `bash scripts/check-anka110-btowc-runtime.sh` with the desired mode.

- `--formal` checks the model and its negated controls.
- `--native` preprocesses the shared cases, compares Stage3 and ABI2 AOM
  bytes, checks signed imports and exports, and exercises both module
  orders. A host diagnostic tests all 256 bytes and eight additional
  integer inputs per function using the preprocessed target source.
- `--gnu` verifies the pinned nano 9.3 inputs and links the GNU helpers
  with the selected provider. Both paths pass the call at line 892 of
  `lib/regcomp.c`. Compilation still stops with status 4 at cursor 625569,
  mapped to line 1238 immediately after `postorder`. Removing only the two
  new declarations from a diagnostic copy reproduces the TC175 input hash.
- `--all` includes formal, native, focused Rust, exact CC2 fixed point
  and both guest compiler paths. The GNU diagnostic runs separately.
  The 36 cases cover 25 normal exits,
  one protection fault, five compiler rejections and five linker rejections.
  They cover all bytes under each locale, function pointers, argument
  evaluation, preservation of errno and a suspended UTF-8 decoding sequence.

## Laptop acceptance

The laptop passed `--all`, verifying the exact CC2 fixed point and all
36 cases on both Stage3 and ABI2. The guest test reported 1867.10575275
seconds for both paths. The Rust harness finished in 1867.12 seconds
with one test passed, zero failures and 2737 filtered out.
