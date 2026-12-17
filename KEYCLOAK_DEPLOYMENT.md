# Keycloak deployment for Anka64 setup

Future work: [post-quantum migration](docs/POST_QUANTUM_MIGRATION.md) records
separate transport, token-signature and holder-proof requirements, exact
provider/profile validation and resource limits. It does not change the current
RS256 deployment or authorize realm/key changes. Nano remains the active priority.

## Current integration status (2026-12-05)

Existing Keycloak administration remains exclusively an operator prerequisite. SU116 consumes one live person/holder flow; HB117 normal boot uses the enrolled machine certificate and current Anka permission, with no browser or realm mutation. Person revocation is not automatically a machine-grant revocation.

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

This is the **operator provisioning guide**, including a separate disposable Podman lab section. It is distinct from the
three-identity developer enrollment acceptance harness. The Keycloak operator
configures the identity service; the host administrator installs its authenticated
selection on each machine. Anka users then run `anka setup login` and sign in in
their browser. The command prepares local machine identity when needed.

`anka setup login` remains a sign-in diagnostic: `authenticated_not_enrolled`,
exit **3**, discards tokens and does not enroll the machine. The integrated
`anka setup handoff` path now combines one fresh sign-in with separately selected
holder, local-permit and provider suppliers, and returns enrolled only after
exact publication and private confirmation. Subsequent `anka boot` uses the
machine credential, not repeated personal browser prompts. The implementation
is merged; [real composed acceptance](docs/ACCEPTANCE.md#hb117-live-accepted) passed.
The observation-expiry repair/evidence update is now merged by developer confirmation.

For a separate local Podman development instance, follow
[local Podman runbook](#local-podman). Its explicit operator helper provisions the
laboratory; it is never called by Anka setup or boot.

## Responsibility and credential separation

| Actor | Responsibility | Credentials used |
|---|---|---|
| Keycloak operator | Configure an existing realm, native login client, authentication policy and signing/TLS lifecycle | Operator's own administration credentials, never supplied to Anka |
| Host administrator / trusted distribution | Install the approved issuer/client/CA profile in the fixed root-owned directory | Host installation privileges; no Keycloak administration |
| Installing person | Run Anka setup and authenticate through the system browser | Existing personal login; Anka never collects the password |
| Anka enrollment authority and credential issuer | Authenticate local action rights, bind the person/action to the exact machine key and issue the appropriate credential | Separately configured authority, not inferred from a Keycloak role or login success |
| Enrolled machine boot | Use enrolled machine credentials and fresh independent boot authority | Not a manually pasted person's access token |

Keycloak is not assumed to issue machine certificates. Its administrator roles are
not Anka enrollment grants. The client below does not use the confidential KC110
introspection secret, require a pre-existing holder certificate, or replace the
existing certificate-bound KC110/IE110 verifier. An OIDC ID token is never supplied
to that verifier as if it were a holder-bound access token.

## 1. Configure the existing realm and native login client

Use the operator's normal management process. Anka contains no provisioning request
for this step, never invokes `lab.py` here, and never inspects admin-only policy.
The pinned hosted profile uses the following settings (UI locations vary by version).

| Setting | Required value / behavior |
|---|---|
| Realm | Existing externally managed realm with recognized personal accounts and operator-selected authentication/MFA policy |
| Issuer | Exact `https://HOST[:PORT]/realms/REALM`; this initial profile does not support a reverse-proxy path prefix such as `/auth` |
| Client type / example ID | OpenID Connect; `anka-setup` (or another explicit ID selected in the profile) |
| Client authentication | **Off**: native public client, no shared client secret on user machines |
| Standard flow | **On**: Authorization Code |
| PKCE challenge method | **S256 required**, not optional and not `plain` |
| Implicit flow, direct access grants, service accounts, device grant | Disabled for this dedicated setup client |
| Valid redirect URI | Exactly `http://127.0.0.1:43821/anka/setup/callback`; no wildcard or `localhost` alias. If the operator chooses another port, change the profile and registration together. |
| Web origins | No wildcard origin; this is not a browser JavaScript client and requires no CORS access |
| ID token signature algorithm | RS256, using an eligible RSA signing key of 2048–4096 bits published by the realm JWKS |
| ID token claims | Exact issuer; audience containing only this client; matching `azp` if present; subject; integer `iat`, `exp`, `auth_time`; echoed nonce. Retain the normal `at_hash` if generated. |
| Authorization response issuer | Include `iss`; leave **Exclude Issuer From Authentication Response** off where that compatibility switch exists |
| Authentication freshness | Honor `prompt=login` and `max_age=0`; no custom mapper may fabricate `auth_time` |
| Scopes / audiences | Retain the default `basic` client scope for `sub`/`auth_time`; setup requests only `openid`. Do not add an unrelated audience to this client's ID token or require offline access |
| Refresh tokens | Setup never requests offline access, stores or refreshes tokens. If the realm returns a refresh token, it is discarded with the response. |
| TLS | Valid server certificate and hostname; distribute the approved CA bundle to the host administrator and browser trust by the deployment's normal process |

The fixed loopback port is a deliberately narrow initial implementation. It binds
only IPv4 `127.0.0.1` before opening the browser; a busy port fails rather than
changing the redirect or borrowing an existing listener. It may reuse completed
TCP connections' TIME_WAIT state, but never uses `SO_REUSEPORT`.

Do not enable the service-account-only KC110 lab clients for personal enrollment.
They test a different path. Where organizational policy requires PAR, signed
requests, another signing algorithm, remote/headless interaction, or an existing
`/auth` prefix, this initial profile must refuse until a separately reviewed profile
supports it. Do not relax those policies merely to make the reference slice pass.

## 2. Stage the non-secret deployment bundle

The operator uses the codebase helper, rather than asking users to compose JSON.
Supply the approved **CA certificate bundle**, not a private key or token. Example
values below must be replaced with the actual deployment:

```bash
python3 scripts/setup/deployment.py stage \
  --issuer https://identity.example.org/realms/anka \
  --client-id anka-setup \
  --ca-file /absolute/path/to/approved-ca.pem \
  --redirect-port 43821 \
  --output target/anka-deployment-01
```

This creates `deployment.json` and `ca.pem` exclusively in a new directory, checks
schema/URL/CA consistency, and makes **no network request**. It does not establish
that the server is configured correctly. Review the issuer, client, CA provenance
and redirect registration through the operator's trusted channels before install.

The JSON schema has exactly `schema=1`, `profile=anka-setup-oidc-pkce-v1`, `issuer`,
`client_id`, `redirect_port`, and `tls_ca_sha256`. The hash detects inconsistent
bundle contents; it does **not** authenticate its own root of trust.

## 3. Install the approved bundle through host administration

Run from a trusted Anka source/distribution, using a trusted host Python. On macOS:

```bash
sudo /usr/bin/python3 scripts/setup/deployment.py install \
  --source target/anka-deployment-01
```

The command installs to the platform's fixed directory:

| Host | Deployment directory |
|---|---|
| macOS | `/Library/Application Support/Anka64/Deployment` |
| Linux | `/etc/anka64/setup` |

Runtime accepts only root-owned files and ancestors, with no group/world write
permissions or symlinks. The root-owned installation mechanism authenticates the
profile selection. There is no runtime `--issuer`, `--deployment`, environment
trust override, or user-provided pin that can select a different identity service.
The helper refuses an existing destination and does not silently rotate or repair
it. Interrupted installation needs explicit administrator inspection. Packaging,
managed fleet distribution and authenticated rotation are still future work.

A same-user malicious process or compromised host is outside this hosted boundary.
This is not secure boot or a rollback-resistant store. Native/FPGA deployments need
a separately authenticated supplier and trust anchor rather than host ownership.

## 4. Run setup as the installing user

After building on the developer laptop or obtaining a trusted distribution:

```bash
target/release/anka setup login
```

The command can prepare the local identity itself. `anka setup` remains available
for offline key/CSR preparation, and `anka setup status` remains read-only. Existing
drafts retain their runtime measurement: a new binary cannot silently adopt an old
draft. For development with a rebuilt binary, use a fresh disposable directory via
`--directory target/setup-login-01`, preserving any previous installation state.

The system browser opens the configured Keycloak login page. Sign in normally; do
not paste a token, password, client secret or three holder identities into Anka.
Return to the terminal after the browser callback. Exit 3 and
`authenticated_not_enrolled` mean the implemented stage completed, **not** that the
machine can boot. `--json` provides a redacted result with `login_verified: true`
for this invocation and all enrollment/boot/admission flags false.

Cancel with Ctrl-C or the identity provider's cancellation control. Closing the
browser alone leaves the attempt waiting until its original deadline. The worker
allows at most 300 seconds for preparation/sign-in, bounded by a 360-second parent
supervisor including dependency checks. Network/crypto operations have shorter
bounded waits. A failed/uncertain code exchange is never automatically retried;
rerun starts a fresh state, nonce, verifier and authorization code. The callback
socket closes and the supervisor terminates its worker group on cancellation.

Only `deployment.binding` (profile digest plus exact installation/public-key IDs)
is added to the private draft. It pins this installation to the selected profile;
subsequent changed profiles fail. No identity token, access/refresh token, person
subject, password, code or PKCE verifier is saved or returned. Temporary signature
verification files contain only the public verification key and signature; signed
token claims are passed through a private pipe. Python does not promise memory
zeroization or protection from host swap/crash dumps. Process exit discards the
in-process credentials, not the identity provider's browser SSO session.

`status` never reports a saved login as current: there is no reusable login receipt.
Login success proves neither active introspection nor current local entitlement.

## Validation and the next boundary

The Python gate exercises a real local TLS server, RSA signatures, loopback HTTP,
PKCE exchange/correlation, expiry, substituted claims/signatures, profile/file
replacement, untrusted roots, bounded failures and persistence exclusions. This is
protocol/mechanics evidence, **not real-Keycloak deployment acceptance**. Run:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-setup.sh --python-only

# Developer laptop only: focused Rust, release build, compiled CLI checks.
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-setup.sh --rust
```

The operator's real acceptance must exercise successful personal sign-in,
cancellation, wrong redirect/client configuration and missing/untrusted CA without
Anka administration credentials. The positive real sign-in subsequently passed on the developer laptop. The
remaining real negative/cancellation cases have not been separately reported;
see [accepted scope](docs/ACCEPTANCE.md#su111-real-login). Preserve only
redacted command results; do not capture callback URLs or token responses.

**SU112 hosted follow-up:** the [setup contract](SETUP.md#setup-enrollment-contract)
now specifies the live login/action/key binding to separate local permission and a
selected holder-bound credential supplier. The laptop formal gate passed; the
reference runtime now implements fresh-login certificate issuance and read-only
reconciliation. Validate the new runtime, then connect production
IE110/EP110 registration and independently retained current-state/recovery evidence.
No public login result may be converted into `A109Valid`, a local grant or a saved
boot credential. Separate boot-attempt consumption and final admission still follow.

## Protocol sources

- [Keycloak OIDC endpoints and flows](https://www.keycloak.org/securing-apps/oidc-layers)
- [Keycloak client administration: PKCE](https://www.keycloak.org/docs/26.2.5/server_admin/)
- [Keycloak authorization-response issuer compatibility](https://www.keycloak.org/docs/23.0.7/upgrading/index.html)
- [RFC 8252: native applications, external browser and loopback redirects](https://www.rfc-editor.org/rfc/rfc8252.html)
- [RFC 9700: OAuth security best current practice](https://www.rfc-editor.org/rfc/rfc9700.html)
- [OIDC Core: authorization code and ID-token validation](https://openid.net/specs/openid-connect-core-1_0.html#IDTokenValidation)

SU111 delivery validation: **40 Python checks passed** with OpenSSL 3.5.9 and
LibreSSL 3.3.6. The OpenSSL run also used an aliased temporary directory with spaces
to exercise macOS-style path handling. No SU111 Rust compilation/tests or real
Keycloak sign-in were run in delivery.

The Keycloak `basic` scope carries the subject and authentication-time mappers;
see the [Keycloak upgrade guide](https://www.keycloak.org/docs/26.4.7/upgrading/index.html).

Subsequent laptop acceptance passed all 40 Python checks, eight focused Rust tests,
the release build and four compiled CLI checks. After operator provisioning, the
real personal browser sign-in also succeeded. See [the observed result and limits](docs/ACCEPTANCE.md#su111-real-login).
The setup command still does not enroll the machine or authorize boot.

<a id="local-podman"></a>
## Local Podman Keycloak for Anka64 browser sign-in

Run these commands from the Anka repository on your Mac. This is an explicit
operator/developer lab setup, **not an action performed by `anka setup` or boot**.
It creates a separate Keycloak/PostgreSQL lab, preserving your previous KC110/LK110
mTLS instances and their realms. No Rust rebuild is required for this helper.

<a id="local-podman-start-the-lab"></a>
### Start the lab

```bash
podman info
python3 scripts/setup/podman_lab.py start --state target/keycloak-login-01 --port 9444
```

If Podman reports that its VM is stopped, run `podman machine start` and retry.
If no machine has ever been created, initialize one with `podman machine init`
before starting it. This helper reuses the repository's Keycloak 26.8.1 and
PostgreSQL 17 image references, pulls them once, then records immutable local image
IDs for resume. It prints progress before each pull; the initial downloads and
server/database initialization can take several minutes.

The helper generates:

- HTTPS on **127.0.0.1:9444**, with localhost SANs and a private 30-day laboratory CA.
- Realm **anka-setup-lab**, public **anka-setup** client, required S256 PKCE,
  standard flow, exact loopback callback and default `basic` claim mappers.
- Personal test account **anka-user**, with a randomly generated password in
  `target/keycloak-login-01/person.secret`.
- Bootstrap administrator **lab-admin**, with a separate random password in
  `target/keycloak-login-01/admin.secret`. You do not need this for Anka sign-in.
- A private, separate Podman network and persistent PostgreSQL volume. PostgreSQL
  publishes no host port. Keycloak's HTTPS endpoint does not require a client
  certificate, because this lab exercises native public-client browser sign-in.
- An approved local profile bundle in `target/keycloak-login-01/deployment`.

Private keys, passwords and realm import remain under `target`, outside Git.
The server certificate mount contains only its own certificate/key, not the CA
private key or personal/admin password files. The container uses UID 0 inside the
rootless developer container to read private mounts, matching the existing lab
pattern; this is not a production deployment profile.

A successful readiness check means HTTPS and the expected realm issuer responded.
It does not prove the subsequent browser login or production enrollment.

<a id="local-podman-trust-this-laboratory-ca-in-your-browser"></a>
### Trust this laboratory CA in your browser

The following command explicitly trusts this lab's generated CA in your **user
login keychain**. macOS may request approval. It does not disable TLS verification.

```bash
security add-trusted-cert -r trustRoot \
  -k "$HOME/Library/Keychains/login.keychain-db" \
  "$PWD/target/keycloak-login-01/ca.pem"
```

Restart the browser if it was already displaying a certificate error. Safari and
Chrome use macOS trust; a browser with its own certificate store may require
importing this same CA through its certificate settings. Do not click through TLS
errors or use insecure flags. Anka independently uses the exact CA in its profile.

<a id="local-podman-install-the-local-deployment-profile"></a>
### Install the local deployment profile

```bash
sudo /usr/bin/python3 scripts/setup/deployment.py install \
  --source target/keycloak-login-01/deployment
```

This installs the approved non-secret bundle at
`/Library/Application Support/Anka64/Deployment`. It refuses an existing deployment
instead of replacing another issuer or trust root. If it refuses because that
location already exists, inspect the existing installation first; do not delete it
to force the lab through. This helper does not implement trust rotation.

<a id="local-podman-sign-in"></a>
### Sign in

Copy the local person's password to your clipboard, then invoke the already-built
Anka binary. The fresh development directory avoids silently adopting a draft
bound to an older executable:

```bash
pbcopy < target/keycloak-login-01/person.secret

target/release/anka setup login --directory target/setup-login-01
```

In the browser enter **anka-user** and paste the password into Keycloak's password
field. Do not use `lab-admin` for this step. After login, return to the terminal.
Expected result: **`authenticated_not_enrolled` / exit 3**. Credentials are discarded;
this standalone login supplies no local entitlement, machine credential issuance,
enrollment publication or boot authority. You may clear the copied password afterward with `pbcopy < /dev/null`.

The admin console, if you want to inspect the disposable realm, is
<https://localhost:9444/admin/>. The person account is not an administrator.
Anka never reads `admin.secret` or performs admin API calls.

<a id="local-podman-restart-and-diagnostics"></a>
### Restart and diagnostics

Do not rerun `start` over existing state. Resume preserves credentials and database:

```bash
python3 scripts/setup/podman_lab.py resume --state target/keycloak-login-01
python3 scripts/setup/podman_lab.py status --state target/keycloak-login-01
```

Resume checks the lab's private manifest, fixed profile and exact saved input hashes.
It refuses altered files and foreign-labeled containers/resources, creates only
missing resources, and restarts stopped owned containers using pinned image IDs.
Existing imported realm state is retained by Keycloak; import is not a policy reset.

If initial creation failed before `lab.json` was saved, preserve that incomplete
state for inspection and use a new `--state` directory. If the failure happens
afterward, use `resume`. A busy HTTPS port must be resolved explicitly; the helper
will not stop or replace another service. The default 9444 avoids the previous lab's
8443/9443 ports. The generated certificates expire after 30 days; no automatic trust
or certificate rotation is attempted.

<a id="local-podman-validation"></a>
### Validation

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  python3 scripts/setup/test_podman_lab.py
```

Eight provisioning checks pass with real OpenSSL and LibreSSL certificates and
mocked Podman commands. No local Mac/Podman instance was started in delivery. The
previous SU111 laptop gate passed 40 Python, eight focused Rust and four compiled
CLI checks. The developer subsequently completed the real Podman/browser path
above successfully; [the acceptance record](docs/ACCEPTANCE.md#su111-real-login)
distinguishes that positive path from unreported real negative cases.

References: [Keycloak containers](https://www.keycloak.org/server/containers),
[realm import behavior](https://www.keycloak.org/server/importExport),
[client-certificate modes](https://www.keycloak.org/server/mutual-tls), and
[default basic claim mappers](https://www.keycloak.org/docs/26.4.7/upgrading/index.html).

SU111's positive real login and the integrated setup changes are now merged by user
confirmation. SU112 does not change the Keycloak client/profile settings above.
The future local entitlement and credential issuer require their own authenticated
operator selection; a Keycloak admin role or realm policy inspection is not an
Anka issuance permit. No new Keycloak provisioning is required to run the formal gate.


## Reference issuer is separate from Keycloak

The [SU112 reference issuer runbook](SETUP.md#hosted-issuance) adds a separately
installed localhost TLS selection and an explicit Anka operator permission for one
person/installation/key. The public setup client settings above remain unchanged.
The issuer verifies the signed ordinary-client ID token and fresh machine proof;
it does not infer entitlement from Keycloak roles or ask Anka to administer a realm.
A holder certificate is not a certificate-bound Keycloak access token. That ordinary
client integration and exact IE110/EP110 publication are now connected by the
merged handoff; real composed enrollment/boot/restart/revocation acceptance passed.
The earlier real SU111 login result does not count as new SU112 issuer acceptance.

The focused SU112 core is accepted and merged. All nine separate
[real existing-Keycloak/issuer acceptance cases](docs/ACCEPTANCE.md#su112-real-acceptance)
subsequently passed on the laptop. That runner reuses this deployment, opens four fresh sign-ins and exercises
only the dedicated issuer's local permissions. It creates no realm, client or user
and performs no Keycloak policy administration.

If the enrollment-provider profile does not exist yet, follow the explicit
[local Anka provider/issuer preparation](SETUP.md#local-provider-preparation).
That profile is not a Keycloak client or realm configuration. The operator helper
creates local reference PKI and an empty EP110 database; it makes no Keycloak calls.

<a id="current-setup-enrollment-boundary"></a>
<a id="local-enrollment-upgrade"></a>
## Upgrade the existing Podman browser lab for enrollment

**Accepted laptop checkpoint:** upgrade `apply` and `status` succeeded while
retaining the existing realm/database. Do not prepare a new lab or recreate clients
for instance 02. The subsequent SU116 live holder/enrollment flow and HB117
initial boot, fresh-process restart and revoked-run denial passed. Follow
[post-acceptance operation](SETUP.md#hosted-boot-accepted), not the original
fresh-enrollment procedure. Boot permission is deliberately revoked; the full
backup restore drill and separate EP110 three-holder acceptance remain open.

The initial December 5 archive and `anka-setup-lab` realm export exposed a concrete
prerequisite gap: the lab has `anka-setup`, but not `anka-holder` or `anka-resource`,
and its recorded server environment uses `KC_HTTPS_CLIENT_AUTH=none`. Passing the
browser login or SU112 issuance acceptance does not establish holder-token readiness.

`scripts/setup/keycloak_enrollment.py` is an **explicit Keycloak operator tool**.
It is not embedded in, imported by, or called by `anka setup`, `anka setup handoff`
or `anka boot`. Its administrator access stays outside Anka's runtime authority
boundary. It upgrades the existing local lab; it does not create another realm.

The upgrade configures:

| Component | Configuration |
|---|---|
| Existing `anka-setup` | Unchanged public browser client and callback on port 43821 |
| `anka-holder` | Public authorization-code client, S256 PKCE, exact callback `http://127.0.0.1:43822/anka/setup/callback`, RS256 ID/access tokens, certificate-bound access tokens, default `basic` scope, no extra consent |
| Holder audience mapper | `anka-resource` in the access token and introspection result, not in the ID token |
| `anka-resource` | Confidential introspection client; browser, password and service-account grant flows disabled; no administration roles assigned |
| Keycloak HTTPS | `request` client-certificate mode and a dedicated PEM truststore containing only the selected credential issuer CA; certificate-free browser requests remain possible |
| Containers | Same pinned Keycloak image, loopback port, network and PostgreSQL container/volume; original server retained stopped for rollback |

### Prepare and apply

Run from the repository as the ordinary lab owner, **not sudo**. Podman must be
reachable. First run the Python-only checks:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-keycloak-enrollment.sh
```

Use the credential CA of the issuer selected for the forthcoming enrollment. For
fresh instance `02`, this is `target/setup-issuer-02/credential-ca.pem`. It must
already exist: prepare the installation/provider/issuer using
[the setup runbook](SETUP.md#prepare-the-local-provider-and-issuer), substituting
`02` for the historical instance `01`. Keep the existing
`target/keycloak-login-01/deployment` and reviewed person-subject input. Do not
reuse a consumed/revoked issuance owner or a draft pinned to an older executable.
This upgrade does not install or rotate root-owned Anka selections.

Before preparing the upgrade, resume the **existing** browser lab if necessary:

```bash
python3 scripts/setup/podman_lab.py resume --state target/keycloak-login-01

python3 scripts/setup/keycloak_enrollment.py prepare \
  --state target/keycloak-login-01 \
  --credential-ca target/setup-issuer-02/credential-ca.pem

python3 scripts/setup/keycloak_enrollment.py apply \
  --state target/keycloak-login-01

python3 scripts/setup/keycloak_enrollment.py status \
  --state target/keycloak-login-01
```

`prepare` performs local checks and read-only administration queries. It refuses
both client names if either already exists, then exclusively saves a private plan,
public CA copy, environment and new resource secret under
`target/keycloak-login-01/enrollment-upgrade`. It performs no remote mutation.
A partial prepare is preserved and is not automatically regenerated.

`apply` authenticates as the existing `lab-admin` using the private `admin.secret`
file over CA-verified HTTPS. The password and transient administrator token are
never command-line arguments or printed. It creates only the two absent clients.
A lost create reply is resolved by reading the exact owned configuration and secret;
it never rotates a secret or adopts a foreign client. Both names are checked before
either creation. Existing users, their passwords, realm policy, signing keys,
`anka-setup`, and the PostgreSQL database are left intact.

The helper stops and renames only the recorded Keycloak server to
`<lab-name>-server-before-enrollment`, then starts its replacement under the original
name. The replacement uses **`start` without `--import-realm`**. Only server TLS
certificate/key and the public credential CA directory are mounted; credential CA
private keys and administrator/password files are not mounted. Original lab files
and their manifest are unchanged. The replacement also omits bootstrap admin
credentials because the account already exists in the retained database.

Use the resource-secret **file path**, never its contents, for the existing
handoff-route staging command:

```text
target/keycloak-login-01/enrollment-upgrade/resource.secret
```

It is mode 0600 and remains outside Git. `status` checks the selected container's
configuration, loopback binding, read-only mounts, realm HTTPS and both client
configurations through the administration API. It creates no objects. Successful
status is configuration evidence, **not a successful person login, holder-token
exchange, enrollment or boot**. Those remain checks of the real SU116/HB117 run.

### Resume or restore the original server

Once an upgrade directory exists, legacy `podman_lab.py resume/status` refuses to
operate on it. This prevents silently starting an old server configuration. Use
`keycloak_enrollment.py apply` to reconcile an interrupted upgrade or restart the
retained upgraded server/database. It refuses a replaced database, foreign
container, changed client, altered secret or changed pinned input. It does not
create a replacement database or volume. A retired/foreign lab needs operator
review, not deletion of its state or a new `start` command.

If the upgraded server cannot start, restore the original browser server:

```bash
python3 scripts/setup/keycloak_enrollment.py rollback \
  --state target/keycloak-login-01
```

Rollback preserves the upgraded container as `<lab-name>-server-enrollment-paused`
when one exists, starts the original server, and preserves the database and added
clients. It does not restore a database snapshot, erase client effects or revoke
Anka grants. An `apply` after a completed rollback with a paused upgraded container
stops for operator review; it does not silently undo the rollback. Keep all saved
containers and upgrade files until the issue is understood. An interrupted
rollback can be repeated. If preparation failed before `plan.json` was written,
there were no remote mutations; retain the partial directory for review.

This helper is specific to the managed, rootless developer lab. It is not a general
production Keycloak migrator. It requires the recorded administrator password to
still be valid. Credential/HTTPS certificate expiry, administrator credential
rotation, an already-existing holder/resource client, or a new credential CA after
this upgrade requires a separately reviewed operator change, not weakening TLS.

Keycloak's [mTLS configuration](https://www.keycloak.org/server/mutual-tls) defines
`request` and dedicated PEM truststores. Its
[server administration guide](https://www.keycloak.org/docs/latest/server_admin/index.html)
describes certificate-bound access tokens. The lab keeps its pinned 26.8.1 image;
this delivery does not silently upgrade the image version.

## Current hosted boot integration

SU115–HB117 and the existing-instance operator workflow are merged. Authenticated
provider checkpoints and exact intent journaling now feed live enrollment publication;
the public boot command uses current machine permission and a retained one-use attempt.
Receipts, diagnostic reports and saved owner frames are not reusable authority.

Review and explicitly activate the staged connection, then run real enrollment and
public boot/restart/revocation acceptance. Follow [the current runbook](SETUP.md#existing-02-live-workflow)
and [central evidence](docs/ACCEPTANCE.md#hosted-live-connection). Normal boot opens no browser,
creates no Keycloak objects and invokes no compiler. Linux and macOS are the hosted
targets; native/FPGA trust suppliers and whole-provider rollback resistance remain
separate work. Preserve uncertain, consumed and revoked state.

## Back up the upgraded Keycloak and PostgreSQL lab

**Current evidence:** the laptop backup completed and file-integrity verification
passed. A full database/Keycloak restore drill remains untested. These commands
create or verify a backup when explicitly needed; repeating backup is not a
prerequisite for the staged connection or boot run.

Run the operator backup helper from the repository. It preserves running services
and writes a new private directory outside the checkout:

```bash
python3 scripts/setup/test_backup_keycloak.py
python3 scripts/setup/backup_keycloak.py
```

The default destination is `~/AnkaBackups/keycloak-<UTC timestamp>-<suffix>`.
Allow several minutes and space for both container images. To use encrypted
external storage instead, pass `--output` with a **new** directory path there.
Do not change realm settings, database roles or lab configuration during the run.
The helper locks against concurrent upgrade operations; it cannot lock out manual
Keycloak administration. PostgreSQL provides a consistent database dump, but the
role dump and host configuration are separate captures.

The backup contains:

- `keycloak.dump`: custom-format logical dump of the entire Keycloak database.
- `postgres-globals.sql`: PostgreSQL roles, including password hashes.
- `keycloak-lab-state.tar.gz`: the private lab directory, including TLS/CA keys,
  passwords, original environment, upgraded environment, trust and resource secret.
- Both pinned images as Docker archives, plus private container/network/volume
  metadata and a copy of repository operator scripts.
- `COMPLETE.json`: file hashes and explicit validation/scope metadata.
- `RECOVERY.txt`: isolated recovery guidance and the container-ID limitation.

A successful backup has `COMPLETE.json` and no `INCOMPLETE` marker. Failure leaves
private partial files; it never stops or restarts services, restores data, rotates
credentials or overwrites an existing backup. The destination directory is mode
0700 and files are mode 0600. **These permissions are not encryption.** Store the
backup on encrypted storage, copy it to independent storage, and keep it outside
Git and chat uploads. No password is placed in a shell argument.

Check a completed backup later with:

```bash
python3 scripts/setup/backup_keycloak.py --verify /absolute/path/to/the/backup
```

The helper checks the dump header and invokes `pg_restore --list`; checksum
verification detects changed files. Neither is a full restore drill. Validate
recovery in a separate empty PostgreSQL instance before relying on the backup.
Use the saved image, restore globals with a distinct bootstrap administrator, then
restore the database with `pg_restore --exit-on-error --create`. Never restore or
use `--clean` against the live lab as a test. Start Keycloak only after restoring
its database, with its saved upgraded environment/TLS mounts and no realm import.

The existing upgrade plan pins old container IDs and host paths. Recreated
containers need an explicit operator-reviewed recovery selection; simply copying
the plan to a new machine will not make `apply` accept them. Automatic recovery
selection is not implemented by this backup helper. Separate Anka machine,
credential issuer, provider databases, installed root selections and consumed boot
attempts are outside this Keycloak-only backup; it is not a coordinated authority
snapshot or a rollback-protection mechanism.

A realm export alone does not cover the same state. See the official
[PostgreSQL 17 pg_dump](https://www.postgresql.org/docs/17/app-pgdump.html),
[global-object backup](https://www.postgresql.org/docs/17/app-pg-dumpall.html),
[Keycloak export limitations](https://www.keycloak.org/server/importExport), and
[Podman image archives](https://docs.podman.io/en/latest/markdown/podman-save.1.html).
