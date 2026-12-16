# TC140 linker control correction

Checkpoint: 2026-12-15. The supplied laptop run built the Rust tests and passed
all eight focused groups before the linker group. That group reported **5 passed,
22 failed and 1 ignored**. Execution stopped there; the dedicated TC140 guest
suites and final regression suite did not run in that first run. The subsequent
rebuilt laptop continuation passes the corrected linker checks; see the update below.

## Causes

**Twenty-one failures shared the terminal control check.** The linker reached
its terminal reply, including successful exit 0 and ordinary refusal statuses
3/4/5/6/9. TC140 introduced a remaining-work counter at control bytes 128–135.
`ankald.c` initializes it from the selected `control_work` at bytes 120–127 and
spends it cumulatively. The Rust terminal check still compared every byte from
88 onward with the original request, which had a zero counter. It replaced the
real linker outcome with `LinkerStateChanged`.

This was a producer/consumer contract mismatch, not work exhaustion. Increasing
the budget would not repair the check. No resource default or guest instruction
changes are needed.

**One failure retained the former 4,096-frame ceiling.** Its 2,049 input modules
each carried two frames. Their combined image now fits the selected byte budget,
so geometry preflight correctly reached the deliberate empty-linker sentinel.
The obsolete assertion expected `InvalidProtectedLayout` instead of that stage.

## Corrected boundary

| Control bytes | Ownership / check |
|---|---|
| 0–47 | Immutable request fields; exact comparison |
| 48–87 | Guest status and result geometry; existing result checks |
| 88–127 | Immutable profile, size allowances, ABI marker and work limit; exact comparison |
| 128–135 | Mutable remaining-work counter; must be within the original selected allowance |
| 136 onward | Reserved word, descriptors, entry name and padding; exact comparison |

Only the additional eight-byte counter is excluded from request equality. The
host uses its original selected allowance to validate the counter. The counter
is diagnostic and never authorizes a new dispatch budget, extra output capacity
or renewed work. Object identity, generation, sealing, trace, process ownership,
input bytes, output geometry and protected result validation remain enforced.

The frame refusal test now derives its oversized input from the configured
application output allowance and includes metadata in the required size. A
separate valid 4,097-function module checks that geometry preflight admits more
than the former frame ceiling. It has unique definitions and matching PFRAME
ordinals; the empty-tool sentinel explicitly distinguishes this preflight test
from execution acceptance.

## Regression evidence

Three new Rust tests cover every immutable control byte, allowed and excessive
counter values, and real tiny guest replies in both ordinary and bounded
transports. They also attempt policy, reserved-byte, descriptor and entry-name
mutation. The fourth new Rust test covers the 4,097-frame admitted control.
**These tests were not executed in the authoring environment; the rebuilt laptop
continuation has now passed them.**

Native C linker diagnostics now check unchanged request/policy words and the
bounded counter on every call. The static-storage exhaustion case confirms the
counter changes on both successful linking and refusal. The existing native
regression suites that share this harness are rerun; exact results and source
hashes are in [the verification record](STATIC_STORAGE_LINKER_FIX.json) and
[the native log](STATIC_STORAGE_LINKER_FIX_NATIVE.log). Bash routing is checked
with recorded commands; that routing check does not run Rust.

The uploaded archive matches the previous implementation byte for byte. C
compiler/linker sources, schemas, Kleis theories and selected resource profiles
are unchanged by this correction. The original native geometry/fixed-source
measurements remain applicable; no fixed-point success is inferred from them.

## Continue on the laptop

```sh
bash scripts/check-anka110-static-storage-runtime.sh --resume-linker
```

This runs the two edited native suites, the watchdog checks, an incremental Rust
test build, linker control and linker tests, loader/publication checks, both TC140
guest suites and the ordinary release library suite. It skips the passed,
unchanged prefix instead of rebuilding all native diagnostics and geometry.

For only the corrected boundary:

```sh
bash scripts/check-anka110-static-storage-runtime.sh --linker-only
```

Keep the original failure log and the continuation logs as separate runs.
The rebuilt continuation supplied on 2026-12-15 reports 5 linker-control passes,
28 linker passes with 1 ignored, 13 loader passes and 23 publication passes.
The exact compiler fixed point also completes. The next failure is the first
Stage-3 source case's root return, recorded separately in
[STATIC_STORAGE_ENTRY_FIX.md](STATIC_STORAGE_ENTRY_FIX.md).
