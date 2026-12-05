# /system/services

## Current integration status (2026-12-05)

The new hosted boot target is a bounded exit-42 acceptance guest. Persistent service orchestration is not claimed by this target; services retain their own authority and lifecycle contracts.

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

Operating services composed through explicit process/domain, IPC, memory and
device authority. The current service sources are in [net/](net/README.md).

Both the legacy stack and the bounded protected CC2 path have returned the
`/alive` response through the virtual NIC. On the protected path HTTP uses
typed socket I/O; the driver owns the NIC capability. Both the legacy and protected UDP reflectors passed the same 17 wire cases.

Each service profile must state its input custody, resource bounds, peer lifetime,
failure cleanup and backing-reuse rules. Changes to these contracts require the
affected Kleis gates before implementation. Current evidence is centralized in
[DN-71](../../../DESIGN_NOTES.md#dn71-status).

Phase 10.10's file-backed persistence service and authority adapters currently run
as Rust host reference components. The CC2 guest Select, Upload and distinct
Download probes in `userspace/bin/` use the bounded outbound virtual-NIC path.
Upload/recovery, charged retrieval, fresh live launch and RR110 independent
bounded guest/service restart are accepted. RR110's real witness passed in 92.13s
using retained precompiled pump/target images and current boot/read/execute evidence.
This does not install a general remote filesystem, integrate whole-machine reboot
or authenticate external HTTP requesters. See [DN-72](../../../DESIGN_NOTES.md#dn72-status).

## Real credential integration and boot boundary

LK110 passed all ten real Keycloak/holder/local-grant/CC2/typed-socket/NIC/file
cases and is merged to `main`. It extends the hosted read witness with actual
credential verification and final E11 checks; it does not turn the legacy network
stack into a general TLS service or grant production boot/execute authority.
The trusted hosted verifier/transport uses Rust/Python and host crypto/network
facilities. Native boot must explicitly supply those functions before workload
admission. See [accepted scope](../../../docs/ACCEPTANCE.md#lk110-laptop-acceptance)
and [boot first, then compiler enrichment](../../../DESIGN_NOTES.md#boot-then-compiler-plan).

Current setup/boot acceptance is maintained in [the central checkpoint](../../../docs/ACCEPTANCE.md#current-checkpoint); historical guest witnesses above do not
constitute whole-machine boot acceptance.

The current hosted boot integration and remaining acceptance are tracked in
[the complete boot path](../../../SETUP.md#hosted-boot-critical-path);
this directory does not supply enrollment or boot authority.
