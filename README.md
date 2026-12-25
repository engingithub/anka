# Anka64

Anka64 is an authority-oriented, 64-bit computer architecture and operating
system under development. Its Rust reference implementation integrates a
protected processor, memory fabric, process execution, durable storage and
network services with a self-hosting C toolchain.

The central design objective is to make authority, object identity, placement,
lifetime and resource accounting explicit throughout execution. An address or
name alone does not confer permission. Protected references and fabric-mediated
operations enforce the boundaries between code, data, processes and devices.

## Architecture

- **Processor and memory fabric:** typed operations, protected object references,
  bounds and lifetime checking, explicit placement, and controlled device/DMA
  access.
- **Operating system:** process admission and lifecycle, authority-bound
  allocations, ordinary byte files and directories, native events and operation
  cancellation. Session authority is modeled independently of presentation and
  transport protocols.
- **Toolchain:** Anka's preprocessor, AnkaCC compiler, AnkaLD linker and protected
  module construction, publication and execution admission.
- **Networking and storage:** bounded Ethernet, ARP, IPv4, ICMP, UDP, TCP,
  typed sockets and HTTP examples; protected upload, download and stored restart
  mechanisms. These are accepted reference compositions, not a claim of a
  complete Internet-facing stack or production OS.
- **Formal engineering:** Kleis contracts specify behavior, authority and resource
  limits before implementation. Positive witnesses and explicitly disproved
  hostile witnesses complement implementation tests and real guest acceptance.

Read [ARCHITECTURE.md](ARCHITECTURE.md) for the architecture, and
[DESIGN_NOTES.md](DESIGN_NOTES.md) for the rationale and engineering decisions.
The original MC68000 work remains in the repository as earlier research.
Native hardware/FPGA execution and alternative backend experiments are separate
development tracks.

## AnkaCC and C23

**AnkaCC is a self-hosting C23 compiler under development for Anka64, with
documented protection-related restrictions.** The reference language target is
ISO/IEC 9899:2024 (C23). The active second-generation compiler, AnkaCC2, has
Stage-3 and ABI-2 protected guest construction paths.

The supported features include typed integer arithmetic, structures and unions,
multidimensional arrays, static storage and linkage, control flow, protected
function pointers, extended fixed arguments, typed variadics and C23 checked
integer operations. The target-library work includes strings, selected locale
and Unicode operations, protected stdio and checked formatting.

This is **not a claim of complete ISO C23 freestanding or hosted conformance**.
Protection takes precedence over compatibility. A conflict with an identified
C requirement must be documented precisely; missing ordinary language or
library features are implementation gaps, not automatically protection
restrictions. No raw-address or authority bypass is provided for compatibility.

See the [C23 convergence and protection policy](docs/C_COMPILER_CONVERGENCE.md),
[compiler guide](userspace/system/compiler/README.md) and
[target library guide](userspace/lib/README.md).

## Current development priorities

The next externally useful milestone is **GNU nano 9.3 built and executed by
AnkaCC**, including interactive open, edit, save, close and reopen with
protected file operations.

The accepted foundations now include checked integer operations (TC146),
native event/process control (NE147), the ordinary signal adapter (SA148),
and common session authority (SM149). The
[trusted terminal reference integration](docs/SIGNAL_TERMINAL_RUNTIME.md)
passed its protected C callback witness, predecessor tests and exact compiler
fixed point. See [integrated acceptance](docs/SIGNAL_TERMINAL_ACCEPTANCE.md)
for the uniform regression and separate guest evidence. The kernel remains
protocol-independent and does not implement POSIX signal semantics.

