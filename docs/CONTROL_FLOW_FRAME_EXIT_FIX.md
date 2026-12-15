# TC138 protected function-exit correction

> Historical correction checkpoint. [Final TC138 acceptance, 2026-12-14](CONTROL_FLOW_ACCEPTANCE.md) records both guest suites and the successful focused P107 rerun. Pending results below describe the delivery stage of this correction.

The subsequent laptop run confirms this correction: the fixed point closes and
the complete control-flow application returns 42. Its next failure is malformed
test input at the preprocessing boundary; see
[CONTROL_FLOW_PREFLIGHT_FIX.md](CONTROL_FLOW_PREFLIGHT_FIX.md). Pending statuses
below describe the earlier delivery checkpoint.

2026-12-14. Based on `Archive(20261214-221335).zip` and
`test-output-aanka110-control-flow-seal-probe-fix.txt.zip`.

## Supplied laptop evidence

The rebuilt run passes 11 focused TC138 tests (2 ignored), 3 request checks,
13 loader checks and 23 publication checks. The seal regression now passes.
CC2_1 and CC2_2 are identical: code/backing 630,496 bytes, entry 434,312.
This confirms closure of the preceding revision's fixed point.

The first protected application compiles but fails admission with
`Adapter(InvalidProtectedManifest)`. The Stage-3 test ends after 229.34 seconds.
No application result, ABI-2 service acceptance or full Rust regression result
was obtained in this run.

## Reproduction and cause

Native execution of both actual compiler C bodies produces the same invalid
frame geometry for `userspace/bin/control_flow_probe.c`. In frame 20, a branch at
code offset `0x2a30` targets `0x2a78`, exactly the exclusive frame end. Frame 22
has the same defect. Both frames end in a branch rather than RET.

These are switch-only functions whose case/default arms return. Switch dispatch
and block activation/cleanup scaffolding is emitted after the source returns.
`q52` recorded the final frame end immediately after those statements without
adding a terminal epilogue. Even unreachable instructions must satisfy the
protected module's structural rules.

`ValidatedPointerProgram::validate_structure` correctly requires:

- Every branch target is strictly between the function entry and exclusive end.
- Every RET is preceded by PUNFRAME, ignoring NOP padding.
- The last non-NOP instruction in each function is RET.

The previous native branch test incorrectly allowed `target == end`. Its comment
that unreachable branches could target the boundary contradicted the actual
validator. Tightening the check reproduces the failure on the supplied source,
before changing either compiler.

## Correction

Both `q52` implementations now call the existing `q49` epilogue emitter before
recording frame end or patching the bootstrap prologue. Deferred branch targets
at the previous end now land on a valid terminal epilogue inside the same
function. Protected output uses PUNFRAME/RET; bootstrap output uses its normal
stack and return restoration. Explicit returns retain their existing epilogues.
The existing no-return rejection remains. No protection rule, ABI, opcode or
resource selection is loosened.

The native checks now inspect strict frame bounds and return structure for all
scalar/pointer/control fixtures and every shared guest acceptance source in both
compiler paths. Additional cases cover both arms returning, a trailing return
block, and loop return/break paths. Preflight also checks the complete producer's
protected frames, not merely whole-code branch bounds.

The short Rust branch/seal regression reuses its already-built Stage-3 seed to
compile all 14 shared guest fixtures in protected profile 2. It feeds the exact
output into the existing protected-module and closed-program constructors before
the long fixed-point run. This is structural preflight, not a replacement for
the self-hosted lineage or application lifetime/fault acceptance.

## Verification and resources

[CONTROL_FLOW_NATIVE.log](CONTROL_FLOW_NATIVE.log): 141 passing native tests in
14 suites. [CONTROL_FLOW_RESOURCE_PREFLIGHT.json](CONTROL_FLOW_RESOURCE_PREFLIGHT.json)
pins the changed compiler sources and measurements:

| Measurement | Result |
|---|---:|
| Stage-3 source | 82,036 bytes |
| ABI-2 source | 125,122 bytes |
| CC_B emission of Stage-3 | 438,584 bytes |
| Native Stage-3 self-source module | 759,144 bytes |
| Native protected ABI-2 producer module | 1,600,496 bytes; 175 valid frame exits |
| Complete control-flow application module | 74,112 bytes; 40 valid frame exits |
| Native traced compiler identities for that application | 4,873 locals + 5 ABI identities |

All measurements fit the existing selected policies. Native tracing is not a
protected guest execution measurement. Rust was not compiled or run here. The
changed compiler sources require a new fixed-point run, guest/service acceptance
and full regressions on the laptop.

After applying the changed-files ZIP, refresh timestamps so Cargo rebuilds the
embedded sources, then run:

```bash
touch src/anka64/dev_compiler.rs \
  userspace/system/compiler/ankacc2_stage3.c \
  userspace/system/compiler/ankacc2_abi2.c
bash scripts/check-anka110-control-flow-runtime.sh --rust
```

Input archive SHA-256:
`0c33173980496b379431de74550f7aa940b659db16c90bcbb7819fa689ade036`.
Extracted laptop transcript SHA-256:
`608a8527f7a3951a515240749cd520547b9ccf9135b64852ab71011c9d51ba41`.
