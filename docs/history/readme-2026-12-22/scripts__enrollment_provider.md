> **Historical snapshot (2026-12-22).** Former `scripts/enrollment_provider/README.md`. This preserves the pre-refresh explanation and checkpoint history; status claims and commands may be superseded. Relative Markdown links have been rebased. See the [live README](../../../scripts/enrollment_provider/README.md) and [acceptance records](../../ACCEPTANCE.md) for current guidance.

# EP110 hosted reference enrollment provider

## Reviewed runtime migration (RM118)

Two reviewed runtime migrations have completed without replacing enrollment.
The first provider restart fenced serial 1; the second migration retained the
consumed serial 2 failure. The successor passed real boot/restart/revocation
acceptance. Its grant is now deliberately revoked. The provider may be stopped
with Ctrl+C; restarting it does not reauthorize boot. See
[post-acceptance operation](../../../SETUP.md#hosted-boot-accepted).

`boot-migrate` is an explicit operator mTLS action, separate from machine boot. It
compares the exact predecessor lane/version/serial/count, keeps record/images
unchanged, rejects pending/revoked predecessors, appends the old lane to
`runtime_history`, and commits a fresh finite successor grant. It preserves global
spent work and consumed counters. Ordinary `boot-grant` cannot change an existing
runtime. The history is bounded to 16 entries and never pruned; do not reopen a
migrated database with provider code that lacks this schema. No whole-host rollback
protection or identity/issuer rotation is implied.

`runtime_policy.py` validates the full-width binding shared with the embedded boot
worker. The server still derives roles from actual TLS peers, not request fields.
The new gate is `bash scripts/check-anka110-runtime-migration.sh --python-only`.

## Current integration status (2026-12-05)

live_authority.py validates exact setup publication; boot_authority.py retains scoped boot grants and one-use attempts. The normal server carries these actions over authenticated TLS. test_boot_authority.py exercises persistence, fencing, full identities, expiry, revocation and budgets.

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

This implements the [accepted EP110 contract](../../../ENROLLMENT_PROVIDER.md) as a
separate Python service, authenticated client and trusted observation adapter.
The formal pair passed on the developer laptop (125 positive, 125/125 hostile
assertions explicitly disproved) and is merged. The provider runtime passed all 104 Python checks on the laptop and is merged
by user confirmation. The subsequent integration slice is described below. It does **not** register an Anka production supplier or enable
`anka installation-enrollment`, boot admission or live execution.

## Run the local gate

From the Anka repository root:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-enrollment-provider.sh
```

The gate needs Python 3.9+, its SQLite/SSL modules, OpenSSL, a POSIX filesystem and
local loopback sockets. It runs **104 Python checks**: 36 provider checks, 13 EP110
runner checks and the 55 existing IE110/BR110 Python regressions. It never runs
Cargo, Rust binaries, Podman or a deployed Keycloak instance. All test certificates,
keys, databases and journals are generated in private temporary directories.

The provider checks use real TLS, RSA, files, SQLite transactions, process crashes
and isolated identity workers. They exercise initial enrollment through the actual
IE110/KC110 observation path. The other three operations exercise durable provider
transitions; full deployed rotation/recovery and separately retained storage remain
acceptance work. These tests do not simulate a power cut, prove hardware flush
behavior, establish independent retention, or rerun LK110's real Keycloak witness.
The full 104-check gate passed in delivery and subsequently on the developer laptop;
the hosted provider and macOS repair are merged.

The unchanged formal gate can still be run using the laptop's local Kleis:

```bash
python3 scripts/check-anka109-gates.py \
  --kleis "$HOME/.cargo/bin/kleis" \
  --kleis-root "$HOME/git/cee/kleis" \
  --only-enrollment-provider --timeout 1800
```

## Trust and process boundaries

| Component | Responsibility |
|---|---|
| `server.py` | Authenticate mTLS callers, verify complete selection and request binding, serialize requests and bound connection work. |
| `store.py` | Current local authority, durable reservation, baseline CAS, record/outcome commit, revocation and recovery fencing in one SQLite lane. |
| `client.py` | Pin the connected server, retain a finite owner, persist immutable local intent before network reservation and reject uncertain/replayed replies. |
| `verifier.py` | Supervise real IE110/BR110/KC110 observations before reserve and commit; submit bound evidence using a separate trusted verifier identity. |
| `common.py` | Strict types, canonical bounded encoding, full-width digests, framing, private files and exclusive deadlines. |

There is one installation per service/database. A fleet needs a separately designed
bounded registry. This slice has no replication, offline authority or migration.

The service configuration selects separate certificate SHA-256 fingerprints for:

- The current installation root administrator: may issue exact action grants,
  revoke them or fence reservations. This is an Anka authority, not a Keycloak admin.
- The trusted verifier: may submit freshly checked identity/custody/journal evidence.
- The recovery reader: may query this installation under the current authority
  version with a different owner/incarnation and query binding.
- The mutation caller: proves possession of the candidate holder credential by
  mTLS; the trusted adapter checks its fingerprint against the candidate.

Root, verifier and reader roles must use distinct certificates. An ordinary caller
cannot self-issue a grant or submit `observe` evidence. The verifier's private key
must be exclusive to trusted adapter code. A compromised verifier/root/provider is
outside EP110's trust model. No caller-supplied positive JSON report is imported.
`people` is an authenticated local recognized-person/service classification; it is
not inferred from a Keycloak username. Initial enrollment requires a person entry
plus a separate exact local grant. Keycloak remains externally administered and
supplies ordinary-client identity observations only.

Provider/client domain identifiers must differ, but identifiers alone prove no
physical separation. Running both on this laptop is only a development fixture.
The selected service must eventually be deployed outside the installation's
restorable administrative/storage domain before production registration.

## Configuration and initialization

For the same-host SU112 development lab, use the explicit
[local provider preparation workflow](../../../SETUP.md#local-provider-preparation).
It creates an actual canonical EP110 configuration, TLS/role credentials and an
empty database without starting the provider. This removes the need to hand-edit
example placeholders for that lab. It does not supply production deployment or
independent retention. Ordinary setup/boot never runs this operator helper.


`service.example.json` contains deliberately invalid placeholders and no keys.
An authenticated operator must supply full-width lower-case SHA-256 values,
trusted person mappings, root/role certificate pins and a selected nonzero epoch.
The `endpoint` value is SHA-256 of the actual server certificate's DER bytes, in
addition to normal CA and hostname validation. Digests are never shortened.

The trusted launcher must authenticate the whole configuration and its initial
root out of band. Computing a hash of an arbitrary local file does not provide
that trust. Runtime configurations use canonical JSON (sorted keys, compact
separators, ASCII escapes, no trailing newline). For an **already authenticated**
configuration, prepare the canonical encoding with `common.canonical` or equivalent
`json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True)`.

All input paths must be absolute, canonical, regular, single-link files owned by
the launching user with mode 0600 or stricter. The database and journal directories
must be private (0700); symlinks, FIFOs and public credentials are refused. TLS
material is loaded from private frozen copies. The deployment must separately
approve the Python/SQLite/SSL/OpenSSL/helper dependency closure.

For existing instance 02, use the staged connection and
`python3 scripts/setup/hosted_live.py serve-provider` from [the continuation runbook](../../../SETUP.md#existing-02-live-workflow).
It selects the existing database and combined provider-role/machine-issuer trust
bundle. Do not run `init` against that instance.

The following manual example is for a new operator-provisioned service; replace
the paths and authenticated pin. It does not generate or obtain trust credentials:

```bash
python3 scripts/enrollment_provider/server.py init \
  --config /absolute/private/provider.json \
  --config-sha256 AUTHENTICATED_CONFIG_SHA256 \
  --database /absolute/private/provider-state/authority.db

