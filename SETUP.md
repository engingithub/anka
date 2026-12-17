# Installing and booting Anka64

Future work: [post-quantum migration](docs/POST_QUANTUM_MIGRATION.md) will require
an authorized credential transition that preserves installation identity,
revocation and consumed attempts. This is not an instruction to regenerate
keys, repeat enrollment or change installed selections. Nano remains the current
priority; the accepted setup and boot procedures below remain current.

<a id="hosted-boot-accepted"></a>
## Current state: real hosted boot acceptance passed — 2026-12-05

The observation-repair candidate passed the laptop Python/Rust/build/CLI gates.
The second reviewed migration committed at version 4, then the public acceptance
runner passed initial guest exit 42, exit 42 in a fresh host process with a separate
consumed attempt, and denied boot after revocation. See
[the exact evidence and bindings](docs/ACCEPTANCE.md#hb117-live-accepted).

**The boot grant is deliberately revoked now.** This is the expected successful
end of `accept --exercise-revocation`. Do not rerun that command, repeat enrollment,
clear started markers, refund consumed attempts, or create another report directory
to bypass the retained run. Further booting requires a separate explicit operator
review and fresh current permission; restarting the provider alone does not grant it.

### Preserve the accepted installation

Keep these executables unchanged because their hashes are retained in enrollment
or runtime-selection history:

- `target/release/anka` — original enrollment runtime.
- `target/hosted-runtime-build/release/anka` — first migrated runtime.
- `target/hosted-observation-build/release/anka` — accepted, currently selected runtime.

Keep `target/setup-enroll-02`, `target/setup-provider-02`, `target/setup-issuer-02`,
`target/keycloak-login-01`, `target/hosted-connection-02`, all installed/retired host
selections, and the reports/plans in `target/hosted-live-02`,
`target/hosted-runtime-03` and `target/hosted-runtime-04`.
The accepted evidence is under `target/hosted-runtime-04/acceptance`:

- `result.json`
- `initial_real_guest.log`
- `fresh_host_process_real_guest.log`
- `revoked_boot_denied_without_execution.log`

The provider terminal may now be stopped with **Ctrl+C**. No issuer terminal is
needed. Service shutdown has not been independently observed; this is an operator
instruction, not a claim that it has already happened. No further live mutation
is needed to complete this acceptance gate.

### What comes next

The observation-expiry fix and acceptance records are now merged by developer
confirmation (2026-12-06). Current work is the formal-only
[compiler evolution foundation](DESIGN_NOTES.md#compiler-evolution-plan); its
Kleis/Python checks need no Rust rebuild, service or boot action. The existing
candidate and successful live evidence remain preserved. Use a separate checkout or
fresh Cargo target for future runtime work; do not overwrite a selected executable.

The agreed development direction after hosted boot is richer guest compiler
support, explicit libraries and initial services. The accepted guest is a bounded
exit-42 program, not an interactive shell or a booted network-service stack.
The full backup restore drill and stronger provider rollback protection remain
separate validation tasks. Keycloak administration stays an external prerequisite.

### Ordinary boot, services and binary installation

The multiple foreground terminals were development orchestration. Enrollment used
an issuer to obtain a machine credential; subsequent boot uses that enrolled
credential and the live provider. A finished hosted package should run the provider
under service management and expose one ordinary launch command. That packaging
has not been delivered yet. The provider remains a live dependency of this profile;
an offline profile needs separately specified authorization/revocation/replay rules.

The initial live driver combined offline CC2 image preparation, installation,
enrollment/authorization and boot. The acceptance run reused the durable installed
images. Neither cold boot nor a fresh-process restart requires recompiling them.
A future binary distribution should ship a verified prebuilt host runtime and
precompiled bootstrap/guest images, with installation, enrollment and upgrades as
separate explicit operations. Native/FPGA boot must supply equivalent trust and
retention properties without inheriting the hosted terminal/Python/SQLite layout.

The procedures below are retained as reproducible implementation history. Their
`hosted-runtime-03` and `hosted-runtime-04` paths already exist on this laptop;
do not execute their staging or acceptance commands again as routine boot.

<a id="boot-observation-repair"></a>
## Completed continuation: consumed attempt and observation-boundary repair

RM118 merged after the corrected laptop Python gate and isolated Rust/build/CLI
checks. Explicit migration committed at version 3; Boot selection
`9036ac35e76428db29963d13509d8516c266ff7b058e11a0d26646ec6feb414a`
selects runtime `62069b922530695ff06eddd6939f3610d58186930bbc8c8b894b1e76cbe6dbf6`.
The original draft runtime remains
`31c78c4fb3ddde9375f35c1ce424021cd19afddec00f69b1833d4c0b9aba3a3f`.

Acceptance then consumed **serial 2**, reaching the bootstrap guest's storage
reply path before refusal. The saved result is failed with no passed checks.
The provider observation is version 3, attempts 1, serial 2, phase `consumed`,
active grant and one retained migration. The failure took 2.212s; 99,991 work
units and 31 reservations remained. It preceded attempt expiry by about 117s
and grant expiry by about 3,464s. This was not exhaustion of those limits.

The embedded worker incorrectly clamped a provider observation to `floor(now)+1`.
That can expire during final validation or in transit across a second boundary.
The fix retains the provider's original expiry and the independent 250 ms
monotonic cache limit, never slides either on reuse, and refuses actual expiry
before encoding a reply. Rust's existing expiry/sequence checks remain unchanged.
Authority-observation failures now emit bounded escaped diagnostics before a
higher layer returns its generic denial. This is a reproduced defect consistent
with the timing; the saved log cannot prove that it was the only cause.

### Preserve the existing installation and both runtimes

Do not repeat `accept` for `hosted-runtime-03`, clear markers, regenerate images,
re-enroll, or refund the consumed attempt. Keep all instance-02 state,
`target/hosted-live-02`, `target/hosted-runtime-03`, `target/release/anka` and
`target/hosted-runtime-build/release/anka`. The last executable is selected now;
rebuilding it would invalidate both the installed selection and retained plan.

You may stop terminal A with Ctrl+C while testing. Its consumed slot is already
durable. Restart only the provider against the same database before staging the
next reviewed migration. There is no need for the issuer or a Keycloak login.

### Validate a separate candidate on the laptop

```bash
bash scripts/check-anka110-boot-observation.sh --python-only
bash scripts/check-anka110-boot-observation.sh --rust
```

The first command runs nine deterministic observation tests and the existing
migration/hosted gates with temporary fixtures. The second uses only
`target/hosted-observation-build` for focused/full release library tests, candidate
build and compiled CLI checks. No Rust compilation/tests were run in delivery.
A rebuilt executable is required because `boot_worker.py` is embedded in Rust;
editing the checkout cannot repair an already-built executable.

### Stage the next reviewed migration only after validation passes

In terminal A, if it was stopped:

```bash
python3 scripts/setup/hosted_live.py serve-provider
```

In another terminal:

```bash
python3 scripts/setup/runtime_migration.py stage \
  --directory target/hosted-runtime-04 \
  --binary "$PWD/target/hosted-observation-build/release/anka"
python3 scripts/setup/runtime_migration.py status \
  --directory target/hosted-runtime-04
```

This is an explicit new runtime successor, not a retry of the failed acceptance.
It retains the exact consumed predecessor in the next history entry. Review the
new plan's hashes and grant window. For the last observed state, the predecessor
must be version 3 / serial 2 / attempts 1, with a consumed slot; the previous
runtime must match `62069b...` and the origin must remain `31c78c...`. Stop on any
unexpected change. An expired but unrevoked predecessor requires this explicit
fresh grant; migration does not silently renew or revive revoked authority.

Use the **new plan hash** and the **installed Boot hash reported by this staging**:

```bash
read -r -p 'Reviewed expected installed Boot SHA-256: ' boot_sha
sudo /usr/bin/python3 scripts/setup/boot_operator.py install \
  --source target/hosted-runtime-04/selection \
  --expected-installed-sha256 "$boot_sha"
```

Only after successful installation:

```bash
read -r -p 'Reviewed new migration Plan SHA-256: ' plan_sha
python3 scripts/setup/runtime_migration.py authorize \
  --directory target/hosted-runtime-04 \
  --expected-plan-sha256 "$plan_sha"
python3 scripts/setup/runtime_migration.py status \
  --directory target/hosted-runtime-04
```

Require the exact new installed selection and confirmed committed/reply-recorded
migration. For the observed predecessor, version becomes **4**, serial stays **2**,
consumed count stays **1**, and the current slot is empty. The consumed predecessor
remains retained; no effect or identity is erased.

Only after those checks:

```bash
python3 scripts/setup/runtime_migration.py accept \
  --directory target/hosted-runtime-04 --exercise-revocation
```

Success requires real guest exit 42 twice, then revoked denial. With no intervening
operations the successful boots use serials 3 and 4; total consumption becomes 3
(including the earlier failed consumed attempt). Evidence belongs to
`target/hosted-runtime-04/acceptance`; the original two failed runs remain untouched.
A failure is terminal for this acceptance invocation: preserve state and inspect
logs, including any `Hosted boot authority observation refused` message. Do not
retry, clear journals or change report names to bypass the started marker.

The earlier RM118 procedure below is retained as the completed first migration.
Its `hosted-runtime-03` commands are not recovery instructions for the consumed slot.

<a id="runtime-migration"></a>
## Completed first runtime migration — RM118

**Current evidence, December 5:** the reviewed connection is installed and public
enrollment committed. The first boot stopped at provider version 2, serial 1,
zero consumed attempts, slot `reserved`. No guest completion was reported.
The immutable-image opener repair subsequently passed laptop validation: four new
Rust regressions and all 92 artifact-module tests (the four are included in 92).
RM118 now implements the explicit runtime change needed to use that repair.
At this earlier checkpoint, its candidate Rust/build/CLI gate passed on the laptop: 2,202 library tests, zero
failures, 22 ignored, and seven CLI checks. The Python gate stopped at a fixture
clock mismatch; apply the test-only correction and rerun `--python-only` before
activation. The remaining Python suites were not reached in that laptop run.
The subsequent repaired runtime passed real boot acceptance; see the current
checkpoint above. This earlier fixture-only correction required no Rust rebuild.

Preserve `target/release/anka`, `target/setup-enroll-02`, `target/setup-provider-02`,
`target/setup-issuer-02`, `target/keycloak-login-01`, `target/hosted-connection-02`,
`target/hosted-live-02` and all installed/retired selections. Do not rerun enrollment,
clear journals, reset the database, edit runtime hashes, make installed images
writable, or boot under sudo. Keycloak upgrade apply/status and backup integrity
passed; the full restore drill remains untested.

The original executable remains pinned by the original enrollment draft and
connection. Migration selects a separate executable for **boot only**, preserving
the installation ID, person, keys, certificate, receipt, images and original draft.
The root-owned Boot selection records the exact predecessor and successor; a
separate provider authorization binds the new runtime and complete boot policy.
The embedded worker still checks the actual executable digest and current grant.
The issuer and Keycloak are not contacted by this continuation.

### 1. Validate and build on the laptop

**For the supplied passing RM118 Rust log:** apply the clock-fixture correction,
then rerun only the Python gate. The existing candidate remains valid; do not
repeat the Rust build for this test/documentation-only follow-up. The complete
commands below remain the reproducible build procedure for a fresh checkout.

Run from `/Users/enginatik/git/cee/anka` after applying the changed files:

```bash
bash scripts/check-anka110-runtime-migration.sh --python-only
python3 scripts/check-anka109-gates.py \
  --kleis "$HOME/.cargo/bin/kleis" \
  --kleis-root "$HOME/git/cee/kleis" \
  --only-runtime-migration --timeout 1800
bash scripts/check-anka110-runtime-migration.sh --rust
```

The Python command runs the new provider/operator checks and the existing hosted
boot and connection gates. These use temporary fixtures, not laptop identities.
The formal pair has 35 positive witnesses and 35 explicitly disproved hostile
claims. The Rust command runs the focused and full release library tests, builds
`anka` and runs seven compiled CLI checks. It fixes `CARGO_TARGET_DIR` to
`target/hosted-runtime-build`, leaving the enrolled `target/release/anka` untouched.
Do not use the older hosted-boot `--rust` command here: it builds in the normal target.
Stop if any gate fails. These commands install nothing and grant no permission.

### 2. Restart only the existing provider

If terminals A and B still run the original services, press **Ctrl+C in each** and
wait for the shell prompts. Save their output if useful; keep all state directories.
Do not use `kill -9`, delete databases or provision new service identities.

In terminal A, start the updated provider against its existing database:

```bash
python3 scripts/setup/hosted_live.py serve-provider
```

Leave it running. This explicit startup fences the old reserved slot, preserving
serial 1 and consumed count 0. Migration itself refuses a still-reserved slot.
The old attempt cannot be consumed or retried. **Leave the issuer stopped**;
normal boot and runtime migration use the already enrolled machine. Do not start
the live enrollment runner or repeat its preflight for a fresh installation.

### 3. Stage and review the runtime successor

In terminal C:

```bash
python3 scripts/setup/runtime_migration.py stage \
  --binary "$PWD/target/hosted-runtime-build/release/anka"
python3 scripts/setup/runtime_migration.py status
```

The new private directory is `target/hosted-runtime-03`. Staging creates a plan,
retained provider/Boot snapshots and an exact copy of the selected images with a
new boot descriptor. It checks the old grant, enrolled record, original connection,
identity files and candidate executable. It neither installs nor grants nor boots.
An existing or partial migration directory is refused and preserved.

Review `plan.json` and `status`: the origin/previous runtime must be the original
runtime for this first migration; the proposed runtime must be the separately
built candidate. The provider must show the retained serial/count, with a fenced
slot. Note the printed **Plan SHA-256** and **Expected installed Boot SHA-256**.
The latter is a Boot-tree fingerprint, **not** the earlier Enrollment-tree hash
`7326e374...`. Do not reuse the earlier connection-install hash.

The plan requests a fresh finite boot grant: 3,600 seconds from staging by default,
100,000 work units and 32 reservations. `--seconds` accepts 60–3,600 at stage time.
This is new explicit authority; spent work, consumed attempts and old serials are
not refunded. A revoked predecessor is refused. An expired but unrevoked predecessor
may be replaced only through this explicit review and fresh authorization.

### 4. Explicitly install, then separately authorize

Use the two hashes just reviewed. These Bash prompts avoid placeholder hashes:

```bash
read -r -p 'Expected installed Boot SHA-256 from stage/status: ' boot_sha
sudo /usr/bin/python3 scripts/setup/boot_operator.py install \
  --source target/hosted-runtime-03/selection \
  --expected-installed-sha256 "$boot_sha"
```

Require the installer to succeed before proceeding. It retains the old Boot tree
under a reported `.retired-...` sibling. Installation grants no authority. The
existing Enrollment and Deployment selections remain unchanged.

```bash
read -r -p 'Reviewed migration Plan SHA-256: ' plan_sha
python3 scripts/setup/runtime_migration.py authorize \
  --expected-plan-sha256 "$plan_sha"
python3 scripts/setup/runtime_migration.py status
```

Require `Runtime migration committed` and status showing
`migration_committed: true`, `authorization_reply_recorded: true`, the exact
proposed installed hash, unchanged consumed count/serial and no current slot.
For the observed laptop predecessor, version advances **2 → 3**, serial remains
**1**, consumed count remains **0**. Any intervening state change is refused.
The atomic provider commit retains the old fenced lane in `runtime_history`.

Authorization writes a durable started marker before sending its one request.
A timeout/lost reply never triggers a resend. `status` can reveal a committed
migration without granting anything; missing completion evidence still blocks
acceptance. Preserve all journals for inspection rather than clearing markers or
constructing a replacement plan. The same applies if the grant expires or a step
fails after installation; no automatic rollback or renewal is performed.

### 5. Run fresh public boot acceptance

Only after the confirmed migration:

```bash
python3 scripts/setup/runtime_migration.py accept --exercise-revocation
```

This invokes the candidate's ordinary `boot` command twice in separate processes,
requires real guest **exit 42**, verifies distinct consumed attempts and unchanged
images/record, then explicitly revokes permission and requires a denied boot with
no new consumption. It performs no enrollment or guest/Rust compilation. With the
reported predecessor and no intervening operations, successful runs consume
serials **2 and 3**; consumed count becomes **2**. Serial 1 remains fenced history.
The revocation check intentionally leaves boot permission revoked.

Evidence is written to `target/hosted-runtime-03/acceptance/`, including
`initial_real_guest.log`, `fresh_host_process_real_guest.log`,
`revoked_boot_denied_without_execution.log` and `result.json`. The original failed
`target/hosted-live-02` remains untouched. A started/failed acceptance cannot be
rerun. Preserve provider/installation state and logs on any failure; improved
bounded boot diagnostics identify the failing phase when available.

Migration history retains at most 16 predecessors and is never pruned by this
workflow. Older provider code that does not understand `runtime_history` must not
be used after migration. The reference SQLite deployment still does not protect
against whole-provider rollback; identity/issuer rotation, credential renewal and
automatic recovery from uncertain effects are separate work.

<a id="readonly-artifact-repair"></a>
### Accepted read-only artifact repair and retained first failure

`ArtifactStore::open_readonly()` formerly requested read/write payload access.
Root-owned mode-0444 boot images correctly reject that request for an ordinary
user. The fix requests read-only access for read-only stores and preserves mutable
store writes. The generic first-failure log is consistent with this defect but
cannot exclude additional later defects. No file-permission relaxation is needed.

The laptop ran `bash scripts/check-anka110-readonly-artifacts.sh` in the isolated
`target/hosted-readonly-validation` target: four new tests passed in 0.35s; all 92
artifact tests passed in 10.62s, with zero failures/ignored. That library-only gate
did not replace the enrolled executable. No Rust compilation/tests were run in
delivery. Continue above with the separately built migration candidate.

<a id="hosted-boot-runbook"></a>
## Original hosted boot workflow — SU116 / HB117

This delivery connects the ordinary hosted path on Linux and macOS. One live
setup sign-in can publish the exact enrollment through the selected provider.
Subsequent `anka boot` uses the machine certificate and key, current local boot
permission, and an independently retained one-use attempt. It does not open a
browser, administer Keycloak, or invoke CC2. **The runtime and operator workflow
are merged to `main`. The latest laptop Python and existing Kleis gates passed;
public enrollment has now committed, but hosted boot/restart/revocation acceptance
subsequently passed after the two retained failures and reviewed runtime upgrades.**
See [current evidence](docs/ACCEPTANCE.md#hosted-live-connection) for provenance and
[the earlier runtime gate](docs/ACCEPTANCE.md#hb117-delivery) for Rust results.

The first selected initial guest is intentionally bounded: it is compiled with
CC2 ahead of boot, downloaded through the real typed-socket/NIC/TCP/file path,
and exits with **42**. A successful public boot command returns **0** and reports
that guest result. This establishes the hosted execution boundary, not an
interactive shell, a native firmware boot, or an FPGA implementation.

<a id="existing-02-live-workflow"></a>
### Retained first-run procedure: operator connection and live run

**Completed first-run preparation; do not repeat for the enrolled instance.**
Use [runtime migration](#runtime-migration) for its current continuation.

**December 5 checkpoint:** Keycloak enrollment upgrade `apply` and `status`
succeeded on the laptop. PostgreSQL/Keycloak backup completed and file integrity
was verified; a full restore drill remains **untested**. Preserve
`target/setup-enroll-02`, `target/setup-provider-02`, `target/setup-issuer-02` and
`target/keycloak-login-01`. Do not run the preparation driver or provision/init
commands again. Keycloak administration remains an external operator prerequisite;
none of the commands in this continuation administers Keycloak.

The original merged connection delivery changed operator Python tooling and documentation
only; RM118 above additionally changes embedded runtime code. It changed no Rust source, embedded worker, Kleis contract or runtime
authority transition.
**Keep the existing `target/release/anka`: its exact digest is already pinned.**
There was no Rust rebuild requirement for that original connection delivery. Rust compilations/tests
remain laptop-run; if independently rebuilding for review, use a separate Cargo
target directory and do not substitute that executable into the existing draft.

**Subsequent laptop checkpoint:** the expanded 28-check operator gate passed,
review/install completed, and both connection hashes now equal
`7326e37425bc35a513b2c142c91c74a158d16e68ce6f792250ce2810cdf5613e`.
Public enrollment committed; first boot failed at a retained reservation.
The following commands document the completed review flow. `status` and `review`
remain read-only, but do not repeat install or the live run as recovery.

```bash
python3 scripts/setup/hosted_connection.py status
python3 scripts/setup/hosted_connection.py review
```

`review` emits JSON with the observed installed hash, staged hash, proposed result
hash, and each added/modified/removed relative file path with its old/new SHA-256
and byte count. It never prints file contents, contacts services, installs a
selection or grants permission. It rechecks the staged inputs and installed tree
before reporting; activation still independently verifies the installed hash.

Read `disposition` as follows:

| Value | Proposed install behavior |
|---|---|
| `preserve` | The configured connection already matches. Existing allowed permit/revocation files remain in place; `changes` is empty. |
| `install` | No installed selection exists. The listed files would be added. |
| `replace` | The selection differs. Review `changes`; installation requires the exact observed installed hash and retains the entire old tree. |

If `installed_permit_files` is nonempty and `permit_handling` says
`retained_only_in_previous_tree`, replacing the selection would remove those files
from the active path while retaining them in the retired tree. Do not interpret
that as permission to revive a revoked installation or repeat enrollment. Review
the existing installation's state before deciding whether replacement is appropriate.
The report is an observation, not an approval or reusable authority receipt.

The earlier differing-hash/no-live-report observation is superseded by the
installed connection and retained failed live run recorded at the top of this guide.

Do not rerun `stage` for this existing connection. For a future prepared instance
whose connection directory does not exist, `hosted_connection.py stage` is the
exclusive creation step; it is not a reset or replacement command.

The default connection is `target/hosted-connection-02`. Staging is exclusive and
uses the four existing state directories, the existing
`target/setup-operator-01/person-subject.txt`, and the pinned release executable.
It checks the draft/public key/CSR, issuer permission scope, installed identity
profile, provider identity/role pins, and the retained Keycloak upgrade's resource
secret and credential CA. It reads the two existing authority databases in
read-only mode; it never opens the issuer's mutating recovery constructor.
It refuses used/uncertain enrollment state, revoked or expired issuance permission,
an altered binary, missing files, aliases and unsafe permissions.

The public selection combines the existing issuer with its handoff, reader and
verifier routes. Its `local-policy.json` commits the selected installation,
provider, runtime and identity profile; it grants no permission. Reader/verifier
keys and the introspection secret remain in their existing private files; only
paths and hashes appear in the installed selection. `provider-clients.pem` is a
new private bundle containing the existing provider CA and existing machine
credential CA. Neither original CA nor pinned `provider.json` changes.

**Review before replacing an installed selection.** A matching connection is
preserved byte-for-byte, including any existing permit/revocation. A different
installed selection causes refusal and prints its full tree SHA-256. After
reviewing that selection and the staged bundle, explicitly acknowledge that exact
fingerprint:

```bash
sudo /usr/bin/python3 scripts/setup/hosted_connection.py install \
  --expected-installed-sha256 PASTE_THE_REPORTED_64_HEX_FINGERPRINT
```

The operator activates the reviewed new tree and retains the entire previous
Enrollment tree in a sibling `Enrollment.retired-…` directory (lowercase on Linux).
This can change the active host selection used by older installations; it never
changes their machine keys, provider databases or permissions. It is not an
IE110 credential/trust rotation or a recovery of an old enrollment owner.
Run it with setup/boot clients stopped. Activation serializes these new installers,
but cannot lock out unrelated legacy administrative commands. A crash between the
two renames leaves the fixed path absent, both trees retained, and runtime fails
closed. Inspect that state manually; no automatic restore, deletion or replay is
provided. An existing selection is never silently overwritten.

Start the existing services as your ordinary installation user in **two separate
terminals**. Keep them running through the live run:

```bash
# Terminal A: existing provider database/server, combined client trust, port 9466.
python3 scripts/setup/hosted_live.py serve-provider
```

```bash
# Terminal B: existing credential issuer and retained issuer database, port 9455.
python3 scripts/setup/hosted_live.py serve-issuer
```

These commands use `serve`, never `init` or `provision`. They do not start or alter
Keycloak. Keycloak must already be running in its upgraded configuration. Do not
start duplicate provider/issuer processes; existing service locks and port binds
refuse that. An explicit service restart preserves/fences retained effects under
the existing protocol. No background service is silently restarted by the runner.

In a third terminal:

```bash
python3 scripts/setup/hosted_live.py preflight
python3 scripts/setup/hosted_live.py run --exercise-revocation
```

Preflight checks installed connection equality, unused local/provider/issuer state,
issuer permission validity, and real pinned TLS handshakes to both services. These
probes consume bounded ingress work, but issue no provider grant or credential.
They are not proof of the real Keycloak holder flow; the live handoff must prove it.
An enrollment permit already installed is a stop, not an instruction to delete or
renew it. The fresh runner must not silently revive revoked/expired permission.
If this is a partial prior run, preserve it and inspect its logs.

If a **Boot** selection is already installed, preflight stops and reports its full
tree hash. Review it first. Add `--expected-boot-sha256` with that exact reported
fingerprint to **both** preflight and run. The new images are fully validated before
replacing it; its entire previous tree is retained as `Boot.retired-…`. A stale
fingerprint refuses replacement. No replacement is inferred merely from an old
selection's existence. This flag affects only explicit operator image selection;
`anka boot` accepts no trust override.

The run creates a new private `target/hosted-live-02` and performs:

1. Offline `anka boot-image` using the existing executable/CC2, before consuming
   personal enrollment. This prepares the bounded exit-42 guest; ordinary boot
   still invokes no compiler.
2. Sign the exact installation/person/runtime/provider enrollment permit for the
   unused provider's observed version 0 and install it with host `sudo`.
3. Invoke the public `anka setup handoff --json` once. Complete the browser sign-in.
   Only exit 0 with `enrolled`/`enrollment_committed`, matching retained provider
   record, and no consumed boot attempt permits continuation. Exit 3 is incomplete
   and stops the run. No prior issuance owner or saved token is reused.
4. Stage/install selected images, then grant exact machine/image/runtime permission
   with the committed provider's version-1 CAS. The runner records a started marker
   before the grant; an uncertain reply is never automatically retried.
5. Run the public boot command twice in separate processes, verify guest exit 42,
   one additional durable consumption per run, distinct attempts and unchanged
   stored images. With `--exercise-revocation`, revoke local Anka permission, run a
   third denied boot, and leave that permission **revoked**. Keycloak is untouched.

Host `sudo` may prompt when installing the permit and images. The runner itself
and the services must not run under `sudo`. Outputs, started markers, child return
codes and the final result stay under the report directory. `boot-acceptance/`
contains the actual boot/restart/revocation logs. Any failure preserves all state;
there is no whole-run resume or automatic refund. A new report-directory name
cannot make consumed enrollment state unused. Do not rerun after uncertainty or
delete journals, permits, records or identities to force success. Inspect the
specific failing step and reconcile retained effects first.

After enrollment, ordinary boot remains:

```bash
target/release/anka boot --directory target/setup-enroll-02
```

It needs the existing provider and a current explicit boot grant, not the issuer
service or a browser/Keycloak administration session. The command is expected to
be denied after the revocation acceptance case until an operator explicitly grants
new permission at the current provider version. Do not use the live enrollment
runner to obtain another boot grant.

Laptop Python and Linux Kleis results are recorded in [ACCEPTANCE.md](docs/ACCEPTANCE.md#hosted-live-connection).
Actual composed laptop enrollment, hosted boot/restart/revocation and the backup
restore drill were separate pending gates at this checkpoint. Live boot/restart/
revocation subsequently passed; the restore drill remains untested.

### Validate before provisioning a new instance

The merged revision has passed the laptop gate. The commands below reproduce its
Python/Rust checks and the two formal refinements (previously passed in Linux
delivery). A documentation-only update needs no rebuild or new installation.
For changed runtime code, use a separate development checkout: the `--rust` gate
below builds and tests `target/release/anka`, so it must not run in the prepared
instance-02 checkout. Validate the final executable before preparing any new pinned
installation state. Rust compilation/tests remain developer-run.

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-hosted-boot.sh --python-only

python3 scripts/check-anka109-gates.py \
  --kleis "$HOME/.cargo/bin/kleis" --kleis-root "$HOME/git/cee/kleis" \
  --only-boot-identity --timeout 1800

python3 scripts/check-anka109-gates.py \
  --kleis "$HOME/.cargo/bin/kleis" --kleis-root "$HOME/git/cee/kleis" \
  --only-hosted-boot --timeout 1800

# Developer laptop: focused and full release Rust tests, build and CLI checks.
bash scripts/check-anka110-hosted-boot.sh --rust
```

Build the final binary **before** preparing an installation: the exact executable
SHA-256 is pinned into its draft and selected boot configuration. Do not reuse a
machine identity prepared for an older executable, edit its runtime hash, delete
its key, or treat an old acceptance directory as unused. Use a fresh reviewed
installation/provider for this reference profile, or a separately implemented and
authorized rotation workflow. Root selection replacement now has the explicit fingerprint-checked operator path
above; it does not migrate pinned installations or recover uncertain setup state. Back up and retain old selections and
journals; their retirement/replacement is an explicit operator action.

### Local preparation exit code and paste-safe continuation

`anka setup` and `anka setup status` deliberately return **3** for
`prepared_not_enrolled`. This is a successfully prepared draft, not an enrollment
success. Do not place the preparation command directly in a `set -e` or `&&`
sequence expecting exit 0; that stops before provider/issuer provisioning.
Do not blindly ignore all nonzero exits either.

For the local instance `02` whose installation was already prepared, use the
repository helper instead of pasting the long provisioning block:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  python3 scripts/setup/prepare_enrollment_lab.py --run
```

Without `--run` it only checks prerequisites and calls read-only setup status.
It requires exit 3, the exact prepared status, and false login/enrollment/boot
flags before continuing. It never recreates the existing installation. It prepares
the missing `setup-provider-02` and `setup-issuer-02`, then resumes and upgrades
`keycloak-login-01` using that issuer's credential CA. It uses the existing reviewed
`setup-operator-01/person-subject.txt`, deployment and compiled release binary.
No compilation or tests are invoked by the helper.

Provider, issuer and upgrade destinations must all be absent before starting.
If any already exists, or a command fails, the helper stops and preserves state;
it is not a generic recovery or reset command. Do not delete partial state to
repeat it. The existing upgrade helper remains responsible for its own explicit
apply/rollback recovery. This operator sequence does not replace root-installed
Anka selections, grant enrollment or perform boot. Complete those existing
runbook steps after the configuration succeeds.

### Continuing after the Keycloak environment-parser refusal

If preparation reported successful provider and issuer creation, followed by
`Keycloak enrollment operator stopped: environment`, preserve `setup-enroll-02`,
`setup-provider-02` and `setup-issuer-02`. The original parser incorrectly restricted
container environment names to uppercase; Podman/image defaults can be lowercase.
The corrected parser accepts standard identifiers and still rejects duplicate
names and altered selected settings. This failure occurs before the upgrade plan
is written and before any client/container mutation by the upgrade helper.

After applying the parser repair, continue at the upgrade step. Do not rerun the
whole preparation driver, which intentionally refuses existing provider/issuer state.
The helper's default lab is `target/keycloak-login-01`:

```bash
python3 scripts/setup/keycloak_enrollment.py prepare --credential-ca target/setup-issuer-02/credential-ca.pem &&
python3 scripts/setup/keycloak_enrollment.py apply &&
python3 scripts/setup/keycloak_enrollment.py status
```

### Continuing after the audience-mapper readback refusal

The real Keycloak diagnostic showed both clients present, all selected fields and
attributes equal, and one additional holder mapper setting:
`"userinfo.token.claim": "false"`. The requested audience mapper now specifies
that exact value. Full configuration equality is retained; this is not an
exception that ignores extra mapper settings.

For this diagnosed case, keep the existing upgrade plan, resource secret and both
clients. After applying the mapper repair, resume the existing apply operation:

```bash
python3 scripts/setup/keycloak_enrollment.py apply &&
python3 scripts/setup/keycloak_enrollment.py status
```

Do not run `prepare` or the full provisioning driver again. Readback reconciliation
reuses matching owned clients and checks the retained resource secret. It does not
update those clients or rotate their credentials. The container replacement proceeds
only after all required client settings pass. This diagnostic establishes client
configuration, not a successful holder-token exchange, enrollment or public boot.

### Prepare trust once, then publish live enrollment

Keep the existing externally administered Keycloak deployment. The operator
prerequisites remain in [KEYCLOAK_DEPLOYMENT.md](KEYCLOAK_DEPLOYMENT.md): browser
PKCE client, holder client, resource introspection credentials, issuer/CA trust,
and the exact person subject. These are deployment provisioning, never boot actions.

For a fresh reference instance, follow the existing steps below for
[provider and issuer preparation](#prepare-the-local-provider-and-issuer),
[holder route](#operator-prerequisites-and-packaging),
[local signed enrollment permit](#explicit-operator-workflow), and
[provider reader checkpoint](#provider-checkpoint). All must select the **same**
installation, provider profile, endpoint, root and person. Keep the issuer and
provider services running. These earlier instructions are prerequisite references;
their historical exit-3 endpoint is superseded by the live publication below.
Do not run an intermediate handoff merely to test prerequisites: it can leave a
one-use issuance/enrollment intent. Complete all operator selections first.

For the supplied local Podman browser lab, complete the
[existing-lab enrollment upgrade](KEYCLOAK_DEPLOYMENT.md#local-enrollment-upgrade)
after provisioning the selected credential issuer and before starting the live
handoff. The recorded lab initially has neither the holder/resource clients nor
client-certificate trust. The operator helper supplies those prerequisites without
recreating the realm. It needs no Rust rebuild and does not perform enrollment.

Keep the three CA purposes distinct:

| TLS boundary | Public trust material |
|---|---|
| Browser/native client → Keycloak server | Existing `keycloak-login-01/ca.pem` |
| Keycloak → holder certificate validation | Selected `setup-issuer-02/credential-ca.pem` |
| Anka client → provider server | Selected `setup-provider-02/ca.pem` plus the existing endpoint pin |
| Provider → authenticated clients | Provider CA for administrator/verifier/reader certificates **and** credential issuer CA for the enrolled machine certificate |

For the local reference provider, create a separate client trust bundle exclusively;
do not overwrite either CA file or modify pinned `provider.json`:

```bash
(
  set -e
  umask 077
  set -o noclobber
  cat target/setup-provider-02/ca.pem \
      target/setup-issuer-02/credential-ca.pem \
      > target/setup-provider-clients-02.pem
)
```

Pass this bundle as `--ca` when starting the existing provider `server.py serve`.
Its `--cert`/`--key` remain the provider's server identity. TLS trust permits the
handshake; exact certificate pins, provider roles, current grants and retained
attempt accounting still decide authorization. The Keycloak operator helper does
not change provider trust, grant permission, replace root selections or copy any
private CA key. A bundle already present must be reviewed rather than overwritten.

The new publication supplier selects the existing dedicated provider **verifier**
role. It is separate from the reader and root-administrator roles. For the example
fresh instance `02` (substitute the actual reviewed instance paths and port):

```bash
python3 scripts/setup/publication_operator.py stage \
  --output target/publication-selection-02 \
  --installation target/setup-enroll-02 \
  --verifier-certificate "$PWD/target/setup-provider-02/verifier.pem" \
  --verifier-key "$PWD/target/setup-provider-02/verifier.key" \
  --provider-ca "$PWD/target/setup-provider-02/ca.pem" \
  --port 9466

sudo /usr/bin/python3 scripts/setup/publication_operator.py install \
  --source target/publication-selection-02 \
  --installation target/setup-enroll-02

PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  target/release/anka setup handoff --directory target/setup-enroll-02
```

Complete the personal sign-in once. Success is **`enrolled`, exit 0**, after exact
provider commit and private Rust-owner confirmation. Missing prerequisites retain
explicit incomplete/refusal results; they never become an enrollment by changing
a JSON flag. `enrollment.receipt` and `enrollment.inventory` are private caches of
the exact outcome and inputs. Boot independently authenticates and checks the
provider; neither file is a reusable authorization or restored Kernel state.

A lost commit reply or failed final private echo can leave a committed provider
record without client success. Preserve the intent and provider outcome. Never
rerun the mutation owner or delete its journal to force enrollment. Existing
provider reconciliation is read-only and separately authorized; this delivery
does not add an automatic user-facing repair of a missing enrollment receipt.
That recovery case remains an operator stop, not a boot success.

### Build and install the selected images

This explicit offline operation invokes CC2. Normal boot does not.

```bash
target/release/anka boot-image --directory target/boot-images-02

python3 scripts/setup/boot_operator.py stage \
  --output target/boot-selection-02 \
  --installation target/setup-enroll-02 \
  --images target/boot-images-02 \
  --provider-directory target/setup-provider-02 \
  --port 9466

sudo /usr/bin/python3 scripts/setup/boot_operator.py install \
  --source target/boot-selection-02
```

The builder retains a CS110 envelope, AS110 file ledger and actual AOM dependency
for each image. The operator pins their complete SHA-256 values and exact local
artifact manifests. Installation is exclusive and places read-only files under
`/Library/Application Support/Anka64/Boot` on macOS or `/etc/anka64/boot` on Linux.
The descriptor is installed last. Partial output is preserved and refused, not
silently repaired. The runtime accepts no alternate trust roots or image paths on
the command line. Local artifact coordinates remain numeric; external identities
and image/attempt bindings are complete 256-bit values.

### Grant boot permission and run

Enrollment does not itself grant execution. The local Anka operator grants the
selected machine/image/runtime scope through the existing provider's authenticated
administrator role. `--expected-version` is a compare-and-swap precondition, not
a suggested value. A fresh version-0 provider followed by one successful SU116
initial enrollment is at version **1**; use that example only if no other grant or
revocation occurred. A stale version is refused; inspect the actual provider state
rather than repeatedly guessing. This changes Anka permission, not Keycloak policy.

```bash
python3 scripts/setup/boot_operator.py authorize \
  --provider-directory target/setup-provider-02 \
  --expected-version 1 --seconds 3600

PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  target/release/anka boot --directory target/setup-enroll-02
```

The reference grant has a finite 100000-call/work allowance and 32 attempts. Each
boot reserves a new full-width nonce and runtime incarnation and consumes exactly
one provider slot before the bootstrap can run. The original attempt lasts at most
120 seconds. Revocation, exhaustion, changed files, unavailable authority, wrong
machine, replay and expiry stop the path. A consumed or uncertain attempt is never
refunded. A new explicitly requested boot starts a distinct attempt; saved files
never resume the old one.

Read disclosure uses bounded live authority observations (at most 250 ms of local
cache); execution admission and its final commit clock force fresh provider checks.
This is bounded freshness, not instantaneous global revocation. Machine permission
is distinct from personal Keycloak status: disabling a person does not automatically
revoke an independently issued machine grant without an explicit policy link.

### Accept real boot and a fresh process restart

Run after the above setup succeeds. The harness invokes the compiled public boot
command twice in distinct host processes, checks the actual guest exit-42 marker,
checks one additional durable consumption per run, and verifies unchanged stored
images and enrollment. Optional revocation exercises a third denied run and leaves
the local boot permission revoked. It performs no Keycloak administration and does
not compile Rust.

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-hosted-boot.sh --real \
  --binary target/release/anka \
  --directory target/setup-enroll-02 \
  --provider-directory target/setup-provider-02 \
  --report-directory target/hosted-boot-acceptance-02 \
  --exercise-revocation
```

Keep the private report directory and provider database. A Python-only test run,
a saved trace, a certificate or a success-shaped JSON object is not this acceptance.
When the real gate passes, record the exact laptop result centrally in
[docs/ACCEPTANCE.md](docs/ACCEPTANCE.md#hb117-delivery).

### Trust boundary and native follow-up

The reference provider uses serialized SQLite transactions, machine mTLS and
persistent budgets. It is independent of guest snapshots and local installation
files. A same-host service/database is **not** resistant to a privileged administrator
restoring the entire host or provider snapshot. Stronger rollback resistance needs
an independently retained epoch/authority anchor. No such hardware property is
claimed here.

The host supplies Python/OpenSSL, TLS, trusted clocks/entropy, supervision and
filesystem durability. These are deployment dependencies, not guest compiler
requirements. Native/FPGA implementations must refine these contracts with their
own trusted suppliers; board-specific root-key custody, counters, reset, DMA and
network implementations remain design/verification work. A formal hosted model
does not establish a silicon proof. After successful hosted boot acceptance, the
next product work is guest compiler/library enrichment and sustained initial services.


## Historical setup checkpoints and prerequisite details

The sections below record successive implementation slices. Their statements that
boot or publication were unavailable are historical. Use the current workflow above
for the public command behavior and acceptance status; reuse prerequisite commands
only against a reviewed fresh installation and its selected profiles.

Installation belongs in Anka64 itself. A normal user must not assemble enrollment
JSON, paste access tokens into commands, supply three holder identities, or run the
EP110 developer acceptance harness to boot a machine. The reference installation
entry point is **`anka setup`**. Local identity preparation and browser sign-in
and reference certificate issuance/reconciliation are implemented and laptop-accepted;
the private Rust owner continuation is also laptop-accepted and merged. The new
[SU114 local-permit adapter](#local-enrollment-permit) supplies explicit scoped
permission; complete enrollment and boot are not yet available. The operator
provisions the existing realm/client using [KEYCLOAK_DEPLOYMENT.md](KEYCLOAK_DEPLOYMENT.md).

## Local preparation (SU110)

From a built checkout:

```bash
target/release/anka setup
target/release/anka setup status
```

In a packaged installation the command will simply be `anka setup`. Packaging that
ships the runtime dependencies remains work; the current hosted command discovers
and checks an existing Python 3.9+ interpreter and OpenSSL executable. It does not
compile Rust or invoke the guest compiler.

The default private installation directory is:

| Platform | Directory |
|---|---|
| macOS | `$HOME/Library/Application Support/Anka64` |
| Other supported Unix hosts | `$HOME/.local/share/anka64` |

Use `--directory PATH` to select a different installation directory, for example
`target/setup-test-01` for development. Advanced overrides `--python ABSOLUTE_PATH`
and `--openssl ABSOLUTE_PATH` select installed hosted dependencies. These are tools
inside the trusted host environment, not credentials or Keycloak administration.
Native/FPGA installation needs equivalent trusted suppliers and is not implemented
by this hosted command.

Setup performs these concrete operations:

1. Check the selected runtime/tool files and available crypto operation before
   creating the installation directory.
2. Reserve a new private directory and durably mark preparation as pending.
3. Generate **one RSA-3072 machine private key**, its public key and a signed PKCS#10
   certificate request. The CSR subject is the fresh installation identifier. No
   certificate is self-issued, installed in Keycloak, or treated as authority.
4. Flush the key and public artifacts, publish the private draft manifest, remove
   the pending marker, and recheck key/CSR consistency and selected file identity.
5. Report `prepared_not_enrolled`, with enrollment, boot, attempt and live-admission
   flags all false. The command explains which production interfaces remain missing.

This is real local preparation, not successful enrollment. **Exit code 3 means
local preparation/inspection completed but setup is incomplete.** Exit 1 means
refused or unavailable; help exits 0. Do not chain this incomplete stage to boot with
`&&`. The plain preparation/status commands make no network request.
The explicit `login` subcommand performs browser authentication as described below.

`anka setup status` is read-only. Running `anka setup` again verifies the existing
draft and keeps the exact same key and installation identifier. It never replaces
an existing directory, regenerates a key, upgrades a manifest, or repairs uncertain
state automatically. The preparation directory contains:

- `machine.key`: private machine key, mode `0600`.
- `machine.pub`: public key in DER form, kept private within the installation.
- `machine.csr`: certificate request for the eventual external credential issuer.
- `installation.json`: private draft record binding runtime/public key/artifact
  hashes and explicit false authority flags.
- After selecting a deployment for login, `deployment.binding`: the profile digest
  bound to this installation/public key; it is not a login receipt or grant.

A `setup.pending` marker, incomplete directory, unexpected file, inconsistent key,
unsafe owner/permissions, symlink or changed runtime makes setup refuse. Keep such
state for inspection; this release has no automatic retry or destructive
reset command. The local draft is **not** a rollback-resistant enrollment record.
A restored or edited local file cannot create production authority.

The Rust entry point embeds the worker source, invokes isolated Python, correlates
an exact private request/reply and enforces a 75-second process-group deadline
for preparation/status (360 seconds for login), EOF and output bounds. It uses the
existing BR110 supervisor. Only explicit login makes network calls; public reports
never contain tokens, subject strings or private key material. Normal host
library/runtime trust is assumed. Checking executable file ownership/hashes does
not attest every shared library, firmware component or administrator.

`anka boot` is now an explicit refusal boundary, rather than an accidental generic
CLI path. It does not consume a boot attempt, inspect local JSON as authority, or
launch a guest. Boot becomes available only after the remaining stages below are
implemented and accepted.

## SU111 browser sign-in and authenticated deployment selection

The operator configures the existing Keycloak realm/client and installs the approved
non-secret profile through host administration, following
[KEYCLOAK_DEPLOYMENT.md](KEYCLOAK_DEPLOYMENT.md). Users then run:

```bash
target/release/anka setup login
```

This command prepares local identity if absent, pins the root-installed profile,
and opens the system browser with Authorization Code + S256 PKCE. It verifies the
loopback callback, exact state/issuer, ID-token nonce/audience/times and RSA signature,
rechecking deployment and installation inputs before completion. Ctrl-C cancels;
a new invocation starts a fresh attempt, never a retry of the old code exchange.

Success is `authenticated_not_enrolled`, exit 3, with `login_verified: true` only
for this invocation. The worker discards tokens and never changes the manifest's
false authority flags. Later `status` cannot replay the login. The separate
`setup enroll` continuation below supplies reference issuance under local entitlement;
production registration remains unavailable;
the ID token cannot substitute for KC110's certificate-bound access token.

Runtime accepts no user-supplied issuer/profile override. Initial trust is the
root-owned host installation boundary, not a hash from the same untrusted JSON.
Only the first explicit login pins a profile; changed profiles refuse pending a
separate authenticated rotation design. The hosted implementation assumes a trusted
OS and system browser; it is not the native bootstrap supplier.

## Intended user lifecycle and remaining implementation

| Stage | User experience | Current state |
|---|---|---|
| Install trusted distribution | Obtain Anka with its trusted bootstrap runtime and operator-selected deployment profile. | Root-installed hosted deployment selection implemented; distributable dependency packaging and native authenticated selection remain pending. |
| `anka setup` | Choose installation location; Anka manages one machine identity and private state. | Local key/CSR preparation and read-only status implemented. |
| Initial personal authentication | Sign in through the existing realm's ordinary configured client flow. Anka handles protocol exchange and sensitive temporary data. | SU111 browser/PKCE login implemented; positive real Podman Keycloak sign-in accepted. No manual token files; no enrollment authority. |
| Enroll installation | Obtain separate local installation authorization and a machine certificate/credential from the configured issuer; publish the exact installation through the independent provider. | SU112 reference certificate issuance and read-only outcome query implemented; focused core runtime accepted and merged; all nine real existing-Keycloak/issuer cases passed. Exact IE110/EP110 integration and real enrollment completed through SU116. Independent retention/rollback/epoch acceptance remains separate work. |
| `anka boot` | Use enrolled machine identity, fresh authority/readiness and one independently consumed boot attempt to admit the selected system image. | HB117 real guest boot, fresh-process restart and revoked-run denial passed. Ordinary boot repeats no personal enrollment; the accepted run deliberately revoked its grant. |
| Rotate or recover | Invoke an explicit supported operation when necessary; authenticate current rights and reconcile uncertain outcomes without replay. | Reference operation contracts exist; user-facing production commands pending. |

The SU111 profile is installed by host administration in a fixed root-owned
platform directory. It identifies the existing issuer/client, exact callback and
explicit TLS trust. A private digest binds that selected profile to the local
installation. Runtime verifies ownership/provenance and rechecks exact inputs;
hashing a user-supplied document is not accepted as root authentication.

The broader production enrollment profile still needs authenticated selection of
local-authority, credential-issuer and independently retained provider services.
The person's login and newly generated machine CSR/key are separate inputs;
Keycloak is not assumed to issue machine certificates. SU111 does not weaken
KC110/IE110 holder binding to make an arbitrary login token fit.

The subsequent supplier integration must connect those verified inputs to current
local entitlement, credential issuance/custody, independent enrollment publication
and read-only recovery. The existing test-only provider cannot be promoted to a
production supplier simply because it returned a successful JSON report.

## Keycloak remains externally administered

Neither installation nor boot creates Keycloak realms, clients, users, roles or
signing keys, and neither needs a Keycloak administrator credential. Existing
identity configuration is an external deployment prerequisite. The setup client
uses the configured ordinary authentication flow; local enrollment rights are
separate Anka authority. Normal boot uses the machine's installed credentials and
fresh authority checks, not a manually supplied person's access token.

The three initial/replacement/recovery identities in
[EP110 supervised integration](ENROLLMENT_PROVIDER.md#supervised-integration) and
[EP110 identity-input workflow](ENROLLMENT_PROVIDER.md#identity-inputs) are **developer test
inputs**, not prerequisites for every new installation. The downloadable guided
acceptance script is also developer tooling and is not the installer. There is no
requirement for a new user to hold three credentials before installing Anka64.

## Validation

Delivery passed **20 Python setup checks**, including real OpenSSL key generation,
CSR/public-key consistency, preserved identity on repeat, read-only status,
tampering, private permissions, hardlinks/symlinks, competing processes, and a real
process exit after manifest flush while the pending fence remains. Tests use
private fixtures and do not contact Keycloak or run Rust.

The developer laptop accepted the preceding SU110 repair: 20 Python, six focused
Rust and three compiled CLI checks. SU111 adds 20 Python login/operator checks;
that SU111 checkpoint gate had 40 Python, eight focused Rust and four compiled CLI checks.
Use the latest [SU115 gate](#provider-checkpoint) for current composed setup coverage.
All passed on the developer laptop. Positive real Podman Keycloak sign-in also
succeeded; see [the evidence and limits](docs/ACCEPTANCE.md#su111-real-login).
No new full-suite or production enrollment acceptance is claimed.

```bash
# Here or on the laptop: Python only.
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-setup.sh --python-only

# Developer laptop: eight focused Rust tests, release build, four CLI checks.
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-setup.sh --rust
```

This slice adds no new authority-bearing enrollment/boot transition and does not
change the accepted IE110/EP110 Kleis contracts. Local preparation is not formal
proof of successful enrollment or boot. SU111 adds hosted login observation only.
The next live login-to-entitlement/credential binding and production admission
extensions must retain the project's Kleis-first authority design and existing
acceptance obligations. Public login reports are never inputs to a grant constructor.

Broad guest compiler enrichment remains after the boot lifecycle is complete.

## LibreSSL 3.3.6 compatibility repair

The initial laptop gate failed 12 of its 18 Python tests with crypto reason `5`;
the chained Rust gate did not run. The same 12 failures were reproduced against
upstream LibreSSL 3.3.6 in the delivery environment. CSR creation had relied on
OpenSSL 3 accepting an empty configuration with `-subj`; LibreSSL requires a
`req`/distinguished-name section even when the subject is supplied explicitly.

Setup now passes a fixed minimal request configuration through private stdin with
`-config /dev/stdin` and disables prompting. It still ignores machine-wide OpenSSL
configuration and does not change system files, Keycloak or supplied credentials.
The CSR subject remains the exact fresh installation identifier.

The repair also requires affirmative CSR signature verification. LibreSSL 3.3.6 can
print `verify failure` while returning zero, so exit status alone is insufficient.
The worker checks the bounded, private verification result and never prints raw
OpenSSL diagnostics. Two new tests cover a cryptographically corrupted CSR whose
manifest hash has been updated, and zero-exit verification without a valid success
result. All 20 Python checks passed with LibreSSL 3.3.6 and OpenSSL 3.5.9 on the
delivery host. Native macOS and compiled Rust/CLI confirmation subsequently
passed, as recorded in the validation section above.

To reproduce the repaired gate, run `--python-only`, then `--rust`. The Rust source is unchanged,
but its embedded Python worker requires the normal rebuild performed by `--rust`.
No Rust compilation or tests were run in delivery.

SU111 delivery validation: **40 Python checks passed** with OpenSSL 3.5.9 and
LibreSSL 3.3.6. The OpenSSL run also used an aliased temporary directory with spaces
to exercise macOS-style path handling. No SU111 Rust compilation/tests or real
Keycloak sign-in were run in delivery.

<a id="setup-enrollment-contract"></a>
## SU112 live setup authorization and credential-issuance contract

**Formal slice, 2026-12-04:** the new
[`anka110_setup_enrollment.kleis`](theories/anka110_setup_enrollment.kleis) contract
and its explicitly false counterparts specify the next boundary after accepted
SU111 login. The laptop accepted 267 positive witnesses and 267/267 hostile
disproofs. The hosted runtime slice below implements certificate issuance and
outcome reconciliation; production registration and boot remain unavailable.
Formal validation is recorded in [acceptance](docs/ACCEPTANCE.md#su112-contract).

### Live handoff, not a saved login report

The current `anka setup login` command discards credentials and exits incomplete.
The `setup enroll` continuation keeps the verified observation inside the same
bounded trusted attempt while obtaining separate local permission. It cannot read
an earlier stdout/JSON `login_verified` flag or turn `deployment.binding` into
current authority. No persisted login receipt or manually pasted token is accepted.

The complete proposed action binds the selected deployment/profile, bootstrap
root, exact identity issuer/client, credential issuer and trust, enrollment provider,
epoch/policy, transaction, installation, recognized person, machine public key,
CSR, exact draft files, empty baseline, hosted platform and credential validity
ceiling. Every observation also binds the owner, incarnation, query and fresh nonce.
The trusted identity mapping must preserve the full issuer/subject pair; it must
not correlate people by display name, email, a bare subject or truncated hashes.

The request authorizes issuance for the exact key/CSR and constraints **before** a
certificate exists. The issuer outcome then binds the actual credential and the
verified final candidate bundle. That produces a fully specified IE110 initial
intent; it does not pretend to know certificate bytes before issuance. The machine
credential issuer may differ from the Keycloak identity issuer. A new certificate
is not a Keycloak certificate-bound access token: obtaining and validating any
required machine/holder access token is a separate ordinary-client integration
obligation. Keycloak is not assumed to issue machine certificates.

### Separate permissions and effects

| Boundary | Required evidence | Result |
|---|---|---|
| Fresh personal login | Private trusted OIDC verification, exact action/session correlation, recognized-person mapping, original observation time and unexpired token | Identity observation only; no introspection/current-Keycloak-policy claim |
| Machine custody | Proof of possession for the selected public key, CSR consistency and unchanged exact inputs | Key/action evidence only |
| Issuance permission | Separately authenticated local authority for the complete action and caller, active version and exclusive expiry | Permission for this one issuance; neither Keycloak roles nor login success supplies it |
| Issuer commit | Exact durable reservation, current permission/version recheck, selected issuer, key, chain/status and policy verification, non-CA holder usage and bounded validity | Retained issuer credential/outcome; installation record remains unchanged |
| Private candidate handoff | Fresh login/custody and credential/issuer-status checks again, exact retained serial/outcome and live original owner | One proposed IE110 intent; no IE110 approval or EP110 publication permission |
| IE110/EP110 publication | Their existing fresh identity/custody, exact candidate, local action grant, journal, independent current baseline and atomic publication requirements | Remains a later runtime gate; SU112 does not bypass it |

Credential validation is a separate fresh private observation on both issuance and
handoff, bound to the complete credential, caller and observation start. An issued
record does not cache a current positive issuer-status verdict. Its earlier validity
limit is retained even if a later observation offers a longer window.

The local issuer authority serializes reservation, permission changes and commit.
An external signer must support this contract through its trusted adapter; an
unrelated permission check followed by an uncontrolled issuance request is
insufficient. The model assumes the issuer does not disclose signed bytes before
retaining the exact durable outcome. It does not prove signing, disk flushes,
certificate revocation, physical independence or external service behavior.
Keycloak administration is outside this serialization and outside Anka setup/boot.

### Owner lifecycle and uncertain issuance

| Transition | Owner / issuer behavior |
|---|---|
| Begin | Spend work; reserve the exact intent durably, allocate a checked nonwrapping serial and capture the current permission version and earliest expiry. |
| Issue | Recheck the complete action, live login/custody and current permission inside the serialized commit; retain the exact credential/outcome before acknowledgement. |
| Take | Recheck again and close the owner after one private candidate handoff. Keep issuer history; do not install a record or grant. |
| Denial, cancellation, disconnect or restart | Close the owner without refill or deadline reset. An uncertain reply does not prove issuance failed. Never resend the mutation automatically. |
| Trusted issuer recovery | Durably fence a still-reserved request; preserve an already-issued credential and outcome even if permission was subsequently revoked. |
| Read-only reconciliation | A distinct bounded reader needs fresh private login and separate exact read permission. Classify the retained issuance or durable fence; a pending/missing/mismatched outcome is unknown. Do not reissue, return a usable credential, install state or reopen the original owner. |

Revocation after issuance cannot undo that external effect; it blocks subsequent
handoff under the revoked permission. Revoking or quarantining an orphaned
credential requires the issuer's separately authorized operational process.
A read permit may remain available after mutation permission is revoked, but it
must match the **current** authority version and service epoch. Restored local state
or a baseline still being present never proves nonissuance. A new owner is not
permission to duplicate a quarantined issuance.

The first profile retains one issuance slot per exact action and has no recycling
transition. The runtime must bound the service registry, retain action/serial fences
across restart and refuse at capacity. Retention loss, snapshot restore or issuer
migration requires authenticated epoch recovery and separate review; a same-host
SQLite/Podman fixture is not independent rollback protection.

### Bounds, assumptions and runtime refinement

The owner has at most 4096 charged transitions, a fixed lifetime at most 300 seconds,
and an action representation at most 65,536 bytes. Observation age is at most five
seconds from **before** I/O. The original wall expiry and monotonic deadline are
independent exclusive bounds; clock rollback denies. A refreshed/replaced login
cannot replace the captured session or extend its earliest validity. Failed calls
spend work; saturation never wraps. These semantic units do not bound the work
inside crypto, parsing or storage: the runtime needs separate byte/call/process/
connection quotas and bounded supplier deadlines, as in IE110/EP110.

All `A109Valid` values stand for trusted complete-record verification; they are not
caller-controlled JSON. Opaque 64-bit values model equality of complete immutable
objects, not runtime digest widths or raw secrets. Private key custody, authentic
selection and a unique mutable owner are explicit assumptions. The contract imports
IE110, adds no axioms and preserves the complete installation store, including boot,
attempt and grant markers, through every issuer transition.

Before runtime implementation, reproduce the new formal gate:

```bash
python3 scripts/test-anka110-setup-enrollment-gate.py

python3 scripts/check-anka109-gates.py \
  --kleis "$HOME/.cargo/bin/kleis" \
  --kleis-root "$HOME/git/cee/kleis" \
  --only-setup-enrollment --timeout 1800
```

Then implement one bounded hosted continuation with private typed evidence,
authenticated local entitlement/issuer selection, exact proof-of-possession,
durable issuer reservation/outcome and read-only recovery. The current SU111 profile
selects only the login deployment; it does **not** yet configure an entitlement or
credential issuer. Extend that authenticated profile deliberately; do not add an
ambient URL, public verdict flag or silent trust override. Keep production enrollment
disabled until real issuer/identity/provider acceptance and independent-retention
requirements pass. Independent boot-attempt consumption and final admission follow;
broad guest compiler enrichment remains after boot completion.


<a id="hosted-issuance"></a>
## Hosted certificate issuance and reconciliation

**Core runtime accepted and merged; real reference acceptance passed, 2026-12-04.**
All nine existing-Keycloak/issuer cases passed after the 125-check Python gate.
See [real evidence and remaining boundaries](docs/ACCEPTANCE.md#su112-real-acceptance).
The private SU113 adapter is accepted and merged. The ordinary-client refinement
registers acquisition and private Rust owner import. This section records the
SU112 boundary; SU116 later connected BR110 inventory and separately authorized
IE110/EP110 publication, now exercised by real enrollment.
`anka setup enroll --directory PATH` performs fresh browser login and one bounded
reserve/issue/take sequence. It does not consume an earlier `setup login` result.
A successful result is `credential_candidate_not_enrolled` (exit **3**). The private
`holder.candidate` contains the exact certificate/outcome and explicitly false
`enrolled` flag. `installation.json` remains unchanged and unenrolled.

`anka setup reconcile --directory PATH` starts a distinct fresh login, proves the
same key, obtains separate current read permission and reports
`issuer_outcome_retained`, `issuer_reservation_fenced`, or `issuer_outcome_unknown`
(exit **3**). None returns a certificate, restores an owner, proves noncommitment,
or grants enrollment/boot authority. A live old owner must be closed, fenced by
issuer restart, or past its original deadline before its outcome is disclosed.
A query spends persistent abuse-control work and may advance authority/clock
high-water metadata; the retained issuance and installation state do not change.

The first profile is localhost TLS with explicit CA verification, hostname checking
and a server-certificate pin. Runtime accepts no issuer URL, CA, profile or permission
override. A separate root-owned `Enrollment` selection lives at
`/Library/Application Support/Anka64/Enrollment` on macOS, or
`/etc/anka64/enrollment` on other Unix hosts. It binds the identity deployment,
credential issuer/CA, endpoint, policy, epoch and intended provider-profile digest.
It is installed exclusively; changing it is not an implicit trust rotation.

The issuer verifies the signed ID token itself, including exact issuer/client,
authentication time and action-bound nonce, and verifies a signature made by the
machine key over each exact request. The operator permission recognizes the full
issuer/subject pair and exact installation/key/CSR/draft. It is independent of
Keycloak roles. Fresh JWKS/signature checks do **not** claim introspection or current
Keycloak administrative-policy visibility. Local revocation is enforced by the
issuer's own versioned permission, not by controlling Keycloak.

The one-slot issuer has no slot recycling or serial refill. A SQLite transaction
retains the exact signed certificate before acknowledgement, and `take` is one use.
The client writes `issuance.intent` durably before requesting reservation; any later
failure makes further `enroll` attempts refuse. Preserve that intent and use
reconciliation. Do not delete it to retry, reset the issuer database, edit a public
success report, or infer that no certificate exists from a failed command. The
client cannot reliably distinguish a lost acknowledgement from a committed effect.
A certificate retained but not delivered needs separately authorized issuer recovery;
this slice intentionally does not implement retrieval, reissuance or slot reset.

### Operator reference setup

These are explicit **Anka operator** tasks, never actions performed by setup/boot
or by Keycloak login. A production issuer must run under an authority/custody boundary
that the installing person cannot edit. The same-account localhost runbook is a
reference lab, not proof of that separation or independent durability.

First build and validate the new runtime on your laptop. A changed runtime binary
has a new draft binding: use a fresh directory for this revision rather than
silently rewriting the old `target/setup-login-01` draft.

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-setup-enrollment.sh --python-only

# Laptop only: current focused Rust checks, release build and compiled CLI checks.
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-setup-enrollment.sh --rust

target/release/anka setup --directory target/setup-enroll-01
# Exit 3 here is expected: prepared, not enrolled. Do not chain with &&.
```

The operator supplies the exact subject ID (`sub`) for the selected realm. For the
existing local lab this is the **ID** of `anka-user`, not its username. Anka never
retrieves it through Keycloak administration. The following workflow creates the
previously missing local reference provider profile using an explicit operator
command; ordinary setup/boot never invokes it.

<a id="local-provider-preparation"></a>
### Prepare the local provider and issuer

For the established lab, the existing directories are:

| Path | Purpose |
|---|---|
| `target/release/anka` | Accepted compiled binary; this helper needs no rebuild |
| `target/keycloak-login-01/deployment` | Existing operator deployment bundle |
| `target/setup-enroll-01` | Prepared machine identity for that binary |
| `target/setup-operator-01/person-subject.txt` | Exact operator-selected person subject, mode 0600, no newline |
| `target/setup-login-01` | Earlier login draft; preserve it, do not substitute it for the new draft |

The new steps create `target/setup-provider-01` and `target/setup-issuer-01`.
They do not change `target/keycloak-preflight-01`, the existing Keycloak lab, earlier
login state, profiling sessions or the release binary.

If the private subject file has not been created yet, record the reviewed ID without
putting it in shell history. This uses terminal input, not a token or password:

```bash
(
  set -e
  umask 077
  mkdir -p target/setup-operator-01
  read -r -p 'Exact Keycloak user ID: ' anka_subject
  test -n "$anka_subject"
  set -o noclobber
  printf '%s' "$anka_subject" > target/setup-operator-01/person-subject.txt
)
```

Skip that command if the file already exists. It refuses to overwrite an existing
file. Do not append a newline or replace the ID with `anka-user`.

1. Create the **local reference provider** configuration and private PKI:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  python3 scripts/setup/provider_lab.py prepare \
  --directory target/setup-provider-01 \
  --installation target/setup-enroll-01 \
  --subject-file target/setup-operator-01/person-subject.txt
```

The standalone-command import repair loads the shared Keycloak helpers before the
login module. If the previous command stopped with `ModuleNotFoundError: preflight`,
it failed before entering preparation and created no provider directory. Apply the
repair, run the Python gate, and repeat the same preparation command; do not delete
or recreate any installation state.

The helper authenticates the root-installed identity deployment, validates the
public installation manifest/key/CSR, and creates a real EP110 `provider.json`,
a TLS server identity, separate administrator/verifier/reader keys and certificates,
and an empty `authority.db`. It does not read the installation's private machine
key. It creates no action grant, contacts no service, starts no daemon and changes
no Keycloak realm, user or policy. The person entry is an operator-selected local
classification; identity is still freshly verified during actual issuance.

`lab.json` records the local preparation and file hashes with false enrollment,
boot, production-registration and independent-retention flags. Logical client and
provider identifiers are distinct, but both remain on this laptop; this does not
prove physical or administrative independence. These are development credentials,
not a production provider deployment. The configuration uses the existing EP110
schema; SU112 pins its complete bytes, but does not call the provider yet.

Preparation is exclusive. An existing destination is refused. A failure leaves
`provision.pending` and any generated material for review; it never deletes,
regenerates, resumes or resets the directory. Do not pass a partial profile to the
issuer. Issuer provisioning rejects a pending provider directory and checks for a
missing profile before creating issuer keys.

2. Provision the separate **credential issuer**, using the actual new profile:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  python3 scripts/setup/issuer.py provision \
  --directory target/setup-issuer-01 \
  --deployment target/keycloak-login-01/deployment \
  --installation target/setup-enroll-01 \
  --subject-file target/setup-operator-01/person-subject.txt \
  --provider-profile target/setup-provider-01/provider.json \
  --port 9455
```

This is a different CA/service from the enrollment provider. The subject and draft
scope the issuer's separate local issuance/read permission. Missing, pending or
changed provider input cannot result in publication of a new issuer selection.

3. Install the issuer's **public selection** using the explicit host administrator
operation:

```bash
sudo /usr/bin/python3 scripts/setup/issuer.py install \
  --source target/setup-issuer-01/selection
```

The destination is `/Library/Application Support/Anka64/Enrollment` on macOS.
Installation refuses an existing selection rather than rotating trust implicitly.
The root-installed selection contains no CA or machine private key. The existing
Keycloak `Deployment` selection is preserved.

4. For the automated acceptance run, go directly to the
[read-only preflight and real gate](#existing-keycloak-acceptance). Do not manually
start the issuer or run `setup enroll` first: the gate owns its service and needs an
unused issuance slot. Four fresh sign-ins and the explicitly requested local
revocation exercise follow only during that real gate.

For a separately selected **manual** development workflow, instead of that gate,
start the already provisioned issuer in its own terminal:

```bash
python3 scripts/setup/issuer.py serve --directory target/setup-issuer-01
```

`provision` exclusively creates a private reference CA, TLS service identity,
one-day local permission, one-slot database and public selection bundle. It does
not contact Keycloak, issue a holder certificate, modify the user's key/draft or
publish an installation. Initial provisioning uses an explicit operator-chosen
subject; ordinary users never paste tokens or prepare the three-holder test fixture.
The dedicated CA and localhost endpoint are a reference profile, not automatic
production CA/remote issuer enrollment. Paths containing spaces and macOS canonical
temporary-directory aliases are supported by resolving operator inputs and retaining
strict canonical private paths at runtime.

In the user's terminal, after the existing Keycloak deployment is available:

```bash
target/release/anka setup enroll --directory target/setup-enroll-01
# Expected candidate result: exit 3, not boot authorization.

# After an uncertain result or for retained-outcome inspection:
target/release/anka setup reconcile --directory target/setup-enroll-01
```

If the host `/usr/bin/openssl` is LibreSSL, use `openssl version` (not `--version`).
The existing affirmative CSR-signature check remains in force. The repaired issuer Python gate and compiled CLI checks passed on the laptop;
the real existing-Keycloak/issuer composition has also passed. Preserve those
validation rules when reproducing the gate. `--openssl ABSOLUTE_PATH` can select another reviewed
OpenSSL binary for both the operator service and user command.

An operator can revoke local issuance permission without undoing a signed effect:

```bash
python3 scripts/setup/issuer.py revoke --directory target/setup-issuer-01
# Add --disable-read only when also withdrawing reconciliation permission.
```

The service and revoke command share an exclusive authority lane. A busy lane
refuses; it does not race or bypass the active request. Existing pending permission
updates and failed provisioning are preserved for explicit inspection. No command
silently restores permission, refills work, rolls back policy version or migrates
an issuer epoch. Do not edit permission files behind a running service.

### Exact remaining boundary

The implemented output is a **certificate candidate**, not yet the model's complete
IE110 intent or approval. It pins but does not contact the selected EP110 provider;
it cannot establish an independently current empty baseline. The next integration
must bind the actual candidate bytes, obtain any required certificate-bound ordinary
Keycloak access credential, perform fresh IE110 identity/custody/local-action checks,
and publish through the selected EP110 authority. Same-host SQLite, root-installed
selection and a signed certificate do not prove independent retention or rollback
protection. Independent boot-attempt consumption and final admission remain later
gates. `anka boot` stays disabled; broad guest compiler enrichment still follows
boot completion.


The repaired SU112 store, now laptop-accepted, supports Python 3.9 using `Path.lstat()` for no-follow database
inspection. The initial runtime ZIP mistakenly used a newer `Path.stat` keyword;
apply the Python compatibility repair if the gate reports that keyword error.
No Python upgrade, permission relaxation, database deletion or new Kleis run is
needed for this repair. The developer passed the repaired Python and Rust/CLI gates. The new acceptance
runner below reuses that binary and does not rebuild it.


<a id="existing-keycloak-acceptance"></a>
## Run the existing-Keycloak acceptance gate

**Accepted on the laptop, 2026-12-04:** all nine cases passed; see the
[evidence record](docs/ACCEPTANCE.md#su112-real-acceptance). The accepted instance uses
`target/setup-acceptance-01/result.json`; its issuer's issue/read permissions are
revoked and its retained outcome must be preserved. The commands below document
reproduction with separately authorized unused resources, not a request to rerun
issuance against the completed instance.

This is developer acceptance of the merged SU112 implementation, not another
ordinary-user installation prerequisite. The user-facing commands remain `anka
setup enroll` and `anka setup reconcile`. The runner automates evidence collection,
issuer restart and local revocation around those compiled commands.

Use the existing release binary that passed the nine Rust and six compiled CLI
checks. **No Rust rebuild or new Kleis run is needed for this tooling-only update.**
First run its Python checks:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-setup-enrollment.sh --python-only
```

The gate now runs 125 checks: the accepted 91, 19 acceptance-runner checks and
15 local provider/provisioning checks. These local
fixtures do not count as real Keycloak acceptance.

Before the real gate, complete [local provider preparation, issuer provisioning and root selection
installation](#local-provider-preparation). Use an **unused dedicated**
issuer/database and the matching prepared installation directory. For this automated
run, skip the standalone `issuer.py serve` and manual `setup enroll` examples: the
runner starts and stops its own service. An existing issuer service must be stopped
by its operator first; the runner will not kill or reuse a foreign process.

The existing Keycloak deployment must already be reachable and trusted by the
browser. Anka does not start Podman, create a realm, retrieve administrator secrets,
learn a subject from unverified claims, or install a new trust profile. The operator's
exact subject remains an explicit operator input. The separate provider preparation
command produces the reference profile; the acceptance runner does not manufacture
configuration or assert that the provider is production-registered.

Check all local inputs without starting the issuer, signing in, issuing a certificate
or changing permission:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-setup-enrollment.sh --preflight \
  --binary target/release/anka \
  --directory target/setup-enroll-01 \
  --issuer-directory target/setup-issuer-01
```

Local permission must cover the exact draft/key and have at least 30 minutes left.
The issuer must have an empty slot and sufficient retained work; old outcomes are
never reset. A changed runtime requires its own correctly bound draft. The command
reports safe failure categories such as missing files, untrusted selection, runtime
mismatch or non-fresh issuer without printing credential material.

Run once, explicitly authorizing the acceptance exercise to revoke this dedicated
issuer's **Anka local permission**:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-setup-enrollment.sh --real \
  --binary target/release/anka \
  --directory target/setup-enroll-01 \
  --issuer-directory target/setup-issuer-01 \
  --report-directory target/setup-acceptance-01 \
  --exercise-revocation
```

Expect **four fresh browser sign-ins** for the same authorized person: issuance,
reconciliation after restart, reconciliation after issuance permission is revoked,
and the final expected denial after read permission is also revoked. No password,
token or private key is pasted into the runner. Each command retains its existing
bounded deadline; the overall session is limited to 25 minutes. Cancellation signals
allow the Rust supervisor to close its private worker before forced cleanup.

The nine checks require both the exact public CLI response and private retained
state. A success string alone cannot pass. The issuer record and candidate must
match, restart must preserve the exact outcome, request work cannot refill, the old
owner cannot issue again, and reconciliation cannot return another credential or
change the installation. The final state is still **unenrolled**, with both local
issuance and read permissions revoked on this dedicated issuer. Keycloak policy is
unchanged. The runner stops only its own service and preserves all issuer/draft files.

A successful run returns exit 0 and prints `PASS: SU112 existing-Keycloak acceptance`.
The shareable result is `target/setup-acceptance-01/result.json`: all nine case IDs,
the unique run ID, selected binary/profile hashes and explicit false authority flags.
It contains no subject, tokens, certificates, keys, raw logs or private configuration.
Do not share the issuer or installation directories themselves.

A failed/interrupted run returns nonzero and retains its last stage and completed
case IDs. Do not rerun the mutation in a new report directory, delete the intent,
reset the database, restore permission automatically or interpret failure as proof
that no certificate was issued. Preserve the state and use separately authorized
`setup reconcile` as appropriate. The runner has no mutation-resume mode. A missing
final result after abrupt termination is incomplete evidence, never acceptance.

With this real gate accepted, the private SU113 handoff is implemented below.
Its concrete acquisition/inspection command is implemented below; connecting separate
IE110/EP110 authorization/publication are next. Independent retention, rollback
protection, boot-attempt consumption and final admission still follow.

<a id="setup-handoff-contract"></a>
## SU113 private setup-to-enrollment handoff contract

SU112 and its accepted real/operator follow-up are merged. The SU113 formal pair
is now laptop-accepted: 124 positive witnesses and 124/124 explicit hostile
disproofs, plus 16 runner checks. The subsequent private runtime adapter is
[described below](#setup-handoff-runtime). Public setup still reports unenrolled
and leaves boot disabled; no token acquisition profile or provider publication has
been registered in the command.

### What must be connected explicitly

| Input or boundary | Required interpretation |
|---|---|
| Original issuer owner | Still live at the single `su112_take` call; terminal, cancelled, reserved-only, exhausted or revoked owners cannot enter. A file or read-only issuer query is not this owner. |
| Person identity | Authenticate the complete issuer/subject mapping. SU112's canonical-JSON person hash and IE110's length-prefixed person/issuer handles are different encodings, not interchangeable identifiers. Email, display name and bare subject are insufficient. |
| Provider selection | Authenticate the entire selected configuration and its endpoint/epoch. The file digest pinned by SU112 is distinct from the logical provider ID used by the IE110 intent. A local profile cannot assert independent retention. |
| Holder-bound access observation | Private trusted verification over the same actual token: selected profile/issuer/audience/client, recognized person, original attempt correlation, exact certificate and key, signed access-token type, correlated active introspection, custody and exclusive validity. An ID token, bearer token, public login receipt or TLS connection alone is insufficient. |
| Complete readiness bundle | Bind the exact draft/runtime/input snapshot, final certificate, mapped person/root/policy, selected provider and access-token binding to a verified final bundle. The earlier issuer candidate bundle is not automatically the IE110 readiness manifest. |
| Result | An initial IE110 intent and phase-zero owner, carrying the remaining work, original monotonic deadline/wall high-water bounds and earliest validity ceiling. No approval, action grant, checkpoint, journal, publication or boot permission is generated. |

The model's token/session/identity handles represent complete immutable values.
The session field is private setup-attempt correlation; it does not assume that
separate OIDC token types have identical `sid` claims. Trusted validity/mapping
fields are outputs of authenticated adapters, never public CLI or JSON switches.
Observation age begins before supplier I/O and is bounded to five seconds; token
expiry and the original attempt deadline remain separate exclusive limits. External
identity-service policy changes are not serialized by Anka; the model requires a
fresh bounded observation, not administrative control or an instantaneous global
revocation guarantee.

Handoff charges the accepted SU112 take and a separate construction step. It cannot
refill work, reset clocks or extend expiry: the minimum of the original ceiling,
current login/custody/credential/local-permission bounds, certificate expiry, access
token expiry and bundle-observation expiry is retained. The source owner closes on
either success or denial. Failure creates no usable IE110 proposal and preserves
the entire retained issuer/installation state, including boot/attempt/grant markers.
The result wrapper and its ceiling must survive later adapter calls; extracting
only the embedded IE110 owner and dropping the ceiling is not a valid refinement.

`su113_handoff` is the model entry point. Internal `su113_finish` and constructors
must never become public deserializers for a caller-asserted SU112 success result.
The positive suite checks the entry's composition with the accepted SU112 take;
smaller factored witnesses then check the mapping and evidence conditions without
re-solving the entire issuer transition for each field mutation.

### Run the native formal gate

```bash
python3 scripts/test-anka110-setup-handoff-gate.py

python3 scripts/check-anka109-gates.py \
  --kleis "$HOME/.cargo/bin/kleis" \
  --kleis-root "$HOME/git/cee/kleis" \
  --only-setup-handoff --timeout 1800
```

The selector runs only the positive/hostile handoff pair; both receive the explicit
timeout. Unknowns, parse/import errors, duplicate witnesses, missing disproofs and
wrong exits cannot pass. Runner tests are not formal proof; both Kleis files must
also pass. No Rust compilation or runtime test is needed for this formal slice.

### Subsequent runtime acceptance

The private continuation now runs inside the same live issuance attempt in the
runtime tests. The next integration must register an explicitly selected
ordinary-client holder-bound credential flow and trusted consumer; if that
supplier/profile is unavailable, refuse without inventing a token or changing
Keycloak configuration. Do not import the
existing saved `holder.candidate`, reuse the completed `setup-acceptance-01` owner,
restore its revoked permissions or reissue its certificate automatically.

Then refine the final IE110 readiness manifest and exact intent, obtain separate
fresh IE110 local action/custody approval and durable journal, and connect the
selected EP110 provider's current baseline and serialized publication. Every later
use must keep the inherited expiry/work and recheck its required evidence. New
end-to-end acceptance requires separately authorized unused resources. Independent
retention/rollback/epoch recovery, one-use boot-attempt consumption and final boot
admission remain later gates; broad guest compiler enrichment still follows boot.

<a id="setup-handoff-runtime"></a>
## SU113 private runtime adapter

This implements the in-process boundary covered by the accepted handoff contract.
`handoff.Adapter` is passed by trusted code to `enrollment.Continuation`; it is not
a CLI option, JSON verdict, plugin path or token-file loader. `anka setup enroll`
still performs SU112 only. The [ordinary-client refinement](#hosted-holder-acquisition)
registers fixed acquisition and a private Rust owner exchange via `anka setup handoff`.
At this SU113 checkpoint neither command published enrollment. SU116 later
connected exact publication through `setup handoff`; production registration
remains outside the accepted hosted reference profile.

### Live operation and lifetime

1. Before the browser or issuer request, authenticate the operator-installed route
   under the existing Enrollment directory's `handoff` subdirectory. Pin the actual
   runtime and OpenSSL files and verify the entire provider file against the hash
   already selected by SU112. A provider file hash is not its logical provider ID.
2. Preserve SU112's existing fresh login, custody proof, local issuance permission,
   reserve/issue/take sequence and durable issuer outcome. A private take window
   can invoke the adapter only once. Read-only reconciliation cannot invoke it.
3. Give the trusted token supplier the exact issued certificate, plan and original
   owner binding plus the original clock/work interface. It returns raw token
   bytes privately. The adapter independently verifies RS256/JWKS, issuer, full
   subject, audience, client, access type, times, exact certificate thumbprint and
   correlated active introspection over mTLS. It does not trust a supplier's verdict.
   Observation age starts before supplier I/O; the original login age/deadline also
   remains in force. No ID-token/access-token `sid` equality is assumed.
4. Map the full issuer/subject to IE110's length-prefixed handles and require that
   the selected provider configuration recognizes that exact person as a person.
   Hash the actual trust and local-policy bytes; do not turn either into a grant.
5. Build an initial IE110-shaped intent (revision one, empty baseline, original
   transaction, logical provider ID) and validate it with the existing EP110
   `intent` validator. Give its private `Proposal` lease to the trusted consumer.
   The lease retains the original full SU112 owner binding, start, wall floor,
   deadline, high-water clocks and remaining work. Inspection spends work. Expiry
   cannot exceed any retained issuer/credential/login/access limit.
6. Close the lease when the callback returns or fails. Copies/pickles are refused;
   returned inspection dictionaries are data, never authority. A saved candidate
   or previous report cannot reconstruct or resume the lease. An error after take
   preserves the retained issuer effect and the terminal issuance intent.

The consumer receives no IE110 approval, journal, checkpoint, enrollment permit,
independence assertion or boot grant. The original slice used a Python private
proposal lease and the shared IE110/EP110 record grammar. The current
[private Rust continuation](#private-rust-continuation) imports the exact live
owner without truncation or a fresh budget. SU116 subsequently connected
authorized publication, exercised by the accepted live enrollment.

### Input bundle and trusted route

The in-memory `su113-live-inputs-v1` bundle commits the exact plan/binding,
operator route, full provider selection (including endpoint/epoch), installation
files, deployment and issuer selection, policy/trust, runtime/OpenSSL, certificate
and token digest. File identities include inode/metadata, so replacement with
identical bytes is still refused. Token bytes and the introspection secret are not
written into the bundle or installation. This is the complete input snapshot for
this proposal, **not** a BR110 readiness inventory or proof of unavailable boot
suppliers; BR110 inventory derivation remains part of the later integration.

The explicit `handoff_operator.py stage/install` workflow below packages these
operator-selected inputs. Users do not assemble JSON or paste tokens at runtime:

| File | Meaning |
|---|---|
| `handoff/handoff.json` | Strict canonical `su113-private-handoff-v1` profile: schema, selected issuer/deployment hashes, issuer/audience/issuing/introspection clients, pinned secret path/hash, CA/policy hashes, age (1–5 seconds), bundle limit (1–65536 bytes). Unknown fields and boolean integers fail. |
| `handoff/provider.json` | Complete existing EP110 configuration. Its byte hash must equal the SU112 selected provider-file pin; installation, issuer and person mapping must agree. A logical domain distinction is not proof of independent retention. |
| `handoff/local-policy.json` | Operator-selected policy bytes, committed by hash; no local action authority is inferred here. |
| `handoff/ca.pem` | Pinned identity HTTPS trust root. Holder certificate/key matching is checked separately against the live issued certificate. |
| Selected introspection secret | Private regular non-symlink file readable by the setup identity, pinned by the root-installed profile; ordinary resource-client credential, never a Keycloak administrator credential. |

The route directory and public route files use the existing root-owned safe-path
checks. Trusted code supplies the current runtime path and source digest; no public
argument can override this route or manufacture a verified token/owner. Supplier
and consumer code run inside the existing trusted, supervised Python process and
must obey the inherited bounded I/O interface. This does not sandbox arbitrary
callbacks or provide process isolation between mutually trusted Python modules.

### Test this slice

From the repository root, run the new Python gate first:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-setup-handoff.sh --python-only
```

Expected: **214 Python checks** (125 SU112 regressions, 42 private handoff tests, 31
ordinary-client/operator tests, 16 SU113 runner checks). Fixtures use actual RSA, HTTPS/mTLS, correlated introspection,
SQLite issuer effects and private files. They supply synthetic signed identity
tokens; this is not real deployed-Keycloak SU113 acceptance.

On the laptop, run Rust/compiled CLI checks separately:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-setup-handoff.sh --rust
```

The original handoff script discovers exactly eleven setup Rust tests, runs them, builds the release
binary and runs seven compiled CLI checks. Delivery did not run these commands.
The developer subsequently passed all eleven Rust/seven CLI checks and confirmed
merge. The newer continuation has its own gate below; earlier acceptance does not
substitute for testing it.
The accepted Kleis files and formal runner are unchanged; the long Kleis gate need
not be repeated just for this runtime update.

### Next integration

The private proposal now reaches a supervised Rust IE110 owner. Next derive
BR110's actual inventory, obtain separate authenticated local enrollment approval
and a current independent checkpoint, durably journal the exact intent, then
perform EP110 reserve/commit without resetting the original binding, clocks or work.
Real existing-Keycloak acceptance precedes production enablement. Independent
rollback/epoch recovery, one-use boot-attempt consumption and final admission then
lead to the first hosted guest boot. The fixed inspector below is not this
publisher and is not evidence of independent retention.

<a id="hosted-holder-acquisition"></a>
## Ordinary-client acquisition toward hosted boot

`anka setup handoff --directory PATH` now runs a fixed embedded continuation.
Success is **`handoff_checked_not_enrolled`, exit 3**. It creates no enrollment
record, boot grant, consumed attempt or guest. It closes the proposal after
inspection and saves only the ordinary SU112 certificate candidate. A printed
status cannot resume that proposal.

### One sign-in, not repeated login prompts

1. Authenticate the operator-installed identity, issuer and handoff profiles.
2. Perform the existing fresh personal browser login once. Receive its PKCE code.
3. Before redeeming that first code, obtain a separate code for the selected holder
   client through existing browser SSO with `prompt=none`, fresh state/nonce and
   S256 PKCE and bounded `max_age` (to require `auth_time` in the ID token).
   Verification still requires authentication since this original setup began.
   No password, consent, `id_token_hint` or subject is passed in the URL.
   This may open a second browser tab, but must not ask for credentials. An
   `interaction_required`, `login_required`, consent error or bad callback stops
   setup before issuance; there is no interactive fallback or retry loop.
4. Redeem the first code, verify the original identity, and complete the unchanged
   SU112 reserve/issue/take operation. This starts the existing five-second evidence
   window only after the browser authorization work; the original 300-second total
   deadline and finite work budget still apply from the beginning.
5. Redeem the held second code once over mTLS using the exact new certificate and
   original machine key. Verify its ID signature/nonce/fresh authentication/same
   person, then independently verify its access signature, issuer/client/audience,
   certificate binding and current correlated introspection in SU113.
6. Pass the exact private proposal through the supervised Rust dialogue described
   below. Rust imports the actual IE110 owner; Python reinspects inputs after the
   acknowledgement and both ends retain the original work/lifetime bounds. With
   no local approval supplier, Rust closes the owner without staging/publication.
   Close all private continuation state on success or failure.

The additional authorization exists to bind access evidence to the newly issued
certificate, not because boot is slow or repeated authentication prevents
revocation. Current introspection and separate local authorization at effect/use
boundaries address revocation. Normal boot is planned to use the enrolled machine
identity; personal login belongs to initial setup, recovery or an explicit
user-presence policy. The repeated sign-ins in historical revocation acceptance
were independent test cases, not the intended ordinary boot experience.

No code/PKCE verifier/access token/refresh token is saved. There is no refresh flow,
password grant, token exchange, administration request or token-file input.
A failed code redemption is terminal. A failure after issuance retains the issuer
effect and cannot recreate the original live handoff from the saved candidate.
The earlier accepted/revoked SU112 instance must not be reset or reused.

### Operator prerequisites and packaging

The existing realm's operator must configure a **separate public holder client**
for authorization-code flow with S256 PKCE, exact loopback redirect
`http://127.0.0.1:43822/anka/setup/callback`, and certificate-bound access tokens.
It must use the same realm and existing browser SSO, require no additional consent
or required actions for this authorized flow, include the selected resource client
as its access audience, and return ordinary RS256 ID/access tokens. Keycloak's
HTTPS endpoint must request client certificates and trust the credential issuer's
CA. Browser-facing HTTPS must remain usable without the machine certificate;
the native token request supplies it. The first setup login client remains separate.

The resource client needs ordinary introspection credentials and the required
correlated claims, including `cnf`, but no realm-management/admin roles. The
secret is a reviewed private user-readable file (0600), pinned by the root-installed
route. Anka checks actual token results; a profile claiming these settings is not
proof that the deployment implements them. The upgraded laptop deployment
subsequently completed the real configured enrollment; other deployments need
their own evidence.
See [Keycloak's certificate-bound-token documentation](https://www.keycloak.org/docs/latest/server_admin/index.html),
[OIDC prompt semantics](https://openid.net/specs/openid-connect-core-1_0.html#AuthRequest)
and [RFC 8705](https://www.rfc-editor.org/rfc/rfc8705.html).

The following commands are for an operator who already has a reviewed, unused
installation/issuer selection, its pinned provider profile, policy file and
resource-client secret. They do not create those credentials, modify Keycloak,
rotate an existing selection or revive completed acceptance state. Use real
reviewed paths in place of `REVIEWED_*`; do not create placeholder policy grants.

```bash
python3 scripts/setup/handoff_operator.py stage \
  --output target/setup-handoff-route-01 \
  --provider-profile REVIEWED_PROVIDER_JSON \
  --local-policy REVIEWED_LOCAL_POLICY_JSON \
  --resource-secret-file REVIEWED_RESOURCE_SECRET_FILE \
  --holder-client anka-holder \
  --resource-client anka-resource \
  --redirect-port 43822

sudo /usr/bin/python3 scripts/setup/handoff_operator.py install \
  --source target/setup-handoff-route-01
```

Staging authenticates the already-installed deployment/issuer, pins the exact
provider bytes and derives the route. Install writes exclusively beneath the
existing Enrollment directory's `handoff` subdirectory. Partial or existing
outputs are refused; no automatic overwrite or trust rotation. The secret is not
copied into the bundle. `local-policy.json` is an input commitment, not an action
grant. The fixed five-second age and 65536-byte bundle limits cannot be configured
upward. The extra `holder-login.json` is strict, root-installed and included in
the checked input snapshot.

After laptop validation and operator preparation, with the selected issuer service
running, the explicit command is:

```bash
target/release/anka setup handoff --directory REVIEWED_UNUSED_INSTALLATION
# Exit 3 means the handoff was checked, not that enrollment or boot succeeded.
```

Do not run this against `target/setup-enroll-01` from the completed/revoked SU112
acceptance. This revision does not provide automatic selection rotation or recover
a consumed handoff. The immediate developer step is the Python/Rust gates above;
real deployment acceptance remains a separate checkpoint.


<a id="private-rust-continuation"></a>
## Private Rust enrollment continuation

This implementation closes the live Python-to-Rust owner boundary. It does **not**
complete enrollment or boot. Without a selected local permit, `anka setup handoff` exits 3 with
`handoff_checked_not_enrolled`; its JSON reason is
`local_enrollment_authority_unavailable`. An exact typed proposal was checked,
but current separately authenticated local approval was unavailable. The command
uses IE110's real missing-approval transition, which closes without staging or
publishing. A login, certificate, policy hash or public report never supplies that approval.

The embedded worker sends two fixed 640-byte snapshots in a bounded private
framed dialogue. The initial snapshot contains the exact configuration/intent,
four complete 256-bit identifiers, original start/deadline/high-water clocks,
wall floor, expiry ceiling, size and remaining work. Rust imports these into the
existing IE110 `Owner`; it does not call the fresh-owner constructor. Local
legacy numeric bindings retain their checked encoding; a full-width identifier
cannot silently truncate into the older hosted observation request.

Rust charges the initial import reservation and echoes the exact snapshot plus
remaining work. Python accounts for that charge, reinspects the live files and
evidence, spends its next inspection charge and sends the second snapshot. Rust
accepts only unchanged scope and nonincreasing work/deadline/expiry, then charges
the missing-approval transition. Python accounts for that charge and requires
real parent EOF before its final source recheck and result. No worker result may
claim success before this exchange completed. Truncation, tails, changed scope,
clock rollback, deadline exhaustion, work refill, replay, cancellation or child
failure close the operation. The supervisor kills its process group on exit.

Monotonic coordinates use explicit little-endian microseconds; deadlines round
down and observations round up. They remain private observations from the trusted
hosted worker, not proof supplied by an external caller. The source lease is
checked throughout; this bridge must not be extended into publication without
current approval and supplier freshness checks at the actual effect boundary.
No raw token, private key, certificate or reusable approval travels in this exchange.

From the checkout, on either supported hosted platform:

```bash
bash scripts/check-anka110-setup-continuation.sh --python-only
# Developer laptop: builds and runs Rust, then compiled CLI checks.
bash scripts/check-anka110-setup-continuation.sh --rust
```

The Python gate runs **229 checks**: 214 accepted regressions plus 15 private-pipe
checks with real crypto/TLS/SQLite fixtures and a simulated protocol peer. These
are not executions of the Rust bridge. The original continuation Rust gate discovers/runs 28 IE110
regressions, eight bridge tests, six duplex-process tests, eleven setup tests,
then builds the binary and runs seven compiled CLI checks. Delivery did not run
Rust compilation/tests. The developer subsequently passed this complete gate:
229 Python, 53 focused Rust, release build and seven CLI checks, and confirmed
merge to main. The later SU116 live run exercised the configured Keycloak
continuation and completed enrollment; this older component gate alone did not.
The Kleis files are unchanged; no repeated long formal run is needed for this slice.

Next: connect the signed local permit to provider-current action approval, an
independent checkpoint and durable journal, EP110 publication, BR110 inventory, then retained
recovery/epoch state, one-use boot attempts and final guest admission. Preserve
completed/revoked acceptance installations and issuers; this gate does not reset them.

<a id="hosted-and-native-platforms"></a>
## Hosted Linux/macOS and future native FPGA boot

Hosted boot is required on **Linux and macOS**. Current setup uses Python 3.9+,
OpenSSL/compatible LibreSSL, Unix process groups/private pipes and a desktop
browser. Linux uses `/etc/anka64/setup`, `/etc/anka64/enrollment` and
`/usr/bin/xdg-open`; macOS uses the corresponding `Anka64` directories beneath
`/Library/Application Support` and `/usr/bin/open`. Ordinary setup cannot override
installed trust. Explicit operator installation requires the host's administrative
privilege. A headless browser flow and distributable dependency packaging remain
separate work; this change does not silently assume either exists.

The Python checks run on Linux in delivery. The developer subsequently passed the SU113 continuation gate on macOS and merged
it. SU114 subsequently passed 253 Python, 60 Rust, release build and seven CLI checks and merged. SU115 below records the next historical checkpoint; the current continuation is at the top of this guide.
Neither result alone establishes complete hosted boot.

Future native FPGA boot, including direct network communication, must replace the
hosted suppliers rather than require the guest compiler to build Python or TLS:

| Boundary | Hosted implementation | Native FPGA requirement |
|---|---|---|
| Bootstrap and trust | Installed runtime and protected operator-selected files | Authenticated initial code/trust selection before guest admission |
| Identity and crypto | Python/OpenSSL, protected key files, TLS client | Protected key custody, entropy and a trusted bounded crypto/identity/network stack |
| Time and freshness | Host monotonic/wall clocks and checked expiry | Explicit trusted time/rollback assumptions; missing freshness denies boot |
| Durable authority | Separately authenticated provider/epoch/journal services | Independently retained enrollment and one-use attempt state; local flash alone is not rollback protection |
| Execution | Rust reference machine and fabric checks | Equivalent final read/execute admission enforced by the native capability fabric |

The local pipe protocol is **not** a network API. Network/FPGA transport must
authenticate endpoints, bind every request to its exact owner/action, bound work
and time, and preserve replay/crash/uncertain-outcome rules. A trusted bootstrap
processor or hardware-supported service is a possible implementation; the board
and partition are not selected here. Remote TLS storage remains separately planned.
Keycloak remains externally administered on every platform. Setup and boot use
ordinary authorized client operations and enforce Anka's own local grants.


<a id="local-enrollment-permit"></a>
## SU114 explicit local enrollment permission

The next supplier is implemented: an operator can sign a permit for one exact
installation, machine public key, person, runtime, identity issuer, provider and
selection/epoch, trust, policy and **initial enrollment**. It is a separate action
from installing identity/issuer profiles. A Keycloak login, a certificate or a
policy file containing an enrollment flag does not create this permission.

The signer's certificate fingerprint must match the bootstrap-root credential
already pinned in the selected EP110 configuration. The operator signs with that
Anka authority's key; this is **not a Keycloak administrator key**. The private key
is never copied into the setup route or exposed to the ordinary setup worker.
A signature from any other certificate, including a certificate supplied as its
own trust root, is refused. Permit files are canonical, bounded and strictly typed;
RSA/SHA-256 verification requires an affirmative result, not just exit status zero.

A permit lasts at most one hour (default 15 minutes), never beyond the signer
certificate. It commits an explicitly reviewed expected provider generation.
**That number is not evidence that the provider is currently at that generation.**
The missing provider checkpoint/action-grant integration must check it under the
current selected root and epoch before publication. A restored file cannot prove
freshness, noncommitment or independent retention.

### Explicit operator workflow

Run the test gate first. The following are operator steps for an already-reviewed,
unused installation, issuer and handoff route prepared by the earlier runbook.
They do not prepare a realm, rotate a selection or reset accepted/revoked state.
The example uses a separate fresh development instance `02`; version `0` is only
correct for a reviewed fresh EP110 instance that has never granted/revoked authority.
Use its actual current version for any other reviewed instance; do not guess.

```bash
# Sign locally as the authorized Anka enrollment operator.
python3 scripts/setup/permit_operator.py stage \
  --output target/setup-permit-02 \
  --installation target/setup-enroll-02 \
  --subject-file target/setup-operator-02/person-subject.txt \
  --root-certificate target/setup-provider-02/admin.pem \
  --root-key target/setup-provider-02/admin.key \
  --expected-provider-version 0 \
  --valid-for 900

# Install the reviewed signed public bundle under the existing trusted route.
sudo /usr/bin/python3 scripts/setup/permit_operator.py install \
  --source target/setup-permit-02 \
  --installation target/setup-enroll-02
```

The subject file identifies the existing person; it is not a token/password file.
Signing validates the prepared public identity and selected provider/root/person,
and creates an exclusive private staging directory. Installation requires host
root, verifies the signature and scope again, and refuses an existing destination.
It writes only `permit.json`, `root.pem` and `signature.bin` beneath the fixed
Enrollment/handoff/enrollment-permit directory. No signing key is installed.
Partial output is retained and rejected; no automatic overwrite/repair is attempted.

After explicit preparation, the ordinary user runs the same `anka setup handoff`
command with the chosen unused installation. There is still one interactive login.
When a valid permit is present, the result is **`local_permit_checked_not_enrolled`,
exit 3**, with reason `provider_checkpoint_unavailable`. Without a permit, the
existing `handoff_checked_not_enrolled` result remains. An invalid, expired or
revoked present permit is an error, not a fallback to permissionless success.
**Do not run a real issuance just to obtain this status:** it consumes the original
issuer attempt but cannot yet publish enrollment. Real deployed acceptance remains
an explicit subsequent checkpoint with a dedicated unused instance.

To revoke the installed local permission, the operator runs:

```bash
sudo /usr/bin/python3 scripts/setup/permit_operator.py revoke
```

Revocation creates a durable local tombstone and preserves signed files. Every
subsequent observation rejects it, including a live handoff between Rust import
and its second check. It does not undo an already issued certificate or committed
provider effect, and does not claim to be global provider revocation. Do not delete
the tombstone or replace the directory to revive authority; authenticated rotation
and recovery remain separate work.

### Live binding and remaining provider boundary

The worker authenticates the optional installed permit before opening the browser,
checks its exact scope against the live person/machine, includes its bytes and
file identities in the proposal bundle and rechecks those identities throughout.
A missing permit cannot appear midway. Expiry narrows the original ceiling, and
file replacement with identical bytes still denies. A signed scope copied into
ordinary user-controlled files or a public report is not accepted as an adapter.

The private proposal frame retains its 640-byte owner core. An optional 104-byte
`SH114L1` extension carries the selected root, permit digest, validity, observation
time and expected provider generation. The complete frame is echoed, and its
scope cannot change between phases. Rust checks the existing IE110 `InitialPermit`
predicate and charges an additional work unit. It then closes the owner because
there is no independent checkpoint. The public status is correlated to completion
of both private checks; it is never a reusable permission or a publication receipt.

This adapter establishes local initial permission only. It constructs no full
`Approval`, current provider `Checkpoint`, durable `Journal` or record mutation.
Next connect provider-current root/epoch/generation and exact action approval,
independently authenticated baseline, durable journal and EP110 reserve/commit;
then BR110 inventory, recovery/rollback and one-use boot/final guest admission.
Neither root-owned host files nor a second local container prove independent state.

### Test commands and platform scope

```bash
bash scripts/check-anka110-local-enrollment-permit.sh --python-only
# On the developer laptop: includes Rust compilation and tests.
bash scripts/check-anka110-local-enrollment-permit.sh --rust
```

Original delivery passed **252 Python checks on Linux** (229 regressions + 23 permit tests).
The current gate has **253 checks** after adding a temporary-path alias regression.
The supplied laptop run passed the preceding 229 but exposed a fixture path error;
the corrected 24 permit tests passed on Linux, including with an aliased `TMPDIR`.
See the [repair evidence](docs/ACCEPTANCE.md#su115-macos-fixture-path-correction).
The private-protocol tests simulate the Rust peer; they do not execute Rust.
The Rust gate expects **60 focused tests** (seven new plus the accepted 53), release
build and seven CLI checks. No Rust compilation/tests were run in delivery.
SU114 subsequently passed the macOS Python/Rust/CLI gate and merged; deployed-Keycloak
acceptance remains unclaimed. Existing Kleis
contracts are unchanged: this supplies the IE110 initial-permit predicate without
adding a new publication or boot transition.

Linux uses the existing `/etc/anka64/enrollment` route; macOS uses
`/Library/Application Support/Anka64/Enrollment`. Native FPGA/network boot must
supply equivalent authenticated root/key/scope/current-state observations through
trusted native services. A host file or local pipe is not a wire protocol or
rollback-proof record. Python/OpenSSL and the desktop browser remain hosted-only
dependencies; no guest compilation is needed to establish boot trust.

<a id="provider-checkpoint"></a>
## SU115 provider checkpoint and durable live intent

SU114 passed laptop acceptance and merged. This change connects live setup to a
fresh provider checkpoint, writes the exact durable enrollment intent and fixes
the provider's legacy owner-width mismatch. **It does not yet publish the live
setup enrollment. `anka boot` still refuses.** The full completion target below
is the governing goal; these checks are implementation evidence, not boot success.

The optional root-installed `handoff/checkpoint/checkpoint.json` selects an existing
EP110 provider on localhost over authenticated TLS. It pins the complete provider
configuration and exact dedicated reader certificate/key/CA files. The server
certificate is pinned by the existing provider selection, and the reader leaf by
its separately selected reader role. The local permit must already be installed.
The operator command neither creates a provider nor contacts Keycloak. No admin
root key is copied to the runtime and no provider admin grant is inferred from
reader access. The reader private key stays in its canonical private source file.

With a **new, reviewed installation and existing provider**, stage and install:

```bash
python3 scripts/setup/checkpoint_operator.py stage \
  --output target/checkpoint-selection-02 \
  --installation target/setup-enroll-02 \
  --reader-certificate /absolute/private/provider/reader.pem \
  --reader-key /absolute/private/provider/reader.key \
  --provider-ca /absolute/private/provider/ca.pem \
  --port 9466

sudo /usr/bin/python3 scripts/setup/checkpoint_operator.py install \
  --source target/checkpoint-selection-02 \
  --installation target/setup-enroll-02
```

The absolute paths and port are deployment inputs, not files the command creates.
Use the selected provider's reviewed port and existing reader material. Do not
reuse or delete a retained/revoked acceptance installation. Staging and installation
are exclusive. Changed files, unknown fields, partial staging, wrong reader key,
wrong provider pin, remote addresses and unsafe paths refuse. Linux and macOS use
the existing platform-specific enrollment root. Native/FPGA boot must supply the
same trusted observations without this hosted Python/filesystem adapter.

At runtime, the original owner pays for provider I/O. Fresh nonce-bound requests
include the exact proposed intent, full-width binding and the permit's expected
provider generation. The provider serializes the read with its SQLite write lane
and returns actual record/root/epoch/generation/serial/pending state. Its database
is unchanged. The client requires an empty, nonpending initial baseline and the
exact expected generation; that observation is not proof of noncommitment of an
older request. The observation starts at request time and lasts at most five
seconds, bounded by the original login/token/permit lifetime. A late reply cannot
refresh it. Three reads surround import and final completion; these are provider
reads, not browser logins or repeated Keycloak prompts.

The `enrollment.intent` file is exclusively created with private permissions,
fsynced with its directory and rechecked by bytes and file identity. It contains
only exact provider selection, intent, owner and proposed next serial/generation;
no token, private key, positive public verdict or boot permission is serialized.
Those proposed numbers must be confirmed by a later successful provider grant and
reservation; the file does not allocate them. Failure preserves uncertain state.
The private Rust frames bind its digest and carry a checked typed Journal; there
is still no full action Approval and the owner closes without publishing.

A successful configured check reports `provider_checkpoint_checked_not_enrolled`
with reason `provider_action_approval_unavailable`, exit **3**. Without a checkpoint
selection the accepted SU114 behavior remains. Neither public status nor a saved
journal is a retry/resume capability. Runtime never initializes a missing provider.

Run the implementation gates before a real setup attempt:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-provider-checkpoint.sh --python-only

# Developer laptop: Rust compilation/tests and compiled CLI checks.
bash scripts/check-anka110-provider-checkpoint.sh --rust
```

The Python gate has 356 checks. The Rust gate has 75 focused tests, release build
and 11 compiled CLI checks. Run the new full-width Kleis refinement as well:

```bash
python3 scripts/check-anka109-gates.py \
  --kleis "$HOME/.cargo/bin/kleis" \
  --kleis-root "$HOME/git/cee/kleis" \
  --only-provider-checkpoint --timeout 1800
```

The delivery run passed 68 positive witnesses and explicitly disproved all 68
hostile assertions. Existing abstract contracts alone did not cover this new
256-bit checkpoint/journal representation. See
[the exact evidence scope](docs/ACCEPTANCE.md#su115-provider-checkpoint).

<a id="hosted-boot-critical-path"></a>
## Complete hosted boot: accepted integration and remaining scope

The public command now passed real authorized guest execution on the developer
laptop, followed by fresh-process restart and revoked-run denial. The table
distinguishes that accepted hosted profile from remaining work. Broad guest
compiler enrichment follows this completed live gate.

| Dependency | Merged implementation | Remaining acceptance or separate follow-up |
|---|---|---|
| Identity, custody and local intent | One personal sign-in, holder evidence, signed local permit, fresh checkpoint and fsynced exact intent feed the original live owner | Real configured existing-Keycloak handoff completed; never reuse a saved token or mutation owner |
| Enrollment publication | Exact grant/observe/reserve/commit and private Rust confirmation are connected to setup | Enrolled success verified against the selected provider; uncertain completion stays fenced, with distinct-reader reconciliation |
| Readiness and recovery | Exact enrollment inventory and authenticated current provider state feed boot checks | Exercise changed inputs and restored local state; automatic uncertain-receipt recovery remains a separate follow-up |
| Identity widths at boot | External identities use full 256-bit vectors through boot-facing interfaces; the generic core also tests 1024-bit identity representation | No legacy truncation/mapping remains in the hosted path; bounded counters and local handles are separate |
| One-use attempt | Serialized independent provider grant/reserve/consume/current operations retain consumed effects and fence pending attempts across restart | Accepted runner verified a new consumption for each real boot and denial after revocation; whole-provider rollback resistance needs a separate retention anchor |
| Running guest | Selected precompiled images, fresh Kernel, typed-socket/NIC/TCP/file download and final admission are wired to `anka boot` | Actual exit-42 guest, fresh-process restart and revoked-run denial passed; native/FPGA boot and sustained interactive services are separate |

Acceptance must cover one real setup-to-enrollment-to-boot run, a separate process
restart, denial after revocation, lost replies and crashes around durable effects,
rejected replay/restored state, exact downloaded artifact execution, and observation
of the running guest. A test provider, a public JSON success flag or a development
runner invocation cannot stand in for those bindings. Local Podman provisions an
explicit development deployment; boot never creates a Keycloak realm or requires
Keycloak administrator privileges. No extra interactive login is required merely
to cross an internal provider boundary.
