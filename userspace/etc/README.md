# /etc

## Current integration status (2026-12-05)

Guest configuration does not supply enrollment or boot authority. Root-selected hosted deployment material stays outside the guest tree, and current machine permission is checked at the independent provider. No saved JSON flag restores authority.

SU116/HB117 implementation is delivered; Rust compilation and actual hosted boot
acceptance remain pending on the laptop. See [the current runbook](../../SETUP.md#hosted-boot-runbook).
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
not ambient guest configuration discovery. [Boot readiness and enrollment](../../DESIGN_NOTES.md#boot-then-compiler-plan)
are the next priority before broad guest compiler enrichment. Keycloak
administration stays external, and one-use boot freshness requires a separately
retained consumption mechanism.

The [BR110 formal readiness contract](../../DESIGN_NOTES.md#boot-readiness-contract)
is laptop-validated, and its hosted diagnostic command passed laptop Rust/CLI
acceptance. The [hosted manifest](../../scripts/boot/README.md) is
explicit trusted-launcher configuration outside this guest directory; no ambient
`/etc` search or guest credential discovery is added. Installation provisioning,
production supplier registration and native readiness remain work. Missing suppliers
deny; no diagnostic report can authorize boot or consume an attempt.

The [IE110 enrollment contract](../../INSTALLATION_ENROLLMENT.md) now specifies
initial provisioning, trust/credential rotation and independent credential recovery.
It is a formal bootstrap contract, not guest configuration or a file CRUD API.
The hosted owner/inspection adapter passed laptop Rust/compiled-CLI acceptance
and is merged by user confirmation. Production enrollment providers remain absent. No private credentials
or bootstrap roots are discovered through this directory; the hosted command
reports `not_enrolled` and installs no configuration or authority.

The [EP110 hosted provider](../../scripts/enrollment_provider/README.md) is a
trusted external bootstrap component with local reference acceptance checks. Its
private configuration, keys and journal do not belong in this guest directory.
Production enrollment/boot registration remains disabled.

Hosted SU112 setup issuance is now accepted by the focused laptop gates and merged;
[the evidence index](../../docs/ACCEPTANCE.md#su112-laptop-acceptance) records its scope.
All nine [real existing-Keycloak/issuer cases](../../docs/ACCEPTANCE.md#su112-real-acceptance)
passed; exact installation publication remains pending. These host tools add no guest credentials, filesystem or boot authority.


Current hosted setup uses the accepted SU113 Rust owner continuation and SU114
local-permit adapter. SU115 adds provider checkpoints and an exact durable journal;
current live provider publication and guest boot admission remain unfinished. Guest compiler/file-CRUD scope is unchanged. See
[the current checkpoint](../../docs/ACCEPTANCE.md#current-checkpoint) and
[Linux/macOS/native boundaries](../../SETUP.md#hosted-and-native-platforms).

The current hosted boot integration and remaining acceptance are tracked in
[the complete boot path](../../SETUP.md#hosted-boot-critical-path);
this directory does not supply enrollment or boot authority.
