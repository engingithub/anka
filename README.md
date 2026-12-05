# Anka64

**A computer architecture built around explicit authority, an inspectable
toolchain, and executable security contracts.**

Anka64 is a custom 64-bit architecture with a Rust reference implementation,
an authority-enforcing memory fabric, an operating-system runtime, a network
stack, and a self-hosting C-subset toolchain. It is a serious systems engineering
project aimed at a deployable secure computing platform, with server and
data-center workloads as a long-term objective.

## Installation and boot

`anka setup` prepares a private machine identity. Operator-selected existing
Keycloak trust and local Anka permission allow `anka setup handoff` to perform one
personal sign-in and publish the exact enrollment through the provider.
`anka boot --directory PATH` then uses machine mTLS, a current image/runtime grant,
and a separately retained one-use attempt to start a fresh Kernel and execute the
selected guest through the typed-socket/NIC/TCP/file download path. Normal boot
opens no browser, administers no Keycloak realm, and invokes no compiler.

**SU116/HB117 and the operator connection/live workflow are merged to `main`.**
The latest laptop operator gate passed **28 Python checks**; the earlier hosted-boot
gate passed **44 Python checks**. These suites overlap. The existing boot-identity and hosted-boot Kleis gates also
passed. The earlier HB117 runtime gate passed 23 focused Rust tests,
**2,198 release library tests (zero failures, 22 ignored)**, the release build and
seven compiled CLI checks. See [evidence and provenance](docs/ACCEPTANCE.md#hosted-live-connection).

The existing Keycloak enrollment upgrade passed laptop `apply`/`status`.
PostgreSQL/Keycloak backup completed and file integrity was verified; a full restore
drill remains untested. The reviewed connection is now installed with the old
selection retained. **Real public enrollment committed and boot permission was
granted at provider version 2.** The first boot reserved serial 1 and stopped
before consumption: no guest success, restart or revoked-run denial is established.

The read-only artifact opener repair passed laptop validation: **four new Rust
regressions and all 92 artifact-module tests**, with overlap. RM118 now supplies
[reviewed runtime migration](SETUP.md#runtime-migration), preserving the enrollment
draft, original executable and attempt history. Its new Kleis gate passed **35
positive witnesses and 35 hostile disproofs**. The laptop candidate build passed
**2,202 library tests (22 ignored)** and seven CLI checks. A Python test clock
fixture was corrected after the laptop failure; its rerun and real execution remain pending. Do not rebuild the original executable
in place, rerun enrollment or edit runtime hashes by hand.

**Real hosted boot, fresh-process restart and revoked-run denial remain pending.** The initial acceptance guest is a bounded CC2-compiled exit-42
program. Passing component tests or staging a connection does not establish that
public execution result.

## Why Anka64 matters

The project's hypothesis is that inherited complexity can be removed rather
than carried indefinitely into the next system. A coherent architecture may
offer a smaller base to understand and verify, with less unnecessary overhead.
Those security and efficiency goals must be earned through implementation,
formal reasoning, and measurement.

Anka64 makes that hypothesis concrete at three connected boundaries:

- **Memory and execution:** knowing an address does not grant access. Object
  identity, authority, and physical placement are separate. Protected pointers
  carry metadata and lifetime information; copying integer bits cannot create
  pointer authority.
- **Processes and devices:** CPU, driver, and DMA operations are subject to
  explicit authority. Delegation can narrow permissions, and revocation must
  prevent stale authority from authorizing later transactions.
- **The software supply chain:** source bundles, guest compilation, linking,
  artifact publication, and execution have distinct contracts. Producing bytes
  does not grant permission to execute them. The rebuild path records the exact
  sources, tools, dependencies, and artifact identity it used.

The value sought is a system whose security boundaries can be stated and
examined across the whole stack. Novelty for its own sake is not the goal.

## A working implementation with demanding clients

The compiler, operating-system services, network stack, and hostile programs
exercise the architecture as real clients. Each new layer has exposed defects
and forced the abstractions beneath it to become more precise.

| Area | Implemented evidence |
|---|---|
| Machine and fabric | Custom ISA, protected object transactions, generation-qualified authority, placement management, modeled multicore and DMA agents |
| Operating environment | Process creation and supervision, IPC, protected calls/returns and event contexts, capability-mediated device operations |
| Networking | Ethernet, ARP, IPv4/ICMP, UDP, TCP, sockets, and an HTTP service that has demonstrated the original CPU-to-HTTP `/alive` path |
| Toolchain | Guest preprocessing, AOM object emission, guest static linking, and a concrete `CC2_0 → CC2_1 → CC2_2` byte-identical fixed point |
| Protected applications | Typed byte/word access, checked pointer arithmetic, local-frame lifetimes, protected calls and spills, typed console input/output |
| Protected allocation | Shared allocation/free service, supported C `malloc/free`, initialized heap/local storage, cleanup and independent-client reuse with stale-alias rejection |
| Compiler resources | Charged source/tool custody, protected ABI-2 producer, bounded output retry, retained artifacts and atomic publication; described workspace tables exercised by real guest CC2 |
| Module composition | Separately compiled protected C modules, merged frame metadata, ordered dependency receipts, publication and ordinary process execution |
| Durable compiler artifacts | Receipt-bound export and CC2 guest upload through the virtual NIC to a host-file store, including lost-reply recovery, charged retrieval and fresh live/restart launch |
| Formal development | Kleis/Z3 contracts, positive witnesses, and deliberately false claims that must be explicitly disproved |

The original MC68000 implementation remains in the repository as the project's
experimental foundation. Active architecture and toolchain development targets
Anka64.

<a id="current-checkpoint--hosted-boot-implementation-delivered"></a>
## Current checkpoint — hosted boot implementation merged

The merged SU115–HB117 implementation connects authenticated provider checkpoints,
exact enrollment publication, full-width boot interfaces, immutable selected image
loading and durable one-use machine boot authority to the ordinary public command.
[Central acceptance evidence](docs/ACCEPTANCE.md#hosted-live-connection) records the passing
laptop suite, earlier formal checks and the failed first real boot and remaining acceptance.
External identity remains 256 bits end-to-end; the generic authority core also has
an arbitrary-width representation and a 1024-bit test. No legacy u64 adapter is
used to narrow the hosted identity.

Earlier accepted work includes the protected compiler/runtime, guest artifact
upload/download, stored restart, Keycloak identity verification, local grants,
and the real LK110 guest/file bridge. These are foundations, not evidence that the
new public boot command has already passed. Broad Phase 10.9 authority/supply-chain
closure and 10.10 deployment/retention work are not declared complete by this delivery.

The RM118 candidate has passed the laptop Rust/build/CLI gate in a separate Cargo
target. Next, rerun the corrected Python gate, explicitly review/install/authorize
the runtime migration, then require real boot/restart/revocation acceptance with
fresh attempts. The read-only artifact fix has passed its laptop gate. After that, enrich the guest compiler, explicit
libraries and initial services. File CRUD, threads/SMP, remote TLS storage and native
FPGA boot retain their separate contracts and validation work. See
[the boot-to-compiler plan](DESIGN_NOTES.md#boot-then-compiler-plan).

## Build and explore

These commands are for a development checkout. Preserve the existing instance-02
`target/release/anka`; rebuilding it changes the digest pinned by that draft.
Use a separate checkout for general development; for this migration use the
isolated build command in [SETUP.md](SETUP.md#runtime-migration).

Use a Rust toolchain supporting edition 2024 and Cargo. From the repository root:

```sh
cargo build --release
./target/release/anka dev
```

Inside the development shell:

```text
help
compile bin/hello.c
run /bin/hello
```

The shell's basic compile path lazily bootstraps CC_B. The CC2 rebuild and
protected-module path has separate acceptance tests; a shell hello program is
not its completion gate. See [the userspace guide](userspace/README.md).

The ordinary protected path is available separately:

```sh
cargo run --release -- rebuild --include shared.h --run main.c helper.c
```

For the accepted finite-input HTTP application witness:

```sh
bash scripts/check-anka108-http-application.sh --real
```

That script runs focused formal/runtime checks and the explicit real guest HTTP
witness. Long real witnesses are deliberately ignored by the ordinary test
runner and must be selected explicitly. To reproduce the historical Phase 10.8
closure gate (distinct from the RR110 acceptance gate):

```sh
bash scripts/check-anka108-closure.sh --final
```

The final command checks the formal prerequisites, runs the ordinary release
suite serially, and discovers and executes the ignored guest witnesses. Each
successful ignored witness has a log under `target/anka108-closure/`; rerunning
the command can reuse it for the same compiled test binary and inputs. The
older `--real` mode is a focused integration check.

Formal gates require Python 3, Kleis with Z3 support, and the matching standard
library. Override `KLEIS_BIN` and `KLEIS_ROOT` for the scripts, or run one gate:

```sh
python3 scripts/check-anka108-gates.py \
  --kleis "$HOME/.cargo/bin/kleis" \
  --kleis-root /path/to/kleis \
  --only-http-application
```

The root must contain `stdlib/prelude.kleis`. Hostile gates succeed on explicit
disproofs; errors, unknown results, and timeouts do not count as proofs.

## Read the architecture and work on it

| Location | Purpose |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | Architectural rules, trust boundaries, implementation facts, and roadmap |
| [DESIGN_NOTES.md](DESIGN_NOTES.md) | Dated decisions, alternatives and deferred work; historical “next” entries retain their original context |
| [SETUP.md](SETUP.md) | User setup, issuer workflow, real acceptance and boot limitations |
| [KEYCLOAK_DEPLOYMENT.md](KEYCLOAK_DEPLOYMENT.md) | Operator client/profile provisioning and the [local Podman runbook](KEYCLOAK_DEPLOYMENT.md#local-podman) |
| [INSTALLATION_ENROLLMENT.md](INSTALLATION_ENROLLMENT.md) | IE110 installation, rotation and recovery contract and inspection CLI |
| [ENROLLMENT_PROVIDER.md](ENROLLMENT_PROVIDER.md) | EP110 contract, supervised integration and developer identity-input workflow |
| [docs/ACCEPTANCE.md](docs/ACCEPTANCE.md) | Current evidence and historical BR110/LK110 acceptance records |
| [PERFORMANCE.md](PERFORMANCE.md) | Xcode profiling procedure, measured SC110 results and measurement limits |
| [src/anka64/](src/anka64) | Rust machine, fabric, operating environment, toolchain adapters, and tests |
| [userspace/](userspace) | Guest compilers, services, headers, and application sources |
| [theories/](theories) | Executable Kleis contracts and hostile witnesses |
| [scripts/](scripts) | Formal gate runners and development build helpers |

Development is **formal-first**: specify the architectural contract and hostile
witnesses, pass the relevant Kleis gates, implement a bounded piece, then demand
concrete execution evidence. A fixed point proves reproducible bootstrap
closure; it does not by itself prove every compiler transformation correct.

The current reference runtime depends on a trusted host. FPGA realization
and an Apple Silicon/Metal execution prototype are planned directions, not
implemented backends. They require refinement against the reference machine,
including authority, synchronization, memory ordering and observable timing.

Directory READMEs retain their local interfaces and commands. Current acceptance
results and their provenance are centralized in [docs/ACCEPTANCE.md](docs/ACCEPTANCE.md).
Dated assessments and earlier checkpoint records retain their historical scope.
