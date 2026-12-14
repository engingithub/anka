# IE110 installation enrollment contract

## Current integration status (2026-12-05)

The live setup owner now completes only after exact external provider publication and private confirmation. Offline status/receipts remain non-authoritative; uncertain publication does not automatically resume. Boot authorization is a separate current machine operation.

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

Historical IE110 acceptance: the formal contract accepted on the developer laptop (258/258) and
merged in [PR #48](https://github.com/engingithub/anka/pull/48), 2026-11-30.
The bounded hosted owner and candidate-observation adapter passed the developer
laptop's focused Python/Rust/compiled-CLI gate and full release library suite:
**2,128 passed, 0 failed, 22 ignored in 270.84s**. The hosted implementation is now merged to `main` by user confirmation (2026-12-01).
The low-level `installation-enrollment` command remains an inspection adapter and
cannot enroll a machine. The user-facing `anka setup handoff` path now connects
live identity, local permission and exact provider publication; `anka boot` is a
separate current machine operation. Their merged implementation passed regression
gates, and real composed enrollment/boot/restart/revocation acceptance has now passed. See [the current workflow](SETUP.md#hosted-boot-runbook).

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

## Formal contract validation

The supplied Linux AMD64 Kleis 1.0.0 binary and matching standard library passed
**258 positive witnesses and 258/258 explicitly disproved hostile assertions**
on 2026-11-30. The binary SHA-256 was
`1c4af4ced450f5df7a71e43d5d1bba707a40680def583e05250e7eadf74bef0a`.
All nine new IE110 gate-runner checks and nine existing BR110 runner regression
checks passed. The full earlier formal sweep was not rerun. These results validate
the stated abstract contracts and runner behavior; they do not provide a concrete
cryptographic, persistence or antirollback implementation. No Rust was compiled
or tested in that formal delivery. The developer subsequently reproduced all
258 positive and 258 explicit hostile disproofs through Podman; PR #48 is merged.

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

## Next provider implementation and acceptance

The bounded hosted owner and candidate-observation adapter are implemented and
laptop-accepted and merged. The [EP110 provider contract](ENROLLMENT_PROVIDER.md)
is laptop-accepted and merged. Its hosted reference service/client implements the
local TLS/durable-store/fencing refinement. Supervised lab integration passed eight
Rust and four compiled CLI checks; independent deployment and production supplier
registration remain pending.
Keep the production publication path unavailable until
authenticated root selection, local entitlement verification, candidate custody
and the independently retained record/CAS/reconciliation provider actually exist.
Use test-private providers for refinement tests, never a public fake-enrolled
mode. The initial CLI can report missing suppliers without enrolling anything.

The accepted hosted gate exercises actual private files, strict bounded framing,
wrong/symlinked/public credentials, local RSA/mTLS identity observations and required
provider-gap denial. The private reference owner tests cover operation shapes,
concurrent CAS and fault boundaries in memory. Concrete provider acceptance must
still exercise authenticated enrollment, rotation, lost-key recovery, revocation
before commit and crashes before intent persistence, before publication and after
publication before reply. Reopening a local journal alone must never assert current
state. Exercise deployed ordinary-client Keycloak identity separately from local
enrollment authorization. Rust compilation and runtime tests remain on the
developer laptop.

Then complete local boot/workload-policy integration, production artifact/recovery
suppliers, independent one-use boot-attempt consumption and final boot admission.
The enrollment-record provider and boot-attempt provider have different contracts;
neither substitutes for the other. Native bootstrap suppliers and remote TLS
storage remain explicit follow-ups. Broad guest compiler enrichment follows boot
completion, including useful guest file operations under separately scoped grants.


## Hosted implementation and laptop acceptance

`src/anka64/installation_enrollment/` supplies a private non-Clone owner and full
32-byte identifiers/digests, complete record/intent/configuration equality,
nonwrapping process-local owner allocation plus a random session, exact initial
T1-derived permit bindings, explicit current-state checkpoints and durable-intent
bindings. Blocking work is outside transitions. Prepare/submit/publication each
recheck authority and time. Closing retains the intent and original deadline.
The reference CAS updates only the selected record/last intent; it preserves boot,
consumed-attempt and grant markers. Read-only reconciliation takes no mutable store.

The reference provider state and trusted verdict records are private Rust types.
They are not a concrete independent database, disk journal or rollback defense.
Only test fixtures currently construct positive local-authority/current-record
proofs. The public adapter has no route from JSON, a successful worker exit or a
local backup to those types. Owner reference tests cover competing writers and
fault boundaries before journal/publication and after commit before reply; these
are **in-memory transition tests**, not real machine-crash/storage acceptance.
Production crash recovery still needs a concrete independent provider and its
fault-injection tests.

The new command is read-only candidate inspection:

```bash
anka installation-enrollment \
  --candidate /absolute/private/enrollment.json \
  --candidate-sha256 TRUSTED_FULL_SHA256 \
  --python /usr/bin/python3
```

Exit 0 is help only. Exit 1 reports `not_enrolled`; exit 2 rejects arguments or an
unsupported platform. `not_enrolled` means this invocation performed no enrollment;
it is not authoritative proof that an installation was never enrolled. All reports have `published`, `boot_authorized`,
`attempt_consumed` and `live_admission` set to false. Even successful real identity
observations report missing `authenticated_installation_authority`,
`local_enrollment_entitlement` and `independent_record_provider`. These gaps cannot
be replaced by a manifest success flag. No grant, persistent journal, key generation,
root installation, record publication or guest launch is performed.

### Candidate schema and observation boundary

[enrollment.example.json](scripts/boot/enrollment.example.json) is an intentionally
invalid template, not a positive fixture. The candidate JSON and its referenced
BR110 manifest must be private canonical files. Every identifier/digest is a
nonzero lowercase 64-character hex value. `baseline` is null only for initial
enrollment; later operations carry the complete prior record, whose currency is
**not** established by reading that JSON. Operations are `enroll`,
`rotate-credential`, `rotate-trust` and `recover-credential`; combined changes,
unknown fields, booleans in integer fields and unsupported profiles reject.

The referenced BR110 manifest selects the actual runtime, Python, OpenSSL,
credential/configuration files and reviewed host dependency closure. IE110 checks
it with the existing strict BR110 file/owner/mode/digest rules, without permission
relaxation. It requires hosted/online configuration and an observation age no
larger than five seconds. Its revision is the local policy revision; it need not
be the installation-record revision. Its scope is the existing local-policy scope,
not automatically a new transaction ID.

| Candidate field | Hosted observation binding |
| --- | --- |
| `installation` | Exact BR110 manifest installation |
| `bundle` | Full SHA-256 of the referenced BR110 manifest |
| `issuer` | `identity_handle(issuer)` in the embedded enrollment worker; domain-separated SHA-256 over length-prefixed UTF-8 |
| `person` | `identity_handle(issuer, subject)` over the complete selected strings; this observes the external principal and does not prove the T1 person permit |
| `credential` | Full SHA-256 of the holder certificate DER, bound to the exact KC110 identity expectation |
| `trust` | Full hash of the selected CA file |
| `policy` | Full hash of the private deny-only local-policy file |
| `root`, `provider`, `transaction` | Structurally bound selected identifiers; their authority/current-state suppliers remain absent |

The worker checks actual CA/certificate/key parsing and matching, the existing
deny-only local-policy predicate, and ordinary-client RS256/mTLS/correlated active
introspection. It does not use Keycloak administrator APIs. A valid service-account
identity may satisfy this observation but cannot become a person enrollment
permit. The exact selected inputs are remeasured after observations; replacement,
permission changes, substituted holder/person/trust and changed files deny.
Provisioning signatures, authentic enrollment root selection and action-specific
local entitlements remain explicit provider integration work.

Runtime/Python/OS loader and complete dependency provenance remain trusted-launcher
assumptions. This command cannot authenticate its own launcher by comparing a
self-selected digest, freeze privileged host modifications or establish whole-machine
rollback protection. Files are measured relative to the selected trusted closure.
No raw token, key, private path or child exception is emitted in public reports.

### Bounds and process supervision

The Rust binary embeds IE110, BR110 and KC110 worker source; no mutable checkout
helper is imported. Two worker invocations maximum are charged before spawn.
Initial structural validation is capped at ten seconds and included in the
original selected lifetime (at most 300 seconds). The observation worker is capped
by both that original deadline and five-second-or-shorter selected observation
age. The owner reserves work before external observation and closes on missing
production evidence; no reconnect/retry refills it. Whole-second owner samples are
supplemented by exact `Instant` deadlines in the supervisor.

The private protocol echoes the entire request and has a fixed 840-byte payload;
real EOF, successful exit and exact length are mandatory. Requests are capped at
10,000 bytes and replies at 65,536. Both candidate and BR110 manifest are capped at
16 KiB. Existing BR110 inventory limits apply: at most 64 files, 64 MiB per file,
128 MiB total per pass, two passes per worker, at most four passes overall. Candidate
record size is separately checked against the retained owner's configured bound.

IE110 shares BR110's process-group supervisor and cooperative SIGINT/SIGTERM
handling; only visibility was widened inside `anka64`. Existing BR110 behavior is
unchanged and its tests remain in the laptop gate. Child output is bounded, the
environment is cleared, and cancellation/timeouts kill and reap the worker group.
SIGKILL or host loss cannot execute cleanup; this read-only adapter leaves no
persistent enrollment mutation or authority to restore.

### Run on the developer laptop

Use the same system-Python selection that passed BR110; do not relax permissions
on a group-writable interpreter:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-installation-enrollment.sh

cargo test --release --locked --lib -- --test-threads=1
```

The focused script runs 17 new Python checks, 20 BR110 Python regressions and both
nine-test formal-runner suites, requires exactly 28 IE110 Rust tests, runs the
BR110 Rust regressions, builds the CLI, then runs six IE110 and five BR110 compiled
CLI acceptance cases. The IE110 compiled cases include actual Rust → embedded
Python → private files and local real RSA/mTLS identity → required provider-gap
denial, plus exact pin rejection, public-verdict argument rejection, help and
cooperative cancellation. The TLS fixture is local; this is not fresh acceptance
against deployed Podman Keycloak.

For Python-only checks, without invoking Rust or an Anka binary:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-installation-enrollment.sh --python-only
```

### Accepted laptop evidence (2026-11-30)

The supplied terminal logs confirm the complete focused gate and full release
library suite passed after the macOS fixture repair below.

| Check | Observed result |
|---|---|
| IE110 Python file/identity checks | 17 passed |
| BR110 Python worker regressions | 20 passed |
| IE110 and BR110 formal-runner regressions | 9 + 9 passed; 55 Python checks in total |
| IE110 focused Rust tests | 28 passed, 0 failed in 0.37s |
| BR110 focused Rust regressions | 20 passed, 0 failed in 0.77s |
| IE110 compiled CLI acceptance | All 6 cases passed, including local RSA/mTLS identity with required provider-gap denial |
| BR110 compiled CLI regressions | All 5 cases passed |
| Full release library suite | **2,128 passed, 0 failed, 22 ignored in 270.84s** |
| Formal contract, previously accepted and merged in PR #48 | 258 positive witnesses and 258/258 explicit hostile disproofs; unchanged by this hosted slice |

Evidence sources: `test-output-anka110_installation_enrollment.txt.zip` and
`test-output-anka110_full_test.txt.zip`. The focused Rust cases overlap the full
suite; do not add them to its total. The 22 ignored tests were not executed by
the full-suite command. Compiler warnings remain in the supplied logs; these are
successful builds and tests, not warning-free builds.

These runs establish the bounded owner and hosted inspection/denial behavior.
The identity fixture uses local RSA/mTLS; it is not a new deployed Podman Keycloak
acceptance run. In-memory CAS/fault tests do not establish independent durable
publication, whole-machine crash recovery or rollback resistance. Suite elapsed
time is correctness-run metadata, not a profiling baseline, boot latency or speedup.
The implementation is laptop-accepted and subsequently merged to `main` by user
confirmation (2026-12-01). No Rust compilation or tests were run for this documentation update.

**Following task:** the [EP110 formal contract](ENROLLMENT_PROVIDER.md) is now
laptop-accepted and merged, and its hosted reference service/client has 104 passing
delivery Python checks. Next validate deployed Keycloak/provider/IE110 composition
and independent retention, then integrate the supervised Rust supplier before
production publication. A restored local journal is never the provider. Boot-attempt consumption and final boot
admission remain later, separate gates; compiler enrichment follows boot completion.


### macOS path-alias fixture repair

The first laptop hosted gate passed 16 of the 17 IE110 Python cases, then the
mismatched-key test errored before the actual keypair probe. The fixture compared
an unresolved key path from its configuration with canonical inventory paths.
On macOS, directory aliases such as `/var` and `/private/var` can make those
strings different. It changed the key bytes without updating the inventory hash;
initial validation correctly refused the inconsistent snapshot and returned a
zero binding. Attempting the next private request with that binding caused the
reported `candidate_rejected` error.

The fixture now resolves the selected key path, requires exactly one matching
inventory entry, updates its hash, and explicitly requires a successful nonzero
snapshot before testing the mismatched keypair. It exercises both the ordinary
configuration path and a directory-symlink alias, restoring the original key in
`finally`. The keypair denial must occur before any introspection request.

The original stale-hash/zero-binding behavior was reproduced using an explicit
directory alias. All 55 Python checks then passed with the repair, including both
path variants inside the existing test. No production validator, file policy,
protocol, Rust source or Kleis contract changed. The subsequent laptop run passed
all 17 IE110 Python cases, the rest of the focused gate including Rust and compiled
CLI acceptance, and the full release library suite recorded above. The earlier
failed run is superseded by that acceptance; no rerun is required solely for this
documentation update.

## EP110 hosted reference refinement

The [provider runbook](scripts/enrollment_provider/README.md) now documents the
implemented service, mTLS roles, durable current-authority/CAS/outcome transaction,
immutable client journal and supervised trusted observation adapter. Its 104-check
Python gate passed both in delivery and on the laptop; the hosted provider is
accepted and merged. The public
Rust IE110 command remains deliberately `not_enrolled`. Local real identity/file
fixtures and process-crash tests do not establish independent deployment or fresh
real Keycloak acceptance. The 2128/0/22 library result above remains historical;
no new Rust compilation/tests or performance claim belongs to this slice.

## Supervised provider composition

The EP110 reference provider is now laptop-accepted (104 Python checks) and merged.
[EP110 supervised integration](ENROLLMENT_PROVIDER.md#supervised-integration) describes its acceptance-only
Rust supervisor and existing-identity runner. Delivery passed 116 Python checks;
the laptop passed eight Rust tests and four compiled CLI checks. The separate
EP110 three-holder Keycloak acceptance remains pending; the normal SU116/HB117
workflow subsequently passed real enrollment and boot. The public production
`installation-enrollment` command still reports `not_enrolled`.

Neither this command nor the acceptance runner provisions or administers Keycloak.
Use externally configured realms and ordinary-client identities. Person enrollment
rights come from Anka's separate local authority. Independent provider retention,
production registration and boot-attempt consumption remain distinct obligations.

## Existing-identity input workflow

The developer laptop passed all eight EP110 supervisor Rust tests and all four
compiled CLI checks, and built the release binary. No new full Rust-suite result
is claimed. The [existing-identity input workflow](ENROLLMENT_PROVIDER.md#identity-inputs) adds
private bundle preparation, local file/key/chain/token checks, and optional bounded
ordinary-client signature/introspection checks. Its 20 new Python tests and 116
regressions pass (136 total). This follow-up changes no Rust or formal authority
contract and runs no Rust compilation/tests in delivery.

No Keycloak realm, client, user, key or token is created or changed. Configuration
and identity provisioning remain external; a successful diagnostic never supplies
an enrollment grant, production registration or boot permission. The next acceptance
action is to supply the three existing recognized-person/holder configurations and
run the existing real gate. The separate EP110 three-holder Keycloak acceptance, independent provider
deployment and rollback/epoch recovery remain pending. SU116/HB117 subsequently
passed normal enrollment, boot-attempt consumption and final admission; broader
guest compiler work follows that accepted hosted gate.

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
