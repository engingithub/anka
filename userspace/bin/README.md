# /bin

## Current integration status (2026-12-05)

`storage_download.c` is the precompiled HB117 download bootstrap, driven through the actual typed-socket/NIC/TCP/file path before selected guest admission. Offline image building is explicit; normal boot never compiles this file.

SU116/HB117 and the operator-selection/provider-trust connection are merged to
`main`. The latest laptop Python gates and the existing boot Kleis gates passed;
see [current evidence](../../docs/ACCEPTANCE.md#hosted-live-connection).
Instance 02’s connection is installed and real enrollment committed. The first
boot reserved attempt 1 but stopped before consumption. The read-only artifact
repair passed laptop validation: four new regressions and all 92 artifact-module
checks (overlapping counts). RM118 now implements reviewed runtime migration;
its candidate build passed the laptop Rust/CLI gate. The Python clock-fixture
repair needs a laptop rerun; real boot acceptance remains pending. Preserve the
original executable and retained state; do not repeat enrollment or the live runner.
**Real public hosted boot, fresh-process restart and revoked-run denial remain
pending.** Follow [the runtime-migration runbook](../../SETUP.md#runtime-migration).
Earlier slice-specific acceptance and limitations below are historical.

Ordinary programs and executable acceptance probes. Placement here conveys no
capabilities and does not imply a Unix process or library ABI.

- `hello.c` is a legacy development-monitor program.
- `socket_echo.c` exercises the original exact-peer IPC/shared-buffer socket ABI;
  its client has no NIC capability. It is not yet a protected CC2 socket client.
- `pointer_probe.c`, `byte_pointer_probe.c` and `protected_pointer_probe.c` exercise
  the successive protected pointer/lifetime contracts.
- `typed_input_probe.c` and `typed_output_probe.c` exercise typed byte I/O.
- `malloc_probe.c` exercises supported protected C allocation/free.
- `storage_select.c` is the protected CC2 outbound persistence probe. Its harness
  supplies the admitted peer, frozen request and virtual NIC. It sends a Select,
  calls `sshut()`, and checks the full canonical reply through EOF. Focused runtime
  acceptance passed for both 64-byte and 4-KiB queues, including lost-reply
  recovery after reopening the file; reproduce with `bash scripts/check-anka110-guest-select.sh --real`
  from the repository root. It is not a standalone authenticated storage client.
- `storage_upload.c` is the bounded protected artifact-exchange client. A trusted
  harness supplies one exact length-prefixed request; the compiled guest sends it
  through typed sockets and checks the echoed reply through EOF. The GA110 harness
  reuses it to upload real compiler output to a file via the virtual NIC and
  guarded localhost TCP. Accepted: seven quick tests and the explicit real witness
  (85.09s), including three payload chunks and exact recovery after a lost Publish
  reply and file-service reopen. Run `bash scripts/check-anka110-guest-artifact.sh --real`;
  the script checks the quick witnesses first. Retrieval and fresh launch have
  their own accepted adapters; this upload probe does not confer execution authority.
- `storage_download.c` is the distinct protected AR110 read pump. It sends one
  exact 168-byte command, receives `200 + count` response bytes and waits for real
  EOF before writing the payload into its charged private report. The trusted
  Kernel adapter compares those bytes with authenticated receive custody and
  assembles contiguous ranges under one budget/deadline. Run
  `bash scripts/check-anka110-guest-download.sh --real` for the real CC2/NIC/file
  witness. Downloaded bytes remain non-executable private custody until separate
  SR110 execute admission. RR110 persists this pump before destroying the original
  compiler/lineage, then admits it under fresh boot authority after restart.
  `bash scripts/check-anka110-stored-restart.sh --real` passed the service-only,
  guest-only and combined restart witness in 92.13s, launching the retained target
  to exit 42 without recompilation. This is a bounded adapter, not a guest
  filesystem or a standalone authenticated storage client.
  The LK110 harness also uses this pump with real Keycloak/holder verification,
  the retained local grant, hosted localhost bridge and final E11 content checks.
  All ten cases passed and LK110 is merged. Reproduce with
  `bash scripts/check-anka110-keycloak-bridge.sh --real target/keycloak-bridge-01`
  against the prepared private disposable lab. This does not enable production
  live/boot admission or add general file CRUD.
- `local_initialization_probe.c` exercises initialized local bytes and pointer kinds.

Some probes intentionally fault or reject malformed inputs; their Rust harnesses
supply the required authority and exact expected inputs. Running every file
without its harness is not a regression suite.

Use `anka rebuild` for the protected compiler/publication path. Use `anka dev`
for legacy CC_B monitor examples. Commands and current acceptance are recorded in
[the source-tree README](../README.md) and [DESIGN_NOTES.md](../../DESIGN_NOTES.md).

Boot completion precedes broad guest compiler enrichment in the
[agreed roadmap](../../DESIGN_NOTES.md#boot-then-compiler-plan). These probes remain
explicitly authorized acceptance workloads, not prerequisites that bootstrap
must compile before it can verify a boot.

Current setup/boot acceptance is maintained in [the central checkpoint](../../docs/ACCEPTANCE.md#current-checkpoint); historical guest witnesses above do not
constitute whole-machine boot acceptance.

The current hosted boot integration and remaining acceptance are tracked in
[the complete boot path](../../SETUP.md#hosted-boot-critical-path);
this directory does not supply enrollment or boot authority.
