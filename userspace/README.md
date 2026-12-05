# Anka64 userspace source tree

## Current integration status (2026-12-05)

HB117 selects precompiled guest images and starts a fresh Kernel. The initial acceptance guest exits 42; it is not an interactive installed service. Normal boot never invokes CC2. Broader compiler/library enrichment follows successful real hosted boot acceptance.

SU116/HB117 implementation is delivered; Rust compilation and actual hosted boot
acceptance remain pending on the laptop. See [the current runbook](../SETUP.md#hosted-boot-runbook).
Earlier slice-specific acceptance and limitations below are historical.

This directory is a host-side source mirror, not a filesystem mounted into the
guest. Host paths, logical source names and runtime `(ObjectId, Generation)`
identities are distinct. A pathname never grants authority.

| Directory | Purpose |
|---|---|
| `system/compiler/` | Guest preprocessing, CC2 compilation and static linking |
| `system/services/` | Operating services, including the implemented network stack |
| `bin/` | User programs and explicit compiler/runtime acceptance probes |
| `include/` | Header source supplied as explicit source-bundle members |
| `lib/` | Reserved guest-library location; no complete libc is installed |
| `etc/` | Reserved configuration payload location |

## Protected rebuild path

From the repository root:

```sh
cargo run --release -- rebuild --run userspace/bin/protected_pointer_probe.c
```

The command builds accepted tool lineage once, runs guest preprocessing and the
protected ABI-2 compiler, retries admitted resource growth, publishes exact AOM,
guest-links and optionally executes a current linked receipt. Compilation,
publication and execution are distinct authority decisions. This is the current
protected path; it is not full ISO C or a Unix ABI.

`--include FILE` adds an explicit bundle member. The CLI uses **exact basenames**
for lookup, including the operands of `#include`; it does not search host include
directories. `--input FILE --run` provides an explicitly authorized bounded input
image to the spawned child. No input or NIC authority is inherited by name.

Phase 10.8 is closed: the protected packet/TCP/socket/HTTP path serves `/alive`
through the virtual NIC, with the original CC_B stack retained as a regression
oracle. Its final closure and the required post-malloc review are recorded in
[DN-71](../DESIGN_NOTES.md#dn71-status).

The accepted `bin/storage_upload.c` probe is compiled through CC2 and uploads real
linked compiler output to a durable host file through typed sockets, NIC DMA and
guarded localhost TCP. Its test harness supplies exact requests and trusted test
evidence; placement in `/bin` conveys no storage grant. The guest Select and upload
probes have separate acceptance scripts. Run the current upload witness with
`bash scripts/check-anka110-guest-artifact.sh --real` from the repository root.

Artifact upload, charged retrieval and fresh live launch are accepted. RR110 also
passed independent bounded guest/service restart: the precompiled download pump
and target are persisted before the compiler/lineage is destroyed. Fresh boot
admission reconstructs the guest; the retained target runs through the real
socket/NIC/file path without recompilation. Reproduce with
`bash scripts/check-anka110-stored-restart.sh --real`. The real witness passed in
92.13s; the subsequent full release suite passed 1,949 tests with 0 failures and
20 ignored. These are historical RR110 results; RR110 is accepted and merged to `main`.
There is no general guest filesystem/CRUD, whole-machine reboot integration,
S3/Ceph backend or production credential provider in this source tree. See [DN-72](../DESIGN_NOTES.md#dn72-status) for current
evidence and [the root README](../README.md) for commands.

## Legacy development monitor

`anka dev` remains the Phase 9 development monitor. Its CC_B bootstrap compile
route and logical-install-path mapping are separate from `anka rebuild`:

```text
anka64> compile bin/hello.c
anka64> run /bin/hello
```

The original network services use explicit legacy mappings, device capabilities
and IPC. They are implemented software, but their original CC_B tests do not
certify their rebuild as protected CC2 applications. Keep the original stack as a protocol regression reference.

## Current hosted identity path and next priority

LK110 is accepted and merged: all ten real Keycloak/holder/local-grant/CC2/
typed-socket/NIC/file cases passed, including final E11 content checks. The hosted
Rust/Python adapters verify ordinary-client evidence; credentials do not become
guest authority by name. Production live and boot admission remain disabled.
The separate real acceptance is documented in
[LK110 acceptance](../docs/ACCEPTANCE.md#lk110-laptop-acceptance). BR110 hosted readiness
is accepted and merged; IE110 hosted candidate inspection subsequently passed
laptop acceptance and is merged by user confirmation. The latest full release library suite
is 2128/0/22 in 270.84s; see [IE110 evidence](../INSTALLATION_ENROLLMENT.md#accepted-laptop-evidence-2026-11-30).
These host commands add no guest filesystem, credentials or enrollment authority.

The agreed sequence is [boot completion, then guest compiler enrichment](../DESIGN_NOTES.md#boot-then-compiler-plan).
The trusted bootstrap must work before guest compilation. Compiler language,
diagnostics and explicit library/header improvements follow; general guest file
CRUD and threads/SMP retain their own OS contracts.

Hosted SU112 setup issuance is now accepted by the focused laptop gates and merged;
[the evidence index](../docs/ACCEPTANCE.md#su112-laptop-acceptance) records its scope.
All nine [real existing-Keycloak/issuer cases](../docs/ACCEPTANCE.md#su112-real-acceptance)
passed; exact installation publication remains pending. These host tools add no guest credentials, filesystem or boot authority.


Current hosted setup uses the accepted SU113 Rust owner continuation and SU114
local-permit adapter. SU115 adds provider checkpoints and an exact durable journal;
current live provider publication and guest boot admission remain unfinished. Guest compiler/file-CRUD scope is unchanged. See
[the current checkpoint](../docs/ACCEPTANCE.md#current-checkpoint) and
[Linux/macOS/native boundaries](../SETUP.md#hosted-and-native-platforms).

The current hosted boot integration and remaining acceptance are tracked in
[the complete boot path](../SETUP.md#hosted-boot-critical-path);
this directory does not supply enrollment or boot authority.
