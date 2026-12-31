# TC198 — complete nano.c compilation

Starting with Anka main `4d07a77`, the TC193 signal and TC195 command
ports, and the pinned GNU nano 9.3 archive, both native AnkaCC paths now
emit the same relocatable main module. This is a compilation checkpoint.
The [interactive milestone](NANO_MILESTONE_ROADMAP.md#nano-milestone-acceptance)
still requires providers, protected startup, linking and execution.

## Target flags

Nano's configure.ac forces its REG_ENHANCED probe to no for the bundled
regex implementation. The pinned lib/regex.h defines REG_EXTENDED as 1
and lacks REG_ENHANCED. The [target configuration](../config/nano-target.json)
therefore selects `#define NANO_REG_EXTENDED REG_EXTENDED`. The provider
header supplies the numeric value. The profile rejects the enhanced
combination and competing identity definitions.

The archive has five source occurrences. nano.c 2351 compiles the quote
pattern, rcfile.c 1284, 1331 and 1333 compile or parse rules, and search.c
37 selects search flags. These are lexical sites. Independent missing
headers still prevent complete rcfile.c and search.c preprocessing.
Ten existing inventory fixtures change only their generated header digest.

## Why the error cursor was at EOF

1. Removing the new definition reproduces diagnostic 9 at the quote
   pattern call. Supplying it lets both parsers reach the final brace.
2. In both producers, q52 consumes that brace and reads the next token
   before checking non-void function fallthrough. The next token is EOF.
   The parser has consumed all 140,011 bytes of the configured TC195 unit
   when it reports diagnostic 4.
3. The signal port has a conditional early return. Its other arm remains
   open. The final event loop uses an explicit `while (TRUE)` test. Under
   [TC177](TC177-loop-termination.md), that loop supplies no evidence
   against fallthrough. Even an omitted for-loop test cannot settle this
   case alone because main also has a named jump to `maybe_two`.
4. The [TC198 port](../scripts/anka_nano_command_port.py) spells out
   `return 0;` immediately after the event loop, the result C assigns
   to reaching the end of main. The original loop, callback, exit paths
   and jump remain intact. The port checks the pinned input and tail.
   The native test verifies that the expanded source differs from the
   configured predecessor by exactly this insertion. The GNU archive,
   both compiler implementations and the return checks remain unchanged.

## Resource evidence

The ordinary 1 MiB compiler output arena cannot hold this object. A
separate [nano main profile](pp136-workspace/nano-main-compiler-run.conf)
uses 2 MiB for forward output and temporary storage at the opposite end.
The native test also refuses an undersized arena in both producers and
checks that neither publishes a partial object.

Starting with the seven service table counts, the native ABI2 rehearsal
needs ten growth requests to finish. The usual eight retries are
insufficient. The dedicated policy permits twelve retries and selects a
finite cumulative allowance of 16 billion compile dispatches. The dispatch
allowance is engineering headroom, not a measurement. No default system
policy changes. The guest compiler test logs progress with the debug
wall-clock cutoff disabled unless the caller selects a timeout.

| Native result | Value |
| --- | --- |
| Expanded input | 140,022 bytes |
| Input SHA-256 | `92649b2e7acc1e3f39693abcfe9cf2011f36045f464a7aa454c87d6999f94449` |
| Stage3 and ABI2 AOM | 1,349,016 bytes |
| AOM SHA-256 | `8cce8922c65e08c668e4142bd9199c5e2048daca26cd04780915a556d63fd330` |
| Function frames | 56 |
| Symbols / imports / relocations | 355 / 293 / 477 |

The hashes describe the selected defaults. The object exports
`int main(int argc, char **argv)`. Executable startup must supply authorized
arguments and satisfy the entry contract. Compilation supplies no such
authority. The import list in the receipt includes other editor modules
and library functions. Its length is not a count of missing implementations.

## Reproduction

Run `bash scripts/check-anka110-nano-main-runtime.sh` with one mode.
Set `ANKA_NANO_ARCHIVE` if the pinned archive is outside the usual distfiles
and Downloads directories.

* `--native` runs actual PP136 preprocessing, compares complete object bytes,
  checks frame-local branches and the main signature, rehearses service
  table growth and runs the target and TC177 regression suites.
* `--formal` rechecks the existing TC177 Kleis rules and their negations.
  These checks cover the return policy. They do not prove nano correctness.
* `--gnu` repeats the cumulative port audit and ten inventories, then
  compiles the complete main module.
* `--probe` adds the Rust quota preflight and protected AOM admission,
  including rejection at a one-byte-short module limit.
* `--all` includes the probe and requires the compiler fixed point and
  byte agreement from both guest compilers. The guest tests replay
  `nano.i` as one expanded source member. The native harness checks PP136
  replay identity. Guest processing of the original header bundle remains
  separate work.

Keep the printed results directory. Its inputs include `nano.i`, `nano.aom`,
`receipt.json` and a checksum manifest. The test never launches the editor.