[FM150 native metadata](docs/FILE_METADATA_RUNTIME.md) reuses ordinary-file,
directory and immutable artifact contracts. Its
[laptop acceptance](docs/FILE_METADATA_ACCEPTANCE.md) is complete:
315 positive and 315 hostile formal witnesses, six focused runtime tests,
exact compiler fixed point (770,520-byte AOM / 500,208-byte image), both
protected guest paths exit 42, and 2,589 ordinary Rust tests passed
(0 failed, 51 ignored). Production clock provisioning remains separate.
[TC151 checked array counting](docs/ARRAY_COUNT_ACCEPTANCE.md) is accepted
through both compiler paths, with corrected-Kleis revalidation, exact guest
fixed point and full ordinary Rust regression. The
[TC153 target gettext interface](docs/NLS_RUNTIME.md) and truthful target
configuration passed focused native checks; NLS and UTF-8 remain enabled.
The [pinned dependency audit](docs/NLS_DEPENDENCY_AUDIT.md) reaches
`uchar.h` in GNU regex. The developer confirmed protected guest linkage
and the exact complete-byte fixed point; actual translation runtime and
full GNU dependency builds remain open. [BA155](docs/BYTE_ACCESS_ACCEPTANCE.md) implements strict TC134 byte-access
refinement using existing PREAD/PWRITE in both producers. Native diagnostics,
focused laptop checks, complete-byte fixed point, both guest paths and broad
integration regression pass (2,595 passed, 0 failed, 55 ignored).
Measured performance comparison remains separate.
No ISA change or replacement for the next dependency task.
[TC154 selected Unicode character interface](docs/UCHAR_ACCEPTANCE.md)
is accepted through both compiler paths: 342 positive / 342 hostile
disproved formal witnesses, unchanged TC142 revalidation, 68 native
checks, twice-confirmed exact compiler fixed point, both positive probes
and all eleven protection refusals per path across two laptop runs.
The corrected continuation reclaimed all five linked results exactly
without increasing limits. No full-regression rerun was required. The
[fresh audit](docs/UCHAR_DEPENDENCY_AUDIT.md) advances GNU regex past
uchar.h to its selected PP136 workspace bound; 26 units now emit
matching AOMs, preserving all 25 previously accepted artifacts.
The [PP136 diagnostic investigation](docs/PP136_WORKSPACE_INVESTIGATION.md)
uses explicitly selected larger resource envelopes to reach a scalar
bit-field in the complete GNU regex translation unit.

[TC157 inline functions](docs/INLINE_FUNCTIONS.md) passed the formal gate and
[full laptop regression](docs/INLINE_FUNCTIONS_RUNTIME.md). Stage-3 and ABI-2
completed 13 guest cases through the protected toolchain. The compiler produced
identical AOM and linked image bytes across both generations. The ordinary
Rust suite recorded **2,601 passed, 0 failed and 59 ignored**. TC144 call
checks and configurable resource limits remain in effect.

