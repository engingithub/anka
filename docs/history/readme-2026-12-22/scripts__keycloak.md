> **Historical snapshot (2026-12-22).** Former `scripts/keycloak/README.md`. This preserves the pre-refresh explanation and checkpoint history; status claims and commands may be superseded. Relative Markdown links have been rebased. See the [live README](../../../scripts/keycloak/README.md) and [acceptance records](../../ACCEPTANCE.md) for current guidance.

# KC110 identity preflight

## Current integration status (2026-12-05)

Keycloak remains an externally administered identity source. Hosted boot does not create realms, users, clients or keys, and it does not repeatedly request a personal login. The separate Anka provider grants and consumes machine boot authority.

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

`anka keycloak-preflight --config FILE` checks a certificate-bound access token
against a separately running Keycloak service. This is a host diagnostic, with
**no live Anka authorization, capability publication, artifact access or boot permission**.
Even successful output says `current_authority: "unknown"`, `live_admission: false`
and `boot_authorized: false`. It is not a saved authority receipt.

The binary dispatches to `preflight.py` in its **build checkout**, using Python
isolated mode and no shell. Keep that checkout and helper available; copying just
the executable to another machine does not install this command. Python 3.9+ and
OpenSSL with RSA/SHA-256 verification support must be on the trusted host PATH.
There are no new Cargo dependencies. Credentials never enter guest memory.

