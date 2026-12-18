# Third-party libraries and Anka ports

**TC142 implementation, 2026-12-17:** TC142 records GNU Unicode table port revision 1, sourced from the pinned nano 9.3 archive. The original table geometry remains 32 bits per bitmap word; the generated port uses typed component accesses with Anka 64-bit integers. All 16 port units compile in both native AnkaCC profiles; complete package and guest-build acceptance are separate.
[Scope, evidence and commands](UNIONS_LOCALE_RUNTIME.md).

**TH141 generation implementation, 2026-12-16:** [target configuration](TARGET_HEADERS_RUNTIME.md)
now renders reviewed Anka facts with exact dependency/port/provider identities,
required-slot checks and explicit diagnostic mode. Unknown upstream template
slots remain errors. The refreshed native audit preserves all upstream pins;
complete package configurations and guest library builds remain blocked.

Decision recorded **2026-12-15**, after the developer confirmed TC139 merged.
This is the dependency-management plan for the [nano milestone](NANO_MILESTONE_ROADMAP.md).
The initial decision established the policy. The **2026-12-16
[regex dependency baseline](REGEX_DEPENDENCIES.md)** now pins the nano-bundled
GNU regex snapshot, gettext 1.0 and libiconv 1.19.1 and records actual native
preprocessing/compiler diagnostics. Complete target builds remain blocked.

## Build target and provenance

The target is upstream nano 9.3 and its complete selected runtime dependency
graph, built through AnkaCC, the guest linker and Anka's protected runtime.
Every selected library translation unit, generated C source, header and required
dependency belongs in the build inventory. Extend the per-unit blocker ledger
beyond the sixteen editor units. A usable header is only one step toward a
compiled, linked and guest-tested dependency.

An upstream library with Anka changes is an **Anka port** of that project. A
substantial independently maintained derivative is an Anka-maintained fork.
Both retain their upstream provenance. The `third_party/` name describes origin;
all resulting code remains subject to the ordinary capability checks.

Maintain two separate identities:

| Identity | Required record |
|---|---|
| Upstream source | Project, exact released version or commit, original archive name, origin URL and verified content hash |
| Anka port | Explicit adaptation revision, ordered patches and hashes, target recipe/configuration, acceptance status |

Preserve upstream version macros, version-reporting strings, copyright and
license notices. Report the Anka adaptation revision separately. A local patch
does not silently turn the source into a different upstream release. Preserve
the original source archive so adaptations can be reproduced and reviewed.

## Repository layout

Use one package directory and one selected version per package for the initial
build. The manifest retains the version; a deep group/artifact/version hierarchy
is unnecessary for this stage.

| Location | Contents and retention |
|---|---|
| `third_party/dependencies.lock.json` | Checked-in exact source selections and dependency edges |
| `third_party/<name>/build.json` | Checked-in selected sources, generated inputs, ordered build steps and references to target settings |
| `third_party/<name>/patches/` | Checked-in, ordered Anka patches with reasons and tests |
| `third_party/<name>/README.md` | Checked-in provenance, license locations, port notes and current build/acceptance status |
| `third_party/distfiles/` | Verified pristine archives, excluded from Git; preserve an offline backup separately |
| `target/deps/<name>/` | Extracted/patched working source, generated headers, AOMs and diagnostic output; excluded from Git |
| `userspace/include/`, `userspace/lib/` | Existing Anka-owned headers, libraries and protected adapters |

These paths are host-side build organization. They neither define a guest
filesystem hierarchy nor grant header, file or execution authority. Keep
logical source-bundle names and admitted artifact identities distinct.

The lockfile, per-file source recipes and reproducible diagnostic helper are now
present for regex/NLS dependencies. Conditional candidates remain distinct from
required link objects; generated target configuration is incomplete. Existing
nano configuration files remain authoritative, and the audit checks their source
pin against the lockfile. No fictitious versions or empty implementations are
introduced to make the inventory look complete.

## Manifest and build identity

Record each package's exact upstream identity, source digest, dependency edges,
Anka port revision, ordered patch hashes, selected source list and recipe hash.
Reference the selected target feature configuration and resource policies.
Record AnkaCC/guest-linker source or admitted artifact identities, ABI/type/data
layout profiles, generated-input hashes and the resulting artifact hashes.
Version labels alone cannot authorize reuse of a compiled artifact.

Bundled source is identified through its containing release and subdirectory.
The nano 9.3 archive already pins `lib/` and `m4/` gnulib material. Keep that
relationship and record a gnulib commit if it can be established. Do not invent
a standalone gnulib release number. Required replacement objects are selected
from actual Anka target results, not host configure observations.

Unknown selections remain explicitly unresolved, and the corresponding build
step cannot report acceptance. There is no implicit `latest` selection or
unrecorded fallback to a different library. Upgrades change the lockfile and
port record together and receive new build and guest-test evidence.

Build helpers and source generators have their own recorded versions, inputs
and outputs. All target C output still goes through AnkaCC. Host diagnostics,
host-generated inputs and actual guest execution are labeled separately.
Use the existing source-bundle, publication and artifact-validation mechanisms;
a new package directory is not an alternative authority or cache mechanism.

## Adapting code to capabilities

Keep upstream archives pristine and apply reviewed patches to working copies.
For every protection-related adaptation, record:

1. Original source location and intended behavior.
2. The concrete Anka invariant the operation would violate.
3. Existing protected operations that can provide the behavior.
4. The chosen adaptation, any remaining limitation and its regression tests.

Unsupported ordinary C remains a compiler gap until an actual protection
conflict is demonstrated. A patch must preserve the intended editor/library
functionality. Reconstructing pointer authority from integer bits, copying
protected references as untyped bytes or assuming ambient filesystem access
requires explicit protected behavior, rather than bypassing enforcement.

Reuse the existing GF130/FS129 file operations and DR132 directory operations.
Truncation, atomic append and replacement rename remain three distinct backend
gaps; ordinary overwrite or no-replace move cannot stand in for them.

## Delivery and acceptance

A small build helper can verify sources, prepare working trees and build the
declared dependency graph in order. Source/archive size, extraction, preprocessing,
tables, output, scratch, retained storage and work must obey selected configurable
policies. Record refusal category and responsible setting; never clip source or
reinterpret exhaustion as unsupported C. Keep schema/ISA bounds separate.

Acceptance records exact source, patches, settings and toolchain for each stage:
preprocessing, AnkaCC compilation, guest linking and guest tests. Library sources
may expose new compiler requirements and therefore influence implementation order.
The final milestone remains guest-built nano performing protected interactive
open/edit/save/reopen through the documented browser terminal.

TC140 globals/static storage is accepted and developer-confirmed merged. The
[dependency audit](REGEX_DEPENDENCIES.md) identifies target headers, regex C
constructs, extended calls and protected realloc as concrete next work. The
[nano gap list](NANO_GAPS.md) distinguishes the production-profile blocker from
the isolated real-regex-header diagnostic.
