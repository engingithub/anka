# TC173 — braced string-literal array initialization

Both AnkaCC paths now initialize character arrays from a single ordinary
string literal inside braces, including a trailing comma. Adjacent tokens
contribute their decoded bytes and share one final implicit zero.

```c
static const char messages[] = { "OK" "\0" "Error" };
char exact[2] = { "OK" };
unsigned char padded[4] = { "OK", };
```

The first array contains nine bytes, including the interior and final zeros.
The second contains just the two payload bytes. The third has two trailing
zeros. A bound smaller than the payload is a compile error.

## Compiler behavior

The inference pass receives the destination element type. It counts decoded
bytes for a string initializing an array of plain, signed or unsigned char,
including qualified elements. For arrays of pointers and rows, the outer
initializer still counts elements. Each character row can have its own
braces. The compiler also handles array members, designators, automatic
arrays, file storage and local statics.

After the decoder joins adjacent literals and skips whitespace, the braced
form requires a comma or closing brace immediately after the string.
An expression such as `{"*"[0], 0}` stays on the element-list path.
A comma after a whole-array string may only precede the closing brace.
Automatic and static initialization reuse the existing zero-fill and
byte-copy paths. The static image contains bytes with no pointer relocation
for the string. No change to pointer authority, `scoped_pointers.rs`, the
ISA or the AOM format is required.

## Configurable limits

Select complete profiles through `ANKA_STRUCTURES_CONFIG` and
`ANKA_COMPILER_RUN_CONFIG`. The checked-in defaults are unchanged.
The alternate native run used these settings.

| File | Key | Default | Alternate |
|---|---|---:|---:|
| structures.conf | array_elements | 65536 | 131072 |
| structures.conf | object_bytes | 1048576 | 524288 |
| structures.conf | nesting | 64 | 32 |
| compiler-run.conf | expression_depth | 256 | 128 |
| compiler-run.conf | bootstrap_functions | 512 | 384 |

For example, copy the two files from `config/` and edit the desired keys.
Run from the repository root with those copies.

```sh
ANKA_STRUCTURES_CONFIG=/path/to/structures.conf \
ANKA_COMPILER_RUN_CONFIG=/path/to/compiler-run.conf \
  bash scripts/check-anka110-braced-strings-runtime.sh --native
```

The 16-bit terminated extent belongs to the compiler's ordinary string
expression type. Its check now runs at expression emission. An initializer
uses the destination shape directly. Source, output, scratch, frame and
work budgets can still bind independently. A larger element budget alone
does not guarantee that an automatic array fits a frame.

## Verification

The first 36 Kleis assertions and their negations passed before the parser
edits. Three additional checks verified the expression encoding boundary
before moving that check. The final suite passed 39 assertions and Z3
disproved 39 generated negations. The model reuses the TC134 byte-array
lowering contract and takes decoded payload bytes as input.

Both native profiles passed storage preflight and the 46-case corpus.
Stage3 used 249 bootstrap functions and the ABI2 producer used 256.
The corpus covers 32 expected exits, two expected protection faults,
11 compile rejections and one cross-module link rejection. Native checks
compare AOMs, inspect static payloads and link in both module orders.
The laptop run confirmed the expected exits and protection faults.

The boundary probes exercise object bytes and array elements at 31 and 32,
and nesting at one and two. A 65,536-byte payload required 65,537 elements
with its inferred terminator. Both compilers refused a budget one short
and emitted identical objects at the exact bound. The linker accepted
the large object. An ordinary expression with a 65,535-byte payload still
failed the packed extent check.

The separate `--gnu` probe passed the error-message initializer at
`lib/regcomp.c` line 177. Both paths reached cursor 399834, status 33,
at line 182. The preprocessed index expression contains `sizeof "Success"`.
Stock GNU regex compilation remains incomplete.

## Laptop acceptance

The developer reported `TC173 --all passed` on `tc173-braced-strings`.
The run verified the exact CC2 fixed point and all 46 cases on both
protected compiler paths, Stage3 and ABI2. The harness reported
763.115196625 seconds for both paths. The final focused Rust test finished
in 763.13 seconds with one pass, zero failures, zero ignored, zero measured
and 2,730 filtered out.

To repeat the focused suite, run
`bash scripts/check-anka110-braced-strings-runtime.sh --all`. Logs default to
`target/braced-strings-acceptance`.
