# /include/anka

## Current integration status (2026-12-05)

The hosted boot integration adds no guest-visible credential or trust-override API. Existing typed interfaces remain the guest boundary; host TLS and enrollment tooling are not guest header dependencies.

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
See [accepted evidence](../../../docs/ACCEPTANCE.md#hb117-live-accepted) and
[post-acceptance operation](../../../SETUP.md#hosted-boot-accepted).
Binary distribution/service packaging, stronger provider rollback protection,
native/FPGA boot and the full backup restore drill remain separate work.
Earlier slice-specific acceptance and limitations below are historical.

Location for explicit Anka64 guest-interface headers. This directory is not an
ambient include search path and has no associated runtime authority.

The include-only guest preprocessor resolves exact quoted names from the supplied
source bundle. The ordinary `anka rebuild --include FILE` command supplies each
file under its basename; callers of the source-bundle API may choose other exact
logical names. No host filesystem fallback, macros or conditional includes are
implied. CC_B itself remains a bootstrap compiler, not a header preprocessor.

The supported allocation declarations are currently in `../stdlib.h`; include
them explicitly when needed. Protected pointer and call rules are specified in
[ARCHITECTURE.md](../../../ARCHITECTURE.md), not by host C layout conventions.

Hosted boot is accepted and merged. The [compiler evolution plan](../../../DESIGN_NOTES.md#compiler-evolution-plan)
now starts with CF119 formal foundations, then language usability, diagnostics,
explicit headers/libraries and supported storage interfaces. General byte copying
of protected values, asynchronous buffer lifetimes, CRUD and thread APIs require
their own runtime refinements. This delivery adds no library/API or ambient include
search and requires no rebuild of the selected runtime.

Current setup/boot acceptance is maintained in [the central checkpoint](../../../docs/ACCEPTANCE.md#current-checkpoint); historical guest witnesses above do not
constitute whole-machine boot acceptance.

The current hosted boot integration and remaining acceptance are tracked in
[the complete boot path](../../../SETUP.md#hosted-boot-critical-path);
this directory does not supply enrollment or boot authority.

## OF128 ordinary files: host backend before guest binding

[The durable-storage review and file contracts](../../../docs/ORDINARY_FILES.md) define the proposed
minimal protected file operations. Existing upload/download probes transfer
compiler artifacts; they are not a general file API. Ordinary contents are plain
bytes, while metadata and protected live handles remain separate. No new C header or
library function is supplied. OF128-R1 now implements a separate host-side Rust
backend and lifecycle witness; laptop Rust acceptance and the retained
fresh-process demonstration passed. OF128 merge to main is confirmed by the developer.
The next guest binding must enforce protected buffers and anchor-derived authority.

[The ordinary-file roadmap](../../../docs/ORDINARY_FILES_ROADMAP.md) prioritizes concurrency
and lifetime contracts, the protected guest file interface and shared bounded
reader/writer helpers. Initial clients are `cat`, `wc`, literal-search `grep`,
`head` and `tail`. File following and thread sharing need separate explicit
semantics; no tool, guest C binding or thread support is implemented by this note.
