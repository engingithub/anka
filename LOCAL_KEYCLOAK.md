# Local Keycloak instructions moved

The complete operator-only Podman runbook is now in
[Keycloak deployment: local Podman lab](KEYCLOAK_DEPLOYMENT.md#local-podman).
It covers start, browser CA trust, profile installation, personal sign-in, resume
and diagnostics. Setup and boot never invoke this provisioning helper.

This short pointer is retained because `scripts/setup/podman_lab.py` prints this
filename. [Accepted real sign-in evidence](docs/ACCEPTANCE.md#su111-real-login).


The subsequent [SU112 issuer workflow](SETUP.md#hosted-issuance) reuses this existing
ordinary-client deployment for fresh login. Its separate explicit Anka operator
provisioning creates reference issuer material and local permission, not a Keycloak
realm/client. It is never invoked by setup or boot. Real SU112 composition is not
established by the previously accepted SU111 login.
