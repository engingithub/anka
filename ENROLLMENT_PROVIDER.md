# EP110 enrollment authority and independent record-provider contract

Status: the formal contract passed the developer laptop's local Kleis gate
(125 positive witnesses and 125/125 explicit hostile disproofs) and is merged by
user confirmation. The hosted reference service, durable store, mTLS client and
supervised trusted observation adapter are now implemented. Delivery verification
passed 104 Python checks; laptop runtime confirmation is pending. The public
`installation-enrollment` command remains `not_enrolled`; production supplier
registration and boot/live admission remain disabled. See the
[hosted runtime runbook](scripts/enrollment_provider/README.md).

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

Next build the deployed Keycloak/EP110/IE110 acceptance harness, exercise all four
operations against independently retained state, and integrate the supervised Rust
supplier boundary before production publication. The checklist below is the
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
