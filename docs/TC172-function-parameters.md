# TC172 — function parameter declarators

In a parameter list, C adjusts a function declaration to a pointer to that
function. Both Stage3 and ABI2 now give these declarations the same protected
callback type.

```c
int apply(int fn(int));
int apply(int (fn(int)));
int apply(int (int));
int apply(int (*fn)(int));
```

GNU regex uses the second spelling for the tree visitors in
`lib/regcomp.c` lines 42 and 45. The parser preserves the name for the
function body. The name and grouping do not participate in type identity.

## Implementation and protection

Parameter lists use mode 2 of `qadecl` and `qachain`. An opening parenthesis
followed by a type specifier or a closing parenthesis can start an unnamed
function suffix. Otherwise the parser recurses through grouping. A function
suffix with no existing derived declarator adds the pointer node that an
explicit `(*fn)` would have supplied. The existing declarator chain handles
return pointers, nested callbacks and explicit pointer precedence.
The parser saves and restores the enclosing parameter list and variadic flag.
Parameter lists now also reject a trailing comma.

The existing TC144 callback machinery checks the result type, parameter
types in order, arity and variadic flag. It places the code pointer in an
even register pair or in the aligned call packet. Argument adjustment grants
no authority to a scalar or data pointer. Indirect calls still require an
authorized live target. The AOM format, linker, ISA, Fabric and
`scoped_pointers.rs` are unchanged. This change covers parameter declarations
within the supported AnkaCC type system. It does not add general function
typedef declarations or aggregate returns.

## Configurable limits

Select a complete compiler policy with `ANKA_COMPILER_RUN_CONFIG`.
The parser shares the existing expression depth, call, shape and bootstrap
budgets. There is no additional callback-specific ceiling.

| Setting | Default | Tested alternate |
|---|---:|---:|
| expression_depth | 256 | 128 |
| call_arguments | 1024 | 128 |
| call_packet_bytes | 65536 | 8192 |
| call_signature_bytes | 1048576 | 524288 |
| call_validation_steps | 1000000 | 500000 |
| bootstrap_functions | 512 | 384 |

Copy `config/compiler-run.conf`, edit the chosen values and run from the
repository root.

```sh
ANKA_COMPILER_RUN_CONFIG=/path/to/compiler-run.conf \
  bash scripts/check-anka110-function-parameters-runtime.sh --native
```

The parser checks the argument count against the selected policy and
the existing 17-bit argument index. For a nonempty list of n parameters,
the signature budget must cover at least 176 + 96n bytes. Serialization
checks the entire type table independently against that same budget.
Signature budgets use 8-byte increments and packet budgets use 16-byte
increments. Work and nesting use the existing counters. Exhaustion
must leave no emitted object.

## Evidence

The initial 33 Kleis assertions and their generated negations ran before
the compiler edits. Four further assertions check publication against the
serialized type table. All 37 assertions passed and Z3 disproved all 37
negations. The model imports the TC144 layout rules and treats canonical
signature identity, liveness and authorization as inputs.

Both default and alternate profiles passed native storage preflight and
the 45-case TC172 suite. Stage3 uses 248 bootstrap functions and the ABI2
producer uses 255. Ten equivalent spellings emitted byte-identical AOM.
The suite includes 25 expected exits, one expected protection fault for
a null callback, 15 compile rejections and four link rejections. Native
checks compare both producers and link multi-module cases in both orders.

| Probe | Accepted | Rejected |
|---|---:|---:|
| Grouped declarator depth | 4 | 3 |
| Signature validation steps | 12 | 11 |
| Nested parameter count | 2 | 1 |
| Spilled call argument count | 9 | 8 |
| Spilled packet bytes | 32 | 16 |
| Serialized type table bytes | 1272 | 1264 |

The separate `--gnu` probe advanced from cursor 394906 to 399746.
Both paths now report status 33 at `lib/regcomp.c` line 177, the closing
brace of the error-message string initializer. The stock regex translation
unit remains incomplete.

## Laptop acceptance

The developer reported `TC172 --all passed` on `tc172-function-parameters`.
The suite verified the exact CC2 fixed point and all 45 cases on both
protected paths, Stage3 and ABI2. The two-path harness reported
730.556772417 seconds. The final focused Rust test finished in 730.57
seconds with one pass, zero failures, zero ignored, zero measured and
2,728 filtered out.

Run `bash scripts/check-anka110-function-parameters-runtime.sh --all`
for formal, native, focused Rust and protected guest checks. The runner
records logs in `target/function-parameters-acceptance` by default.
