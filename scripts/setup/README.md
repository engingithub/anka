# Hosted setup and browser sign-in

## Current integration status (2026-12-05)

New entry points are publication_operator.py (select the existing verifier role), boot_operator.py (stage/install images and grant local boot permission), boot_worker.py (embedded supervised machine-authentication dialogue), and boot_acceptance.py (real compiled boot/restart/revocation evidence). They never administer Keycloak.

SU116/HB117 implementation is delivered; Rust test compilation and focused checks
passed on the laptop. The corrected full-suite assertion, binary/CLI and actual
hosted boot acceptance remain pending. See [the current runbook](../../SETUP.md#hosted-boot-runbook).
Earlier slice-specific acceptance and limitations below are historical.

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

The compiled worker now embeds twelve modules (including the private handoff and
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

## Current setup/enrollment integration

SU114 is accepted and merged: 253 Python checks across two laptop runs, 60 focused
Rust tests, release build and seven CLI checks. SU115 now connects authenticated
provider state reads and an exact durable journal to the live setup owner. EP110
also preserves full-width identifiers through its mutation/recovery path. Live
setup action approval/publication and boot are still incomplete.

Use the [current operator and test runbook](../../SETUP.md#provider-checkpoint),
[whole hosted boot path](../../SETUP.md#hosted-boot-critical-path), and
[central acceptance](../../docs/ACCEPTANCE.md#su115-provider-checkpoint).
The current gate is `bash scripts/check-anka110-provider-checkpoint.sh --python-only`
(356 checks); `--rust` selects 75 focused tests, release build and 11 CLI checks.
No additional interactive login or Keycloak administration is introduced.

`checkpoint.py` checks the selected reader material and bounded TLS replies, and
creates the immutable `enrollment.intent`. `checkpoint_operator.py` stages and
installs the public selection; private keys remain in pinned private files.
`local_permit.py` verifies local entitlement, separately from checkpoint read
permission. `bootstrap.py` embeds twelve fixed modules, including both suppliers.
`enrollment_pipe.py` binds both observations and the journal to the original Rust
owner. No public JSON report or retained file supplies a resumable owner.

### HB117 macOS CSR fixture repair (2026-12-05)

The initial laptop HB117 Python run passed the nine provider boot-authority checks
then stopped in all four publication tests while constructing the verifier CSR.
The new fixture had omitted the explicit CSR configuration already required by
our sanitized OpenSSL wrapper for LibreSSL. It now supplies the trusted nonempty
DN configuration on stdin with `-batch` and `-sha256`. A new test requires that
configuration and verifies the resulting CSR and certificate/key pair. Production
cryptographic checks are unchanged; neither Rust nor formal contracts changed.

The repaired gate contains 43 tests (9 + 5 + 8 + 5 + 16). Rerun it on macOS before
the Rust gate. Only paste commands into the terminal, not previous test output.

### Defined enrollment status test correction (2026-12-05)

The laptop passed all 43 Python and 23 focused Rust checks. The full library suite
reported 2197 passed, 1 failed, 22 ignored: an older setup codec test still called
status 12 reserved. SU116 defines status 12 as committed enrollment. Only the test
is corrected, with explicit undefined full-width status cases. Runtime handoff
mode and private publication confirmation remain required. Rerun the Rust gate;
release binary/CLI and real boot acceptance have not yet completed.
