# Hosted setup and browser sign-in

This is the embedded backend for `anka setup`, not the three-identity enrollment
acceptance runner. See [SETUP.md](../../SETUP.md) and the operator's
[Keycloak deployment guide](../../KEYCLOAK_DEPLOYMENT.md).

- `hosted.py`: private machine key/CSR preparation, immutable draft inspection and
  bounded internal request/reply. Plain setup/status make no network requests.
- `login.py`: root-installed deployment selection, private profile binding, system
  browser Authorization Code + S256 PKCE, loopback callback and RS256 ID-token checks.
- `bootstrap.py`: loads only code embedded in Rust, including the existing KC110
  bounded HTTP/JSON/JWK primitives. No checkout imports at runtime.
- `deployment.py`: operator staging/install helper, with no Keycloak administrative
  operations or credentials. Host root installs the reviewed bundle; setup runs as
  the installing user and cannot override the deployment root.

Success remains `prepared_not_enrolled` or `authenticated_not_enrolled` (exit 3).
No token is retained and no local enrollment or boot authority is created.

- `podman_lab.py`: explicit operator-only disposable browser-login lab. It is never
  invoked by setup or boot. Its [runbook](../../KEYCLOAK_DEPLOYMENT.md#local-podman)
  covers provisioning, trust installation, resume and diagnostics.

`bash scripts/check-anka110-setup.sh --python-only` runs 20 SU110 and 20 SU111 tests.
The `--rust` gate runs eight focused Rust tests, a release build and four compiled
CLI checks on the developer laptop. Both gates passed there; the positive real
Podman Keycloak browser login subsequently succeeded. The [acceptance record](../../docs/ACCEPTANCE.md#su111-real-login)
distinguishes these from unreported real negative/cancellation cases and production
registration. No new full Rust suite is claimed.

The LibreSSL 3.3.6 CSR repair remains mandatory: an affirmative signature verification
result is required even when the crypto tool returns zero. Delivery checks covered
OpenSSL 3.5.9, LibreSSL 3.3.6 and aliased temporary paths with spaces. Rust compilation
and real Mac/Podman acceptance were performed on the developer laptop, not in delivery.
