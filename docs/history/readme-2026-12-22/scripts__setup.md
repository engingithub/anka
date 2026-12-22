> **Historical snapshot (2026-12-22).** Former `scripts/setup/README.md`. This preserves the pre-refresh explanation and checkpoint history; status claims and commands may be superseded. Relative Markdown links have been rebased. See the [live README](../../../scripts/setup/README.md) and [acceptance records](../../ACCEPTANCE.md) for current guidance.

# Hosted setup and browser sign-in

**Current result:** real public boot, fresh-process restart and revoked-run denial
passed. Boot permission is now deliberately revoked. Preserve all installed and
retained state; see [post-acceptance operation](../../../SETUP.md#hosted-boot-accepted).


## Reviewed runtime migration (RM118)

`runtime_migration.py stage/status/authorize/accept` continues the existing enrolled
installation using a separately built runtime. Follow the complete
[runbook](../../../SETUP.md#runtime-migration). The completed first migration fenced
attempt 1; the second retained consumed attempt 2 and passed live acceptance. The
issuer is not needed. Stage/status are
local checks; root Boot installation and exact provider authorization are separate
operations. Started journals prevent replay after uncertainty. No identities,
images or enrollment drafts are recreated, and the old executable remains intact.

The script default `target/hosted-runtime-03` is an existing historical plan. The
accepted successor is `target/hosted-runtime-04`, with evidence under `acceptance/`.
Do not repeat either run or rebuild either selected executable. Future runtime
changes need a separate build target and a separately reviewed migration plan. `runtime_policy.py` and `boot_worker.py` are embedded
in the candidate; migration operator tools are not. All Rust compilation/tests
remain laptop-run.

## Current integration status (2026-12-05)

Use `hosted_connection.py stage/status/review/install` to connect the existing instance-02
issuer/provider and root-installed enrollment routes. It stages a combined provider
client trust bundle without replacing either CA or creating identities.
`operator_selection.py` preserves matching selections and requires the exact old
fingerprint before retaining/replacing a different tree. `hosted_live.py` supplies
foreground service launch, preflight and one live enrollment-to-boot acceptance run.
For the accepted instance, follow [post-acceptance operation](../../../SETUP.md#hosted-boot-accepted).
The original live workflow below is retained for a fresh prepared installation.
These operator tools are not embedded in Rust; preserve the existing pinned binary.
`hosted_connection.py review` compares the validated staged and installed trees,
reports hashes/sizes without contents, and identifies how permit/revocation files
would be handled. It changes no selection and grants no authority. Connection review/install, RM118 and live acceptance are complete. Do not
stage the connection or provision identities again.
`bash scripts/check-anka110-hosted-live.sh` runs the focused Python checks only.


Runtime support includes `publication_operator.py` (select the existing verifier role), `boot_operator.py` (stage/install images and grant local boot permission), `boot_worker.py` (embedded supervised machine-authentication dialogue), and `boot_acceptance.py` (real compiled boot/restart/revocation evidence). They never administer Keycloak.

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

This directory contains the embedded `anka setup` backend plus separate operator
and acceptance tools. The connection, live runner and Keycloak administration
helpers are not embedded runtime modules. See [SETUP.md](../../../SETUP.md) and the operator's
[Keycloak deployment guide](../../../KEYCLOAK_DEPLOYMENT.md).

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
  invoked by setup or boot. Its [runbook](../../../KEYCLOAK_DEPLOYMENT.md#local-podman)
  covers provisioning, trust installation, resume and diagnostics.

`bash scripts/check-anka110-setup-enrollment.sh --python-only` now runs 125 checks:
20 SU110, 20 SU111, 36 SU112 runtime, 15 formal-runner and 19 real-acceptance-runner
checks, plus 15 provider preparation/provisioning checks. The preceding 91-check Python gate, nine focused Rust tests, release build
and six compiled CLI checks passed on the developer laptop; SU112 is merged.
The new runner changes no Rust code and does not require recompilation of the
accepted binary. Its real existing-Keycloak run passed all nine cases. See the
[acceptance record](../../ACCEPTANCE.md#su112-real-acceptance).
No new full Rust suite or production registration is claimed.

The LibreSSL 3.3.6 CSR repair remains mandatory: an affirmative signature verification
result is required even when the crypto tool returns zero. Delivery checks covered
OpenSSL 3.5.9, LibreSSL 3.3.6 and aliased temporary paths with spaces. Rust compilation
and real Mac/Podman acceptance were performed on the developer laptop, not in delivery.

## Existing Keycloak lab enrollment upgrade

`keycloak_enrollment.py` is an explicitly invoked operator companion to
`podman_lab.py`. It prepares private pinned inputs, creates only absent owned
holder/resource clients, replaces only the lab's Keycloak container, and preserves
the original server for rollback. A dedicated public credential-CA mount enables
optional client-certificate HTTPS without changing browser login. It never runs
from `anka setup`/boot and is not included in embedded runtime source lists.

Run `bash scripts/check-anka110-keycloak-enrollment.sh` for the 39 Python checks.
Follow [the operator runbook](../../../KEYCLOAK_DEPLOYMENT.md#local-enrollment-upgrade)
for prepare/apply/status/rollback. After preparation, legacy lab resume is fenced;
use the upgrade helper. Real upgrade apply/status passed on the laptop; public enrollment subsequently committed; public boot, fresh-process restart and revoked-run denial subsequently passed.

## SU112 hosted setup continuation

SU112's formal, Python and focused compiled laptop checks passed and the runtime
is merged; [accepted evidence](../../ACCEPTANCE.md#su112-laptop-acceptance).
`anka setup enroll` obtains a private certificate candidate under separate local
permission, while `setup reconcile` makes a fresh read-only outcome query.
Neither command administers Keycloak or grants installation/boot authority.
All nine [real existing-Keycloak/issuer cases](../../ACCEPTANCE.md#su112-real-acceptance)
passed on the laptop after the 125-check Python gate. The completed issuer instance
has issue/read permissions revoked; preserve its state. At that checkpoint the next boundary was authenticated local enrollment approval,
BR110 inventory and EP110 publication. SU116/HB117 now connects those mechanisms;
real composed enrollment/boot/restart/revocation acceptance has now passed. Keep user/operator instructions in the [setup runbook](../../../SETUP.md).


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
[repair evidence](../../ACCEPTANCE.md#su112-python-39-compatibility-repair).

## Existing-Keycloak acceptance runner

`acceptance.py` checks the selected inputs and drives the existing compiled setup
command through nine cases, including issuer restart and explicit local permission
revocation. It starts only its own reference issuer; it never provisions or
administers Keycloak. `test_acceptance.py` covers report validation, subprocess
cleanup, input replacement and the composed Python/TLS/SQLite path.

The default `check-anka110-setup-enrollment.sh --python-only` gate now runs 125 checks
(91 existing, 19 runner and 15 provider preparation/provisioning checks). `--preflight` performs local input checks;
`--real` requires an exclusive report directory and explicit `--exercise-revocation`.
Follow the [canonical runbook](../../../SETUP.md#existing-keycloak-acceptance); the real
run ends with both local issue and read permissions revoked on its dedicated issuer.

## Local reference provider preparation

`provider_lab.py prepare` supplies the missing operator workflow for a real local
EP110 configuration, separate role PKI and empty database. It uses the prepared
installation's public files and explicit subject, authenticates the installed
identity profile and never accesses the machine private key or Keycloak admin API.
`test_provider_lab.py` covers actual certificates/store initialization, issuer
binding, private input checks and incomplete-state preservation. Follow the
[ordered runbook](../../../SETUP.md#local-provider-preparation), then the real gate.
That operator helper initializes reference state; it does not register or boot
an installation. The merged handoff/boot workflow below supplies the runtime
composition; real acceptance passed. Stronger rollback protection remains open.

The standalone provider command now initializes its shared helper import path before
loading `login`. Two subprocess regressions run with a minimal environment from an
unrelated working directory, so earlier test imports cannot hide this dependency.
The negative CLI check also rejects a traceback masquerading as a normal refusal.

## Current setup/enrollment integration

SU115–HB117 and the existing-instance operator workflow are merged. Authenticated
provider checkpoints and exact intent journaling now feed live enrollment publication;
the public boot command uses current machine permission and a retained one-use attempt.
Receipts, diagnostic reports and saved owner frames are not reusable authority.

Reviewed connection activation, public enrollment and boot/restart/revocation
acceptance completed on the laptop. Follow [post-acceptance operation](../../../SETUP.md#hosted-boot-accepted)
and [accepted evidence](../../ACCEPTANCE.md#hb117-live-accepted). Normal boot opens no browser,
creates no Keycloak objects and invokes no compiler. Linux and macOS are the hosted
targets; native/FPGA trust suppliers and whole-provider rollback resistance remain
separate work. Preserve uncertain, consumed and revoked state.

`bash scripts/check-anka110-hosted-boot.sh --python-only` selects 44 checks.
`bash scripts/check-anka110-hosted-live.sh` selects 28 operator checks after the
read-only selection-review extension. That expanded gate passed in delivery; the
preceding 21-check gate and the 44-check gate passed on the laptop. The gates overlap
in six boot-operator checks. `--rust` selects
the focused and full release Rust suites, release build and seven compiled CLI
checks. Run that rebuilding gate only in a separate development checkout or before
preparing a new installation; preserve instance 02’s pinned executable.
`--real` selects the actual boot/restart acceptance harness;
include `--exercise-revocation` for the denial case. Use the runbook's complete
arguments and operator prerequisites. The provider-checkpoint gate remains a
prerequisite regression entry point; its passing result alone is not real boot.

`checkpoint.py` checks the selected reader material and bounded TLS replies, and
creates the immutable `enrollment.intent`. `checkpoint_operator.py` stages and
installs the public selection; private keys remain in pinned private files.
`local_permit.py` verifies local entitlement, separately from checkpoint read
permission. `bootstrap.py` embeds the fixed trusted modules, including checkpoint and publication suppliers.
`enrollment_pipe.py` binds both observations and the journal to the original Rust
owner. No public JSON report or retained file supplies a resumable owner.


## Local instance-02 preparation continuation

`prepare_enrollment_lab.py` handles the expected setup-status exit code 3 and
validates `prepared_not_enrolled` before preparing the provider/issuer and applying
the existing Keycloak upgrade. It uses the already-created installation and
refuses existing downstream state; it never resets or regenerates credentials.
Default mode checks only; `--run` explicitly executes operator provisioning.
Instance 02 has already completed this preparation: continue with the staged
connection instead of invoking this driver again.
See [the continuation runbook](../../../SETUP.md#local-preparation-exit-code-and-paste-safe-continuation).
Run `python3 scripts/setup/test_prepare_enrollment_lab.py` for its nine control-flow
checks. These simulate child commands; they do not establish real provisioning.

The container environment parser accepts ordinary mixed/lowercase identifiers,
including Podman's `container` variable. It still rejects duplicate or malformed
names and requires the exact selected Keycloak settings. The upgrade fixtures now
include container defaults for both original and replacement servers.

The audience mapper explicitly sets `userinfo.token.claim` to the string `false`,
matching the real Keycloak readback. Full mapper equality remains required; missing,
boolean, enabled or unknown settings are rejected. Existing matching clients are
reconciled by `apply` without recreation or secret rotation.

## Keycloak/PostgreSQL backup

`backup_keycloak.py` creates a private logical database/roles backup, lab-state
archive, pinned image archives, metadata, checksums and recovery notes without
stopping services. Its default destination is outside the repository under
`~/AnkaBackups`; `--verify` checks an existing backup. Read the
[backup runbook](../../../KEYCLOAK_DEPLOYMENT.md#back-up-the-upgraded-keycloak-and-postgresql-lab)
for scope, secret handling and restore limitations. Run
`python3 scripts/setup/test_backup_keycloak.py` for the 13 backup checks. The real
laptop backup and file-integrity verification passed; a full restore remains untested.
