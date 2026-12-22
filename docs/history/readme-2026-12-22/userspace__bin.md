> **Historical snapshot (2026-12-22).** Former `userspace/bin/README.md`. This preserves the pre-refresh explanation and checkpoint history; status claims and commands may be superseded. Relative Markdown links have been rebased. See the [live README](../../../userspace/bin/README.md) and [acceptance records](../../ACCEPTANCE.md) for current guidance.

# /bin

**SA148 first implementation slice:** See [ordinary signal adapter and compiler transport](../../SIGNAL_ADAPTER_RUNTIME.md). The selected target header and ordinary C library passed [local guest acceptance](../../SIGNAL_ADAPTER_ACCEPTANCE.md); trusted terminal/I/O integration remains pending, after [SM149](../../SESSION_AUTHORITY.md).

**TC146 checked integer implementation checkpoint, 2026-12-22:** [implementation and evidence](../../CHECKED_INTEGER_RUNTIME.md) cover C23 checked add/subtract/multiply through both AnkaCC paths. The developer confirmed all 342 positive and 342 hostile Kleis witnesses. Native compiler diagnostics and a fresh pinned audit pass their scoped checks; the audit advances regex to `stdcountof.h` (`lib/regex_internal.h:31`). Exact guest fixed point, protected runs and full Rust regression remain pending on the laptop. This is not functional acceptance of TC146 or the upstream libraries.

**TC145 functional acceptance complete, 2026-12-22:** [protected stdio
and checked formatting](../../STDIO_FORMATTING_RUNTIME.md) passes all 27 focused checks, the
unchanged exact compiler fixed point, and Stage-3/ABI-2 fresh file-backed
launches returning 42. Full ordinary regression: **2,543 passed, zero failed,
47 ignored in 2,839.62s**. The [acceptance record](../../STDIO_FORMATTING_ACCEPTANCE.md)
distinguishes the supplied guest log from the reported full-suite summary.
The libraries reuse TC139/DR132/GF130/FS129 with configurable, publication-bound
resource policies. The historical TC145 audit reached
`stdckdint.h` in regex and `signal.h` in nano. Generated configuration, complete
dependency builds and interactive nano acceptance remain open.

**TC142 implementation, 2026-12-17:** `unions_locale_probe.c` exercises union copying and aliases, Unicode classes/case/width, split UTF-8, locale handles and fresh-instance static state. Guest exit 42 and subsequent TC142 acceptance passed.
[Scope, evidence and commands](../../UNIONS_LOCALE_RUNTIME.md).

TH141 `target_headers_probe.c` checks target widths, generated line origins and
cross-module errno access, returning 42. Both compiler profiles compile/link it
natively. [Guest run instructions](../../TARGET_HEADERS_RUNTIME.md) validate
protected execution and fresh state on repeated launches.

**TC139 accepted scope, 2026-12-15:** `nano_adapter_probe.c` exercises nested arrays, delegated path walking, two independent directory streams, EOF, rewind and close. Dedicated guest tests add stale-borrow and row-bound faults; both guest paths passed on the laptop.

[Scope and tests](../../NANO_ADAPTERS_RUNTIME.md): both dedicated guest suites passed on the laptop.
The corrected P107 also passed in 510.11 s; [acceptance by run](../../NANO_ADAPTERS_ACCEPTANCE.md) preserves the separate results.

**TC138 accepted on the laptop:** `control_flow_probe.c` and the dedicated cases pass both guest compiler paths, with an exact compiler fixed point. The earlier library sweep's sole reported failure passed a focused P107 rerun. [Acceptance by run](../../CONTROL_FLOW_ACCEPTANCE.md).

`types_probe.c` exercises TC137 integer widths/conversions, qualifiers, enums and
aggregate declarations. [Native evidence and passed local Rust acceptance](../../TYPES_INTEGERS_RUNTIME.md)
record successful compile/link diagnostics, dedicated protected guest execution,
and focused reruns closing all six reported library regressions.


> **TC135 acceptance, 2026-12-12:** the structures baseline is merged. The integration/current-request follow-up passed 157 native checks, 14 watchdog checks, 73 positive and 73 hostile integration witnesses, the full release library (2,400 passed, zero failed, 29 ignored), and all ten explicitly selected guest tests. The developer confirmed this follow-up merged into `main`. [Correction and verification](../../STRUCTURES_INTEGRATION_IMPLEMENTATION.md).

TC135 adds `userspace/bin/structure_probe.c` as the complete local/nested structure,
initialization and typed-copy guest probe. Native compilation/linking pass in both
profiles, and the probe passed both protected guest paths on the laptop.
TC135 is merged; the integration/current-request correction passed full laptop acceptance and is merged into `main`. See
[structures runtime](../../STRUCTURES_RUNTIME.md).

