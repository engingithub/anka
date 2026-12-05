# Anka64

**A computer architecture built around explicit authority, an inspectable
toolchain, and executable security contracts.**

Anka64 is a custom 64-bit architecture with a Rust reference implementation,
an authority-enforcing memory fabric, an operating-system runtime, a network
stack, and a self-hosting C-subset toolchain. It is a serious systems engineering
project aimed at a deployable secure computing platform, with server and
data-center workloads as a long-term objective.

## Installation and boot

`anka setup` prepares one private machine key/CSR; `anka setup status` inspects it
without mutation. **`anka setup login`** now selects the host administrator's
root-installed deployment profile, opens the system browser and verifies an OIDC
Authorization Code + PKCE sign-in. No manual token files are required.

Preparation reports `prepared_not_enrolled`; sign-in reports
`authenticated_not_enrolled`. Both exit **3** because machine enrollment and boot
remain unavailable. Tokens are discarded, and a successful login is never local
Anka authority. `anka boot` explicitly refuses without starting a guest.
See [SETUP.md](SETUP.md) and the operator's
[Keycloak deployment guide](KEYCLOAK_DEPLOYMENT.md).

Users will not prepare three identities, paste tokens or run the enrollment
acceptance harness to install Anka64. Those are developer fixtures. Setup and boot
use an existing externally administered Keycloak deployment and never create a
realm or require Keycloak administrator credentials. Hosted browser login is
implemented. `anka setup enroll` now adds fresh-login reference certificate issuance;
`anka setup reconcile` inspects an uncertain issuer outcome with separate fresh
authorization. These commands still exit **3**, create no enrollment or boot grant,
and passed focused laptop acceptance. The SU112 core is merged, and all nine
[real Keycloak/issuer acceptance cases](docs/ACCEPTANCE.md#su112-real-acceptance)
subsequently passed. Exact enrollment publication and production registration remain pending. Broad guest compiler enrichment still
follows completion of boot.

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

## Current checkpoint — hosted setup login accepted

The developer laptop passed 40 Python setup checks, eight focused Rust tests,
a release build and four compiled CLI checks. **Real personal browser sign-in
also succeeded** against the explicitly provisioned local Podman Keycloak lab.
Setup discarded credentials and correctly reported that the machine is not enrolled
or boot-authorized. See [the observed result](docs/ACCEPTANCE.md#su111-real-login).

Phase 10.8 is closed and merged. Phases 10.9–10.10 remain open: the bounded artifact,
restart, local-authority, Keycloak/guest/file, hosted readiness and enrollment
reference checkpoints are accepted, while production enrollment and boot are still
unfinished. The latest reported full release suite remains the IE110 checkpoint:
**2,128 passed, 0 failed, 22 ignored**. The developer confirmed the setup/integration and consolidated documentation
merged to `main`. No new full-suite run is inferred from focused setup acceptance. [Acceptance history](docs/ACCEPTANCE.md) records the
specific formal, runtime and real-system evidence without adding overlapping counts.

Anka64 cannot control Keycloak. Setup and boot consume ordinary identity-service
responses and never administer its realm, users, keys or policies. Anka's own
entitlement and admission decisions remain separate. The explicit Podman lab
helper is operator provisioning, never part of normal setup or boot.

## Next priority — boot completion, then guest compiler enrichment

1. The [SU112 Kleis contract](SETUP.md#setup-enrollment-contract) now specifies
   the live login/action/machine-key binding, separate local issuance permission,
   exact credential outcome, one-use candidate handoff and read-only reconciliation.
   The laptop passed 267 positive / 267 hostile Kleis checks, 91 Python checks,
   nine focused Rust tests, the release build and six CLI checks; SU112 is merged.
   The subsequent 125 Python checks and all nine real existing-Keycloak/issuer
   cases passed; [accepted scope](docs/ACCEPTANCE.md#su112-real-acceptance).
   The real-acceptance/operator follow-up is also merged. Public login reports never become grants.
2. SU113's [formal gate](SETUP.md#setup-handoff-contract) passed on the laptop
   (124 positive / 124 hostile). Its [private runtime adapter](SETUP.md#setup-handoff-runtime)
   passed 183 Python checks, ten focused Rust tests, a release build and six CLI
   checks on the laptop and is merged. The [ordinary-client refinement](SETUP.md#hosted-holder-acquisition)
   implements `anka setup handoff`: one interactive login, private code redemption
   with the issued certificate, and phase-zero proposal inspection. It is merged
   after laptop acceptance: 214 Python, eleven Rust, release build and seven CLI checks.
   The new [private Rust continuation](SETUP.md#private-rust-continuation) imports
   the live IE110 owner and closes on missing local approval. Rust acceptance for
   this change and real SU113 acceptance are pending. Next connect authenticated
   local approval/checkpoint/journal to EP110 publication and derive BR110 inventory.
   Complete real enrollment-path acceptance and independently retained current-state,
   installation rollback, provider recovery and authenticated epoch handling.
3. Complete independently retained one-use boot-attempt consumption, current local
   boot/workload policy and final boot/read/execute admission, including crash and
   uncertain-outcome recovery. Package or explicitly supply the trusted dependencies;
   Hosted Linux and macOS are required targets; future native/FPGA network boot
   must provide equivalent trusted suppliers without Python, a host OS or guest
   compilation. See [platform boundaries](SETUP.md#hosted-and-native-platforms).
4. After boot acceptance, enrich the guest compiler's supported C subset, diagnostics,
   explicit headers/libraries and measured generated-code costs. Preserve the CC2
   fixed point and protected ABI. Guest file CRUD, threads/SMP and remote TLS storage
   keep their separate contracts.

The three-holder enrollment harness remains developer acceptance tooling, not the
installer. Personal setup login is distinct from normal machine boot. See
[the boot-to-compiler plan](DESIGN_NOTES.md#boot-then-compiler-plan) and
[compiler backlog](DESIGN_NOTES.md#toolchain-compatibility-backlog).

## Build and explore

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

Documentation now has **23 Markdown files**, down from 25. Two redirect-only pages
were removed after their CLI messages were updated to name the consolidated guides.
Directory READMEs retain their local interfaces and commands; acceptance counts are
centralized rather than copied into each directory.
