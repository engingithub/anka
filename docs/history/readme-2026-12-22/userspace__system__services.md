> **Historical snapshot (2026-12-22).** Former `userspace/system/services/README.md`. This preserves the pre-refresh explanation and checkpoint history; status claims and commands may be superseded. Relative Markdown links have been rebased. See the [live README](../../../userspace/system/services/README.md) and [acceptance records](../../ACCEPTANCE.md) for current guidance.

# /system/services

## Current integration status (2026-12-05)

The new hosted boot target is a bounded exit-42 acceptance guest. Persistent service orchestration is not claimed by this target; services retain their own authority and lifecycle contracts.

**Real HB117 hosted boot acceptance passed on the laptop (2026-12-05):**
initial guest exit 42, fresh-process guest exit 42 with a separate consumed attempt,
and denied boot after revocation. The selected runtime is the observation-repair
candidate; explicit migration committed at version 4 while preserving enrollment
and prior attempt history. Its full Rust gate passed 2,202 tests (22 ignored),
the build and seven CLI checks; all Python suites passed. The issuer, Keycloak
administration and compilation are not ordinary boot actions.

Boot permission is deliberately revoked after acceptance. Preserve the three
runtime executables, instance-02 state, earlier failed reports, and
`target/hosted-runtime-04/acceptance`. SU116/HB117, the operator connection and RM118
were previously merged; the observation repair and evidence update are also
merged by developer confirmation (2026-12-06).
See [accepted evidence](../../ACCEPTANCE.md#hb117-live-accepted) and
[post-acceptance operation](../../../SETUP.md#hosted-boot-accepted).
Binary distribution/service packaging, stronger provider rollback protection,
native/FPGA boot and the full backup restore drill remain separate work.
Earlier slice-specific acceptance and limitations below are historical.

Operating services composed through explicit process/domain, IPC, memory and
device authority. The current service sources are in [net/](userspace__system__services__net.md).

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
admission. See [accepted scope](../../ACCEPTANCE.md#lk110-laptop-acceptance)
and [boot first, then compiler enrichment](../../../DESIGN_NOTES.md#boot-then-compiler-plan).

Current setup/boot acceptance is maintained in [the central checkpoint](../../ACCEPTANCE.md#current-checkpoint); historical guest witnesses above do not
constitute whole-machine boot acceptance.

The current hosted boot integration and remaining acceptance are tracked in
[the complete boot path](../../../SETUP.md#hosted-boot-critical-path);
this directory does not supply enrollment or boot authority.
