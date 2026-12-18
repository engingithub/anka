# TC142: active seed arithmetic at the shared initializer

Correction prepared 2026-12-17 from `Archive(20261218-004450).zip` and
`test-output-aanka110-unions-locale-build-fix.txt.zip`.

## Subsequent laptop result

The next supplied laptop run rebuilt successfully and passed the exact active
seed arithmetic/full CC_B bootstrap test in **0.71 seconds** (seed 27,860 bytes;
CC_B source 20,686 bytes; generated CC_B 83,304 bytes). Focused checks 01–08 also
passed. Fixture execution then reached three failing cases per compiler profile;
see [the subsequent execution correction](UNIONS_LOCALE_EXECUTION_FIX.md).
The evidence below records the earlier bootstrap delivery, not the current blocker.

## Observed failure

The laptop Rust build succeeds. Focused checks 01–08 pass: storage admission,
current union wire capture, pointer/null protection, atomic copy/resource refusal,
and locale ownership, policy and query behavior. Check 09 fails before any of its
32 fixtures execute. Every attempt rejects the same 20,686-byte CC_B construction
source with compiler error 1 at byte 785 and output cursor 5,032 of 2,097,152.
The shared bootstrap, not 32 separate fixture results, is the failure boundary.

`bootstrap_table_source()` prepends the literal Stage-3 `btinit` definition to
the generated CC_B source. TC142 added the selected-count arithmetic bound:

```c
if(((((1<<62)-1)+(1<<62))/(*(b+80)+1)-15)<*(b+64)){*49176=29;return 0;}
```

The slash is at zero-based byte **785** of that exact prefix. CC_B and both later
compilers support it; the active Rust-built CC_A lexer and multiplicative parser
did not. The frozen seed lexer diagnostic reproduces the exact offset. Increasing
source, output, execution or owner quotas would not fix this rejection.

## Correction and bootstrap coverage

Active CC_A recognizes `/` and `%` at multiplication precedence and emits existing
checked signed CPU DIV/REM instructions (opcodes 12/13). Operator selection uses a
separate local from the expression-stack scratch slot. Operands are evaluated
once, left to right; the CPU retains zero-divisor and signed-overflow faults.
There is no software division routine, new opcode, resource relaxation or change
to the TC142 layout arithmetic bound.

The frozen construction witness retains its original AST and lexer. Active CC_A
continues using the selected source controls. Its emitted code must fit below
the existing fixed source/control ABI; the focused prerequisite checks this
before execution. Source/output/table/work policy still comes from the existing
configuration. The native lexer diagnostic now also sizes its input from
`bootstrap_source_bytes`, rather than a private 65,536-byte array.

The new exact Rust test:

- Compiles through the real active CC_A, checks DIV/REM emission, and executes
  signed boundaries, precedence, nested operands and single-evaluation cases.
- Exercises all four zero-divisor/`INT64_MIN / -1` and remainder fault cases.
- Compiles every byte of the current generated CC_B source and runs that image,
  including the shared initializer, before using it for the arithmetic probe.

The runner places this prerequisite immediately after `cargo --no-run`, ahead of
focused fixtures and all guest-only selections. Missing named passes, failed
builds and failed prerequisites stop the run. TC142 and the adjacent TC140 fixture
tests prepare their shared guest linker outside the independent failure-collection
loop, preventing repeated bootstrap panics while preserving separate instances.

The earlier native resource preflight started at CC_B compiling Stage-3; it did
not execute CC_A constructing CC_B. Its successful measurements were therefore
insufficient for this earlier edge. The preceding edge now has an explicit test.

## Evidence and continuation

All **215 native C/Python tests pass**, all **32 fixture cases regenerate without
byte changes**, and the complete native compiler/linker resource preflight passes.
See [verification](UNIONS_LOCALE_BOOTSTRAP_FIX.json) and
[native log](UNIONS_LOCALE_BOOTSTRAP_FIX_NATIVE.log).

These results do not execute the revised Rust AST seed or the protected machine.
The revised Rust build and runtime checks remain for the laptop:

```sh
bash scripts/check-anka110-unions-locale-runtime.sh --focused-only
```

This starts with the build, then writes the exact seed result to
`target/unions-locale-acceptance/seed-bootstrap.log`, followed by the existing
focused checks. After that selection passes, continue with `--guest-only` and
then `--full-regression`. Keep the logs with this source revision; TC142 is not
yet recorded as fully accepted.
