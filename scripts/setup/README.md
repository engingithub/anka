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

`bash scripts/check-anka110-setup-enrollment.sh --python-only` now runs 125 checks:
20 SU110, 20 SU111, 36 SU112 runtime, 15 formal-runner and 19 real-acceptance-runner
checks, plus 15 provider preparation/provisioning checks. The preceding 91-check Python gate, nine focused Rust tests, release build
and six compiled CLI checks passed on the developer laptop; SU112 is merged.
The new runner changes no Rust code and does not require recompilation of the
accepted binary. Its real existing-Keycloak run passed all nine cases. See the
[acceptance record](../../docs/ACCEPTANCE.md#su112-real-acceptance).
No new full Rust suite or production registration is claimed.

The LibreSSL 3.3.6 CSR repair remains mandatory: an affirmative signature verification
result is required even when the crypto tool returns zero. Delivery checks covered
OpenSSL 3.5.9, LibreSSL 3.3.6 and aliased temporary paths with spaces. Rust compilation
and real Mac/Podman acceptance were performed on the developer laptop, not in delivery.

## SU112 hosted setup continuation

SU112's formal, Python and focused compiled laptop checks passed and the runtime
is merged; [accepted evidence](../../docs/ACCEPTANCE.md#su112-laptop-acceptance).
`anka setup enroll` obtains a private certificate candidate under separate local
permission, while `setup reconcile` makes a fresh read-only outcome query.
Neither command administers Keycloak or grants installation/boot authority.
All nine [real existing-Keycloak/issuer cases](../../docs/ACCEPTANCE.md#su112-real-acceptance)
passed on the laptop after the 125-check Python gate. The completed issuer instance
has issue/read permissions revoked; preserve its state. The next boundary is the
holder-bound access-credential/IE110 handoff and EP110 publication, which remain pending. Keep user/operator instructions in the [setup runbook](../../SETUP.md).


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

## Existing-Keycloak acceptance runner

`acceptance.py` checks the selected inputs and drives the existing compiled setup
command through nine cases, including issuer restart and explicit local permission
revocation. It starts only its own reference issuer; it never provisions or
administers Keycloak. `test_acceptance.py` covers report validation, subprocess
cleanup, input replacement and the composed Python/TLS/SQLite path.

The default `check-anka110-setup-enrollment.sh --python-only` gate now runs 125 checks
(91 existing, 19 runner and 15 provider preparation/provisioning checks). `--preflight` performs local input checks;
`--real` requires an exclusive report directory and explicit `--exercise-revocation`.
Follow the [canonical runbook](../../SETUP.md#existing-keycloak-acceptance); the real
run ends with both local issue and read permissions revoked on its dedicated issuer.

## Local reference provider preparation

`provider_lab.py prepare` supplies the missing operator workflow for a real local
EP110 configuration, separate role PKI and empty database. It uses the prepared
installation's public files and explicit subject, authenticates the installed
identity profile and never accesses the machine private key or Keycloak admin API.
`test_provider_lab.py` covers actual certificates/store initialization, issuer
binding, private input checks and incomplete-state preservation. Follow the
[ordered runbook](../../SETUP.md#local-provider-preparation), then the real gate.
No Rust change or new authority transition is introduced. Production registration
and independent retention remain unavailable.

The standalone provider command now initializes its shared helper import path before
loading `login`. Two subprocess regressions run with a minimal environment from an
unrelated working directory, so earlier test imports cannot hide this dependency.
The negative CLI check also rejects a traceback masquerading as a normal refusal.

## SU113 private handoff runtime

The [formal pair](../../SETUP.md#setup-handoff-contract) passed on the laptop:
124 positive witnesses and 124 explicit hostile disproofs. The new
[private runtime adapter](../../SETUP.md#setup-handoff-runtime) is embedded with
setup and connected to the live issuance callback; its lease closes on return or
failure. It independently verifies access evidence and uses the existing EP110
record grammar without creating approval, publication or boot authority.

`bash scripts/check-anka110-setup-handoff.sh --python-only` (from the repository
root) runs 183 checks: 125 existing SU112, 42 handoff and 16 formal-runner checks.
Delivery passed them. `--rust` is for the laptop and expects ten focused Rust tests,
a release build and six CLI checks; delivery did not run it. The accepted Kleis
files are unchanged. Public supplier/consumer registration and real SU113 acceptance
remain pending; neither setup nor boot creates or administers a Keycloak realm.

`handoff.py` accepts only trusted in-process supplier/consumer code. Its root-owned
route and original clock/work are checked before I/O and again before disclosure.
No public option accepts a supplier command, token file, verified flag or provider
URL. `bootstrap.py` embeds the shared `enrollment_provider/common.py` validator as
`enrollment_common`; no checkout imports are needed by the compiled worker.
