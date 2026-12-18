# TC142 unions, character classes and locale implementation

Laptop acceptance now passes the active seed bootstrap, all 46 protected
execution fixtures, exact CC2 fixed point, all 22 Stage-3 modules and all 22 ABI-2
modules. Both linked profiles exit 42 twice in fresh instances. ABI-2 completed
in **3,098.55 seconds** and refunded all transient service storage.

The [corrected full ordinary regression](UNIONS_LOCALE_ACCEPTANCE.md) passes
**2,490 tests, zero failed, 45 ignored in 3,365.09 seconds** on the laptop.
The completed full-regression selector also gates the sweep on six exact
oversized-publication tests. The [fixture correction](UNIONS_LOCALE_PUBLICATION_FIX.md)
uses the existing global storage policy and retains owner/global denial, byte
validation, read-only publication and refund checks. TC142 runtime acceptance
is complete. Earlier [compiler execution](UNIONS_LOCALE_EXECUTION_FIX.md),
[runtime deadline](UNIONS_LOCALE_RUNTIME_TIMEOUT.md) and fixture-failure records
remain historical evidence. The final patch changed tests and orchestration;
production bytes and the successful guest build evidence are unchanged.

The [formal contract](UNIONS_LOCALE.md) remains unchanged: 311 positive witnesses
and 311 explicitly disproved hostile witnesses. Its earlier proof evidence is
separate from this implementation's [native evidence](UNIONS_LOCALE_NATIVE_VERIFICATION.json).

## Implemented scope

- Both Stage-3 and ABI-2 parse named/anonymous union types, forward declarations,
  nested records/arrays, member access, designated initialization, assignment and
  static objects. Public compatibility distinguishes structures and unions.
  Invalid `_Bool` representation reads fault; scalar bytes cannot manufacture a
  protected pointer or typed null.
- Fabric shadow state tracks the selected alternative, protected pointer cells
  and member-view ancestry. Switching alternatives clears obsolete pointer tags,
  including inactive tails. Captured pointees retain their independent lifetime;
  aliases to union members recheck the selected view. Compatible common initial
  sequences use canonical field identity, not coincidental byte offsets.
- Typed copies preflight initialized semantic leaves, pointer metadata, overlap
  and resource admission before destination changes. Static initialization and
  relocations carry union recipes and complete member-guard paths. Existing
  TC135/TC139/TC140 authorization and publication paths remain the foundation.
- `ctype.h`, `locale.h`, `wctype.h`, `wchar.h`, `langinfo.h` and their real guest C
  providers implement byte/wide classification, simple case conversion, scalar
  width, locale selection/handles and incremental UTF-8. Bulk conversion retains
  the first unconverted source position on errors and bounded-work refusal.
- Startup is C; supported names are C, POSIX and C.UTF-8. Empty-name selection
  uses the explicit operator policy. Locale handles are owned opaque tokens;
  duplicate handles have separate identities, successful `newlocale` consumes
  an ordinary base, and bound/global handles cannot be freed. Query results are
  protected read-only snapshots; replacing a query retires the prior view.
- Unicode 17.0.0 comes from nano 9.3's pinned GNU tables. Sixteen C translation
  units retain upstream notices and hashes. Anka port revision 1 replaces packed
  whole-record pointer casts with typed component access. The 32-bit bitmap
  geometry is preserved despite Anka's 64-bit `int` storage.

These are compiler, library and fabric changes using the existing instruction
set. Locale services use protected syscall selectors 34/35; they are not new
CPU instructions. National locale tailoring, gettext catalogs, collation,
timezone services and complete libiconv integration remain separate work.
UTF-8 and NLS intent remain enabled in the nano target.

## Formats and resource policy

Public type evidence `ANKATY1` is now **version 4**. Static manifests are
**version 5**: object records include union-recipe length; relocation records
include guard-recipe length. The C emitters/linker and Rust parser, capture,
publication and loader are migrated together. Old formats remain rejection
cases. AOM container and compiler request framing do not change: the protected
compiler request stays profile 4, 1,216 bytes.

Array counts live in canonical descriptors with a 30-bit count and separate
declarator flag. They no longer share expression identity bits. The selected
default is 65,536 elements; the encoding ceiling is 1,073,741,823. Object size,
physical allocation, shape records, work and output limits remain independent.
The layout arithmetic ceiling derives from the selected array count:
`floor(INT64_MAX / (array_elements + 1)) - 15`. Both compilers reject an unsafe
combination before evaluating layout products. Boundary tests cover old, default
and maximum encodable counts.

