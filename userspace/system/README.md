# /system

## Current integration status (2026-12-05)

HB117 creates a fresh Kernel and runs a selected bounded guest. Sustained initial services and native/FPGA reset integration are separate follow-up work; no old process, pointer or capability state is restored.

SU116/HB117 and the operator-selection/provider-trust connection are merged to
`main`. The latest laptop Python gates and the existing boot Kleis gates passed;
see [current evidence](../../docs/ACCEPTANCE.md#hosted-live-connection).
Instance 02’s connection is installed and real enrollment committed. The first
boot reserved attempt 1 but stopped before consumption. The read-only artifact
repair passed laptop validation: four new regressions and all 92 artifact-module
checks (overlapping counts). RM118 now implements reviewed runtime migration;
its candidate build passed the laptop Rust/CLI gate. The Python clock-fixture
repair needs a laptop rerun; real boot acceptance remains pending. Preserve the
original executable and retained state; do not repeat enrollment or the live runner.
**Real public hosted boot, fresh-process restart and revoked-run denial remain
pending.** Follow [the runtime-migration runbook](../../SETUP.md#runtime-migration).
Earlier slice-specific acceptance and limitations below are historical.

Source mirror for programs that form the Anka64 operating environment.

- `compiler/` contains real guest compiler, preprocessor and linker sources.
- `services/net/` contains the implemented Ethernet-through-HTTP stack and the
  accepted protected packet/TCP/socket/HTTP rebuild path.

System membership and logical names do not grant privilege. Device access,
source/tool admission, publication and execution require their explicit runtime
authorities. Original CC_B services and protected ABI-2 rebuilt applications are
separate execution profiles; neither is silently upgraded to the other.

See [compiler details](compiler/README.md), [network details](services/net/README.md)
and the [closed Phase 10.8 record](../../DESIGN_NOTES.md#dn71-status).
The [accepted persistence work](../../DESIGN_NOTES.md#dn72-status) supplies durable storage:
the protected upload and download probes live in `userspace/bin/`. Upload,
retrieval, fresh live launch and RR110 bounded independent restart are accepted.
RR110 reuses a persisted precompiled download pump and reconstructs fresh guest
state under current boot authority. The file service and evidence adapters are
Rust host reference components, not additional C services installed here.
The merged hosted implementation connects provider enrollment and public boot;
real composed boot/restart/revocation acceptance remains pending;
see the [current checkpoint](../../docs/ACCEPTANCE.md#current-checkpoint).

## Real credential integration and boot boundary

LK110 passed all ten real Keycloak/holder/local-grant/CC2/typed-socket/NIC/file
cases and is merged to `main`. It extends the hosted read witness with actual
credential verification and final E11 checks; it does not turn the legacy network
stack into a general TLS service or grant production boot/execute authority.
The trusted hosted verifier/transport uses Rust/Python and host crypto/network
facilities. Native boot must explicitly supply those functions before workload
admission. See [accepted scope](../../docs/ACCEPTANCE.md#lk110-laptop-acceptance)
and [boot first, then compiler enrichment](../../DESIGN_NOTES.md#boot-then-compiler-plan).

The current hosted boot integration and remaining acceptance are tracked in
[the complete boot path](../../SETUP.md#hosted-boot-critical-path);
this directory does not supply enrollment or boot authority.
