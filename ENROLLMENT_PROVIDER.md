# EP110 enrollment authority and independent record-provider contract

Future work: [post-quantum migration](docs/POST_QUANTUM_MIGRATION.md) covers
provider TLS, signed enrollment records, root/key rotation and recovery, with
Kleis contracts and configurable resource policies. Credential migration must
preserve current authority, revocations and consumed boot attempts. No provider
state or protocol changes are made now; nano remains the current priority.

## Current integration status (2026-12-05)

The provider now also hosts SU116 exact live publication and the HB117 serialized boot lane. Machine peer, full record/image/runtime scope, current grant generation, finite work and one-use consumption are enforced. Reference SQLite remains outside guest snapshots, not outside whole-host rollback.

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
See [accepted evidence](docs/ACCEPTANCE.md#hb117-live-accepted) and
[post-acceptance operation](SETUP.md#hosted-boot-accepted).
Binary distribution/service packaging, stronger provider rollback protection,
native/FPGA boot and the full backup restore drill remain separate work.
Earlier slice-specific acceptance and limitations below are historical.

> Developer acceptance tooling is separate from installation. A normal user does
> not need three identity configurations or token files. See [SETUP.md](SETUP.md)
> for integrated setup and [KEYCLOAK_DEPLOYMENT.md](KEYCLOAK_DEPLOYMENT.md) for
> operator provisioning and browser login. The acceptance inputs below remain
> developer-only; login does not supply enrollment authority.

Historical EP110 acceptance: the formal contract passed the developer laptop's local Kleis gate
(125 positive witnesses and 125/125 explicit hostile disproofs) and is merged by
user confirmation. The hosted reference service, durable store, mTLS client and
supervised trusted observation adapter are now implemented. All 104 Python checks subsequently passed on the developer laptop, including the
macOS crash-fixture repair, and this hosted runtime is merged by user confirmation. The public
`installation-enrollment` command remains an inspection-only `not_enrolled` path.
The separate `setup handoff` and `boot` commands now compose publication and
current admission; their real laptop enrollment/boot/restart/revocation acceptance passed. See the
[hosted runtime runbook](scripts/enrollment_provider/README.md).

## Current runtime successor contract

RM118 adds an explicit operator `boot-migrate` action to the existing serialized
boot lane. It preserves the enrolled record, images, serial and consumed count;
retains the old non-pending lane; and advances the authority version for an exact
new runtime/policy. A pending slot must be fenced by explicit service startup.
This is runtime selection for an existing identity, not enrollment rotation or
authority restoration. See [architecture](ARCHITECTURE.md#runtime-migration) and
[the current continuation](SETUP.md#runtime-migration). The original EP110 contract
and dated acceptance below retain their scope.

## Selected first deployment profile

Use one separately administered, authenticated enrollment authority service with
one serialized transaction lane per installation. It owns both the current local
action entitlements and the installation record. They must participate in the
same atomic commit decision; checking a permit in one process and later issuing
an unrelated database update is insufficient.

The service runs outside the installation's restorable storage/administrative
failure domain. Hosted localhost artifact storage remains our first read transport;
this enrollment authority service is a different component with a different trust
boundary. A second Podman container or volume on the same snapshotted laptop is
only a development fixture, not evidence of independent retention.

The first production profile is online-only. When the selected service is
unavailable or its current epoch cannot be authenticated, enrollment and recovery
deny. A restored local journal, cached token, old signed record or successful
readiness report cannot establish current authority. Offline operation, provider
migration and replicated consensus require separate contracts.

| Event or actor | Required behavior / trust assumption |
|---|---|
| Installation disk rollback, cloned local state, or lost credential | The independent service retains the current record, authority version and transaction fence. Stale local state cannot overwrite it. |
| Lost connection or reply; delayed or duplicated message | Reconcile the exact retained transaction using a fresh authenticated reader. Never resubmit automatically. |
| Installation or service process crash | Recover only acknowledged durable service transactions. Pending reservations are quarantined until serialized recovery fences or completes them. |
| Provider media restored to an old snapshot | Outside this profile's permitted same-epoch recovery. Fence the service and establish a new independently authenticated epoch before use; never silently restart under its old identity/epoch. |
| Compromised provider administrator, root of trust, trusted validator or durability implementation | Outside the proved threat model. The protocol does not protect against the authority service itself lying or losing acknowledged state. |
| Keycloak administrator or external identity change | Keycloak remains external. Anka64 does not inspect or control its administrative policies. Identity observations do not constitute local enrollment entitlement. |

An inequality between two domain identifiers is only a model binding. Deployment
review must establish actual administrative/storage separation. If both domains
can roll back together, this profile's independence requirement is unmet.

## Trust selection and local authority

The trusted launcher selects the complete IE110 configuration, pinned service
endpoint identity, client/provider domains and a nonzero service epoch. Initial
selection requires authenticated out-of-band installation-root provisioning;
a configuration file and its own hash cannot authenticate that root. Subsequent
selection changes require the already trusted root and current independent state.
The pin denotes a complete endpoint identity, not a truncated digest or hostname
alone. Channel authentication must bind the actual connected peer to that pin.

The service's local entitlement binds the complete IE110 intent: installation,
operation, transaction identifier, provider, baseline and candidate records. It
also binds the authorizing root, person, a nonwrapping authority version and active
status. Initial enrollment still requires IE110's T1 recognized-person **and**
separate local permit. Machine/service-account recognition cannot replace it.
Credential recovery uses an independently authorized replacement credential;
it must not require possession of the lost old key.

The existing IE110 checks retain full configuration, caller incarnation/query,
identity/holder, candidate possession/custody, exact journal and fresh current
checkpoint bindings. Every commit rechecks those observations and the service's
current local entitlement. Revocation or an authority-version change between
reservation and publication prevents commit even if earlier identity observations
were valid. Trusted management and record publication serialize through the same
lane. Keycloak administration is not in this lane and remains external.

EP110 models revocation as an internal management transition. It does not expose
an unauthenticated revoke endpoint, grant-creation API or administrator credential.
The hosted refinement implements pinned mTLS administrator, verifier and reader
roles, strict management commands and exact local grants. Initial authenticated
root provisioning and reviewed independent deployment remain operator/integration
obligations. No caller-supplied positive verdict flags grant authority.

## Durable transaction and fencing protocol

The service retains, per installation, the complete selected record and last
published intent; current entitlement/version; service identity/epoch; and one
bounded outcome slot containing a serial, exact intent, caller binding and captured
authority version. Serial allocation is checked, monotonic and nonwrapping.

| Operation | Atomic service behavior |
|---|---|
| Reserve | Require current authority, exact baseline, IE110's durably journaled intent and a live owner. Allocate exactly the next serial and persist the complete reservation before acknowledgement. No installation-record change. |
| Commit | Require that exact reservation, caller, serial and unchanged authority version. Recheck current authority, complete baseline CAS, identity/custody observations and deadline. Persist the new record and committed outcome together before acknowledgement. |
| Revoke | Disable the local entitlement and advance its version without wrapping. Preserve the record and any outstanding reservation/outcome. Exhaustion stays denied. |
| Recovery fence | A trusted serialized recovery action may durably mark a reserved transaction aborted. It cannot change a committed outcome or the selected record. A later commit for that serial must fail. |
| Query | A separate bounded reader with fresh scoped read permission classifies the exact retained transaction. It does not modify service state, install local records, mint authority or retry the mutation. |

The service serial is distinct from the IE110 transaction identifier, owner/query,
installation-record revision, authority version and boot-attempt identifier.
All must retain their own bindings. A busy reservation cannot be displaced.
A terminal slot may be replaced by a newly authorized reservation only at the
next serial. Reuse additionally requires a strictly newer local authority version,
a new transaction identifier, a different owner/incarnation and a new query. An
aborted original owner cannot simply ask for another serial. Authority management
must retain its version high-water mark and never reissue an old action grant.
Any old delayed commit then fails its serial/binding check. A query
for an overwritten outcome returns unknown; the model does not pretend to provide
an unbounded audit history. Do not reclaim serial high-water state or reset it
when reconnecting or restoring the installation.

Atomicity here means a real storage transaction with the required durability
barrier, not merely a language mutex. The runtime must demonstrate crash-safe
record/outcome consistency. Crypto and network operations occur outside the
serialized transaction; bound observations and current authority are rechecked
inside it without blocking callbacks.

## Lost replies and reconciliation

A failed or uncertain mutation closes the original owner. A distinct reader has
its own finite work/deadline and query binding, but cannot refill or reopen the
mutation owner. Its fresh read permit binds the exact intent, reader, selected
service and current authority version; it is a separate action-specific permission.
Revocation of a mutation permit need not prevent an independently authorized
recovery read. A stale read permit is refused.

- **Committed:** the retained serial/intent/caller match, the outcome is committed,
  and both the current candidate record and last published intent match exactly.
- **Proved uncommitted:** the exact retained outcome is durably aborted/fenced and
  the record remains the exact baseline. The fence makes a delayed commit impossible.
- **Unknown:** a reservation is still pending; the outcome is missing or overwritten;
  state/epoch/authority is stale; a later record differs; permission is absent; or
  the service is unavailable. Keep the local installation quarantined.

Seeing the baseline still present is insufficient: a previously sent commit might
still arrive. A read-only query cannot itself abort a transaction to turn unknown
into proved uncommitted. The separately authorized service recovery action must
establish that fence first. A fresh mutation requires new current authorization
and a new owner/reservation; recovery never automatically repeats the old effect.

Enrollment changes preserve existing boot, consumed-attempt and grant markers.
Independent one-use boot-attempt consumption remains a different service contract.
An enrollment receipt is never boot permission or a saved current-use receipt.

## Formal model and bounds

`theories/anka110_enrollment_provider.kleis` imports the accepted IE110 contract.
It adds the selected-provider, current-local-authority, durable-slot and read-permit
state plus reserve/commit/revoke/fence/query transitions. No new axioms are added.
Opaque bitvector handles denote complete immutable values; runtime uses complete
records and full-width authenticated digests. No real keys or tokens are fixtures.

IE110's original work, exclusive deadline and clock high-water checks remain in
force. The modeled owner has at most 4096 transitions, a lifetime at most 300s and
bounded candidate bytes; the selected hosted identity profile uses a five-second
observation cap. Denied service calls spend work and retain clock high-water marks.
Queries spend the fresh reader's work without changing either store. Runtime byte,
call, connection, transaction, storage and admission quotas remain mandatory;
logical transition counts do not bound the work inside crypto or storage calls.
No new wire layout or database format is fixed by this formal slice.

The model assumes truthful trusted authentication/durability/independence verdicts
and serialized atomic transitions. It proves their composition, not cryptographic
security, disk flush semantics, fault detection, consensus or physical independence.
The per-installation slot is bounded; a service-wide registry must have a configured
finite installation limit and deny admission at capacity without evicting active
or fencing state.

## Validation and commands

The pair contains 125 positive witnesses/laws and 125 matching hostile assertions.
Every hostile assertion must be explicitly disproved, not merely fail execution.
The new selector is included in the default formal sweep. The 13 new gate-runner
checks plus nine IE110 and nine BR110 regressions passed; these mocked runner
checks do not replace running Kleis. The complete EP110 gate passed in the delivery
environment: **125 positive witnesses and 125/125 explicitly disproved hostile
assertions**, using Linux AMD64 Kleis 1.0.0 with SHA-256
`1c4af4ced450f5df7a71e43d5d1bba707a40680def583e05250e7eadf74bef0a`.
The matching standard library was supplied through `--kleis-root`. The developer subsequently reproduced the 125/125 gate using local Kleis and
confirmed merge. The full earlier formal sweep was not rerun for the runtime slice. No file splitting was needed after flattening repeated witness fixtures.
The committed-slot recovery property is stated universally and proved by Z3;
unknown results still fail the runner.
No Rust compilation/tests, fresh deployed Keycloak witness or performance result
are part of either the formal or hosted reference delivery. IE110's prior laptop suite remains 2128 passed,
0 failed, 22 ignored in 270.84s.

Optional historical Podman route (the developer now uses local Kleis):

```bash
python3 scripts/test-anka110-enrollment-provider-gate.py

podman run --rm --pull=never \
  --platform linux/amd64 --network=none \
  -v "$PWD:/work/anka:ro" \
  localhost/kleis-br110:tested \
  python3 /work/anka/scripts/check-anka109-gates.py \
  --kleis /usr/local/bin/kleis \
  --kleis-root /opt/kleis \
  --only-enrollment-provider --timeout 1800
```

Or with a local Kleis installation:

```bash
python3 scripts/check-anka109-gates.py \
  --kleis "$HOME/.cargo/bin/kleis" \
  --kleis-root "$HOME/git/cee/kleis" \
  --only-enrollment-provider --timeout 1800
```

## Hosted reference implementation and remaining acceptance

Implemented in `scripts/enrollment_provider/`: one installation per service,
current root/action authority and record/outcome state in a SQLite transaction,
pinned mutual TLS roles, bounded canonical framing, durable immutable client intent,
nonretryable owners and a supervised IE110/KC110 observation adapter. It checks
actual files/identity/key custody before reserve and commit. Recovery startup
fences pending work, never resumes writes. Read-only queries classify exact retained
outcomes without changing the store. Production Anka registration remains absent.

Run the local gate without Rust compilation:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-enrollment-provider.sh
```

Delivery verification passed 36 new provider checks and 68 EP110/IE110/BR110 Python
regressions (104 total). Tests use real local TLS/RSA, files, subprocesses and SQLite,
including crashes around reservation and commit, lost replies, current-authority
revocation, finite work, fresh slot reuse and supervised identity observations.
All four operation shapes exercise durable state transitions; only initial enrollment
currently composes the full real file/identity/holder observation fixture. No deployed
Keycloak, independent retention, hardware power-loss test or new Rust suite is claimed.

The concrete framing/storage/roles, bounds and trusted deployment assumptions are
in the [runtime runbook](scripts/enrollment_provider/README.md). The public Rust
command remains `not_enrolled`, and enrollment still cannot authorize boot.

The supervised Rust lab boundary and existing-identity acceptance harness are now
implemented and locally accepted (see [supervised integration](#supervised-integration)). Next run the real identity gate, then
exercise all four operations against independently retained state and complete
production supplier integration before publication. The checklist below is the
production acceptance target; local mechanics tests satisfy only its stated subset.

Required runtime evidence, before registration as a production supplier:

1. Authenticate root selection, connected service, person/holder and exact local
   action permission; reject altered pins, caller/verdict injection, wrong epochs,
   stale authority versions and cross-installation/cross-operation substitutions.
2. Exercise all four IE110 operations with real files and replacement-key checks.
   Prove Keycloak identity alone cannot enroll, rotate or recover a machine.
3. Kill/restart the service before and after reservation durability, before and
   after atomic record/outcome commit, and before reply delivery. Verify exactly
   one effect, preserved boot/grant state and read-only reconciliation.
4. Race commit, revocation, two writers, recovery fencing and delayed old requests.
   No result may acknowledge a record whose corresponding durable outcome is absent.
5. Roll back the installation while preserving the independent service; reject
   stale baselines and replay. Attempt provider snapshot restore and demonstrate
   fencing/new-epoch handling, never same-epoch silent rollback.
6. Exercise quota exhaustion, serial/revision/version overflow, corrupt/torn state,
   clock rollback, expiry, disconnects and unavailable suppliers. No retry refills
   resources, removes a tombstone or extends original authorization.
7. Compose the deployed service with the real ordinary-client Keycloak path and
   IE110 adapter. Verify cleanup and absence of secrets in reports. Keep publication
   disabled until this gate passes; then address the separate boot-attempt service
   and final boot/read/execute admission.

Wizard work uses these accepted interfaces. Broad guest compiler enrichment still
follows boot completion. Native/FPGA suppliers and remote TLS artifact storage
remain separate planned refinements.

## Guide navigation

- [Supervised integration and real gate](#supervised-integration): embedded Rust/Python boundary, evidence and 14-case acceptance.
- [Existing-identity input workflow](#identity-inputs): private fixture preparation, local/online checks and macOS repair.
- [Service implementation runbook](scripts/enrollment_provider/README.md): storage, roles, protocol and operational limits.

The real SU111 personal browser login passed separately; it neither obtains these
three developer fixture identities nor completes EP110 enrollment acceptance.
See [current evidence](docs/ACCEPTANCE.md#current-checkpoint).

<a id="supervised-integration"></a>
## EP110 supervised enrollment-provider integration


The hosted provider and macOS crash-fixture repair are laptop-accepted and merged:
104 Python checks passed. This follow-up adds an acceptance-only Rust supervisor,
embedded Python client/identity composition and a runner for **preprovisioned
Keycloak identities**. Production registration and boot/live admission remain off.

<a id="supervised-integration-fixed-boundary-boot-does-not-provision-keycloak"></a>
### Fixed boundary: boot does not provision Keycloak

Anka64 boot, enrollment and their acceptance runner do not create Keycloak realms,
users, clients, roles or keys, and do not read Keycloak administrator credentials.
Keycloak configuration is an external prerequisite administered outside Anka64.
The ordinary-client path verifies existing identity evidence. Anka's separate local
authority issues exact enrollment grants; a Keycloak identity does not issue those
grants. Machine boot remains distinct from initial recognized-person enrollment.

The new runner uses already supplied person identity tokens and holder credentials.
It makes no Keycloak administrative requests and performs no realm setup or cleanup.
It does not request passwords, issue tokens or refresh expired tokens. Renew inputs
through the existing authorized identity flow outside this runner when necessary.
The disposable **Anka provider** uses its own local test CA and administrative role;
that role has no Keycloak privilege. No guest compiler is needed for this path.

<a id="supervised-integration-implemented-scope"></a>
### Implemented scope

`anka enrollment-provider-lab` supervises the complete source closure embedded in
the Rust executable. It accepts a private, pinned acceptance manifest and binds a
fresh nonce, the manifest pin and actual executable path into the private request.
It requires exact reply length, EOF, request echo, successful worker exit, original
deadline, valid outcome fields and complete committed-record shape. It exports no
Rust `Approval`, `Checkpoint`, production supplier or boot permission from JSON.
The existing `anka installation-enrollment` diagnostic remains `not_enrolled`.

The embedded client creates a private durable intent journal, validates actual IE110
candidate/BR110 files and existing KC110 identity, reserves the exact provider slot,
rechecks identity/custody and current input bindings, then commits through pinned
mTLS. Failed/uncertain owners close without automatic retry. A separate reader
reconciles only an exact retained committed or durably aborted transaction.

Nested observation and crypto children stay in the supervisor's process group.
Observation timeout terminates that group, preventing detached identity workers.
The Rust supervisor bounds the whole call to 30 seconds; the Python operation uses
25 seconds and retains the existing five-second observation limit. Source arguments
are split to stay below macOS per-argument limits. No mutable checkout helper is
imported by the compiled command. The existing provider configuration validator is
shared through `common.py`, with unchanged validation semantics.

The acceptance manifest permits only a disposable loopback provider and reports
`independent_retention: false`. There is no production-enable flag. The service's
TLS is real, but this does not implement remote TLS **artifact storage** or establish
independent administrative/storage retention. Platform flush assumptions remain as
specified in [EP110](ENROLLMENT_PROVIDER.md).

<a id="supervised-integration-validation-status"></a>
### Validation status

- Delivery: **116 Python checks passed**: the prior 104, eight embedded-pipeline
  checks and four acceptance-runner checks.
- The local runner test exercises all 14 acceptance cases with actual RSA, mTLS,
  files, SQLite and fresh provider processes. Its identity server is a local fixture
  and its supervisor boundary is Python; it is not deployed Keycloak/Rust evidence.
- Laptop evidence now confirms **eight Rust supervisor/codec tests** and **four
  compiled CLI checks** passed, with a successful release build. No full-suite
  run was supplied for this integration. Rust was not run in delivery.
- Follow-up input workflow: **20 new Python checks**, bringing the full Python
  gate to **136**. See [input preparation/checking](#identity-inputs).
- The separate EP110 three-holder existing-Keycloak/compiled-Rust acceptance is pending. No new full Rust suite,
  independent-retention proof, performance measurement or boot acceptance is claimed.
- The accepted 125-positive/125-hostile EP110 Kleis contract is unchanged. No formal
  rerun is required solely for this integration refinement.

Run locally from the repository root:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-enrollment-integration.sh --python-only
```

Then, on the developer laptop, compile and run the Rust/CLI checks:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-enrollment-integration.sh --rust
```

The latter discovers exactly eight focused Rust tests, runs them, builds the release
binary and runs the four compiled command checks. It does not start or configure
Keycloak. The public command help is:

```bash
target/release/anka enrollment-provider-lab --help
```

<a id="supervised-integration-existing-identity-prerequisites-for-the-real-gate"></a>
### Existing identity prerequisites for the real gate

Use the [input workflow](#identity-inputs) to assemble a pinned bundle,
check it offline, and optionally verify the existing identities online before
starting the provider acceptance run. No Keycloak provisioning is included.

Use [identity.example.json](scripts/enrollment_provider/identity.example.json) as a
schema template. Its placeholders are deliberately invalid. Supply a private file
owned by the invoking user, an authenticated SHA-256 pin and these existing inputs:

| Input | Requirement |
|---|---|
| `subject` / `kind` | The exact recognized person subject and explicit local `person` classification. Service-account recognition cannot substitute for initial T1 enrollment. This classification is trusted local selection, not inferred from a Keycloak administrator role. |
| `initial` | Existing ordinary-client KC110 configuration with the initial certificate-bound access token and matching holder certificate/private key. |
| `replacement` | A distinct, already provisioned holder and its matching current token for the same person. |
| `recovery` | A third distinct, already provisioned holder and matching current token for that same person. |
| Each `config` / `sha256` | Canonical absolute private config path and authenticated full-file hash. Use the existing KC110 schema; its referenced input files retain their existing permissions/size checks. |
| Common scope | All three identities select the same issuer, audience, issuing client, introspection client and server-CA bytes. Actual token issuer/subject/holder correlation is verified through the real ordinary-client path. |
| `holder_ca_file` / `holder_ca_sha256` | Existing CA bundle that authenticates the holder certificates to the disposable provider. This is explicitly separate from the CA that authenticates the Keycloak HTTPS server. |

The KC110 configurations contain their existing `token_file`, `holder_cert_file`,
`holder_key_file`, `ca_file` and `introspection_secret_file` references. They may use
the existing ordinary-client introspection credential. They must not contain a
Keycloak administrator credential. Keep these files outside Git and do not paste
credentials into terminal commands or reports.

The standard service-account-only Keycloak laboratory configuration is insufficient
for initial recognized-person enrollment. This runner will not create a person,
change a realm, or relabel a service identity to make the gate pass. Provisioning
and token acquisition belong to the identity operator/user's existing workflow.
All three tokens must remain valid through the run; expiry fails closed.

The supplied pin selects a trusted input for the acceptance test. Hashing an
arbitrary file does not authenticate an installation root or confer production
rights. The runner copies credential material into its private disposable run
directory and verifies the original inputs remain untouched in regression tests.
Lost-key recovery removes **only the disposable copy** of the old replacement key.
The test trust rotation extends only its local CA bundle; Keycloak trust and policy
are unchanged. This is a fixture for the four operation shapes, not a deployment
recommendation to add the test provider CA to a real trust store.

Once the externally prepared inputs are ready:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-enrollment-integration.sh --real \
  --identity /absolute/private/ep110-identity.json \
  --identity-sha256 AUTHENTICATED_IDENTITY_BUNDLE_SHA256 \
  --run target/ep110-integration-01 \
  --binary target/release/anka
```

`--run` must name a new directory; the runner refuses to overwrite or resume a
previous mutation attempt. It starts and stops its own private loopback provider.
A private parent pipe also stops the fixture service if its runner exits. There
is no Keycloak cleanup because the runner made no administrative changes.

<a id="supervised-integration-real-gate-cases-and-evidence"></a>
### Real gate cases and evidence

The runner checks these 14 cases:

1. Existing valid identity without a local action grant cannot enroll.
2. Initial recognized-person enrollment through compiled Rust and real identity.
3. Credential rotation to the supplied replacement holder.
4. Lost-old-key recovery using the supplied recovery holder.
5. Local trust-bundle rotation with the holder unchanged.
6. The committed record survives provider restart.
7. Fresh read-only reconciliation leaves database bytes unchanged.
8. Losing the commit reply produces an uncertain owner outcome.
9. The fixture process actually reaches its intentional post-commit exit `73`.
10. A fresh reader recovers the committed effect after restart.
11. The original owner cannot replay its saved journal.
12. A revoked local action grant prevents publication.
13. Restoring a stale client intent/baseline cannot obtain a current local grant.
14. Provider boot/attempt/grant markers remain unchanged.

The post-commit crash hook is confined to `fixture_service.py`. The normal provider
CLI has no fault switch. The runner deliberately retains the database and client
journals for review. `evidence.json` contains only case results, a stage on failure,
compiled-binary hash and explicit false production/independence/admission flags.
It contains no tokens, keys, subjects or raw exception text. This private directory
contains credentials even though its report is redacted; do not commit or share the
whole directory. A failed run does not authorize retrying its original owner.

<a id="supervised-integration-remaining-boot-work"></a>
### Remaining boot work

The laptop Rust gate passed; completing the real-identity gate would establish the hosted local
composition only. Next address a reviewed independent provider deployment, actual
installation rollback against separately retained state, authenticated provider
recovery/epoch handling and production supplier registration. Same-host retention
is not independent rollback protection. The independent one-use boot-attempt
service and final boot/read/execute admission remain separate contracts/gates.
Only after boot completion should broad guest compiler enrichment begin.

Keycloak realm/client/identity provisioning stays external throughout these steps.
Native/FPGA boot must supply equivalent trusted functions without relying on a
host OS or guest-compiled bootstrap code.

<a id="identity-inputs"></a>
## EP110 existing-identity input workflow


The laptop has passed all eight Rust supervisor tests and all four compiled CLI
checks, with a successful release build. That was a focused gate, not a new full
Rust-suite result. The next acceptance step needs three existing person/holder
configurations. This workflow prepares and checks those inputs; it does not obtain
them from Keycloak or create enrollment authority.

<a id="identity-inputs-boundary-and-prerequisites"></a>
### Boundary and prerequisites

Keycloak realms, clients, users, certificates and token acquisition remain external
to Anka64 boot and this tool. Use the realm's existing authorized ordinary-client
workflow to obtain three certificate-bound tokens for the **same recognized person**,
one for each of the initial, replacement and recovery holders. The holders must be
distinct. Service accounts cannot replace initial recognized-person enrollment.
`kind: person` is a trusted local selection for the test, not a claim of authority
derived from a token's roles. Actual enrollment still requires its separate local
grant and current checks.

Required inputs:

- Three existing KC110 JSON configurations, using the schema in
  [the integration runbook](#supervised-integration-existing-identity-prerequisites-for-the-real-gate).
  Each references its token, matching holder certificate/private key, server CA,
  and ordinary-client introspection secret. All three use the same issuer,
  audience, issuing client, introspection client and server-CA bytes.
- The existing holder CA bundle that validates all three client certificates.
  This is separate from the Keycloak HTTPS server CA.
- A private UTF-8 file containing the exact existing person subject. A single
  trailing newline is allowed in this subject file. Token files must contain the
  exact token bytes, **without a trailing newline**.

Use dedicated private input files owned by your account. The bundle, configs,
subject file and holder CA must have private permissions (for example `0600`).
Referenced token/key/introspection-secret files must also be private. Supplied paths
must resolve without symlinks; macOS paths under `/var` may need their canonical
`/private/var` spelling. The tool rejects unsafe files; it does not change their
permissions or alter credentials. Do not change a system Python or shared trust
store to make this check pass.

No administrator credential, password, login flow, token endpoint, realm import,
Keycloak configuration write or provider start is part of this workflow.

<a id="identity-inputs-check-the-workflow-on-your-laptop"></a>
### Check the workflow on your laptop

From the repository root:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-enrollment-integration.sh --input-checks
```

This runs 20 tests against local cryptographic/TLS fixtures. It requires no deployed
Keycloak and does not run Cargo. The complete Python regression gate is now 136
checks (the previous 116 plus these 20):

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-enrollment-integration.sh --python-only
```

<a id="identity-inputs-assemble-a-private-bundle"></a>
### Assemble a private bundle

Replace the example paths below with your **already existing** files. Create the
output's private parent directory first. The tool computes hashes of the selected
configs and holder CA, performs all local checks, then exclusively creates the
bundle. It never overwrites an existing output.

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  python3 scripts/enrollment_provider/identity_inputs.py prepare \
  --initial /absolute/private/initial/config.json \
  --replacement /absolute/private/replacement/config.json \
  --recovery /absolute/private/recovery/config.json \
  --holder-ca /absolute/private/holder-ca.pem \
  --subject-file /absolute/private/subject.txt \
  --output /absolute/private/ep110-identity.json
```

Success reports `status: prepared` and `bundle_sha256`. Record that pin and review
the selected configuration/trust provenance. Computing a hash does not authenticate
a root or establish that files came from a trusted operator. This creates the
existing `ep110-preprovisioned-identity-v1` bundle; no new authority format is added.
Preparation checks token shape and lifetime, but does not verify its signature or
make network requests. A failed/timed-out write can leave an incomplete new output;
inspect it rather than blindly retrying or overwriting it.

The default minimum remaining token lifetime is **120 seconds**, checked both before
and after the operation. `--minimum-validity N` permits a value from 0 to 3600; it
never extends token expiry or changes authority freshness limits. Choose enough
remaining lifetime for the later acceptance run. Zero still rejects expired tokens.

<a id="identity-inputs-local-and-online-checks"></a>
### Local and online checks

Use the reported and reviewed pin in place of `REVIEWED_BUNDLE_SHA256`:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  python3 scripts/enrollment_provider/identity_inputs.py local \
  --identity /absolute/private/ep110-identity.json \
  --identity-sha256 REVIEWED_BUNDLE_SHA256
```

`local_checked` means all three configurations, holder certificate/key pairs,
client certificate chains, token shapes, selected subjects/scopes and expiry margins
passed. It does **not** mean the token signature or current Keycloak state passed.
No network request occurs. Certificate identity is compared using DER fingerprints,
so alternate PEM whitespace cannot disguise a duplicated holder.

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  python3 scripts/enrollment_provider/identity_inputs.py online \
  --identity /absolute/private/ep110-identity.json \
  --identity-sha256 REVIEWED_BUNDLE_SHA256
```

`online_checked` additionally means each selected token passed the existing KC110
signature and certificate-bound introspection checks during this run. The tool uses
only the existing realm's signing-key and introspection endpoints, with exact token,
subject, holder and scope correlation. It stops on the first rejection and never
refreshes or replaces a token. All three local checks finish before any network I/O.
Inputs are rechecked after each online observation and before success.

The report is diagnostic, not an admission certificate, reusable observation or
claim that all three tokens remain active afterward. It is never consumed as an
Anka grant. The actual acceptance run revalidates identity and local authority.

<a id="identity-inputs-redacted-failures"></a>
### Redacted failures

Output contains only fixed stage/role labels and results; it omits subjects,
issuers, paths, tokens, keys, introspection secrets and exception text. A `rejected`
result exits nonzero. Inspect the indicated files locally without sharing secrets.

| Stage | Check locally |
|---|---|
| `input_selection` / `bundle` | Bundle pin/schema, selected private files and holder CA pin. |
| `configuration` | Config pin/schema/permissions and common issuer/client/audience/server CA. |
| `holder_key_and_chain` | Matching key, distinct holder, certificate validity/client usage and correct holder CA. |
| `token_shape_scope_and_lifetime` | Exact token bytes, selected person/holder/scope and remaining lifetime. |
| `signature_and_introspection` | Current token/signing key, ordinary introspection credential, HTTPS trust and service reachability. |
| `final_input_and_lifetime_check` | Files changed during the check, clock rollback, or lifetime ran out. |
| `exclusive_bundle_write` | Output already exists or its parent cannot safely be written. |
| `supervisor` | Worker deadline, invalid reply, excessive output or startup failure. |

Every run has a 75-second outer process-group deadline, bounded output and exact
request-nonce correlation. The worker additionally checks monotonic/wall-clock
progress, existing KC110 network limits, and input replacement. Temporary OpenSSL
copies are private. Timeout kills the worker process group, including descendants.

<a id="identity-inputs-proceed-to-the-existing-acceptance-gate"></a>
### Proceed to the existing acceptance gate

Once the inputs pass, run the existing gate with a new disposable run directory:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-enrollment-integration.sh --real \
  --identity /absolute/private/ep110-identity.json \
  --identity-sha256 REVIEWED_BUNDLE_SHA256 \
  --run target/ep110-integration-01 \
  --binary target/release/anka
```

This separate command starts only its disposable Anka provider and runs the 14
acceptance cases. It does not administer Keycloak. Real Keycloak acceptance remains
pending until this gate succeeds on your selected deployment. This developer
three-holder harness is distinct from the merged normal setup/boot workflow.
SU116/HB117 now connects publication and one-use boot admission, with real composed
enrollment/boot/restart/revocation acceptance passed. Stronger independent rollback
protection remains open; broader guest compiler work follows this accepted boot gate.

<a id="identity-inputs-macos-temporary-directory-fixture-repair"></a>
### macOS temporary-directory fixture repair

The initial laptop input gate failed nine cases at `initial/configuration`, before
network I/O. The shared test fixture wrote aliased temporary paths (for example,
macOS `/var/...`) into configurations, while the input checker correctly requires
canonical paths (`/private/var/...`). The same failure was reproduced in delivery
using a symlinked `TMPDIR`.

The repair canonicalizes only the generated test fixture root. Caller-supplied
inputs still face the original canonical-path, permissions, key and identity checks.
A new regression launches fresh processes under a symlinked temporary directory
and exercises local checking, online fixture verification and bundle preparation.
The input gate now has 20 top-level tests; the full Python gate has 136. Delivery
verification used the aliased temporary directory. The developer subsequently
confirmed all 20 input checks passed on macOS in 15.305 seconds. No Rust source, runtime checker, Kleis contract, Keycloak realm or
credential is changed by this fixture repair.

## SU112 predecessor to exact enrollment publication

This historical SU112 slice predates the merged SU116 publication path.
The [live setup contract](SETUP.md#setup-enrollment-contract) specifies initial
machine credential issuance under separate local permission. Its private handoff
constructs proposed IE110 data only; it does not construct an IE110 approval, EP110
authority, journal commitment or current independent checkpoint. The final credential
bytes and bundle are bound after issuer completion, and the complete resulting
intent still needs the existing current-person/custody/local-authority and provider
checks. Certificate issuance and record publication are separate durable effects;
a failure between them leaves an orphan requiring issuer-specific reconciliation,
not automatic reissuance or inferred enrollment. The EP110 three-holder real gate
and independent deployment remain pending. The laptop formal gate passed. A hosted reference certificate-candidate
continuation was implemented at that checkpoint, before final IE110 intent
construction and EP110 publication were connected. The focused laptop runtime gates passed and the
implementation is merged; [accepted evidence](docs/ACCEPTANCE.md#su112-laptop-acceptance).
All nine [real SU112 existing-Keycloak/issuer cases](docs/ACCEPTANCE.md#su112-real-acceptance)
subsequently passed. SU116 now connects the exact candidate and required
holder-bound access evidence to IE110 authorization and EP110 publication; real
composed enrollment/boot/restart/revocation acceptance has now passed. This does not complete
the separate EP110 three-holder acceptance or independent-retention requirements.

<a id="current-setup-enrollment-boundary"></a>
## Current hosted boot integration

SU115–HB117 and the existing-instance operator workflow are merged. Authenticated
provider checkpoints and exact intent journaling now feed live enrollment publication;
the public boot command uses current machine permission and a retained one-use attempt.
Receipts, diagnostic reports and saved owner frames are not reusable authority.

The reviewed connection and real enrollment/public boot/restart/revocation
acceptance have passed. The accepted installation was left with boot permission
revoked. Preserve its identities, consumed attempts and reports; use
[post-acceptance operation](SETUP.md#hosted-boot-accepted) for a later authorized
boot, rather than repeating initial enrollment. See
[central evidence](docs/ACCEPTANCE.md#hb117-live-accepted). Normal boot opens no browser,
creates no Keycloak objects and invokes no compiler. Linux and macOS are the hosted
targets; native/FPGA trust suppliers and whole-provider rollback resistance remain
separate work. Preserve uncertain, consumed and revoked state.
