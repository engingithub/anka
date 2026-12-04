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

Preparation/login retain their existing incomplete results (exit 3); issuance
adds `credential_candidate_not_enrolled`, also exit 3.
No token is retained and no local enrollment or boot authority is created.

- `podman_lab.py`: explicit operator-only disposable browser-login lab. It is never
  invoked by setup or boot. Its [runbook](../../KEYCLOAK_DEPLOYMENT.md#local-podman)
  covers provisioning, trust installation, resume and diagnostics.

`bash scripts/check-anka110-setup-enrollment.sh --python-only` runs 91 checks:
20 SU110, 20 SU111, 36 SU112 runtime and 15 SU112 runner checks. The new `--rust`
gate runs nine focused Rust tests, a release build and six compiled CLI checks
on the developer laptop; it has not yet been run for this slice. The preceding
SU110/SU111 gates passed there; the positive real
Podman Keycloak browser login subsequently succeeded. The [acceptance record](../../docs/ACCEPTANCE.md#su111-real-login)
distinguishes these from unreported real negative/cancellation cases and production
registration. No new full Rust suite is claimed.

The LibreSSL 3.3.6 CSR repair remains mandatory: an affirmative signature verification
result is required even when the crypto tool returns zero. Delivery checks covered
OpenSSL 3.5.9, LibreSSL 3.3.6 and aliased temporary paths with spaces. Rust compilation
and real Mac/Podman acceptance were performed on the developer laptop, not in delivery.

## SU112 hosted setup continuation

The [SU112 contract](../../SETUP.md#setup-enrollment-contract) passed the developer's
laptop gate: 267 positive witnesses, 267/267 explicit hostile disproofs and 15 runner
checks. `anka setup enroll` now performs fresh private login and reference holder
certificate issuance under separate local authority; `setup reconcile` performs a
fresh read-only outcome query. Neither command administers Keycloak or grants
installation/boot authority. The private result is a certificate candidate; final
IE110 intent construction, holder-bound access-credential integration and EP110
publication remain pending. See the [operator/user runbook](../../SETUP.md#hosted-issuance)
and [acceptance record](../../docs/ACCEPTANCE.md#su112-contract).

Runtime modules added for issuance:

- `issuance.py`: exact bounded values, TLS framing, pinning and clock/work budgets.
- `credential.py`: actual CSR/key/holder certificate signing and verification.
- `enrollment.py`: embedded fresh-login continuation, immutable private intent and
  candidate, plus fresh read-only reconciliation.
- `issue_store.py`: operator service's one-slot SQLite state, durable work/version
  fences and crash recovery; never imported into the ordinary user's worker.
- `issuer.py`: explicit operator provision/install/serve/revoke commands. The
  issuer verifies identity and custody independently and serializes local policy.
  It never calls Keycloak administration. Root installs public selection separately;
  the ordinary setup worker never receives the issuer CA private key.

The compiled worker embeds six modules. No checkout imports, saved public login
reports, user-supplied issuer profiles or environment-selected trust are accepted.

The Python 3.9 compatibility repair replaces unsupported `Path.stat` keyword calls
with `Path.lstat()` in the issuer store. The no-follow inode checks remain enforced;
the gate includes older-pathlib API and database replacement regressions. See the
[repair evidence](../../docs/ACCEPTANCE.md#su112-python-39-compatibility-repair).
