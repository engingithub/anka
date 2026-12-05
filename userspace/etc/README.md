# /etc

## Current integration status (2026-12-05)

Guest configuration does not supply enrollment or boot authority. Root-selected hosted deployment material stays outside the guest tree, and current machine permission is checked at the independent provider. No saved JSON flag restores authority.

SU116/HB117 is merged to `main`. Laptop Python, focused Rust, full release library,
release build and compiled CLI checks passed. Real public hosted boot, fresh-process
restart and revocation acceptance remain pending. See [the current runbook](../../SETUP.md#hosted-boot-runbook).
Earlier slice-specific acceptance and limitations below are historical.

Reserved for future configuration payloads. There are no active configuration
files in this directory. It implies neither Unix `/etc` semantics nor automatic
filesystem access, credential discovery or runtime authority.

An installation recognizes one explicitly configured trust anchor in the Phase
10.9 model. The hosted KC110/LA110/LK110 profile now uses Keycloak with RS256
verification and TLS/certificate-bound holder evidence; this does not make OIDC
an ISA or Kernel requirement. Recognition, local grants and boot admission are
separate decisions. This directory does not yet implement persistent installation
configuration or login. See [DN-72](../../DESIGN_NOTES.md#dn72-status).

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

The real public hosted boot/restart/revocation run is still pending. See
[the current evidence](../../docs/ACCEPTANCE.md#hb117-delivery) and
[the operational runbook](../../SETUP.md#hosted-boot-runbook). This directory remains
reserved configuration payload space; file CRUD and native/FPGA bootstrap suppliers
are separate work.
