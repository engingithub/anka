# Installing and booting Anka64

Installation belongs in Anka64 itself. A normal user must not assemble enrollment
JSON, paste access tokens into commands, supply three holder identities, or run the
EP110 developer acceptance harness to boot a machine. The reference installation
entry point is **`anka setup`**. Local identity preparation and browser sign-in
and reference certificate issuance/reconciliation are implemented and laptop-accepted;
complete enrollment and boot are not yet available. The operator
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
state for inspection; this release has no automatic retry, migration or destructive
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
| Enroll installation | Obtain separate local installation authorization and a machine certificate/credential from the configured issuer; publish the exact installation through the independent provider. | SU112 reference certificate issuance and read-only outcome query implemented; focused core runtime accepted and merged; all nine real existing-Keycloak/issuer cases passed. Exact IE110/EP110 integration and independent retention/rollback/epoch acceptance remain pending. |
| `anka boot` | Use enrolled machine identity, fresh authority/readiness and one independently consumed boot attempt to admit the selected system image. | Explicitly unavailable. No requirement to repeat personal enrollment during ordinary unattended machine boot. |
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
the current gate has 40 Python, eight focused Rust and four compiled CLI checks.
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
The next implementation is the exact holder-bound evidence/IE110/EP110 handoff.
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

# Laptop only: nine focused Rust checks, release build, six compiled CLI checks.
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

With this real gate accepted, the next implementation boundary is the exact holder
access-credential/IE110 intent handoff and EP110 publication. Independent retention,
rollback protection, boot-attempt consumption and final admission still follow.