The browser setup lab is distinct from this KC110 lab. Its new
[enrollment upgrade](../../../KEYCLOAK_DEPLOYMENT.md#local-enrollment-upgrade) lives in
`scripts/setup/keycloak_enrollment.py`; it is a Keycloak operator command, never
part of boot or preflight. It configures the holder/resource clients and selected
credential CA in the existing browser realm. It does not reset or upgrade the
separate KC110/LK110 containers. Upgrade apply/status passed on the laptop. Public
enrollment subsequently committed; public boot, fresh-process restart and revoked-run denial subsequently passed.

## Acceptance status

**Historical LK110 checkpoint (2026-11-28): LK110 passed all ten real cases and is merged
to main.** The latest invocation passed 16 driver checks, compiled the release
executable and completed restoration. The repair's Python-only gate passed 80
checks; no new full-suite result is implied by that focused run. Its prior library
checkpoint was 2080/0/22 in 412.20s. The subsequent IE110 hosted acceptance passed
the full suite (2128/0/22 in 270.84s); see [current evidence](../../../INSTALLATION_ENROLLMENT.md#accepted-laptop-evidence-2026-11-30).
That later gate uses local RSA/mTLS fixtures and does not replace or rerun the
[real Keycloak acceptance](../../ACCEPTANCE.md#lk110-laptop-acceptance).
KC110 and AC110 remain diagnostics/test harnesses, not boot admission commands.


**Accepted and merged to main, developer confirmation on 2026-11-23.** KC110 has
201 positive / 201 hostile formal witnesses, all 40 Python checks, a successful
Rust binary build and all 14 real Keycloak acceptance cases passing on the laptop.
The final fixture/helper timings were 4.476s and 0.007s. Resume repaired the import
filename while preserving credentials and database, then the real lab accepted
certificate-bound tokens and exercised all rejection, revocation, rotation,
expiry, outage and server-restart cases listed below.

Evidence: `target/keycloak-preflight-01/acceptance-1795466633415870000.json`.
Keep it and all private state outside Git. A new full Rust suite was not reported
for KC110. No Rust or real Podman run was performed in the delivery environment.
The following commands reproduce acceptance; they are not outstanding blockers.
The CLI remains diagnostic and publishes no live/boot authority. SA110 formal
and Rust gates are accepted (185/185 formal, 33/33 focused Rust). SA110 and AC110
are merged by user confirmation. AC110 passed 15/15 focused Rust and the real Podman
probe; that checkpoint full suite passed 2012 tests, with 0 failures and 20 ignored.
AC110 is an administrative test harness and supplies no runtime authority.

## Run on the laptop

From the Anka repository root, after applying this ZIP overlay:

```bash
bash scripts/check-anka110-keycloak-preflight.sh

# Build on your laptop, as usual; no Rust build was performed for this delivery.
cargo build --bin anka --locked
./target/debug/anka keycloak-preflight --help

# A working Podman machine is required on macOS.
podman info
python3 scripts/keycloak/lab.py start --state target/keycloak-preflight-01
python3 scripts/keycloak/lab.py check \
  --state target/keycloak-preflight-01 --binary target/debug/anka
```

`start` refuses to reuse an existing state directory. It pulls Keycloak **26.8.1**
and PostgreSQL **17**, resolves their local immutable image IDs and repository
digests into `lab.json`, and launches by those IDs. The PostgreSQL patch release
therefore depends on the first pull; its resolved ID is retained for reproduction.
This is a reproducible per-lab image pin, not a claim of a verified upstream image
signature or supply-chain admission. Keep the pinned images and evidence.

The lab creates a private seven-day CA, a localhost TLS server certificate, two
distinct client certificates, random client/admin/database secrets, realm import,
and a private JSON configuration. The server binds **127.0.0.1:8443** only;
PostgreSQL has no published host port. Use `--port 9443` on `start` if 8443 is busy.
The images run in a dedicated network with a named persistent database volume.
The Keycloak container runs as UID 0 inside the rootless developer container so it
can read owner-only bind mounts; this is a local test setup, not production hardening.
The Anka runtime container does not contain a JVM or a Keycloak server.

The realm has a confidential service-account issuing client (`anka-workload`),
RS256 signatures, certificate-bound access tokens, and an explicit
`anka-preflight` audience mapper. `anka-preflight` is the distinct confidential
introspection client/resource audience. Interactive, implicit and direct-password
flows are disabled on these clients. The separate bootstrap admin uses the master
realm only to administer this disposable lab during acceptance.

`check` acquires fresh real tokens and invokes the selected Anka binary for:

- A valid signed certificate-bound access token, with no operation/boot authority.
- Wrong issuer, resource audience, issuing client and holder certificate.
- **Realm not-before** advanced past the token's issue time: exact `inactive`
  denial is required. It restores the previous not-before only in this lab.
- Creating a higher-priority RSA signing provider, accepting its new token, then
  deleting the old RSA providers and requiring `key_selection` denial for the old
  token. Every invocation fetches JWKS anew; no positive key cache is used.
- A real five-second access token before and at its exclusive expiry boundary.
- Stopping Keycloak, requiring a transport denial, then restarting and accepting
  a new token using the existing realm/database.

The lab intentionally changes keys and policy. Run it **only against the lab it
created**, never against a production realm. A failed case stops the sequence and
writes a redacted `acceptance-*.json` with `complete: false`. Full completion writes
`complete: true`, each observed status/reason, and the image IDs. A plain `denied`
is insufficient for the specific revocation/key-withdrawal checks: their expected
reason must match. This records the behavior of realm not-before and key withdrawal;
it does not assert that logout, disabling a client or RFC 7009 revocation behave
the same way. Those actions need their own tests before later adoption.

If a lab action fails, its JSON error now identifies the stage, exit status or
HTTP status, and allowlisted diagnostic clues. It also saves `failure-*.json` in
the state directory when possible. Run `doctor` below to inspect the existing lab.
Raw exception text, command arguments, environment values and log lines remain private. Do not paste environment
files, realm imports, token files, private keys or raw server logs into chat.
`lab.json` gives the container-name prefix and pinned image IDs. Retry `check`
after correcting the cause; it starts by acquiring a fresh token. Certificates
expire after seven days; create a new state directory for a new lab then.

To inspect one result or verify database persistence across removing containers:

```bash
python3 scripts/keycloak/lab.py token --state target/keycloak-preflight-01
./target/debug/anka keycloak-preflight \
  --config target/keycloak-preflight-01/config.json

python3 scripts/keycloak/lab.py stop --state target/keycloak-preflight-01
python3 scripts/keycloak/lab.py resume --state target/keycloak-preflight-01
python3 scripts/keycloak/lab.py check \
  --state target/keycloak-preflight-01 --binary target/debug/anka
```

`resume` is safe after partial startup: it reuses running containers, starts
stopped containers with the pinned image, and creates only missing containers.
It refuses an existing container with a different image or an unsafe state. It
does not delete/recreate containers, regenerate credentials, or reset the database.
Podman lookup errors now stop recovery instead of being treated as absence.

`stop` removes only the two named containers. The database volume, network, local
images and private state remain. `resume` uses the retained image IDs and database;
Keycloak skips import when the realm already exists. Keep all files under `target/`
out of Git and delivery archives. No automatic volume deletion is provided.
The lab administration helper is separate from the bounded preflight: image pulls,
server readiness and acceptance setup take longer than a single verification.

## Recovery for the first laptop run

The uploaded log proves all 26 fixture tests passed and the Rust binary built.
It contains only generic failures for `start` and `check`; it contains no Podman
container status, server logs or failure details. The subsequent Keycloak log identifies the startup cause exactly: the generator
wrote `anka-realm.json` for realm `anka-kc110`, but Keycloak requires
`anka-kc110-realm.json`. The generator is now corrected. `resume` validates and
renames the legacy file, preserving its bytes and permissions, before restarting
the existing container. It refuses conflicting files, invalid realm content or
unsafe file permissions. No credentials or database contents are regenerated.
The subsequent developer run repaired this filename and passed all 14 real
acceptance cases; these recovery instructions remain for reproducing old labs.

Apply the patch in the same build checkout. No Rust source changed, so keep the
already-built `target/debug/anka`. From the repository root:

```bash
bash scripts/check-anka110-keycloak-preflight.sh
python3 scripts/keycloak/lab.py doctor \
  --state target/keycloak-preflight-01

python3 scripts/keycloak/lab.py resume \
  --state target/keycloak-preflight-01 &&
python3 scripts/keycloak/lab.py check \
  --state target/keycloak-preflight-01 --binary target/debug/anka
```

If recovery fails, run `doctor` again and share its JSON plus the new failure
JSON. The report includes fixed reason codes, database/Keycloak state, exit code,
OOM flag, recognized log-error categories and the realm HTTPS probe. Its log
categories are clues, not a diagnosis. It never includes the raw inspect/config
output, log text, tokens, passwords, certificates or environment values. These
new reports are intended to be shareable; the other lab state files remain private.

Do not run `start` again against the existing directory, and do not delete the
state or database volume. If `doctor` reports a missing manifest, preparation did
not finish: preserve that directory and create a new lab directory after fixing
the reported prerequisite. A Podman connection failure requires repairing or
starting the selected Podman machine before retrying; this script does not change
your Podman connection selection or initialize a new machine automatically.

## Input and output contract

The exact configuration fields are generated in `config.json`:

| Field | Initial profile |
| --- | --- |
| `schema`, `profile` | `1`, `keycloak-26.8.1-rs256-mtls-v1` |
| `issuer` | Exact HTTPS realm URL, no query/fragment/userinfo; endpoints derived from it |
| `audience` | Required resource audience, equal to this profile's introspection client |
| `issuing_client` | Exact JWT `azp` and introspection `client_id` |
| `introspection_client` | Confidential resource client used for authenticated introspection |
| `introspection_secret_file`, `token_file` | Exact private file bytes; no trailing newline |
| `ca_file` | Explicit TLS roots; ambient system roots are not added |
| `holder_cert_file`, `holder_key_file` | One PEM holder certificate and matching unencrypted PEM key |
| `timeout_seconds` | Integer 1–20, one original monotonic verification deadline |
| `max_observation_age_seconds` | Integer 1–5, measured from introspection query start |

File paths are relative to the config directory or absolute. All inputs must be
bounded regular files owned by the invoking user. Config/token/key/secret files
must have no group/other permissions; public certificate/root files must not be
group/world writable. Final-component symlinks are rejected. Trusted parent
directories, helper/Python/OpenSSL executables, host clocks and OS are assumptions.
File identity, size, timestamps and SHA-256 snapshots are rechecked before success.
This detects replacement during verification; it is not a transaction against a
malicious host, and no output may be replayed as current authority.

Only compact, canonical base64url JWS with exactly `alg=RS256`, `typ=JWT` and `kid`
in its header is accepted. The signed payload must have `typ=Bearer`, exact issuer,
required audience, exact issuing client, a nonempty subject, integer `iat`/`exp`,
optional integer `nbf`, and exactly one `cnf.x5t#S256` matching the local certificate.
There is no expiry grace. ID/refresh/offline/plain bearer and other header profiles
are rejected. JSON duplicates, nonfinite numbers, excessive nesting, ambiguous or
weak/wrong-use RSA keys and mismatched signatures fail closed.

The configured CA authenticates the two HTTPS requests (JWKS and introspection),
and the helper presents its holder certificate/key. OpenSSL verifies RS256 against
one unambiguous eligible JWKS key. Introspection must be authenticated, active and
correlated with the exact posted token: issuer/subject/times/audience/client/holder
must agree, and all shared claims must agree without bool/integer coercion.
Successful TLS and matching `cnf` support this **local diagnostic**; they do not
prove holder possession on an Anka request channel or provide the future full-scope
Anka holder statement, principal mapping, grant or current-authority fence.

| Bound | Value |
| --- | --- |
| Token/config/each JSON response | 16 KiB |
| JSON nesting / JWKS count | 16 levels / 16 keys |
| RSA modulus | 2048–4096 bits, odd exponent 3…2³²−1 |
| Other input files / introspection secret | 64 KiB / 4 KiB |
| Entire HTTP response stream, including framing/trailers | 128 KiB plus fixed library buffering |
| Accepted response headers | 16 KiB aggregate; stdlib also bounds individual lines/count |
| Worker work units | 8; failures do not refund; no retries, discovery or caches |
| Socket/OpenSSL wait | At most 3 seconds and remaining operation deadline |
| Parent supervisor | 30 seconds, terminates worker process group including OpenSSL |

The public command always runs through the supervisor, which bounds DNS stalls
as well as network/crypto work; no CLI flag bypasses it. Each invocation
is a fresh diagnostic; it does not implement retry budgets for live operations.
No redirects, proxies, compressed responses or token-supplied endpoint/key URLs are
followed. Chunked responses are supported within the total wire cap. Observed wall
or monotonic clock rollback rejects the run; there is no cross-process trusted clock
or rollback-resistant persistent state in this CLI.

Exit `0` means diagnostic `preflight_valid`; `1` means verification denied;
`2` means CLI/startup usage failure. Output is one JSON result, with fixed sanitized
denial codes. Success includes issuer, subject, token SHA-256, certificate thumbprint,
expiry and observation age—identity metadata that should still be treated as private.
Tokens, secrets and private keys are never printed. A result file is never an Anka
authority credential, regardless of exit status or later edits to its JSON.

## Checks and remaining work

The original 26 checks cover real RSA/mTLS, malformed token/header/JSON, expiry and
clock rollback, key substitution/rotation/withdrawal, inactive and mismatched
introspection, missing claims, exact typing, CA/key mismatch, response bounds,
chunked trailers, input changes/permissions/symlinks/FIFOs, deadlines and child
termination, redaction, and the generated lab profile. They run without Cargo or
Podman. Fourteen additional tests cover safe diagnostics, Podman lookup errors,
partial-start recovery, image/state mismatch refusal, private failure reports,
the legacy filename repair and conflict/invalid-input rejection.
They do not prove Keycloak internals, distributed revocation atomicity or
Rust refinement. The laptop binary build has passed; run the real acceptance above and your
normal Rust suite on the laptop; retain the results when reproducing this accepted milestone.

The [LG110 formal contract](../../../DESIGN_NOTES.md#local-grant-contract) is accepted and merged.
The bounded local grant owner/evidence interface is laptop-accepted (38/38 LG110,
33/33 SA110, full suite 2050/0/20); runtime is merged to main (user confirmation, 2026-11-27). LA110 below delivers hosted identity verification and holder-proof encoding.
Trusted transport/provider integration follows laptop acceptance. Anka64 cannot control Keycloak;
no runtime admin credential, internal policy inspection or exclusive-writer
attestation is required. Remote freshness and local revocation need separate
semantics. HTTP stays outside guarded effect callbacks. The real
CC2/typed-socket/NIC/file admission path, external boot-attempt consumption,
enrollment, installation, guest CRUD and threads/SMP remain separate work.

Sources for this pinned setup: [Keycloak 26.8.1 release](https://www.keycloak.org/2026/10/keycloak-2681-released),
[containers](https://www.keycloak.org/server/containers),
[mutual TLS](https://www.keycloak.org/server/mutual-tls),
[truststore](https://www.keycloak.org/server/keycloak-truststore),
[OIDC endpoints](https://www.keycloak.org/securing-apps/oidc-layers),
[administration](https://www.keycloak.org/docs/latest/server_admin/index.html),
and [OpenSSL signature verification](https://docs.openssl.org/1.1.1/man1/dgst/).
The Keycloak guides are rolling references; the pinned release must pass the lab
acceptance rather than inheriting assumptions from a newer guide.


<a id="ac110-control-probe"></a>

## AC110: coordinator-to-Podman control probe

This new command uses the actual Rust SA110 coordinator to close a barrier before
remote administration. It temporarily raises realm `notBefore`, verifies old-token
inactivity, restores the saved value, and verifies fresh-token activity. It leaves
the coordinator **closed**, with current authority **Unknown** and live/boot
admission **false**. It exercises a privileged disposable-lab administration path.
It is not an ordinary runtime adapter and never supplies live file grants.

Acceptance is 56/56 formal and 21 new Python tests, plus 40 existing Python
regressions. The developer confirmed 15/15 AC110 and 33/33 SA110 Rust tests, this
real Podman probe, and a full suite of 2012 passed / 0 failed / 20 ignored (272.04s).
Both slices are merged. To reproduce, use the prepared private disposable lab:

```bash
python3 scripts/keycloak/lab.py resume --state target/keycloak-preflight-01
bash scripts/check-anka110-keycloak-control.sh --real target/keycloak-preflight-01
```

The gate builds/tests Rust on your laptop. Omitting `--real STATE` runs the fixture
and Rust gates without contacting the real lab. A successful real run emits
`status: control_probe_valid`, `action: probe`, `coordinator: closed` and the three
denying authority fields. Preserve that output with the Rust test results.

The directory, credentials and recovery files must remain private. Do not run
other lab administration (including `lab.py check`) concurrently. The advisory
lock protects AC110 workers only; it does not fence direct administrators, database
writers or automatic server changes. Setting `hostname-admin` is not sufficient
to restrict Admin REST access. These are harness isolation limits; they do not
create a requirement for Anka64 to administer or fence Keycloak.

If the worker fails, inspect private `control-failure-*.json` for the fixed reason.
If `control-recovery.json` exists, a new probe refuses to start. Recover using:

```bash
target/debug/anka keycloak-control-lab \
  --state target/keycloak-preflight-01 --recover
```

Recovery verifies the input fingerprint, realm ID and observed value before
restoring, and verifies readback before removing the journal. On a conflict,
retain the record and inspect the lab rather than deleting it and rerunning.
The check-before-write is not atomic CAS, and the journal is not boot authority
or rollback-resistant storage. A timeout may leave no failure report but still
leave a journal. Successful recovery reports `action: recover` and still grants
no authority. Run a new probe afterwards for the complete revocation sequence.

No existing `access.token`, keys, credentials or database is replaced. Tokens used
by the probe stay in worker memory; the fixed binary pipe contains only correlation
and bounded result fields. The worker uses TLS endpoint observations for this
control probe; KC110's separate signature/preflight checks remain unchanged.
See [the full AC110 contract and limitations](../../../DESIGN_NOTES.md#keycloak-control-probe).


## Runtime and test credential separation

Keycloak is externally administered. The ordinary Anka64 adapter must validate
configured token/signature/holder evidence and, when required, authenticate to
introspection using ordinary client credentials. It must not use Admin REST,
inspect internal policies or depend on this lab's privileged credentials.
Anka64 controls local grant issuance, scope, revocation and effect ordering.

AC110's separate administrator credential is only for provoking remote changes in
the disposable lab. Passing that probe does not turn remote observations into
current local permission. The accepted [LG110 contract](../../../DESIGN_NOTES.md#local-grant-contract)
defines freshness, expiry, outage and local grant semantics, refining the original
KC110/SA110 assumption. LA110 supplies the accepted hosted verifier; LT110 and
LK110 passed the hosted transport and combined real credential/guest/file gates.
All are merged. Production live/boot defaults and CLI authority remain disabled.


## LG110 formal acceptance and bounded runtime delivery

The [local grant contract](../../../DESIGN_NOTES.md#local-grant-contract) passed on the
developer laptop: 264 positive witnesses and 264/264 explicit hostile disproofs,
then merged to main. To reproduce the formal gate from the repository root:

```bash
python3 scripts/check-anka109-gates.py \
  --kleis "$HOME/.cargo/bin/kleis" \
  --kleis-root "$HOME/git/cee/kleis" \
  --only-local-grants --timeout 1800
```

The bounded local grant owner and default-denying trusted evidence interface are
laptop-accepted: 38/38 LG110 tests, 33/33 SA110 regressions and full suite
2050 passed / 0 failed / 20 ignored in 267.41s. Runtime merge was confirmed by the developer on 2026-11-27.
The existing AC110 privileged helper remains a disposable-lab fixture for provoking
remote changes; it supplies no local grant or runtime admin credential. Remote
outage retains only an already issued grant's bounded validity. Local revocation is
terminal for that grant, including when a positive refresh reply arrives later.
Run the new owner tests and 33 shared-validator SA110 regressions on the laptop:

```bash
bash scripts/check-anka110-local-grants.sh
```

The developer ran Rust compilation and tests successfully. This acceptance did
not execute the 20 ignored real witnesses or add a live identity-backed file run.
The trusted source is an interface, not a complete ordinary-client adapter or a
new permission-producing CLI. See the [runtime boundary](../../../DESIGN_NOTES.md#local-grant-runtime).
Concrete evidence staging and holder-proof encoding subsequently passed in LA110;
LT110/LK110 passed and merged the real CC2/socket/NIC/file composition. Production
live/boot defaults stay false/Unknown.

Boot also depends on trusted tooling. The hosted Rust/Python/OpenSSL functions,
platform clocks, entropy, TLS/network and credential storage must have explicit
native suppliers before guest workload admission. This is now recorded in the
[boot dependency plan](../../../DESIGN_NOTES.md#boot-dependency-readiness).
Keycloak administration remains external, and neither Podman nor successful token
validation consumes the independent one-use boot attempt.

## LA110 ordinary-client verifier bridge

LG110 is now accepted and merged to main (user confirmation, 2026-11-27). LA110 adds
`scripts/keycloak/adapter.py` and the Rust hosted adapter. The worker uses ordinary
JWKS/introspection access and verifies holder signatures; it has no Admin REST
access and never signs holder requests. Its binary stdout is private to a trusted
parent, not a public permission API. Continue using the existing preflight CLI for
diagnostics; do not launch the private worker as a replacement CLI.

```bash
bash scripts/check-anka110-local-adapter.sh --python-only
# On the laptop, including Rust:
bash scripts/check-anka110-local-adapter.sh
```

15 new Python fixtures passed, along with the 26 preflight, 14 lab and 21 control
regressions. The 19 LA110 Rust tests were not run in the delivery workspace; the user subsequently accepted and merged LA110. The default gate runs
those Rust tests and then the accepted LG110/SA110 gates. LA110 alone did not
claim real Podman or guest-file acceptance; LK110 below supplies that composition.

The trusted caller must provide an immutable profile, a separately provisioned
local grant and a channel observation from the actual authenticated transport.
The signature covers the complete canonical proposal/token/channel record, while
the owner rechecks its current bounds before use. See [LA110 design and wire
layout](../../../DESIGN_NOTES.md#local-adapter-runtime) for limits, clocks and remaining
provider integration. Live/boot defaults remain disabled.


## LT110 hosted holder and localhost bridge

LA110 is accepted and merged. LT110 adds the private `holder.py` helper for explicit
hosted holder delegation. It signs only bridge-created canonical action-2 records,
checks immutable credential/configuration binding, and returns a fixed-size private
signature response. The independent LA110 `adapter.py` remains a verifier and never
signs. Neither helper is a public admission CLI. No administrator access is added.

```bash
bash scripts/check-anka110-local-bridge.sh --python-only
# Laptop, including the ignored real guest/file mechanics witness:
bash scripts/check-anka110-local-bridge.sh --real
```

Four signer checks plus 55 LA110/preflight/lab regressions passed here. The Rust gate
expects eleven focused bridge tests and one ignored CC2/typed-socket/NIC/TCP/file test;
all eleven focused tests and the separate guest witness now passed on the laptop,
along with the LA110/LG110/SA110 regressions. The repaired N110 fixture passed its
exact rerun (1/1), and the final full suite passed **2080/0/21 in 409.66s**. The guest
witness uses private authority fixtures, not a real Keycloak token. LK110 below
subsequently passed and merged the combined ordinary-client Keycloak identity/
holder and final guest-side read/content verification path. Production live
admission remains a separate gate. Use the existing disposable lab for administrative fault
setup only; runtime adapters cannot control Keycloak policy.

The user selected hosted localhost first. Remote TLS storage transport is recorded
in the [plan](../../../DESIGN_NOTES.md#remote-storage-tls-plan), including actual TLS
session binding and separate-process hostile acceptance.


## LK110 combined real credential and guest-file acceptance

`bridge_acceptance.py` supervises the new ignored Rust witness, supplies an ordinary-
client configuration, and coordinates ten positive/negative cases against the
existing disposable Podman lab. LA110 independently verifies real token and holder
evidence; no parent JSON/status marker is consumed as authority. Administrative
credentials stay in the lab driver and are not copied into the runtime profile.

```bash
bash scripts/check-anka110-keycloak-bridge.sh --python-only
python3 scripts/keycloak/lab.py resume --state target/keycloak-preflight-01
bash scripts/check-anka110-keycloak-bridge.sh --real target/keycloak-preflight-01
```

Only the `--real` gate builds/runs Rust. The laptop invocation passed 16 driver
checks, compiled the release executable and passed all ten real cases. The repair's
full Python-only gate previously passed 80 checks in the delivery workspace.
The driver requires exact ignored-test discovery, all ten cases, a final marker,
one passing libtest result and successful restoration. It writes private schema-2
reports on success and failure, preserving primary, cleanup and restoration errors
separately. Private `bridge-acceptance-*.log` files preserve detailed failures.

Realm not-before/lifespan mutations are journaled in `bridge-recovery.json`; outage
cases preserve the database. If interrupted with a journal remaining, use:

```bash
python3 scripts/keycloak/bridge_acceptance.py recover --state target/keycloak-preflight-01
```

Restore refuses unexpected realm identity or policy. Use the disposable lab without
concurrent administrative mutation. This harness does not make Anka64 a Keycloak
administrator or enable live/boot admission. See the
[full LK110 runbook](../../ACCEPTANCE.md#lk110).


### LK110 strict TLS certificate repair (2026-11-28)

> Historical checkpoint, superseded by the successful ten-case laptop run below.

The laptop compiled the LK110 additions and passed the full library suite:
**2080 passed, 0 failed, 22 ignored in 412.20s**. The combined real witness was
pending at this checkpoint (the later ten-case run passed). Both disposable
containers started, but realm readiness failed with TLS
verification code 85 (missing Authority Key Identifier).

The lab generator now explicitly supplies Subject Key Identifier and Authority
Key Identifier on each issued leaf certificate. The repair helper reissues only
the existing server certificate with the same server key and CA, validates it with
a strict Python TLS handshake, updates the mounted certificate and restarts the
verified lab Keycloak container. It preserves holder certificates/keys (including
their token-binding fingerprints), CA, client/admin secrets and database. TLS chain,
purpose and hostname checks remain enabled. No runtime authority semantics change.

From the repository root after applying the repair overlay:

```bash
python3 scripts/keycloak/repair_server_certificate.py --state target/keycloak-bridge-01
python3 scripts/keycloak/lab.py doctor --state target/keycloak-bridge-01
bash scripts/check-anka110-keycloak-bridge.sh --real target/keycloak-bridge-01
```

The repair uses the existing administrative-test lock, refuses pending recovery,
foreign container images and unsafe key paths, and retains public certificate
backups. If interruption leaves the certificate copies different, rerunning repair
reissues and installs a matching pair without changing any key or CA. If readiness
still fails after repair, use `doctor`; do not disable TLS verification.

Five new certificate regressions pass, including real reproduction of error 85,
strict handshake after repair, wrong-hostname rejection and key/holder preservation.
Together with existing checks the Python-only gate passes 76 tests. No Rust compile,
Rust tests or real Podman/Keycloak run was performed in this repair workspace.
At this checkpoint the real LK110 run remained unaccepted; it subsequently passed.
Live/boot admission remains disabled.


### LK110 delivery refresh and failure recovery (2026-11-28)

> Historical checkpoint, superseded by the successful ten-case laptop run below.

The laptop's certificate repair passed strict TLS. The subsequent real witness
completed CC2 bootstrap and initial grant issuance, then failed in its first
positive case with `storage reply refused` / `Run(SocketProvisionRejected)`.
The old log does not identify the denied predicate; it is not evidence that the
credential chain passed. A recovery journal remained from that failed attempt;
it was successfully processed before the accepted rerun.

The test embedding now refreshes the same retained grant before host EOF processing
and before ordinary virtual-NIC reply frames/FIN. This addresses the scheduling gap
between expensive signed host writes and guest delivery. Refresh uses a correlated
real observation outside the authority lanes; it does not replace the owner or
reset work, the five-second freshness bound, or the original deadline. Delivery
refresh is suppressed after an intentionally injected fault. First-denial diagnostics
report fixed stages/errors and nonsensitive counters to identify any remaining failure.

The Python driver preserves test, cleanup and restoration errors separately in a
private schema-2 report. Pipe cleanup cannot skip restoration, and a restoration
conflict retains the journal. All **80 Python checks passed** in this delivery,
including 16 driver checks; both changed Rust files passed static syntax parsing.
No Rust compilation/tests or real Podman witness were run here. The earlier laptop
full-suite result remains **2080 passed, 0 failed, 22 ignored in 412.20s**.
At this checkpoint real ten-case acceptance was pending. It subsequently passed
on the laptop; live and boot admission remain disabled.
See [the recovery and retry instructions](../../ACCEPTANCE.md#lk110-delivery-refresh-retry).


### LK110 real laptop acceptance passed (2026-11-28)

The uploaded terminal output confirms successful journal recovery, **16/16 driver
checks**, release compilation, and **all ten real Keycloak/CC2/E11/file cases**.
The driver printed `LK110 accepted; live and boot admission remain disabled.`
This supersedes the earlier same-day TLS and first-positive-case failure checkpoints.
LK110 is merged to `main` by developer confirmation (2026-11-28).
No fresh full-suite or performance result is claimed.
See [case results, evidence filename and acceptance limits](../../ACCEPTANCE.md#lk110-laptop-acceptance).

## Next integration priority

Complete [boot dependency readiness, enrollment and boot admission](../../../DESIGN_NOTES.md#boot-then-compiler-plan)
before broad guest compiler enrichment. Python, OpenSSL, host TLS/networking and
private credential files are explicit trusted hosted dependencies. Native boot
must supply their functions independently of an unadmitted guest compiler/workload.
Keycloak remains external; boot-attempt consumption needs its own nonrollback
mechanism and cannot be inferred from active tokens, introspection or this lab's
recovery journal. Remote TLS storage remains separately planned.

## BR110 boot readiness boundary (2026-11-29)

[BR110](../../../DESIGN_NOTES.md#boot-readiness-contract) now has laptop formal
acceptance: 239 positive / 239 explicit hostile disproofs and nine runner checks
through Podman. Its hosted Rust owner and `anka boot-readiness` diagnostic are
implemented and laptop-accepted: twenty focused Rust and five compiled CLI checks
passed, alongside twenty Python and nine runner checks. This adds
no Keycloak privilege or live/boot admission. The worker embeds KC110 verification,
uses ordinary-client mTLS/RS256/introspection and cannot inspect/administer Keycloak
policy. See [manifest selection and supplier gaps](scripts__boot.md).
Keycloak availability and verified identity satisfy only one dependency role;
local boot permission and independently retained attempt consumption stay separate.
The full inventory includes actual Python/helper/OpenSSL/SSL dependency closure,
credential custody, clock/network suppliers and gaps. A missing attempt provider
must deny readiness; an AC110/LK110 lab recovery journal cannot substitute for it.

## IE110 installation enrollment (2026-11-30)

The [formal enrollment contract](../../../INSTALLATION_ENROLLMENT.md) follows merged
BR110. Anka64 uses ordinary-client Keycloak identity observations; initial
enrollment, credential rotation, trust replacement and recovery require separate
local authority over the exact installation change. A Keycloak active token or
administrator role is not an Anka64 enrollment permit. Anka64 neither controls nor
inspects Keycloak administrative policy, and these contracts require no runtime
Keycloak administrator privilege.

The IE110 formal gate is laptop-accepted and merged in PR #48. Its hosted
candidate-observation adapter passed laptop acceptance: 55 Python checks, 28 IE110
and 20 BR110 Rust tests, six IE110 and five BR110 CLI cases. The full release library
suite passed 2128/0/22 in 270.84s. Hosted changes are merged by user confirmation.
It preserves the five-second external-identity age bound, exact holder binding and
supervised private helper boundary. Its local RSA/mTLS fixtures passed; no fresh
real Podman Keycloak deployment acceptance is claimed. Valid identity observations
still report `not_enrolled` because local enrollment authority and current-record
providers are absent. The independent enrollment
record provider now has an [EP110 hosted reference implementation](scripts__enrollment_provider.md),
whose formal contract is accepted/merged. The independent boot-attempt provider
remains separate future work; the Keycloak lab database and recovery journals
implement neither service. EP110 reuses ordinary-client identity checks in isolated
workers and needs no Keycloak administration privileges. Its 104 passing local
Python checks do not replace the next deployed Keycloak/EP110/IE110 acceptance or
prove independent retention. Production Anka registration remains unavailable.

## EP110 consumes existing identities; no realm provisioning

The [enrollment integration runner](../../../ENROLLMENT_PROVIDER.md#supervised-integration) uses a pinned
bundle of existing ordinary-client configurations for three holders of the same
recognized person identity. It does not invoke this directory's administrative lab
setup/control tools, create a realm/user/client/key, or read administrator secrets.
Boot has no Keycloak administration responsibility. The earlier KC110/AC110/LK110
laboratory administration remains a separate, explicitly invoked test facility.

The service-account-only laboratory profile cannot stand in for initial T1 person
enrollment. The identity operator/user must supply the required existing identity
inputs through their external workflow. The adapter validates identity, while the
Anka provider checks a separate local enrollment grant. The compiled gate passed eight Rust and four CLI checks; the real EP110
enrollment-identity gate has not yet run. Local Python integration checks passed. Production boot remains off.

## EP110 ordinary-client input checking

Historical component checkpoint: the following acceptance and remaining work
refer to this slice. SU116/HB117 and the operator connection now implement the
public composition; see the current integration section below for the next action.

The laptop passed eight EP110 Rust tests and four compiled CLI checks. The
[input workflow](../../../ENROLLMENT_PROVIDER.md#identity-inputs) adds 20 local tests
(136 Python checks total) for private bundle preparation and optional ordinary-client
verification. It never provisions Keycloak or supplies enrollment/boot authority.
The separate EP110 three-holder Keycloak acceptance and independent provider
deployment remain pending; the normal SU116/HB117 live workflow passed.

## User setup versus developer acceptance

Historical component checkpoint: the following acceptance and remaining work
refer to this slice. SU116/HB117 and the operator connection now implement the
public composition; see the current integration section below for the next action.

The first user-facing [setup stage](../../../SETUP.md) now lives in the Anka executable:
`anka setup` prepares one private machine key/CSR and a deny-only draft;
`anka setup status` checks it without mutation. It does not complete enrollment.
The three-identity acceptance runner remains developer tooling and is not the way
other users will install or boot Anka64. [SU111](../../../KEYCLOAK_DEPLOYMENT.md)
now supplies root-installed hosted deployment selection and `anka setup login`
through the system browser with PKCE. It reports `authenticated_not_enrolled`,
discards tokens and grants no authority. SU112 subsequently accepted credential issuance. Production
registration remains separate work. Setup and boot never administer Keycloak.

For a separate local browser-login Podman lab, use the explicit operator helper
and [local Keycloak instructions](../../../KEYCLOAK_DEPLOYMENT.md#local-podman). This provisions
only a new developer lab; Anka setup and boot never invoke it.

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
