# TC140 protected C entry correction

Checkpoint: 2026-12-15. Input archive: `Archive(20261215-210148).zip`;
test output: `test-output-anka110-static-storage-runtime.txt.zip`.

## Observed boundary

The incremental Rust build took 18.95 seconds, confirming the source correction
was rebuilt. Linker-control tests passed 5/5; the linker group passed 28 with 1
ignored; loader tests passed 13/13; publication tests passed 23/23. The exact
compiler fixed point completed with CC2_1 and CC2_2 both reporting code/backing
764,936 bytes and entry 445,832.

The first TC140 Stage-3 case then failed after preprocessing, compilation and
linking succeeded:

```c
int count; char *text;
int main(void) { return count == 0 && text == 0 ? 42 : 1; }
```

The linked program has 568 code bytes. At PC 0x210 it moves the result to r0;
0x218 releases its automatic frame; 0x220 is `RET`. The reported fault is
`ControlFlowViolation`, object 0, offset 0, at 0x220. The directly spawned entry
has no caller and no CALL return authority. Both native compiler profiles emit
this same sequence. This is an entry-mode mismatch, not a resource exhaustion
or failed static-object read. Raising dispatch, stack or object budgets would
not repair it.

## Correction

`RebuildArtifactStore::run_linked_c_application` reuses the store's exact receipt,
dependency, policy and sealed-byte validation, then selects the existing
`run_registered_c_application_with_config` path. That path binds the selected
function to the authenticated artifact and executes the existing CALL / move
return value / SYS_EXIT launcher. It derives the run profile from the current
environment. Raw process entry continues to use its explicit-exit contract.
The CPU's return authority rules are unchanged.

The Stage-3 cases now use C entry. Their source bytes and reviewed return
expectations remain unchanged. Hostile literal-write and one-past-read cases
use that same path. Two admitted neighbors check literal reading and moving a
one-past pointer back into bounds. The ABI-2 service already used callable C
entry; its source cases remain unchanged and it gains the same admitted
neighbors. No compiler, ISA, schema, Kleis theory or resource default changes.

## Check before self-compilation

`generate-anka110-static-storage-execution.py` preprocesses the exact source
bytes using the current preprocessor diagnostic, then uses both native compiler
bodies and native linker to verify all 21 contract cases plus the four runtime
access cases. It retains the accepted AOM bytes as generated Rust test inputs.
It does not repair source endings, rewrite returns or replace guest acceptance.
The native suite regenerates these inputs in memory and compares them exactly.

Two non-ignored `tc140_entry_` tests run on the laptop before the fixed point:

- The first verifies denied execution without authority, rejected changed receipt,
  direct-entry root-return rejection, callable return 42, repeated fresh launches
  and preservation of the published receipt.
- The second executes 40 inputs: 16 accepted contract cases, two admitted access
  controls and two hostile cases, each from both compiler profiles. It uses the
  existing publication fixture, actual guest linker, receipt checks, loader,
  Fabric and CPU. Each case has its own store; independent failures are collected
  so the first assertion cannot hide the remaining cases.

These short tests isolate the execution boundary without rebuilding CC2 first.
Their fixture producer is not the real C compiler. The later Stage-3 and ABI-2
suites still perform actual guest compilation, capture/publication and execution.

Native validation: 11 static-storage tests and 11 main-entry tests passed.
The static-storage suite includes exact preprocessing and regeneration of the
40 execution inputs. The supplied Rust tests have not been built or run in the
authoring environment, per the laptop testing workflow. Full TC140 acceptance
remains open. See [the native log](STATIC_STORAGE_ENTRY_FIX_NATIVE.log) and
[verification record](STATIC_STORAGE_ENTRY_FIX.json).

## Continue on the laptop

```sh
cd /Users/enginatik/git/cee/anka &&
touch src/lib.rs &&
bash scripts/check-anka110-static-storage-runtime.sh --resume-guest
```

This keeps the existing selected build cache and runs the focused entry checks,
then both TC140 guest suites and the ordinary full library suite. It skips the
already-passed unchanged linker/loader/publication prefix. `--entry-only` stops
after the focused checks; `--stage3-only` and `--abi2-only` also run the entry
checks first. The full `--rust` route includes them in its initial TC140 group.

The earlier linker ZIP used midnight timestamps. Cargo consequently reused a
test binary built later that day until `src/lib.rs` was touched. New packages
retain current file timestamps; the explicit touch also handles cached binaries
and clock differences without discarding dependency builds. Keep each run's
logs with the source revision and selected configuration that produced it.