TC134 implementation update (2026-12-11): protected C literals and the 28-function
`string.c` library are supplied with native diagnostics and laptop guest tests.
[Scope, limits and acceptance commands](../../STRINGS_RUNTIME.md). Rust/guest acceptance passed; both string guest suites also passed the TC135
integration regression run on 2026-12-12.
`string_probe.c` is the complete guest acceptance probe; existing tools retain their earlier regression sources.

## Current integration status (2026-12-05)

`storage_download.c` is the precompiled HB117 download bootstrap, driven through the actual typed-socket/NIC/TCP/file path before selected guest admission. Offline image building is explicit; normal boot never compiles this file.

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

Ordinary programs and executable acceptance probes. Placement here conveys no
capabilities and does not imply a Unix process or library ABI.

- `hello.c` is a legacy development-monitor program.
- `socket_echo.c` exercises the original exact-peer IPC/shared-buffer socket ABI;
  its client has no NIC capability. It is not yet a protected CC2 socket client.
- `pointer_probe.c`, `byte_pointer_probe.c` and `protected_pointer_probe.c` exercise
  the successive protected pointer/lifetime contracts.
  TC124's repaired `byte_pointer_probe.c` places a char target between adjacent
  sentinel bytes and expects exit 365 after byte truncation. It checks target
  access width without forbidding legitimate word loads of raw pointer locals.
  The repaired p107 test and final TC124 full suite passed on the laptop;
  this revised probe is validated with its exact exit 365.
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
- `local_initialization_probe.c` exercises explicit zero/null initializers,
  reused frames, typed pointer values and nested arguments. Core/Fabric tests
  separately check physical backing scrubbing; TC138 rejects uninitialized C reads.

Some probes intentionally fault or reject malformed inputs; their Rust harnesses
supply the required authority and exact expected inputs. Running every file
without its harness is not a regression suite.

Use `anka rebuild` for the protected compiler/publication path.
TC126 adds `--storage-profile config/compiler-storage-large.conf` for explicit
fresh-service storage ceilings; [scope and validation](../../COMPILER_STORAGE_PROFILES.md)
distinguish this from physical pools and language limits. TC126 laptop acceptance
passed; merge to main is confirmed by the developer. Use `anka dev`
for legacy CC_B monitor examples. Commands and current acceptance are recorded in
[the source-tree README](userspace.md) and [DESIGN_NOTES.md](../../../DESIGN_NOTES.md).

Hosted boot is now accepted and merged. The
[compiler evolution roadmap](../../../DESIGN_NOTES.md#compiler-evolution-plan) starts
with CF119 formal foundations and grows toward ordinary persistent applications.
These probes remain
explicitly authorized acceptance workloads, not prerequisites that bootstrap
must compile before it can verify a boot.

Current setup/boot acceptance is maintained in [the central checkpoint](../../ACCEPTANCE.md#current-checkpoint); historical guest witnesses above do not
constitute whole-machine boot acceptance.

The current hosted boot integration and remaining acceptance are tracked in
[the complete boot path](../../../SETUP.md#hosted-boot-critical-path);
this directory does not supply enrollment or boot authority.

### Process exit versus function return

The boot/restart references to **exit 42** describe a process status. Hosted
C-application launches use a validated CALL-to-main launcher that invokes
`SYS_EXIT` with main's returned value. Raw process-entry probes have no caller;
use `syscall(0, status, 0, 0)` to finish them. A bare `return 42` at raw entry
would attempt RET without return authority. Called helper functions retain
ordinary C returns. Compiler acceptance must test the selected entry contract.

## GF130-R1 guest file witnesses

`file_lifecycle.c` performs create → write → close → reopen → read using an
explicitly supplied protected file scope. `file_readback.c` reads the same retained
bytes from a fresh process. Both use `anka/file.h`, bounded byte buffers and
ordinary `main` return. They grant no ambient pathname or directory authority.
[Runner and laptop gate](../../GUEST_FILE_RUNTIME.md); GF130-R1 is laptop
accepted and merged.

## FT131-R1 file tools

`cat.c` emits the exact supplied snapshot; `wc.c` emits `<newlines> <bytes>\n`.
Both call `anka/file_tools.h`, use one 256-byte reader buffer and close their
handle on failure or success. The existing runner now has `cat`/`wc` modes;
[commands and runtime gate](../../FILE_TOOLS_RUNTIME.md). FT131 formal
acceptance passed; focused laptop guest runtime acceptance passed and FT131 is merged.

## Directory lifecycle witness

`directory_lifecycle.c` creates nested directories and two files through the
protected directory bridge, moves a subtree, rejects a cycle and nonempty rmdir,
and tests enumeration and a retained read after unlink. `directories-demo cat|wc`
runs the unchanged tools on the explicitly resolved `left/right/note` file.
[DR132-R1 acceptance](../../ACCEPTANCE.md#directories-runtime-accepted) passed on the laptop.
No new full-library run is established by that log. DR132 is now verified in
merged main; see [the current documentation audit](../../STATUS_AUDIT_2026-12-13.md).