[TC156 protected scalar bit-fields](docs/BIT_FIELDS.md) has passed formal
and [corrected protected guest acceptance](docs/BIT_FIELDS_CORRECTED_LAPTOP_VERIFICATION.json)
through both AnkaCC paths, with exact compiler convergence (811,408-byte AOM /
532,008-byte image). The canonical ATY1 correction resolves the previously
failing TC144 mutation test; all nine focused Rust tests pass. The earlier
full regression reported 2,599 passed, one failed and 58 ignored. The
subsequent TC157 run passed. The [post-TC156 audit](docs/POST_TC156_DEPENDENCY_AUDIT.md)
reached `static inline` in GNU regex. A fresh audit with TC157 is pending. Integer/pointer representations and
configured resource limits are unchanged.
[Change-impact-based acceptance](docs/DEVELOPMENT_METHODOLOGY.md#change-impact-based-testing-effective-2026-12-23)
uses focused gates for isolated changes and full regression at broad-impact
and integration checkpoints, without relaxing exact compiler convergence.

[TC152 integer header](docs/INTEGER_HEADER_ACCEPTANCE.md) is accepted:
652 positive and 652 explicitly disproved hostile Kleis witnesses, 127 native
tests plus preflight, exact compiler fixed point, both protected guest paths,
and 2,591 ordinary Rust tests passed (0 failed, 53 ignored). The
[TC152 pinned dependency audit](docs/INTEGER_HEADER_DEPENDENCY_AUDIT.md)
reaches `libintl.h` in GNU regex, exact `int32_t` assumptions in gettext
printf-support candidates, and `curses.h` in all 16 nano translation units.
Generated gettext/libiconv configuration, complete dependency builds, curses/terminal integration and interactive nano
acceptance remain on the docket.

- [Nano milestone roadmap](docs/NANO_MILESTONE_ROADMAP.md)
- [Measured nano gaps](docs/NANO_GAPS.md)
- [Pinned dependency audit](docs/INTEGER_HEADER_DEPENDENCY_AUDIT.md)
- [Native events](docs/NATIVE_EVENTS_RUNTIME.md),
  [signal adapter](docs/SIGNAL_ADAPTER_RUNTIME.md) and
  [session authority](docs/SESSION_AUTHORITY_RUNTIME.md)

## Development methodology

Nano remains the immediate milestone. After it, development will gradually
move onto standalone Anka64, starting with MCPUR (the Rust reference CPU)
and later Anka64 on QEMU where appropriate. Host Rust development continues
for machine semantics, reference work, verification and other tasks where
it is the right environment. See the
[development methodology and transition plan](docs/DEVELOPMENT_METHODOLOGY.md).

## Developer quick start

Use a Rust toolchain with Cargo, Python 3 for the supporting scripts, and a
local [Kleis](https://github.com/eatikrh/kleis) installation for formal gates.
Build and run on the developer machine. For an existing enrolled installation,
do **not** overwrite selected runtime executables or reuse an existing migration
target.

From the repository root, use a separate developer build directory:

```bash
export CARGO_TARGET_DIR="$PWD/target/development-build"
cargo build --release --locked
"$CARGO_TARGET_DIR/release/anka" dev
```

In the development monitor, for example:

```text
compile bin/hello.c
run /bin/hello
```

For a protected source-to-guest rebuild outside the monitor:

```bash
"$CARGO_TARGET_DIR/release/anka" rebuild --run userspace/bin/protected_pointer_probe.c
```

See the [userspace guide](userspace/README.md) for source authorization and
build options. Resource policies are configurable, bounded and charged;
adjust selected profiles explicitly rather than bypassing admission.

Formal, focused native, exact compiler fixed-point, protected guest and full
regression acceptance are distinct evidence. The [acceptance records](docs/ACCEPTANCE.md)
identify which checks passed and which remain open. Run the relevant
`scripts/check-anka110-*.sh` gate on the developer machine; do not infer a later
acceptance layer from an earlier one.

<a id="current-checkpoint--hosted-boot-implementation-delivered"></a>
## Hosted boot and enrollment

The hosted reference installation supports enrollment, independently checked
boot permission, a real protected guest launch, fresh host-process restart and
revoked-run denial. It is not a complete native hardware boot or an ISO C
hosted-conformance result.

The accepted installation was deliberately revoked at the end of the witness.
Preserve existing identities, private state, selected executables and retained
authority records. Use [SETUP.md](SETUP.md) for enrollment, controlled runtime
migration and post-acceptance operations, and
[KEYCLOAK_DEPLOYMENT.md](KEYCLOAK_DEPLOYMENT.md) for the identity deployment
and backup procedures.

## Repository guide

| Area | Documentation |
| --- | --- |
| Architecture and design | [Architecture](ARCHITECTURE.md), [design notes](DESIGN_NOTES.md), [performance](PERFORMANCE.md) |
| Guest programs and libraries | [userspace](userspace/README.md), [headers](userspace/include/anka/README.md), [libraries](userspace/lib/README.md) |
| Compiler and linker | [toolchain](userspace/system/compiler/README.md), [C23 roadmap](docs/C_COMPILER_CONVERGENCE.md) |
| Services | [system services](userspace/system/services/README.md), [networking](userspace/system/services/net/README.md) |
| Third-party provenance | [pinned dependencies](third_party/README.md) |
| Hosted installation | [setup](SETUP.md), [enrollment](INSTALLATION_ENROLLMENT.md), [provider](ENROLLMENT_PROVIDER.md) |
| Acceptance and history | [acceptance records](docs/ACCEPTANCE.md), [previous README snapshots](docs/history/readme-2026-12-22/INDEX.md) |

Related projects: [Kleis](https://github.com/eatikrh/kleis) provides the formal
verification language; [anka-wland](https://github.com/engingithub/anka-wland)
explores future display/window and session-service architecture. These are
separate repositories; exploratory designs are not current runtime features.

See [LICENSE](LICENSE) for licensing.
