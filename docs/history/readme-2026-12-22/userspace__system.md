> **Historical snapshot (2026-12-22).** Former `userspace/system/README.md`. This preserves the pre-refresh explanation and checkpoint history; status claims and commands may be superseded. Relative Markdown links have been rebased. See the [live README](../../../userspace/system/README.md) and [acceptance records](../../ACCEPTANCE.md) for current guidance.

# /system

## Current integration status (2026-12-05)

HB117 creates a fresh Kernel and runs a selected bounded guest. Sustained initial services and native/FPGA reset integration are separate follow-up work; no old process, pointer or capability state is restored.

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

Source mirror for programs that form the Anka64 operating environment.

- `compiler/` contains real guest compiler, preprocessor and linker sources.
- `services/net/` contains the implemented Ethernet-through-HTTP stack and the
  accepted protected packet/TCP/socket/HTTP rebuild path.

System membership and logical names do not grant privilege. Device access,
source/tool admission, publication and execution require their explicit runtime
authorities. Original CC_B services and protected ABI-2 rebuilt applications are
separate execution profiles; neither is silently upgraded to the other.

See [compiler details](userspace__system__compiler.md), [network details](userspace__system__services__net.md)
and the [closed Phase 10.8 record](../../../DESIGN_NOTES.md#dn71-status).
The [accepted persistence work](../../../DESIGN_NOTES.md#dn72-status) supplies durable storage:
the protected upload and download probes live in `userspace/bin/`. Upload,
retrieval, fresh live launch and RR110 bounded independent restart are accepted.
RR110 reuses a persisted precompiled download pump and reconstructs fresh guest
state under current boot authority. The file service and evidence adapters are
Rust host reference components, not additional C services installed here.
The merged hosted implementation connects provider enrollment and public boot;
real composed boot/restart/revocation acceptance passed;
see the [current checkpoint](../../ACCEPTANCE.md#current-checkpoint).

## Real credential integration and boot boundary

LK110 passed all ten real Keycloak/holder/local-grant/CC2/typed-socket/NIC/file
cases and is merged to `main`. It extends the hosted read witness with actual
credential verification and final E11 checks; it does not turn the legacy network
stack into a general TLS service or grant production boot/execute authority.
The trusted hosted verifier/transport uses Rust/Python and host crypto/network
facilities. Native boot must explicitly supply those functions before workload
admission. See [accepted scope](../../ACCEPTANCE.md#lk110-laptop-acceptance)
and [boot first, then compiler enrichment](../../../DESIGN_NOTES.md#boot-then-compiler-plan).

The current hosted boot integration and remaining acceptance are tracked in
[the complete boot path](../../../SETUP.md#hosted-boot-critical-path);
this directory does not supply enrollment or boot authority.
