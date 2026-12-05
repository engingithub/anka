# /include/anka

## Current integration status (2026-12-05)

The hosted boot integration adds no guest-visible credential or trust-override API. Existing typed interfaces remain the guest boundary; host TLS and enrollment tooling are not guest header dependencies.

SU116/HB117 and the operator-selection/provider-trust connection are merged to
`main`. The latest laptop Python gates and the existing boot Kleis gates passed;
see [current evidence](../../../docs/ACCEPTANCE.md#hosted-live-connection).
Instance 02’s connection is installed and real enrollment committed. The first
boot reserved attempt 1 but stopped before consumption. The read-only artifact
repair passed laptop validation: four new regressions and all 92 artifact-module
checks (overlapping counts). RM118 now implements reviewed runtime migration;
its candidate build passed the laptop Rust/CLI gate. The Python clock-fixture
repair needs a laptop rerun; real boot acceptance remains pending. Preserve the
original executable and retained state; do not repeat enrollment or the live runner.
**Real public hosted boot, fresh-process restart and revoked-run denial remain
pending.** Follow [the runtime-migration runbook](../../../SETUP.md#existing-02-live-workflow).
Earlier slice-specific acceptance and limitations below are historical.

Location for explicit Anka64 guest-interface headers. This directory is not an
ambient include search path and has no associated runtime authority.

The include-only guest preprocessor resolves exact quoted names from the supplied
source bundle. The ordinary `anka rebuild --include FILE` command supplies each
file under its basename; callers of the source-bundle API may choose other exact
logical names. No host filesystem fallback, macros or conditional includes are
implied. CC_B itself remains a bootstrap compiler, not a header preprocessor.

The supported allocation declarations are currently in `../stdlib.h`; include
them explicitly when needed. Protected pointer and call rules are specified in
[ARCHITECTURE.md](../../../ARCHITECTURE.md), not by host C layout conventions.

The [agreed sequence](../../../DESIGN_NOTES.md#boot-then-compiler-plan) completes boot
before broad guest compiler enrichment. Explicit headers and reusable guest
libraries are part of that later work; no new library/API or ambient include
search behavior is introduced by the plan. File CRUD and thread interfaces depend
on separately specified and implemented OS services.

Current setup/boot acceptance is maintained in [the central checkpoint](../../../docs/ACCEPTANCE.md#current-checkpoint); historical guest witnesses above do not
constitute whole-machine boot acceptance.

The current hosted boot integration and remaining acceptance are tracked in
[the complete boot path](../../../SETUP.md#hosted-boot-critical-path);
this directory does not supply enrollment or boot authority.
