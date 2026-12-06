# Anka64 boot complexity and FPGA suitability: current assessment

**Assessment date:** December 5, 2026 (America/Chicago)
**Author:** Codex, following discussion with Engin Atik
**Status:** Provisional engineering assessment, not an accepted architecture change

**Subsequent integration update (December 5):** the operator connection and RM118
are merged. The observation-expiry repair passed laptop Python, focused Rust,
2,202 full library tests (zero failed, 22 ignored), build and seven CLI checks.
A second reviewed runtime migration preserved enrollment and failed-attempt
history. Real public guest boot to exit 42, fresh-process restart and revoked-run
denial all passed; the grant is deliberately revoked. The repair and this evidence
update were subsequently confirmed merged on December 6. See [accepted evidence](../ACCEPTANCE.md#hb117-live-accepted).
The earlier serial 2 failure remains recorded; its generic log does not establish
the expiry race as its only possible cause. This addendum establishes bounded
hosted target execution, not performance, sustained interactive services or FPGA
results. The mechanism assessment retains its original source scope.

## Judgment

Anka64 has a defensible boot-security core, surrounded by more hosted orchestration than we have demonstrated is necessary. Some current steps protect essential properties. Others arise from composing separately developed reference implementations and acceptance mechanisms. We should not presume that every hosted step belongs in the eventual native machine.

The original immediate goal was actual public hosted boot: an enrolled machine obtains current permission, consumes a fresh attempt, loads the selected guest under Kernel accounting, and executes it. The subsequent live run met that bounded goal, including restart and revocation. This execution evidence supplements component and regression tests; it does not establish that every hosted mechanism is necessary for a native machine.

This assessment may change with execution evidence, measurements, threat-model decisions and available technology. Technological progress may change the cost or feasibility of a mechanism; it does not, by itself, prove that a security obligation has been satisfied.

## Evidence and limits

The developer confirmed that the hosted implementation and subsequent documentation update were merged to main. Reported laptop validation includes 2,198 passing release library tests, zero failures and 22 ignored tests, plus 23 focused Rust tests, 43 Python checks, a successful release binary build and seven compiled CLI checks. These counts overlap and must not be added.

At the original assessment, real SU116/HB117 enrollment and public boot acceptance had not been reported. Enrollment subsequently committed; successful public boot, fresh-process restart and revoked-run denial were then reported and accepted as recorded above. Earlier real Keycloak, issuer and guest/file witnesses remain separate evidence.

This assessment examines the supplied source snapshot, particularly the public Rust boot path, Python boot worker, provider boot transitions, private IPC and loopback storage transport. It is not a complete security audit, a hardware implementation study or a performance benchmark. No source was changed and no Rust compilation or tests were run for this assessment.

The earlier informal estimate of “0–500 additional runtime lines” is withdrawn as an engineering forecast: it was not supported by a complete analysis of the remaining execution path. The useful distinction is between unexercised implementation, concrete integration defects and genuinely missing requirements.

## Installation and ordinary boot must remain distinct

Installation may require a person, an existing Keycloak deployment, credential issuance, explicit Anka permission and durable enrollment publication. Those operations should establish the installation that subsequent boots use.

The implemented ordinary boot path uses machine mTLS and current Anka permission. It does not perform a browser login, administer Keycloak or compile a guest. Importing hosted helper modules with login-related names does not mean that boot performs personal authentication.

An enrolled machine does not automatically have permission to execute every image. Conversely, checking its current execution permission does not inherently require repeating personal enrollment. Disabling a person in Keycloak must not be described as revoking an independent machine grant unless that policy relationship is explicitly implemented.

## Essential properties and replaceable mechanisms

| Present mechanism | Required property in the selected profile | Native/FPGA assessment |
|---|---|---|
| Machine authentication and selected image/runtime binding | Establish which machine may execute which exact content under which policy | Retain the property; choose concrete key-custody and verification facilities for the target |
| Fresh attempt and durable consumption | A consumed authorization cannot become usable again through reset or restored local state | Retain under the selected one-use policy; volatile FPGA state alone is insufficient across reset |
| Image and dependency validation | The admitted bytes match authenticated selection and cannot be substituted afterward | Useful at load and custody boundaries; hardware hashing is one possible implementation, not an established design |
| Kernel accounting and fresh capabilities | Memory and execution are admitted without resurrecting stale authority | Central to Anka64 and relevant to hardware implementation |
| Python subprocess, private pipes, process supervision | Bound and correlate the hosted supplier's work and responses | Host-specific realization; an isolated native supplier would require equivalent protections through its own interface |
| File ownership, inode checks and runtime-binary pinning | Preserve trusted inputs and detect replacement in the hosted filesystem | Replace with the target's authenticated configuration, loader and custody model; do not port filesystem checks mechanically |
| Repeated provider RPCs and TLS establishment | Obtain authority observations within the declared freshness limits | Freshness matters; the current connection/query pattern is not an architectural invariant |
| Loopback TCP bridge and host-file comparisons | Exercise and validate the complete hosted guest-download composition | Useful reference and acceptance machinery; not automatically required for native local-image boot |
| Provider SQLite transactions and journals | Serialize durable authority transitions and retain uncertain or consumed effects | A reference implementation of the obligation; SQLite is not required on the board, and same-host storage does not defeat whole-provider rollback |

A process or container boundary does not by itself create an independent rollback domain. The chosen deployment must identify which state remains trustworthy when guest, local installation or provider state is restored.

## Concrete simplification candidates

### 1. Retain an authenticated connection instead of reconnecting for every RPC

**Observed:** `boot_worker.Session.request` creates a TCP connection and TLS session for each actual provider request. Some current-authority checks use a short cache; cache misses and forced checks still invoke that request path.

**Assessment:** Fresh authority does not inherently require fresh transport establishment. A retained authenticated connection could preserve per-request correlation, deadlines, exact scope and server-side policy checks while reducing connection work.

**Required evidence before changing it:** Define connection loss, server restart, credential expiry, cancellation, bounded buffering and request ownership. Reconnection must not replay an uncertain mutation or refill budgets.

Keeping a connection is different from extending a permission's lifetime. Replacing current checks with a boot-long lease would change revocation semantics and needs an explicit policy decision.

### 2. Validate content at actual custody boundaries

**Observed:** Python hashes installed images. Rust checks bootstrap content, storage content and the downloaded target. The Rust reply verifier also reopens the host target file and compares returned payload bytes against that local source.

**Assessment:** Several checks protect different boundaries and may be necessary. However, a general network-boot receiver should not require a second local copy of the source file merely to verify the received bytes. That comparison is a hosted validation mechanism, not a universal boot obligation.

A simpler implementation could validate bytes as they enter protected custody, retain an exact binding to that custody, and verify at subsequent transfers or admission boundaries where substitution remains possible. Hashing once is insufficient if another agent can change the bytes afterward.

**Required evidence before changing it:** Identify each writer and custody transition; show that removing a check leaves no unchecked substitution interval. Preserve authenticated digest selection, dependency validation, range accounting and execution admission. A digest alone is not an execution grant.

### 3. Justify reservation and consumption as separate transitions

**Observed:** The worker reserves an attempt before the Rust restart path finishes bootstrap preparation and validation. The restart path consumes that attempt before bootstrap execution. Provider restart fences reserved attempts; consumed effects are retained.

**Assessment:** This separation may protect required concurrency, accounting or recovery properties. It is not yet established that every boot profile needs both operations. A smaller profile might prepare and validate inputs first, then perform one atomic authorization-and-consumption operation.

**Required evidence before changing it:** Determine exactly what reservation protects, including competing requests, stale policy, resource expenditure, crash points and lost replies. Collapsing the transitions would require revising and revalidating the affected Kleis contracts. This assessment does not authorize treating the existing reservation as redundant.

### 4. Separate boot admission from a mandatory network transport

**Observed:** The hosted witness uses a precompiled guest download bootstrap, typed sockets, virtual NIC traffic, a loopback TCP bridge and a host-file backend before admitting the target.

**Assessment:** This is useful evidence for the network-loaded profile. A native machine loading an authenticated local image need not fabricate a network transfer merely to reproduce this witness. Local and network sources should satisfy the relevant content, custody, accounting and final-admission requirements through explicitly defined profiles.

**Required evidence before changing it:** State which loading profile is selected and test that profile's actual path. Local-image acceptance must not be presented as network-path acceptance, or vice versa. The current loopback bridge is not already a board-to-remote-storage transport.

## What can be useful in an FPGA implementation

Repeated authority checks can be useful even when repeated remote requests are not. A fabric can, in principle, compare each transaction against protected local state: authority generation, rights, object bounds, lifecycle state and the applicable boot incarnation. These are architectural checks, not inherently TLS operations.

The relationship between that local state and external policy still needs a defined update and freshness mechanism. A local check cannot discover an external revocation that has not arrived. Neither a lease nor a revocation channel should be assumed to solve that problem without specified failure behavior.

A native design must also avoid circular bootstrap dependencies. If boot authorization requires a network service, that service and its required authority must be available before the workload it authorizes. It cannot depend on successfully booting that workload first. The same applies to crypto, clocks, entropy, key access and persistent state.

Wide identity fields are not a reason to narrow authority identifiers into machine words. The architecture should preserve the selected identities exactly; concrete hardware widths, comparison costs and storage layouts are implementation questions. The generic model's support for wider bitvectors is not a claim that a finite hardware device supports every width without cost.

“Replace the hosted adapter” therefore names work to do; it does not establish that native boot is solved. Concrete suppliers and their failure assumptions must be identified for the selected board or deployment.

## Engineering priority

The development process accumulated individually defensible mechanisms without demonstrating their complete public composition soon enough. That is an integration failure in how the work was organized, even if many components are useful.

The original priority was to execute the configured hosted path and address concrete failures. That bounded acceptance is now complete. Preserve its evidence and review the repairs; future simplification requires measurements and explicit custody/authority analysis rather than another prerequisite document.

Before adding a new layer, identify the exact missing obligation. Before removing a layer, identify the property it currently enforces and where that property will remain enforced. Track runtime changes separately from tests, fixtures, operator tooling and documentation; aggregate line count obscures the actual boot dependency burden.

The hosted completion criterion was actual selected guest execution through the public command, a fresh-process restart with a distinct consumed attempt, and denial after revocation without undoing retained effects. The reported live run now satisfies it. The initial exit-42 guest establishes bounded hosted execution, not a sustained interactive OS or native/FPGA boot.

## When to revise this assessment

Revisit the conclusions when any of the following supplies new evidence:

- The real hosted boot run reveals missing connections or unnecessary work.
- Measurements show where boot time, network exchanges, hashing or durable writes are spent.
- A custody analysis proves that a verification pass is redundant—or exposes a gap it currently masks.
- Formal analysis establishes whether reservation and consumption must remain separate.
- The deployment chooses online-only versus explicitly bounded offline operation, or changes revocation and rollback assumptions.
- A concrete native target supplies different key custody, storage, network, crypto or reset facilities.
- New technology changes a mechanism's cost or feasibility enough to justify a different implementation.

Future revisions should state which evidence changed, which conclusion changed and whether the security contract changed. Preserve this dated assessment as the record of what was understood at this point.

## Source basis

Implementation observations were made against the supplied archive `Archive(20261205-073615).zip`, with subsequent documentation-only updates. No Git commit identifier was established for this assessment.

Principal inspected source files:

- `src/anka64/hosted_boot.rs`: public boot composition, content checks and admission evidence.
- `src/anka64/hosted_boot/ipc.rs`: embedded worker supervision and correlated dialogue.
- `src/anka64/hosted_boot/transport.rs`: loopback transport and storage evidence checks.
- `src/anka64/hosted_boot/hash.rs`: full-image hashing.
- `scripts/setup/boot_worker.py`: machine authentication, selection checks, RPC lifecycle and attempt journal.
- `scripts/enrollment_provider/boot_authority.py`: grant, reservation, consumption, current checks and restart fencing.
- `scripts/enrollment_provider/store.py`: serialized persistence and startup handling.
- `src/anka64/os/compiler_retry/publication/consumer/published/storage/restart.rs`: bootstrap validation and consumption boundary.

This is an assessment of those mechanisms, not a claim that every potential simplification has been proved safe or that a particular FPGA technology has been evaluated.

Source archive SHA-256: `54e8a5980dd02c26e15064e04e473a396038a917da5fd870e08855b1bd2b7236`.
