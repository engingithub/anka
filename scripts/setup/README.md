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
has issue/read permissions revoked; preserve its state. The next boundary is authenticated local enrollment approval, BR110 inventory
and EP110 publication, which remain pending. Keep user/operator instructions in the [setup runbook](../../SETUP.md).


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

The compiled worker now embeds ten modules (including the private handoff and
`enrollment_pipe.py`); earlier SU112 used six. No checkout imports, saved public login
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

## SU113 hosted handoff and Rust continuation

The ordinary-client refinement is merged after laptop acceptance (214 Python,
eleven focused Rust, release build and seven CLI checks). The new private
Python/Rust exchange transfers the exact proposal into the IE110 owner and closes
without publication when local approval is absent. It adds no interactive login,
Keycloak administration, enrollment grant or boot authority.

Use the [canonical continuation runbook](../../SETUP.md#private-rust-continuation)
and [central acceptance record](../../docs/ACCEPTANCE.md#su113-rust-continuation).
`check-anka110-setup-continuation.sh --python-only` runs 229 checks;
`--rust` is the developer's separate gate. Hosted Linux and macOS use the same
protocol; [native FPGA suppliers](../../SETUP.md#hosted-and-native-platforms) remain planned.

`enrollment_pipe.py` is selected only by the embedded Rust bootstrap for handoff.
It sends fixed-size, nonce-bound proposals over private pipes, reinspects inputs
after acknowledgement, accounts for Rust work charges and requires EOF before
its final report. No runtime argument can load a saved proposal or callback.
`holder_login.py` retains the one-interactive-login PKCE/mTLS flow;
`handoff_operator.py` stages/installs operator-reviewed routes without network I/O.
