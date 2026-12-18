# One current protected compiler request

**TC138 format update, 2026-12-14:** the delivered request is profile 4,
1,216 bytes. Workspace-directory schema 2 carries a frozen byte ceiling;
control budgets and the run-policy workspace ceiling occupy words 144–151.
[Implementation, word layout and passed laptop acceptance](CONTROL_FLOW_RUNTIME.md)
supersede earlier request geometry. TC142 uses ATY1 type evidence version 4
and static manifest version 5; the request remains profile 4/1,216 bytes.
Locale policy and Unicode identity join the sealed policy evidence.
[TC142 validation status](UNIONS_LOCALE_RUNTIME.md) is separate from prior acceptance.


Decision and correction: 2026-12-12, based on `Archive(20261212-220256).zip`.
Status: implemented and accepted. Revised Kleis, native, watchdog, full-library
and all selected guest checks passed. The developer confirmed merge into `main`
at the inspected revision `1c8bb092216e6f264cb2b8ad358ba21728242d33`.

## Decision

Anka64 is being developed from the ground up. Obsolete internal compiler-request
formats have no compatibility obligation. Update producers, consumers, formal
contracts and fixtures together. Retain old-format bytes as rejection cases.

The current protected ABI-2 compiler accepts only request profile 4:
**1,216 bytes**, including the workspace directory, structures policy, TC137
source policy and TC138 control/workspace policy. Profiles 0–3, unknown profiles,
missing policy and inconsistent lengths are refused. The complete selected run
policy and directory are bound through loading, retries, publication and receipt
consumption. TC138 runtime acceptance passed; [the final record](CONTROL_FLOW_ACCEPTANCE.md)
keeps the full sweep and focused regression closure distinct. Earlier TC135/TC137
results below remain historical evidence for their own revisions.

The native compiler's bootstrap stages remain construction mechanisms. This
decision removes obsolete protected request formats, not the stages required
to build and self-host the compiler.

## Historical TC135 failure and correction

The earlier laptop log reported **2,399 passed, one failed, 29 ignored**, in
610.98 seconds. The failure was
`c3_workspace_retry_publication_flow_freezes_directory_then_releases_budget`:
`Publication(Binding)` at `flow/tests.rs:172` in the supplied revision.

Its initial fixture supplied a profile with no selected-policy evidence. It
then replaced the compiler request with a structures-aware workspace request
but retained that old profile. Publication correctly rejected the mismatch.
The preceding integration patch updated the main fixture and service but left
this combination possible by keeping multiple accepted request formats.

The correction establishes one format throughout:

- The loader always supplies a workspace directory and selected policy. An
  explicit directory or one carried by a retry takes precedence; an initial
  request without a selection uses the existing service geometry.
- Fabric validates the exact current request before publishing its protected
  cells. Guest CC2 rejects older profiles and reads table/policy values from the
  request; its fixed-table and frozen-policy fallbacks are removed.
- Publication always binds the full selected policy and a complete directory
  plan. An absent policy cannot produce publication evidence. Mixed selected
  policies remain rejected by consumers.
- Positive fixtures use that same format. Old-format and unbound-profile
  fixtures assert rejection. The former 64-function/16-tag refusals become
  positive coverage beyond those obsolete limits. Existing small-directory
  exhaustion tests retain workspace-capacity replies and cleanup-bound retry.
- Retry plans retain their directory through job resume and producer publication.
  Source admission uses the existing current source bound in both entry paths.

## Historical TC135 resource effects

The initial workspace counts are the existing service selection:
128/256/64/64/32/128/128, plus 128 companion frame records. They require 60,928
bytes, reserved as 61,440 bytes. Explicit directory construction and the existing
validated growth protocol still select different capacities. These counts are
initial allocations, not ceilings on source complexity.

The 1,088-byte request is wire geometry. Source, workspace, output, metadata and
owner reservations remain independently enforced. No production quota ceiling is
increased. Tests at the full current source bound reserve enough owner storage
for that source and its workspace instead of inheriting the old small-source
fixture allowance. Failure/refund and deliberate exhaustion checks remain.

## Verification evidence and repeat command

- The uploaded run passed 155 native checks and 14 host-watchdog checks before
  its 2,399/1/29 Rust result. The script stopped there; later ignored guests did
  not execute in that run.
- This correction passed **157 native checks in 14 suites**, including two new
  ABI-2 request/policy rejection tests. These compile the actual guest C source
  through native adapters; they are not guest execution. See
  [the native log](COMPILER_REQUEST_CURRENT_NATIVE.log).
- The revised shell runner passed syntax and stubbed command-order/failure-stop
  checks. No Rust compiler or Rust tests were invoked here.
- The TC135 transport Kleis model at this checkpoint requires profile 2 unconditionally. Its 33
  positive and 33 hostile witness names remain paired; the two former
  old-format acceptance cases now require rejection. The latest laptop log
  confirms all three integration pairs: 33/33 transport, 21/21 bootstrap and
  19/19 accounting, plus 53 gate-runner checks.

Run:

```bash
bash scripts/check-anka110-structures-integration.sh &&
bash scripts/check-anka110-structures-closure.sh --full
```

The runtime gate now checks request validation, loader, ingress, flow, job retry
and publication before the long full-library run. It then runs the explicit
TC135/TC134 and workspace/source/typed-module guests. `--focused` stops after
the affected component checks. Because this correction changes the producer
and request contract, new full acceptance was required and has now passed as
recorded below.

## Laptop compile correction and continuation

The next supplied run, based on `Archive(20261212-222253).zip`, passed the revised
73 positive / 73 hostile integration witnesses, 157 native checks and 14 watchdog
checks. The first Rust invocation then stopped at compilation with six E0308
errors in `os/compiler_retry/loader/tests.rs`; no Rust tests executed in that run.

The new request-size constant has type `usize`, while the test's `bytes` helper
accepts `u64`. Replacing an inferred integer literal with the constant required
an explicit conversion at each of six call sites. All six now use
`STRUCTURES_REQUEST_BYTES as u64`; the fixed 1,088-byte value is representable.
This changes test argument types, not request geometry or runtime limits.

The successful continuation used the following command without repeating the
formal/native/watchdog prefix:

```bash
bash scripts/check-anka110-structures-closure.sh --resume-rust
```

This retains the affected Rust preflight groups, complete release library suite
and all explicit guest checks from `--full`, along with the same selected
policies, build cache and watchdog. It stops on failure and does not claim to
rerun the skipped prefix. No Rust build or test for this correction ran here.

The missed boundary was the actual Rust helper signature. Native C diagnostics
and Kleis proofs do not type-check Rust test calls; an uncompiled Rust correction
must remain explicitly pending laptop compilation.


## Final current-request acceptance

The subsequent laptop transcript, `test-output-anka110-current-request-type-fix.txt`,
completes all 15 commands in `--resume-rust` with exit zero. The full release
library reports **2,400 passed, zero failed, 29 ignored (590.78s)**. All ten
explicit TC135, TC134 and C3 guest tests pass; TC135 covers all 13 shared cases
through both compiler paths. The earlier 157 native, 14 watchdog, 53 gate-runner
and 73 positive / 73 hostile integration results provide the successful prefix.
No new runtime change was needed after the six test argument conversions.

See [the final evidence and scope](STRUCTURES_WORK_STATUS.md#final-laptop-acceptance).
The current-only request migration is accepted and merged. Obsolete
formats remain rejection cases; no compatibility path or production quota
increase is introduced.
