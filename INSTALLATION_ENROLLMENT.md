# IE110 installation enrollment contract

Status: Kleis-first formal slice, 2026-11-30. BR110 is accepted and merged by
developer confirmation. IE110 does not yet supply an installer or production
enrollment service. Boot and live admission remain disabled.

## What is being established

An installation needs an authenticated selection of its trust configuration and
machine credential before readiness can become useful boot evidence. Recognizing
a person through Keycloak does not authorize that person to enroll a machine,
replace trust, rotate a credential or recover an installation. Those operations
require separate, action-specific local authority.

The pair `theories/anka110_installation_enrollment{,_false_witnesses}.kleis`
refines the T1 enrollment boundary. It imports `anka109_enrollment.kleis`, adds no
axioms, and models complete installation records, exact transaction correlation,
bounded owners, durable-intent ordering, atomic publication and read-only outcome
reconciliation. It neither changes Keycloak policy nor requires Keycloak
administrative access.

| Operation | Required baseline and allowed change |
| --- | --- |
| Initial enrollment (1) | Independently authenticated empty installation record; T1 recognized person and separate enrollment permit; provision a complete first record at revision 1 under the selected bootstrap root and issuer |
| Credential rotation (2) | Independently authenticated current record; replace credential and bundle, advance revision exactly once; preserve installation, person, platform, root, issuer, trust and policy |
| Trust rotation (3) | Current record and explicit authorization under its existing root; replace trust and bundle, advance revision once; may replace root, issuer and policy; preserve credential, installation, person and platform |
| Credential recovery (4) | Independently verified current record plus recovery-specific authority and possession/custody of the replacement credential; same field restrictions as credential rotation; an old local backup supplies no current-state evidence |

Credential recovery does not require possession of a lost old machine key. The
possession evidence concerns the proposed replacement key, while current person
identity and separate local recovery authorization remain required. Rotating
trust and credentials together, transferring enrollment to another person,
reinstalling an already enrolled identity as empty, and offline recovery are
outside this contract and deny. A future extension must specify them explicitly.

## Trust and evidence boundary

The bootstrap root and complete configuration must be authenticated by an already
trusted installation mechanism. A manifest cannot authenticate its own root,
and a digest comparison cannot establish who authorized that manifest. Every
owner captures the exact selected configuration; changes close it. The selected
platform is explicit (hosted=1, native=2). A native model fixture does not supply
native crypto, storage, clocks or credential custody.

The T1 initial permit is checked as part of initial approval, including the
person, root, installation, policy epoch, challenge and current wall time. The
T1 root-scoped identity/permit records are semantic evidence, not raw OIDC claims.
The hosted refinement must derive them from independently validated identity and
local installation authority; Keycloak tokens cannot manufacture a local permit.
For subsequent operations, the local entitlement covers the exact operation,
baseline, candidate and transaction authenticated by the approval.

`A109Valid` denotes a trusted validator's result over the complete associated
record. A future public interface must not accept these verdicts from a user,
guest, JSON success flag or private-pipe exit status. The approval binds every
intent field, current root, person, owner/incarnation/query and platform. It also
requires current identity, action entitlement, authenticity, replacement-key
possession and custody validation. Candidate validation must cover the whole
approved bundle: trust material/endpoints, issuer, public credential/key binding,
local policy, file permissions and dependency provenance.

The current-state checkpoint comes from the selected independently retained
provider. It authenticates the exact baseline and current observation, including
the empty baseline for first enrollment. A copied local journal, restored disk
image or matching revision number is insufficient. The model assumes this
provider's authenticity, independence and serialization; it does not implement
them or claim protection against compromise of the trusted provider.

All 64-bit identifiers are abstract equality handles for complete immutable
values. They are not shortened digests, raw keys, bearer credentials or a proposed
wire format. A runtime must compare complete canonical values/full digests with
the appropriate provenance, reject ambiguous encodings and prevent identifier
reuse within its authority domain. Secrets do not belong in diagnostic reports.

## Publication and failure behavior

1. **Prepare:** validate the complete candidate and current authorization under a
   bounded owner, then retain private staging. No selected record changes.
2. **Submit:** revalidate current evidence and require durable-journal evidence
   bound to the exact intent and owner before entering the pending phase.
3. **Publish:** at the provider's atomic linearization point, recheck current local
   authority, deadline, evidence and exact expected record. Compare-and-swap
   selects the complete candidate once and records the complete intent. A
   competing change or reused transaction cannot overwrite the winner.
4. **Close/reconcile:** fence a failed or uncertain owner while retaining its
   exact intent. A distinct bounded reader can classify a fresh authenticated
   outcome as exact committed, proved uncommitted, or unknown. It cannot install
   the reported snapshot, resubmit the mutation, refill the original owner or
   grant boot authority. Unknown, stale, contradictory or unavailable evidence
   leaves the outcome quarantined.

