> **Historical snapshot (2026-12-22).** Former `userspace/etc/README.md`. This preserves the pre-refresh explanation and checkpoint history; status claims and commands may be superseded. Relative Markdown links have been rebased. See the [live README](../../../userspace/etc/README.md) and [acceptance records](../../ACCEPTANCE.md) for current guidance.

# /etc

## Current integration status (2026-12-05)

Guest configuration does not supply enrollment or boot authority. Root-selected hosted deployment material stays outside the guest tree, and current machine permission is checked at the independent provider. No saved JSON flag restores authority.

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

Reserved for future configuration payloads. There are no active configuration
files in this directory. It implies neither Unix `/etc` semantics nor automatic
filesystem access, credential discovery or runtime authority.

An installation recognizes one explicitly configured trust anchor in the Phase
10.9 model. The hosted KC110/LA110/LK110 profile now uses Keycloak with RS256
verification and TLS/certificate-bound holder evidence; this does not make OIDC
an ISA or Kernel requirement. Recognition, local grants and boot admission are
separate decisions. This directory does not yet implement persistent installation
configuration or login. See [DN-72](../../../DESIGN_NOTES.md#dn72-status).

Installation credentials and trust configuration belong to the trusted bootstrap,
not ambient guest configuration discovery. Root-selected host deployment, enrollment
provider and boot-image material live outside this directory. Keycloak administration
stays external; personal setup identity, Anka local permission and machine boot
admission remain separate decisions.

BR110 readiness and the low-level IE110 inspection commands remain diagnostics;
their reports do not authorize boot. The merged SU116/HB117 path connects exact
live enrollment publication and fresh machine admission using current provider
state and independently retained one-use attempts. It does not load authority from
a guest JSON file or restore saved Kernel capabilities.

The real public hosted boot/restart/revocation run passed; its grant is now revoked. See
[the current evidence](../../ACCEPTANCE.md#hb117-live-accepted) and
[the operational runbook](../../../SETUP.md#hosted-boot-runbook). This directory remains
reserved configuration payload space; it is not wired into the accepted GF130/DR132
file and directory services. Native/FPGA bootstrap suppliers remain separate work.
