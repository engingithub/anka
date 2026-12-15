# TC138 P107 rejection fixtures: scope correction

> Historical correction checkpoint. [Final TC138 acceptance, 2026-12-14](CONTROL_FLOW_ACCEPTANCE.md) records both guest suites and the successful focused P107 rerun. Pending results below describe the delivery stage of this correction.

2026-12-14, America/Chicago. Source: `Archive(20261215-022520).zip`.
Evidence: `test-output-anka110-control-flow-byte-probe-fix.txt.zip`.

## Failure introduced by the fixture

The latest laptop run passes the corrected local-initialization probe, the
intervening language/runtime checks, the byte probe (exit 365), and the protected
pointer probe (exit 10). It then fails at `userspace_rebuild.rs:414` because the
new fixture `int main(){int x;return syscall(0,x,0,0);}` exits with zero instead
of the asserted protection fault. P107 takes 446.44 s and remains failed.

That negative fixture was added in the earlier local-initialization correction.
Its expectation was wrong for the current implementation. The subsequent review
of the byte-store assertion failed to catch it. Native compile/link success did
not establish its expected guest runtime outcome.

## Actual scope boundary

`q52` compiles the function body's outer declaration list directly. A scalar or
pointer local there receives the original R1 zeroed frame backing, but does not
receive TC138 lexical activation merely because it is declared. `qcfdecl` has no
active block to register it in. Zero/null can therefore be observed on that path.

An explicit nested block is handled by `qcfstatement` and `qcfblock`. Its entry
prologue calls syscall 33 mode 4 for the declared slots; Fabric registers their
initialization maps and renews their identities. An unwritten tracked byte,
integer or pointer cell then fails the common read precommit check. Pointer-cell
loads cross that check before accepting an all-zero payload as null.

Arrays/structures can also acquire initialization tracking through `qsgdecl` and
aggregate registration. That is why the original root-level array probe failed
while the newly added root-level scalar rejection did not. These paths must not
be conflated. TC138 does not establish universal C uninitialized-read detection,
and this correction does not change the root-frame behavior or expand that claim.

## Correction and complete remaining-path review

Put all three new byte/scalar/pointer rejection fixtures in explicit nested
blocks. Keep their `ProtectionFault` expectations. The native preflight now
follows entry branches and constant syscall arguments, requiring slot-zero
activation before the first protected read in both compiler outputs. Removing
the nested block is a mutation that must lose that activation. This is a structural
preflight, not a replacement CPU/Fabric interpreter or guest acceptance result.

The existing short Fabric renewal test now checks both sides of the boundary:
zero and null before activation; denied byte, eight-byte and pointer-cell reads
after activation; a successful scalar read after writing eight bytes; continued
pointer-cell denial until all sixteen bytes are written; and repeated retirement
and renewal. `--p107-only` runs this test before the expensive compiler fixed point.

All nine independent rejection cases now collect compile/link errors, execution
errors and unexpected results, print each outcome, and continue. Their failure
list is asserted empty at the end of P107, after the remaining typed-I/O and
publication-identity checks. No failed case is accepted or converted into success.
An unrelated assertion elsewhere can still fail the test immediately.

| Remaining group | Review and unchanged requirement |
| --- | --- |
| Three new uninitialized reads | Explicit block activation; scalar/byte reads and pointer-cell loads pass through initialization precommit. |
| Six existing pointer/authority faults | One-past read, escaped frame, negative pointer displacement, untyped output, scaled offset overflow and subtraction overflow retain `ProtectionFault`. |
| Literal/type refusals and successful stores | Oversized unsuffixed decimal remains error 3; pointer addition remains error 9; initialized element/byte reads exit 42; unused block local exits zero. |
| Typed output and input | Existing sources write before reading; output remains `[65,0,255,66]` and `[65,0,255,66,67]`; invalid spans and EOF retain their checks. |
| Producer identity | Changed key, entry and compiler bytes still fail publication identity checks. |

All 23 P107 inline sources and six included programs pass the existing native
preprocessing/compiler/linker preflight. The new scope checks pass for both
Stage-3 and ABI-2. Total delivery execution: **23 native tests** (9 control-flow,
14 types), with [the log retained](CONTROL_FLOW_P107_SCOPE_NATIVE.log).
Python and shell syntax checks pass. No Rust build or test ran here.

Compiler, ISA, Fabric production implementation, selected resource policies and
fixed-point comparison are unchanged. This is a fixture and test-harness correction.
The new short Fabric checks and complete P107 guest result remain pending on the
laptop. The prior full-suite count remains 2,428 passed, one failed and 36 ignored;
these focused attempts must not be relabeled as another full-suite run.

## Focused rerun

```bash
cd /Users/enginatik/git/cee/anka &&
touch src/anka64/userspace_rebuild.rs src/anka64/fabric/local_frames/tests.rs &&
bash scripts/check-anka110-control-flow-runtime.sh --p107-only
```

Logs: `target/control-flow-acceptance/local-lifetime.log` and `p107.log`.
The wrapper keeps the existing policies, build cache and authenticated lineage.