An exact committed outcome requires both the complete candidate and matching
last intent. Proved uncommitted requires the exact baseline and authenticated
absence of that transaction. A later record is deliberately inconclusive in this
bounded model; historical outcome lookup is a separate extension. An unsuccessful
publication result is not permission to assume the remote mutation never happened
when transport completion is unknown. Loss of a reply after commitment does not
undo the commitment. A retry must reconcile before any separately authorized new
operation; no automatic retry is modeled.

The abstract provider must make expected-record comparison, current local
authorization and publication one serialized decision. Blocking network, crypto
and file work happens outside the owner lane; exact bound observations are
rechecked on reentry. External identity freshness is bounded observation, not a
claim of instantaneous detection of Keycloak administrator changes.

Owners retain their original absolute deadline, configuration and correlation.
They allow 1–4096 work units, at most 300 monotonic seconds, a configured observation
age of 1–300 seconds and at most 65,536 candidate bytes. Hosted identity refinement
must retain KC110's stricter five-second age. Both clocks have nondecreasing
high-water marks; expiry is exclusive. Every transition spends at most one
remaining unit, including denial, without wrapping or refund. Runtime I/O needs
additional byte/call/process limits; abstract steps do not account for unbounded
work inside a validator. Closed owners never reopen.

Publication preserves existing boot, consumed-attempt and grant markers.
Reconciliation preserves the entire caller's local store even on a successful
classification. Enrollment status is not readiness, live admission, boot
authorization or proof of unused boot attempts.

## Validation in this delivery

The supplied Linux AMD64 Kleis 1.0.0 binary and matching standard library passed
**258 positive witnesses and 258/258 explicitly disproved hostile assertions**
on 2026-11-30. The binary SHA-256 was
`1c4af4ced450f5df7a71e43d5d1bba707a40680def583e05250e7eadf74bef0a`.
All nine new IE110 gate-runner checks and nine existing BR110 runner regression
checks passed. The full earlier formal sweep was not rerun. These results validate
the stated abstract contracts and runner behavior; they do not provide a concrete
cryptographic, persistence or antirollback implementation. No Rust was compiled
or tested. Developer laptop formal confirmation is the next acceptance step.

The cases cover four successful operations, missing/changed record fields,
configuration and owner substitution, T1 identity/permit separation, independent
checkpoint failures, expiry and clock rollback, bounds, revision exhaustion,
durable-intent correlation, rechecks at each phase, competing publication, lost
replies and read-only reconciliation. Eight universal laws cover budget/clock
monotonicity, retained intent/configuration/binding/deadline and exclusive expiry.

## Checks

Run from the Anka repository root; these commands do not compile Rust:

```bash
python3 scripts/test-anka110-installation-enrollment-gate.py

python3 scripts/check-anka109-gates.py \
  --kleis "$HOME/.cargo/bin/kleis" \
  --kleis-root "$HOME/git/cee/kleis" \
  --only-installation-enrollment --timeout 1800
```

The previously built Linux Kleis image can run the same gate without rebuilding:

```bash
podman run --rm --pull=never \
  --platform linux/amd64 --network=none \
  -v "$PWD:/work/anka:ro" \
  localhost/kleis-br110:tested \
  python3 /work/anka/scripts/check-anka109-gates.py \
  --kleis /usr/local/bin/kleis --kleis-root /opt/kleis \
  --only-installation-enrollment --timeout 1800
```

Every positive assertion must pass, and every hostile assertion must be explicitly
disproved by Z3. Unknown, parse/import failures, timeouts, missing disproofs and
unexpected exit status fail the gate. The hostile assertions negate the accepted
cases/laws; the checker requires disproof rather than treating any test failure
as success. Runner unit tests validate routing/output handling using mocked child
results; they are separate from running the real Kleis theories.

## Next implementation and acceptance

After developer acceptance of IE110, implement the bounded hosted enrollment
owner and trusted adapter. Keep the production publication path unavailable until
authenticated root selection, local entitlement verification, candidate custody
and the independently retained record/CAS/reconciliation provider actually exist.
Use test-private providers for refinement tests, never a public fake-enrolled
mode. The initial CLI can report missing suppliers without enrolling anything.

Runtime acceptance must exercise actual private files, strict bounded framing,
wrong/symlinked/public credentials, substituted identity/permit/configuration,
key rotation, lost-key recovery, concurrent CAS, revocation before commit and
crashes before intent persistence, before publication and after publication before
reply. Reopening a local journal alone must never assert current state. Test the
ordinary-client Keycloak identity path independently from local enrollment
authorization. Rust compilation and runtime tests remain on the developer laptop.

Then complete local boot/workload-policy integration, production artifact/recovery
suppliers, independent one-use boot-attempt consumption and final boot admission.
The enrollment-record provider and boot-attempt provider have different contracts;
neither substitutes for the other. Native bootstrap suppliers and remote TLS
storage remain explicit follow-ups. Broad guest compiler enrichment follows boot
completion, including useful guest file operations under separately scoped grants.
