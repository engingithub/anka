# Future work: post-quantum migration

Recorded 2026-12-17 against Anka64 main
`584245086e79a7d896b378d0485dd576908c645b` (TH141).

## Priority and decision

**Nano 9.3 remains the current priority.** Finish the compiler, dependencies,
file/runtime integration and interactive editor acceptance described in the
[nano milestone roadmap](NANO_MILESTONE_ROADMAP.md). Post-quantum migration is
deferred work, not an additional prerequisite for that milestone. This document
records the intended security boundaries, Kleis work and resource discipline;
it does not begin implementation or select a deployment date.

When this work is activated, migrate TLS, Keycloak credentials and boot identity
through explicit, reviewed cryptographic profiles. Preserve Anka's existing
authority, freshness, revocation and lifetime rules throughout the transition.
Algorithm agility must not become acceptance of an arbitrary algorithm supplied
by an untrusted peer.

No keys, certificates, trust roots, Keycloak realms, enrollment records, installed
runtime selections or boot grants are changed by this documentation. Existing
accepted profiles remain current until a separately accepted migration replaces
them. No post-quantum implementation, Kleis gate or runtime acceptance is claimed.

## Verified starting point

The repository audit found no previously explicit post-quantum migration plan
or acceptance evidence. The current implementation supplies useful authority
and lifecycle foundations, but they do not establish post-quantum protection.

| Area | Current evidence | Migration consequence |
| --- | --- | --- |
| Hosted TLS | Python SSL contexts require TLS 1.2 or later; selected endpoints use certificate verification, pins and machine mTLS. See the [provider transport](../scripts/enrollment_provider/README.md) and [boot worker](../scripts/setup/boot_worker.py). | Record and enforce the actual negotiated profile. A minimum TLS version or an upgraded library alone does not prove post-quantum protection. |
| Keycloak | The [deployment guide](../KEYCLOAK_DEPLOYMENT.md) and [preflight](../scripts/keycloak/preflight.py) use the exact `keycloak-26.8.1-rs256-mtls-v1` profile with RS256/RSA verification. | Token signing, JWKS validation, holder proof and transport must each acquire an explicit compatible profile. |
| Enrollment and boot | [Setup](../SETUP.md) provisions RSA-3072 machine credentials; the [local permit](../scripts/setup/local_permit.py) uses an RSA/SHA-256 signature. HB117 requires current provider authority in addition to machine authentication. | Replace credential formats and verification without recreating enrollment or restoring revoked permission. |
| Signature transport | The [adapter](../scripts/keycloak/adapter.py) accepts 256–512-byte RSA signatures; the [holder](../scripts/keycloak/holder.py) pads its reply to 512 bytes. | These are current RSA-profile assumptions, not suitable general post-quantum buffer limits. Audit framing and every producer/consumer together. |
| Formal assurance | [Keycloak](../theories/anka110_keycloak_adapter.kleis) and [boot identity](../theories/anka110_boot_identity.kleis) contracts consume trusted cryptographic evidence. | Extend the evidence and policy contracts; do not describe a solver result as a proof of an algorithm's quantum resistance. |
| Native/FPGA readiness | [Boot readiness](../theories/anka110_boot_readiness.kleis) tracks dependencies needed before admission. | Supply entropy, trusted verification and protected key custody before starting the guest that depends on them. |

Inventory Python's linked SSL library, the OpenSSL command-line executable and
its providers, and Keycloak's JDK/security providers independently. They can be
different builds. Record exact versions, executable/library identities, enabled
providers, configuration and interoperable wire formats. Existing provider
rollback limitations also remain limitations until separately resolved; a new
signature algorithm does not fix whole-host rollback.

## Separate migration tracks