python3 scripts/enrollment_provider/server.py serve \
  --config /absolute/private/provider.json \
  --config-sha256 AUTHENTICATED_CONFIG_SHA256 \
  --database /absolute/private/provider-state/authority.db \
  --cert /absolute/private/server.pem \
  --key /absolute/private/server.key \
  --ca /absolute/private/client-ca.pem \
  --listen 127.0.0.1 --port 9543 --connections 4096
```

For the composed SU116/HB117 local lab, `--ca` must trust both the provider CA
(administrator/verifier/reader certificates) and the selected credential issuer CA
(enrolled machine certificate). The provider's server certificate and endpoint pin
remain unchanged. See [the CA wiring table](../../../SETUP.md#prepare-trust-once-then-publish-live-enrollment).
The [Keycloak operator upgrade](../../../KEYCLOAK_DEPLOYMENT.md#local-enrollment-upgrade)
configures only Keycloak's client trust; it does not configure this provider or
create a local Anka grant.

`init` creates exclusively and never overwrites an existing store. `serve` refuses
missing/corrupt stores and changed configuration/epoch. A directory lock prevents
two CLI services from owning the same lane. Startup durably fences pending
reservations as aborted and clears external observations; it never resumes a
write. Committed records, authority/serial high-water marks and consumed work
remain retained. Even an unchanged-byte file replacement is refused while open.
Configuration changes require a separate authenticated migration procedure; no
in-place trust reset or automatic reinitialization is supplied.

## Protocol and trusted client sequence

Transport uses mutual TLS 1.2 or newer with normal certificate/hostname validation
and an exact server certificate pin. Addresses are literal IPs to avoid unbounded
DNS resolution. Each connection carries one 4-byte big-endian length followed by
canonical JSON, at most 65536 bytes. Only that single request is dispatched; the
connection closes after its one reply, and extra request frames are never executed.
The client requires reply EOF and rejects suffixes, truncation, stale nonce,
wrong request hash or selection, and any positive boot/live admission flag.

Each request binds schema 1, complete service selection, a fresh 32-byte nonce,
exclusive Unix-second expiry no more than five seconds away, action and exact body.
The server bounds handshake/frame/reply work to five seconds and 4096 accepted
connections per process; malformed/TLS-failed connections spend that process quota.
The database retains a separate finite mutation-call quota across restarts.
Reads do not change the database; their request/connection deadlines still apply.
These are distinct budgets, not a claim that a restart preserves socket counters.

Authenticated service actions are `grant`, `revoke`, `observe`, `reserve`, `commit`,
`fence` and `query`. The administrator CLI in `client.py` exposes only grant,
revoke, fence and query, using a private canonical request file and the same pinned
configuration/TLS options. It does not expose mutation or observation verdict flags.

Trusted integration uses the Python API:

1. An authenticated administrator issues `grant` over the exact intent, owner
   binding, caller certificate, original expiry, work and expected authority version.
2. Construct `client.Owner(caller_client, intent, binding, next_serial, version,
   journal_path, seconds=30)`. This exclusively writes and syncs the immutable
   intent/selection/serial/version journal and directory before any reservation IO.
3. Call `verifier.run(owner, verifier_client, candidate_path, candidate_sha256,
   runtime_path, grant_until)`. Its isolated worker validates the journal, complete
   IE110 candidate and BR110 inventory, current ordinary-client identity, holder,
   actual keypair/CA and deny-only policy. It repeats observation before commit.
4. The provider rechecks exact grant, current version, observation age/serial,
   baseline, retained reservation, remaining work and original expiry under the
   same transaction lock. Only then may it persist record and committed outcome.
5. Failure closes the owner. Retain the journal for a separate fresh-reader query;
   never reconstruct an owner or automatically resend the original mutation.

The worker has a five-second total supervision deadline including startup,
crypto and network work, capped further by the original owner's remaining time.
Timeout kills the dedicated worker process group and descendants. Environment is
minimal; OpenSSL selection follows the measured BR110 inventory. Raw credentials
and exception text never appear in public reports or the provider database.

A query binds the original intent/owner/serial plus a new reader binding and the
**current** authority version. The pinned reader role is installation-scoped;
each query is freshly authenticated and correlated over TLS. It cannot mutate,
fence, install a record or authorize boot. A pending/missing/replaced outcome is
unknown. Only an exact retained committed outcome proves commitment; only a
retained durable abort fence plus exact baseline proves noncommitment.

## Durable storage and remaining acceptance

SQLite rollback journaling (`DELETE`), `synchronous=EXTRA`, `fullfsync=ON` and one
`BEGIN IMMEDIATE` transaction cover current authority and record/outcome writes.
The single bounded state blob is capped by the 64KiB protocol parser, with an
additional 4096-page SQLite ceiling. Management, observation, reserve/commit and
fencing share the lane. No network or crypto callback runs while its lock is held.

Authority/deadline checks precede the durable write decision; filesystem flushes
can finish after expiry. A late or lost reply is unknown to the owner and requires
reconciliation, even if the transaction committed. Provider OS/storage flush
semantics remain trusted assumptions: Python cannot bound a hung kernel `fsync`
or prove power-loss durability. See the official [SQLite transaction description](https://www.sqlite.org/atomiccommit.html)
and [synchronous settings](https://www.sqlite.org/pragma.html#pragma_synchronous).

The database retains boot/attempt/grant marker fields unchanged at zero. They are
placeholders for noninterference checks, not a boot-attempt ledger or integration
with an existing Anka installation. No accepted enrollment result creates boot
permission. The Rust IE110 diagnostic continues reporting `not_enrolled`.

Next: validate this gate on the laptop, then build the deployed ordinary-client
Keycloak/EP110/IE110 acceptance harness for all four operations and reviewed
independent retention. Include installation rollback against retained remote state,
provider recovery fencing under a new authenticated epoch, and supervised Rust
supplier integration before production publication. Same-epoch provider snapshot
rollback is outside this profile; there is no hidden rollback detector here.
Independent one-use boot-attempt consumption and final boot/read/execute admission
follow. Guest compiler enrichment follows boot completion; native/FPGA suppliers
and remote TLS **artifact storage** are separate work from this enrollment transport.

## macOS crash-fixture repair

The first laptop runtime gate passed the other 34 provider tests, but the two
process-crash tests failed at all six fault boundaries: child status was `-11`
(SIGSEGV), not the intentional exit `73`. The gate therefore stopped before its
later regression suites. These unexpected crashes are failures, not successful
fault injection or evidence of durable recovery. The terminal output alone does
not identify the native stack responsible.

Those fixtures previously used `os.fork()` and then executed Python/SQLite work
inside the child. They now start a fresh isolated Python interpreter via
`subprocess.run`, import SQLite there, and open a new database connection. No
parent Python/SQLite state is reused by the worker. Each child emits the exact
action/boundary marker immediately before its intentional `os._exit(73)`; both
that marker and exit status are required. Reaching the end without hitting the
requested boundary returns `74` and fails the test. The parent always reopens the
store and recovers a hot journal before the next case, including on worker failure.
The crash fixture's explicit transaction/recovery clock is kept consistent so
interpreter startup latency cannot accidentally turn this into an expiry test;
separate deadline/clock-rollback checks are unchanged.

All six crash points and their commit/noncommit/unknown assertions remain active.
No production provider code, permissions, TLS checks, Kleis theory or Rust source
changed. The repaired 104-check gate passed in the Linux delivery environment;
The developer subsequently confirmed all 104 checks passed on macOS, including
both repaired crash tests, and merged the implementation. No Rust build or Kleis rerun is required for
this test-only portability repair.

## Supervised integration with preprovisioned Keycloak identities

[EP110 supervised integration](../../../ENROLLMENT_PROVIDER.md#supervised-integration) documents the next slice:
`anka enrollment-provider-lab`, embedded source supervision, read-only recovery and
an existing-identity acceptance runner. The new Python gate passes 116 checks in
delivery. The laptop subsequently passed eight Rust tests and four compiled CLI
cases. The separate EP110 three-holder existing-Keycloak run remains pending. Rust was not run in delivery.

Neither boot nor this runner creates a Keycloak realm, user, client or key, reads
an administrator credential, or calls a Keycloak admin API. Use the externally
prepared [identity bundle template](../../../scripts/enrollment_provider/identity.example.json) with ordinary-client
credentials. Keycloak administration stays outside Anka64. The provider's local
administrative role governs only Anka enrollment entitlements.

The existing standalone provider gate remains 104 checks. The new integration gate
has explicit `--python-only`, `--input-checks`, `--rust` and `--real` modes. Same-host acceptance always
reports `independent_retention: false`; production enrollment and boot admission
remain disabled.

## Prepare and check existing identity inputs

Historical component checkpoint: the following acceptance and remaining work
refer to this slice. SU116/HB117 and the operator connection now implement the
public composition; see the current integration section below for the next action.

The developer laptop passed all eight EP110 supervisor Rust tests and all four
compiled CLI checks, and built the release binary. No new full Rust-suite result
is claimed. The [existing-identity input workflow](../../../ENROLLMENT_PROVIDER.md#identity-inputs) adds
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

## User setup versus developer acceptance

Historical component checkpoint: the following acceptance and remaining work
refer to this slice. SU116/HB117 and the operator connection now implement the
public composition; see the current integration section below for the next action.

The first user-facing [setup stage](../../../SETUP.md) now lives in the Anka executable:
`anka setup` prepares one private machine key/CSR and a deny-only draft;
`anka setup status` checks it without mutation. It does not complete enrollment.
The three-identity acceptance runner remains developer tooling and is not the way
other users will install or boot Anka64. [SU111](../../../KEYCLOAK_DEPLOYMENT.md)
now implements root-installed hosted deployment selection and browser/PKCE login.
It discards tokens and supplies no enrollment authority. SU112 subsequently accepted credential issuance;
production registration remains separate work. Setup and boot never administer Keycloak.

The subsequent [SU111 positive real browser login](../../ACCEPTANCE.md#su111-real-login)
passed on the developer laptop. This hosted setup evidence adds no guest authority
and does not complete EP110 production enrollment or whole-machine boot.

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


## Current setup/enrollment integration

SU115–HB117 and the existing-instance operator workflow are merged. Authenticated
provider checkpoints and exact intent journaling now feed live enrollment publication;
the public boot command uses current machine permission and a retained one-use attempt.
Receipts, diagnostic reports and saved owner frames are not reusable authority.

Review and explicitly activate the staged connection, then run real enrollment and
public boot/restart/revocation acceptance. Follow [the current runbook](../../../SETUP.md#existing-02-live-workflow)
and [central evidence](../../ACCEPTANCE.md#hosted-live-connection). Normal boot opens no browser,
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

`checkpoint` is a dedicated-reader operation serialized against the provider
store and rolled back without changing database bytes. Full-width `nonce/owner/
incarnation/query` bindings and legacy numeric `session/owner/incarnation/query`
bindings are disjoint grammars. Neither representation is coerced into the other.
