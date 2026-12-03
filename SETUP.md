# Installing and booting Anka64

Installation belongs in Anka64 itself. A normal user must not assemble enrollment
JSON, paste access tokens into commands, supply three holder identities, or run the
EP110 developer acceptance harness to boot a machine. The reference installation
entry point is **`anka setup`**. Local identity preparation and browser sign-in
are implemented; complete enrollment and boot are not yet available. The operator
provisions the existing realm/client using [KEYCLOAK_DEPLOYMENT.md](KEYCLOAK_DEPLOYMENT.md).

## Current implemented step: SU110 hosted preparation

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
false authority flags. Later `status` cannot replay the login. Current entitlement,
holder-bound credential issuance and production registration remain unavailable;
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
| Enroll installation | Obtain separate local installation authorization and a machine certificate/credential from the configured issuer; publish the exact installation through the independent provider. | Reference IE110/EP110 interfaces exist; production supplier registration, independent retention/rollback/epoch acceptance and credential issuance integration pending. |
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