| Track | Required outcome |
| --- | --- |
| TLS key establishment | Protect newly established session secrets under the selected post-quantum or standardized hybrid profile, including the threat of recording traffic for later decryption. |
| TLS authentication | Validate server and client certificate chains, peer identity and required signatures under the selected trust policy. Post-quantum key establishment does not make a classical certificate signature post-quantum. |
| Keycloak identity | Verify the selected ID-token/access-token and holder-proof profiles, including issuer, audience, client, holder, expiry and authorized keyset generation. TLS protection does not replace token-signature verification. |
| Enrollment and boot | Bind machine keys, issuance, local permits, current provider records and authorized runtime selection to a reviewed successor credential profile. Authentication still does not grant boot permission. |
| Native/FPGA execution | Provide the same accepted cryptographic and authority semantics with an explicit trusted implementation and custody boundary. Hosted OpenSSL cannot remain an undeclared native boot dependency. |

Start the TLS investigation with interoperable TLS 1.3 hybrid key-establishment
profiles. Select an exact standardized profile only after checking its current
specification and support in the pinned endpoints. Do not invent a hybrid
combiner. If a chosen profile requires multiple cryptographic components, all
required components must verify; accepting either one is not equivalent.

NIST FIPS 203 defines ML-KEM for key establishment; FIPS 204 defines ML-DSA
signatures; FIPS 205 defines SLH-DSA signatures. These are candidates for a
review, not algorithm or parameter-set selections for Anka. Their roles differ:
a KEM does not replace a signature. OpenSSL 3.5 added implementations of these
algorithms and hybrid TLS groups, but that availability does not establish what
our installed Python, Keycloak or remote endpoints negotiate or enforce.
See the [primary references](#primary-references).

Review the role and required security level of symmetric encryption, hashes and
content identities separately. A SHA-256 content identifier establishes a byte
binding in its protocol; it does not by itself authenticate the publisher or
grant authority. Do not change every hash width merely because signature formats
change. Any changed identifier format needs an explicit schema and migration.

## Keycloak and boot transition rules

Before choosing a token profile, test the actual pinned Keycloak/JDK/provider
combination and every consuming verifier for the required JOSE/JWK algorithms
and encodings. This plan does not assert that the current Keycloak profile
supports post-quantum JWT signatures. If support is absent, record that as a
blocker; do not disguise another signature as RS256 or introduce a custom token
format without a new reviewed contract.

Retain authenticated key discovery and exact issuer/audience/client/holder
bindings. An unverified `alg`, `kid`, `jku`, `x5u` or issuer field must not choose
a new trust root, arbitrary destination or weaker verification rule. Record
keyset generation, refresh authorization and revocation behavior, including
retained tokens and sessions. Person identity and machine permission retain
their existing separate revocation semantics.

Credential migration must preserve installation identity, enrollment scope,
provider history, runtime/image bindings, revocations and consumed attempts.
Use an authorized prepare/verify/commit/retire transition:

1. Prepare successor keys and certificates in protected custody under current
   operator/provider authority. Bind the old and new credential identities,
   intended roles, policy generation and complete installation scope.
2. Verify the complete new trust and interoperability path without publishing
   new boot permission. Reserve resources before expensive work.
3. Commit the successor selection durably, with an explicit rule for each
   participant and interrupted or partially completed transitions.
4. Retire the previous profile according to the committed policy. Refuse stale
   records, snapshots and old credentials after the cutover condition is met.

Any temporary overlap must be explicitly authorized, scoped and bounded, with
an authenticated retirement condition. It must not create an indefinite legacy
compatibility path. Recovery uses separately authorized current recovery
authority; it must not silently restore an older cryptographic policy, reissue
permission, reset attempt history or refund consumed work. Restoring a backup
does not by itself authorize an old key or provider state.

Define how trust-root rotation and emergency replacement work even when a prior
key is suspected compromised. Do not rely solely on that compromised key to
authorize its successor. Document the provisioning and recovery trust roots,
their custody, audit evidence and retirement procedures.

Apply these rules to issuer TLS, provider TLS, Keycloak TLS, holder proof and
signed enrollment records. Compose future remote artifact/storage TLS with the
[existing remote TLS plan](../DESIGN_NOTES.md#remote-storage-tls-plan); do not
create a second authority system. Reconnection, session resumption and retained
tickets must not preserve a revoked peer/profile or replenish a cumulative
request budget. Define early-data policy explicitly before admitting any
replay-sensitive operation.

## Kleis work before implementation

Add contracts before changing accepted runtime behavior. The following are
proposed theory families, not files or gates delivered by this documentation;
assign a milestone number when the work is scheduled. Use shared core
definitions and separate positive/hostile witness files for each family so
translation cost remains manageable without weakening the propositions.

| Proposed family | Invariants and hostile cases |
| --- | --- |
| `pqc_profiles` | Exact algorithm/parameter/provider/profile identities and roles; authorized policy generation; distinguish key establishment from authentication; reject unknown, substituted or disabled profiles and algorithm confusion. |
| `pqc_transport` | Evidence binds the actual negotiated session, peer, trust policy and required components; refuse prohibited downgrade, missing components, wrong roots and stale resumption state; reconnect preserves current authority and cumulative budgets. |
| `pqc_identity` | Verify complete canonical, domain-separated records with authenticated profile/key identifiers and full issuer/audience/holder/scope bindings; reject key substitution, replay, partial-record signatures and attacker-selected trust. |
| `pqc_migration` | Authorized successor selection, durable commit and retirement; preserve enrollment, revocation, consumed attempts and runtime identity; model crash/restart, mixed participants, root rotation, old snapshots and authorized recovery. |
| `pqc_resources` | Checked lengths and field-width round trips before allocation/verification; profile-valid encodings; atomic quota reservation; bounded cumulative work; exact cleanup/refunds; rejection cannot publish partial credentials or mutate current authority. |

Compose these with existing contracts for
[Keycloak](../theories/anka110_keycloak_adapter.kleis),
[installation enrollment](../theories/anka110_installation_enrollment.kleis),
[setup enrollment](../theories/anka110_setup_enrollment.kleis),
[provider authority](../theories/anka110_enrollment_provider.kleis),
[boot identity](../theories/anka110_boot_identity.kleis),
[hosted boot](../theories/anka110_hosted_boot.kleis),
[runtime migration](../theories/anka110_runtime_migration.kleis) and
[boot readiness](../theories/anka110_boot_readiness.kleis).

Retain the existing gate discipline: named positive witnesses, matched hostile
counterclaims explicitly disproved, no success from unknown/timeout or missing
evidence, and exact selector registration. Pin the Kleis executable and library
versions with the evidence. Prefer shared symbolic terms and smaller contract
files where translation cost requires them; do not replace a failed proof with
an assumed intermediate result.

Kleis establishes the modeled protocol, authority and resource properties given
trusted cryptographic primitives. Algorithm security assumptions, implementation
correctness, entropy quality, constant-time behavior, side-channel resistance
and interoperability need separate evidence. Include standard known-answer
tests and malformed-input tests for the selected implementation.

## Configurable resource policy throughout the path

Distinguish **algorithm-defined sizes and wire-format widths** from
**configurable operational budgets**. An operator cannot make an invalid
signature length valid by increasing a buffer limit. Conversely, the current
512-byte RSA transport limit must not silently cap a new accepted profile.
Version a protocol if its existing field width cannot represent the required
size; never truncate, wrap or reinterpret that field.

Select one explicit policy per role/profile and carry its identity and effective
values through configuration, installer, helper IPC, TLS/HTTP framing, Keycloak
adapter, verifier, provider storage and boot admission. Include the later native
path. Check both producers and consumers; a configurable outer buffer is not
enough if a helper, decoder or storage schema still contains a smaller constant.

| Policy group | Limits to inventory and configure |
| --- | --- |
| Encoded material | Public/private key containers, CSR, certificate, complete chain, JWK/JWKS, token, signature and signed-record bytes; decoded sizes and complete serialized envelopes. |
| Transport | TLS handshake accumulation, fragments, HTTP headers/bodies, IPC frames, queue depth, concurrent connections and pending requests. |
| Parsing and verification | Nesting, item/key counts, certificate/path length and search work, key lookup/refresh, signature/decapsulation attempts and aggregate verification work. |
| Memory and storage | Transient crypto workspace, copies and parser state; live and retained keys/certificates/evidence; per-owner and service-wide reservations; concurrent peaks and durable quotas. |
| Time and retries | Startup and per-operation deadlines, cumulative work/attempt budgets, cancellation and bounded cleanup. Progress output and retries must not reset an overall deadline. |

Compute transport sizes including DER/PEM or JSON/base64 expansion, length
prefixes, certificate chains, all hybrid components, temporary copies and
concurrent operations. Audit integer widths, casts, additions, multiplication,
alignment and units at every boundary. CPU/register width does not imply that
a parser index or wire length has the same range.

Use generous defaults justified by measured representative workloads and their
concurrent peaks. Do not choose numerical defaults before selecting profiles
and measuring them. Validate configurations and provider support before network
or key-generation work where possible. Report an explicit refusal when the
selected policy cannot admit an operation; do not clamp it, silently raise it,
disable validation or fall back to a weaker algorithm.

Enforce reservations atomically before allocation, key generation and expensive
verification. Cancellation and rejection must release transient charges exactly
once, preserve previously published state and retain any required audit or
cleanup obligations. Use the selected cryptographic provider's supported secret
cleanup facilities; resource reclamation alone is not evidence of secret erasure.

Test deliberately small policies and non-default larger policies through every
real entry point, not only direct helper tests. Cover exact fit, one byte over,
overflow/narrowing, malformed length fields, missing/invalid configuration,
caller/callee mismatch, concurrent exhaustion and cleanup after interruption.
Diagnostics must identify phase, selected profile/policy, requested versus
allowed resources with units, and measured high-water usage. Never log private
keys, raw bearer tokens or secret key material.

## Delivery sequence and acceptance

This sequence begins only when scheduled after the current nano work:

1. **Inventory and select profiles.** Recheck standards, errata and exact
   endpoint/provider capabilities. Pin dependencies and Anka adaptations under
   the [third-party library policy](THIRD_PARTY_LIBRARIES.md), including upstream
   version/hash, license, port revision and build recipe. Record unsupported
   deployment combinations as blockers.
2. **Formalize.** Complete the Kleis families and resource preflight design
   before changing verification, negotiation or migration behavior.
3. **Exercise small real paths.** Establish known-answer, encoding, framing and
   interoperability tests before expensive boot or whole-system runs. Measure
   key generation, handshake, signing, verification, retained storage and peaks.
4. **Implement each security track.** Keep TLS establishment, TLS authentication,
   Keycloak tokens/holder proof and boot credentials separately reportable.
   Partial deployment must not be labeled complete post-quantum protection.
5. **Accept migration end to end.** Exercise initial enrollment, fresh-process
   boot, revocation, rotation, crash recovery, bounded transition overlap,
   rejection of retired profiles and unchanged attempt accounting. Include
   wrong peers/algorithms/keys, downgrade attempts, malformed/oversized inputs,
   resource denial and failure without partial publication.
6. **Close native/FPGA dependencies separately.** Build selected native libraries
   through the Anka toolchain when its prerequisites are available. Specify
   entropy and key-custody interfaces, accelerator/DMA authority and observable
   fault semantics. Preserve Rust reference and future RTL conformance; no
   hardware throughput or side-channel claim follows from hosted acceptance.

Retain exact source, provider, policy and tool identities with test logs. Run
focused preflight and conformance checks before slow integration; keep the
current accepted configuration's evidence separate from migration candidates.
Review the full cryptographic dependency and trust closure before claiming
end-to-end completion.

## Primary references

These references identify candidates and design inputs, not accepted Anka
deployment settings. Recheck revisions, errata and interoperability when the
work is activated.

- [NIST approval of FIPS 203, 204 and 205](https://csrc.nist.gov/News/2024/postquantum-cryptography-fips-approved).
- [FIPS 203: ML-KEM](https://csrc.nist.gov/pubs/fips/203/final).
- [FIPS 204: ML-DSA](https://csrc.nist.gov/pubs/fips/204/final).
- [FIPS 205: SLH-DSA](https://csrc.nist.gov/pubs/fips/205/final).
- [OpenSSL 3.5 release notes](https://www.openssl-library.org/news/openssl-3.5-notes/).