| Selected file | Scope |
|---|---|
| `config/structures.conf` | Arrays, object/frame bytes, nesting, shape records, combined aggregate/union tracking and scratch storage |
| `config/locale.conf` | Instances, opaque handles, name/query/table bytes, retained/staging bytes, work, cleanup and empty-name selection |
| `config/compiler-run.conf` | Source, output, compiler tables, execution and workspace limits |
| `config/compiler-service-memory.conf` | Service memory layout and input-pool boundary |
| `config/compiler-storage-large.conf` | Explicit acceptance storage profile, including retained artifacts and staging |
| `config/linker-memory.conf` | Producer/application linker placement, RAM, virtual and stack limits |
| `config/unions-locale-acceptance.json` | TC142 guest phase wall deadline; explicit debug environment overrides take precedence |

The runner selects these files explicitly and preserves supplied environment
overrides. Empty, malformed and inconsistent selections fail; it does not clamp
them. Locale policy and the complete 256-bit profile identities participate in
sealed publication evidence. Unicode static data measures **164,544 Anka bytes**
in each compiler profile. The selected locale table budget is 1,048,576 bytes. The
[current compiler measurement](UNIONS_LOCALE_EXECUTION_FIX.json) reports a 566,184-byte
Stage-3 bootstrap image and a 1,899,512-byte ABI-2 protected image. Compiler
admission ends at 4,063,232, below the explicitly configured 4,194,304 service
input-pool boundary. Linker placement is checked both for actual artifacts and
selected artifact ceilings. These measurements leave finite headroom and do not
replace runtime admission.

The wide ABI is signed 64-bit `wchar_t`/`wint_t`, WEOF=-1, and a 64-byte,
8-aligned pointer-free `mbstate_t`. Four state words bind the exact 256-bit
LC_CTYPE profile. A malformed or incompatible partial state returns EILSEQ and
resets without publishing a character. A successful resumed decode reports only
bytes consumed in that call. UTF-8's four-byte maximum and 32-bit bitmap words
are format facts, separate from configurable resource limits.

## Validation and laptop commands

Acceptance is complete for the reported source revision. These commands remain
available to reproduce the focused publication checks and ordinary regression;
this documentation-only acceptance update does not require another run:

```sh
bash scripts/check-anka110-unions-locale-runtime.sh --regression-fixes-only &&
bash scripts/check-anka110-unions-locale-runtime.sh --full-regression
```

The runner compiles the release library-test target before each selection and
preserves the Cargo build cache. The focused selector skips compiler bootstrap
and guest builds. The full selector runs those same exact six checks before the
long sweep. Logs, source hashes and selected policy hashes remain under
`target/unions-locale-acceptance/`; the default Cargo target remains
`target/unions-locale-build/`, overridable with `CARGO_TARGET_DIR`.

For future changes that invalidate guest evidence, `--focused-only` runs the
complete protected fixture set and prerequisites, `--guest-only` builds both
profiles with one fixed point, and `--stage3-only`/`--abi2-only` select one profile.
`--native` runs the actual compiler/preprocessor/linker through native diagnostic
adapters, checks 46 positive/hostile fixture cases, Unicode bitmap identity and
full-source resource geometry. `--rust` runs native, focused and combined guest
checks. Native results are not Rust or guest execution acceptance.

## Dependency progress and remaining blockers

The [207-unit audit](UNIONS_LOCALE_DEPENDENCY_AUDIT.md) records actual native
preprocessing/compiler diagnostics, retaining source, configuration and port
identity. All 16 ported Unicode units compile in both profiles. Regex advances
past `ctype.h` to `stdio.h`; gettext's generated libgnuintl consumers also reach
stdio. `plural.c` passes preprocessing and union parsing, then reaches an
aggregate-valued `plural_eval` declaration rejected by both compilers (status 12).
Nano's 16 source units still stop at `signal.h`.

The ledger also retains `uchar.h`, `stdint.h`, `stdarg.h`, assertion/system
headers, explicit gnulib platform-port diagnostics and remaining call/declaration
gaps. These observations do not establish a complete gettext, libiconv, regex or
nano build. Generated iconv layout/configuration remains unresolved until its
actual conversion objects and callbacks are supported and tested.

Next is work chosen from this measured ledger; TC142 runtime acceptance is closed.
Nano remains the priority; LLVM, RTL, JIT, optimization and post-quantum migration
remain future work.
