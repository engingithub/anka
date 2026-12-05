# BR110 hosted boot dependency diagnostics

## Current integration status (2026-12-05)

BR110 diagnostics remain useful checks, not boot authority. The public HB117 path is now implemented in src/anka64/hosted_boot and scripts/setup/boot_worker.py, with actual file validation and independent machine-authorized consumption. Use the central runbook for current boot commands.

SU116/HB117 is merged to `main`. Laptop Python, focused Rust, full release library,
release build and compiled CLI checks passed. Real public hosted boot, fresh-process
restart and revocation acceptance remain pending. See [the current runbook](../../SETUP.md#hosted-boot-runbook).
Earlier slice-specific acceptance and limitations below are historical.

The BR110 Kleis contract passed on the developer's laptop through Linux AMD64
Podman: **239 positive witnesses, 239/239 explicit hostile disproofs, nine runner
checks** (2026-11-29). The hosted Rust owner and diagnostic command are now
implemented and laptop-accepted: **20 Python checks, nine runner checks, 20 focused
Rust tests and all five compiled CLI checks passed**. The full library suite passed
**2100/0/22 in 411.82s** at BR110 acceptance. The later IE110 gate below passed all
BR110 regressions and the full suite (2128/0/22 in 270.84s). These results establish
the hosted diagnostic slice, not
production boot readiness or admission. See [acceptance evidence](../../docs/ACCEPTANCE.md#br110).

Run from the Anka repository root:

```bash
# Python file/pipe/crypto/mTLS fixtures + formal-runner behavior; no Rust:
bash scripts/check-anka110-boot-readiness.sh --python-only

# On the developer laptop: includes release Rust tests, binary build and CLI checks:
bash scripts/check-anka110-boot-readiness.sh

# Full library regression, separately:
cargo test --release --locked --lib -- --test-threads=1
```

The focused gate requires exactly 20 distinct BR110 Rust tests, then runs five
compiled command checks. The tests use a temporary local manifest and no live
Keycloak, Podman administration, guest compilation or storage mutation. Test-only
positive owners are private fixtures; the public command has no fake-ready mode.
The existing Kleis pair and default selector are unchanged by this implementation.

## Diagnostic command and trust boundary

```bash
target/release/anka boot-readiness --help

target/release/anka boot-readiness \
  --manifest /absolute/canonical/private/manifest.json \
  --manifest-sha256 TRUSTED_LOWERCASE_SHA256 \
  --python /absolute/path/to/trusted/python3
```

Arguments are ordered as above. Exit 0 is help only. The shipped diagnostic
returns exit 1 and `status: not_ready`; bad arguments or an unsupported host return
exit 2. Stdout is one bounded JSON report using fixed vocabulary and twelve role
names; it contains no paths, issuer/subject strings, token hashes, credentials,
exception text or raw child output. All reports have `live_admission: false`,
`boot_authorized: false`, and `attempt_consumed: false`. An `observed` row records
an observation made during this scan, not a reusable current-authority receipt.
Later roles are `not_checked` after denial; known unimplemented roles are explicitly
`unsupported_supplier` even when the scan stopped before reaching them.

This is an **operator-selected hosted profile**. The launcher, OS/loader and
Python startup must already be trusted. The manifest SHA-256 must arrive through
that trusted installation/launch configuration, independently of the manifest's
untrusted delivery. Computing a checksum beside an arbitrary file does not
authenticate it. Passing the digest is not machine enrollment and does not give
the caller local authority. No claim of secure/measured native boot is made.

The operator reviews the full transitive runtime/helper/crypto configuration and
file closure and approves its exact manifest. The diagnostic measures that supplied
closure; it does not discover missing imports, libraries, OS services or hidden
loader dependencies. A version string or a few file hashes cannot establish the
completeness of the closure. There is no automatic installer, manifest signer,
privileged enrollment service or rollback-resistant trust-anchor store in this slice.
System services such as the clock and entropy remain explicit trusted-host
assumptions. This profile is unsuitable if the host/launcher or selected file
owners are adversarial. Current input checks compare observations before/after
probes; they do not freeze concurrent privileged host mutations.

The Python worker and KC110 verifier source are embedded in the Rust executable
at build time. They are not imported from the mutable checkout at runtime.
`python -I` uses private stdin/stdout, a cleared environment, no shell, bounded
input/output, exact EOF and successful exit. OpenSSL lookup for identity verification
is bound to the measured selected executable directory. No raw output or child
exceptions are forwarded. The supervisor kills the helper process group, including
its OpenSSL descendants, on completion, failure, SIGINT or SIGTERM. Host loss
or SIGKILL cannot run process cleanup; no durable permission/attempt state is
created by this command.

## Manifest schema and current suppliers

`manifest.example.json` is a **nonfunctional template**, not an enrolled profile.
Replace paths, owner IDs and every zero digest from independently reviewed inputs.
Keep the final manifest mode 0600. Paths for measured files must be absolute and
canonical (resolve macOS `/var` and executable symlinks first). No symlink/FIFO is
accepted as a measured file. Every file must match its complete SHA-256, exact
selected UID and stable inode/size/mode/mtime/ctime. Files writable by group/others
are refused. Private files must be root/current-user owned and have no group/other
permissions; KC110 credentials additionally retain its current-user ownership rules.

The exact schema accepts no unknown fields, duplicate JSON keys, flags such as
`ready`/`valid`, arbitrary commands, guest supplier names or platform substitutions.
`installation` and `scope` are full nonzero 32-byte deployment identifiers;
`revision` is a nonzero u64. These are exact handles, not truncated digests.
`files` contains at most 64 entries, each with exactly `id`, `path`, `sha256`,
`uid`, `private`. There are exactly twelve ordered `roles`, each with exactly
`role`, `supplier`, `files`. Every file is referenced; repeated roles, IDs, paths
and references are rejected. Each entry's digest includes the full manifest pin
and canonical role record. The whole inventory commitment therefore also binds
implicit dependencies of built-in validators.

| Role | Supported supplier | Observation and limit |
| --- | --- | --- |
| runtime | `pinned-host-runtime-v1` | Actual current executable path and approved file closure measurements; relies on trusted loader, not attestation of running memory. |
| helpers | `pinned-python-worker-v1` | Actual Python executable and approved closure; worker sources embedded in runtime; bounded parent supervision. |
| crypto | `pinned-openssl-v1` | Measured OpenSSL executable can run; Python SSL is available. Operator approves their dependency closure and algorithm policy. |
| clocks | `host-clock-pair-v1` | Positive wall time, monotonic/nonadjustable clock and nondecreasing samples; trust is supplied by the hosted profile. |
| entropy | `host-entropy-v1` | Trusted host entropy API supplies 32 bytes; not an entropy-quality certification. |
| credentials | `private-file-credentials-v1` | KC110 input custody, parsed CA and actual holder certificate/private-key pairing; not enrollment or hardware key custody. |
| local_policy | `deny-only-local-policy-v1` | Exact local installation/scope/revision and explicit disabled live/boot policy; no grants installed. |
| network_tls | `keycloak-https-v1` | Ordinary-client mTLS discovery; exact issuer, JWKS and introspection endpoint bindings; no admin privileges. |
| external_identity | `keycloak-client-v1` | Existing KC110 real RS256, mTLS, exact token/subject/holder and correlated active introspection verification. |
| artifact_service | `unsupported-v1` | Accepted LT110/LK110 mechanics do not yet register a production readiness supplier. |
| attempt_service | `unsupported-v1` | No independent rollback-resistant attempt supplier; never reserve/consume a lab journal or token. |
| persistent_recovery | `unsupported-v1` | Existing file/restart mechanics do not establish a whole-installation durability/recovery supplier. |

Every role also allows `unavailable-v1`, which denies. In particular, roles 10–12
cannot be changed to a positive implementation by editing the manifest. No supplied
manifest can make the shipped command return full readiness. Native and offline
profiles are rejected rather than mapped to the hosted online profile.

The file IDs `runtime`, `python`, `openssl` bind the actual corresponding paths.
The `local_policy` file must be private JSON with exactly:

```json
{
  "schema": 1,
  "installation": "SAME_64_HEX_DIGITS_AS_MANIFEST",
  "scope": "SAME_64_HEX_DIGITS_AS_MANIFEST",
  "revision": 1,
  "live_admission": false,
  "boot_authorized": false
}
```

`identity` may be `null`, in which case dependent probes deny. To exercise the
ordinary-client path, it must have exactly `config` (a private file ID for the
existing KC110 config), `subject` and `holder_sha256` (full certificate DER digest).
All files referenced by that KC110 configuration must also be measured members
of the manifest. Token, holder-key and introspection-secret entries must be marked
private. The config's issuer/audience/client, CA, credentials and token bytes are
pinned by the manifest. No Keycloak administrative policy inspection is attempted.
Do not place token/key contents in the manifest, reports or Git.

## Bounds and BR110 refinement

The profile uses monotonic **seconds** and wall **UNIX seconds**, with explicit
clock domain selection in the authenticated manifest. Work is 25–4096; original
lifetime is 1–300 seconds; observation age is 1–300 seconds. With identity
configured, age must also be no greater than KC110's maximum (at most five seconds).
Measurements start before external work, and later observations never refresh
an earlier expiry. A slow scan denies; increasing a test runner timeout does not
change these semantic limits.

The owner is non-Clone. Exclusive mutable transitions serialize its lane, and
no external IO or callbacks run inside a transition. Begin reserves work and
records owner/incarnation/sequence/slot/start/exact manifest entry; completion
checks the whole private response. The final diagnostic check consumes the
candidate even on denial. Cancellation, malformed input, stale sequence, clock
rollback, exhaustion and changed inputs close permanently. Process-local owner
IDs cannot wrap and are not durable boot freshness. There is no restore/refill API.
Boot and consumed markers are framed; no effectful authority is returned.

A private transport response echoes the complete original bounded request and
returns fixed-size metadata. It never accepts diagnostic JSON as evidence. The
full snapshot digest covers the manifest and file metadata/measurements. The
worker remeasures the complete selected set before/after each probe, and the next
transition requires the same exact snapshot. Reply size is 16384–65536 bytes in
this concrete profile (a stricter subset of the model's 1–65536 range); requests
are at most 10000 bytes. Manifests are at most 16384 bytes, files at most 64 MiB,
and the selected closure at most 128 MiB per validation pass. Reads stream in
bounded blocks. There are at most 26 supervised helper invocations: initial
manifest validation, twelve prepare/probe pairs, and final current-input validation.
Each worker performs at most two complete validation passes. These separate
finite IO/worker budgets never refill; they supplement the BR110 transition budget.

Initial manifest validation has a ten-second cap. Its time is included in the
original manifest-selected lifetime. Subsequent workers are capped by the original
deadline and the earliest retained/current observation expiry. Timeouts and killed
workers do not refund work. The current implementation intentionally remeasures
rather than caching positive evidence. Measure this cost only after correctness
acceptance; no latency or speedup claim is made here.

## Following work

BR110 is laptop-accepted and merged. The [IE110 formal contract](../../INSTALLATION_ENROLLMENT.md)
now specifies installation enrollment and authenticated trust/credential rotation
and recovery. Its formal gate is laptop-accepted/merged and its bounded hosted
owner/inspection adapter is laptop-accepted and merged. The EP110 reference runtime
now exists; next validate independent deployment and integrate production
authenticated local installation authority, action entitlements and an independent
current-record/CAS/reconciliation provider before real enrollment publication.
Local boot/workload-policy integration remains a separate obligation.
Then supply independent one-use boot-attempt consumption and crash/uncertain-result
reconciliation under an explicit rollback threat model, register production
artifact/recovery suppliers, and integrate final boot/read/execute admission.
Remote TLS storage and native suppliers stay explicit follow-ups. Broad guest
compiler enrichment follows boot completion. Keycloak remains an external identity
provider, administered externally.


## Accepted macOS interpreter selection (2026-11-29)

The first laptop attempt selected a Python executable with mode 0775. Its
nonempty size, exact owner and canonical path passed, but group write permission
correctly caused rejection. The later `Refused: 1` errors were downstream of the
missing initial snapshot, not independent protocol regressions. The system Python
had mode 0755 and passed the same policy; OpenSSL mode 0555 also passed. No installed
permissions were changed and no validator checks were relaxed.

The complete focused gate passed with:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-boot-readiness.sh
```

This selects system tools only for this command. It does not change the shell's
persistent PATH or repair an untrusted production installation. A deployment still
needs an approved complete manifest and trusted interpreter selection. Temporary
`br110-diagnose.py`/`BR110_DIAGNOSTIC_README.md` troubleshooting files are not runtime
dependencies and need not be committed. The shipped profile still reports
`not_ready` because production suppliers are absent. The developer confirmed merge
to `main`.

## IE110 formal enrollment boundary

[IE110](../../INSTALLATION_ENROLLMENT.md) now adds `enrollment.py`, embedded behind
`anka installation-enrollment`. This is candidate inspection, not an installer.
Its formal gate is `--only-installation-enrollment`; the linked runbook includes
native Kleis and existing Podman image commands, neither of which builds Rust.
A pinned manifest and successful diagnostic cannot enroll an installation.
Authenticated initial selection, separate local authority, credential custody and
an independently retained current record/CAS provider are required. Read-only
reconciliation of a lost reply cannot install a restored backup or grant boot
permission. Missing production providers remain explicit gaps.


## IE110 hosted gate

Run `PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" bash scripts/check-anka110-installation-enrollment.sh`
from the repository root on the laptop. `--python-only` runs 55 Python checks without
Cargo. The full gate includes 28 IE110 Rust tests, BR110 regressions, six IE110 and
five BR110 compiled CLI cases. All passed on the developer laptop, including
20 BR110 Rust regressions; the full release library suite passed 2128/0/22 in
270.84s. The accepted Kleis pair is unchanged and PR #48 is merged. The hosted
implementation is now merged by user confirmation. See the
[acceptance evidence](../../INSTALLATION_ENROLLMENT.md#accepted-laptop-evidence-2026-11-30).

The [candidate template](enrollment.example.json) deliberately contains invalid
placeholders. A private candidate references a separately pinned BR110 manifest;
its baseline is proposed data, never independently current evidence. Real identity,
keypair and file observations still yield `not_enrolled` with missing providers.
There is no public success-fixture switch, journal restore or record publication.
See the [schema, limits and remaining providers](../../INSTALLATION_ENROLLMENT.md#hosted-implementation-and-laptop-acceptance).

## EP110 provider reference runtime

The [EP110 formal contract](../../ENROLLMENT_PROVIDER.md) passed the laptop's local
Kleis gate (125/125) and is merged. The new [provider service/client](../enrollment_provider/README.md)
implements local authority, durable record/outcome transactions, immutable intent
journals and supervised reuse of these IE110/BR110/KC110 validators. Its Python-only
gate passed 104 checks both in delivery and on the laptop; the hosted provider
is accepted and merged. It registers no
Rust production supplier: `boot-readiness` remains `not_ready` and
`installation-enrollment` remains `not_enrolled`. Deployed composition and independent
retention are next, before boot-attempt consumption and final admission.

## Existing-Keycloak provider composition

The hosted EP110 provider and crash repair are accepted/merged after 104 laptop
Python checks. The [supervised integration](../../ENROLLMENT_PROVIDER.md#supervised-integration) now has
116 delivery Python checks; eight Rust and four compiled CLI checks subsequently
passed on the laptop. Its real enrollment-identity gate remains pending. This adds
an acceptance-only command, not production boot permission.

Boot never creates a Keycloak realm or uses a Keycloak administrator credential.
The runner likewise takes only preprovisioned ordinary-client identity inputs and
has no Keycloak setup/cleanup actions. Realm/client/trust provisioning remains an
external prerequisite. Independent state/attempt providers and final admission
remain open.

## Existing identity inputs remain external to boot

The laptop passed eight EP110 Rust tests and four compiled CLI checks. The
[input workflow](../../ENROLLMENT_PROVIDER.md#identity-inputs) adds 20 local tests
(136 Python checks total) for private bundle preparation and optional ordinary-client
verification. It never provisions Keycloak or supplies enrollment/boot authority.
Real EP110 enrollment-path Keycloak acceptance and independent provider deployment
remain pending.

## User setup versus developer acceptance

The first user-facing [setup stage](../../SETUP.md) now lives in the Anka executable:
`anka setup` prepares one private machine key/CSR and a deny-only draft;
`anka setup status` checks it without mutation. It does not complete enrollment.
The three-identity acceptance runner remains developer tooling and is not the way
other users will install or boot Anka64. [SU111](../../KEYCLOAK_DEPLOYMENT.md)
now supplies root-installed hosted deployment selection and `anka setup login`
through the system browser with PKCE. It reports `authenticated_not_enrolled`,
discards tokens and grants no authority. Credential issuance and production
registration remain pending. Setup and boot never administer Keycloak.

The subsequent [SU111 positive real browser login](../../docs/ACCEPTANCE.md#su111-real-login)
passed on the developer laptop. This hosted setup evidence adds no guest authority
and does not complete EP110 production enrollment or whole-machine boot.

## SU112 hosted setup continuation

SU112's formal, Python and focused compiled laptop checks passed and the runtime
is merged; [accepted evidence](../../docs/ACCEPTANCE.md#su112-laptop-acceptance).
`anka setup enroll` obtains a private certificate candidate under separate local
permission, while `setup reconcile` makes a fresh read-only outcome query.
Neither command administers Keycloak or grants installation/boot authority.
All nine [real existing-Keycloak/issuer cases](../../docs/ACCEPTANCE.md#su112-real-acceptance)
passed on the laptop after the 125-check Python gate. The completed issuer instance
has issue/read permissions revoked; preserve its state. At that checkpoint the next boundary was authenticated local enrollment approval,
BR110 inventory and EP110 publication. SU116/HB117 now connects those mechanisms;
real composed acceptance is still pending. Keep user/operator instructions in the [setup runbook](../../SETUP.md).


## Current setup/enrollment integration

SU115–HB117 is merged after passing the laptop regression gates. Authenticated
provider checkpoints and exact intent journaling now feed live enrollment publication;
the public boot command uses current machine permission and a retained one-use attempt.
Receipts, diagnostic reports and saved owner frames are not reusable authority.

The remaining immediate gate is the real configured setup-to-enrollment and public
boot/restart/revocation run. Follow [the current runbook](../../SETUP.md#hosted-boot-runbook)
and [central evidence](../../docs/ACCEPTANCE.md#hb117-delivery). Normal boot opens no browser,
creates no Keycloak objects and invokes no compiler. Linux and macOS are the hosted
targets; native/FPGA trust suppliers and whole-provider rollback resistance remain
separate work. Preserve uncertain, consumed and revoked state.

`bash scripts/check-anka110-hosted-boot.sh --python-only` selects 43 checks;
`--rust` selects the focused and full release Rust suites, release build and seven
compiled CLI checks. `--real` selects the actual boot/restart acceptance harness;
include `--exercise-revocation` for the denial case. Use the runbook's complete
arguments and operator prerequisites. The provider-checkpoint gate remains a
prerequisite regression entry point; its passing result alone is not real boot.
