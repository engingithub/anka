# TC164 protected C32 case conversion

The [R1 specification](TC164-c32case.md) passed all 270 assertions and
270 negated controls on Anka `9de30a7f9c95` in laptop run
`20261227-184219-WqMmLi`. The original R1 files remain byte-identical.
Runtime acceptance is pending. The following describes the implementation
and what each check is intended to establish.

## Target interface

Include `<uchar.h>` through the authorized source bundle. Both functions are
addressable. Each resolves the active LC_CTYPE at invocation through TC142.

| Export | Provider | Delegate |
| --- | --- | --- |
| `wint_t c32toupper(wint_t wc)` | `userspace/lib/c32_case.c` | `towupper` |
| `wint_t c32tolower(wint_t wc)` | `userspace/lib/c32_case.c` | `towlower` |

Anka uses a signed 64-bit wint_t. The C profile maps ASCII alone.
C.UTF-8 uses the existing pinned Unicode 17 simple mappings. Each call
returns one word and preserves errno on success. WEOF, surrogates and
out-of-range words are preserved by the target's defensive identity rule.
The program checks zero, negative and wide operands, the ends of the
U+DC80–U+DCFF byte-token range, the 18 R1 vectors and both ASCII directions.
Invalid scalar identity does not establish gnulib byte-decoding semantics.

Rust full case conversion can expand an input to multiple scalars. The
Cranelift comparison in R1 informs the tests for sharp S, dotted capital I
and the ffi ligature. The runtime keeps the existing Unicode lookup tables,
immutable data layout, checked reads and signed displacements. It allocates
no replacement tables, host locale cache or expansion buffers.

## Provider selection

The explicit `anka-c32-simple` profile in
[config/c32case-providers.json](../config/c32case-providers.json) pins the
shared wrapper, locale, narrow and wide implementations and two Unicode
mappers. The target header generation receipt covers those files, the profile
and Unicode inputs. The checker compares the generated Unicode profile and
kernel identity with the versioned files. A provider edit requires review
of its digest. The header alone supplies no link or runtime evidence.

For a target link, call `anka_uchar_header.select_case_sources(units)` on
the source paths. The selection replaces both upstream conversion units
with one Anka wrapper. Conflicting or duplicate source selections fail.
Bring the remaining TC142 dependencies separately. The guest inventory in
`src/anka64/userspace_rebuild/c32case_tests.rs` lists the complete 22-unit
probe link. The GNU check also links the actual pinned get/apply helpers,
the Anka classifiers and string implementation with both conversions.
It leaves the standalone TC163 lookup and apply providers out of that link.

This choice is local to the selected target links. The unmodified upstream
audit still reports the independent `unicase.h` dependency of the GNU
implementations. No global HAVE_WORKING or replacement facts are inferred.
A complete GNU regex build and nano delivery remain open.

## Protected execution

The existing ankapp, Stage-3, ABI-2 and ankald sources are unchanged. Native
diagnostics use the actual tool sources via the repository adapters.
Both compilers see the same preprocessed bytes. Accepted AOMs must match
exactly. Native checks require signed scalar imports and definitions, link
both module orders and check distinct statuses for duplicate definitions,
missing exports, mismatched types and insufficient output capacity.
No refused link may publish image bytes.

The hosted guest uses the existing protected compiler service, with no host
case conversion. The ordinary scalar convention carries the argument and
result in r0. Indirect calls use the authenticated code pair in r8:r9 and the
empty packet in r10:r11. A compatible classifier cannot establish the
identity of a converter. The checks exercise provider selection, forged
and null calls, retired tokens, signature mutation and denial without
publication. The real probe saves both callbacks across setlocale and
uselocale changes, checks an unrelated category, single evaluation and
return to the global locale, and must exit 42.

The shared guest harness builds the exact compiler lineage once for the
nine cases. It checks effective source equality, full AOMs, complete linked
bytes, code size, literal boundary, entry and separate sealed publications.
It revalidates both receipts before application compilation. ABI-2 reruns
admitted images, revokes linked receipts, drains cleanup within the selected
budget and checks retained module receipts and custody restoration.
There is no receipt reuse across independent runs or normalization of types.
This gate provides hosted Anka evidence only. MCPUR2 and standalone QEMU
acceptance remain separate.

## Laptop commands

Run `bash scripts/check-anka110-c32case-runtime.sh MODE` after installation.
The external runner additionally packages logs, the install manifest and
exit status in `target/c32case-runtime-acceptance/<run>.zip`. Its backup
directory stays local. Gates stop on failure.

| Mode | Scope |
| --- | --- |
| `--native` | R1, provider and Unicode identities, PP136, both native compiler adapters, ankald and TC154 header controls |
| `--gnu` | Pinned nano archive, original GNU helper link and unmodified regex replay |
| `--preflight-only` | Provider identity, per-source and simultaneous batch storage before bootstrap |
| `--focused-only` | Preflight plus selected protected call, cell and fixed-point controls |
| `--quick` | Native, GNU and focused gates without guest bootstrap |
| `--guest-only` | Provider check, both storage checks inside the guest test, exact bootstrap and nine cases on each compiler |
| `--all` | Default TC164 acceptance including the guest, without the full predecessor chain |
| `--library-only` | Ordinary release library tests, excluding ignored tests |
| `--remaining` | Full TC163 predecessor chain, including the TC163 guest and release library regression, without the TC164 ignored guest test |
| `--full-regression` | TC164 acceptance and the predecessor chain |

Use either `--all` or `--quick` followed by `--guest-only` on unchanged
inputs. The latter repeats cheap storage checks inside the guest test.
After either sequence, `--remaining` avoids another TC164 bootstrap.
The predecessor chain is expensive and includes its own full library run.

The GNU replay requires the pinned nano 9.3 tarball. Set
`ANKA_NANO_ARCHIVE` if it is outside Downloads, third_party/distfiles and
prior audit caches. Both paths must pass the first stock `c32toupper(ch)`.
For the pinned revision, the expected following diagnostic is status 9 at
`goto offsets_needed;` in lib/regex_internal.c line 328. The checker accepts
that precise stop or successful compilation and saves `stock-regex.json`.
Another stop needs review. This replay cannot establish full nano readiness.

## Resource controls

The guest subshell defaults to the existing TC163 storage and service
geometry. Select alternatives through `ANKA_COMPILER_STORAGE_CONFIG` and
`ANKA_COMPILER_SERVICE_MEMORY_CONFIG`. The batch estimate shares TC163
observations and uses the actual number of inputs. It reserves through
the real service ledger. No production quota changes. Real execution and
cleanup still enforce the configured limits.

GNU transport overrides are local to the replay. Supported settings include
`ANKA_PP_WORKSPACE_BYTES`, `ANKA_PP_LOCATION_RECORDS`,
`ANKA_REGEX_AUDIT_CONFIG`, `ANKA_REGEX_AUDIT_COMPILER_SOURCE_BYTES`,
`ANKA_REGEX_AUDIT_COMPILER_OUTPUT_BYTES` and
`ANKA_REGEX_AUDIT_NATIVE_MEMORY_BYTES`. The runner also honors
`ANKA_COMPILER_RUN_CONFIG`, `ANKA_EXECUTION_DEBUG`, `ANKA_DEBUG_TIMEOUT_SECS`,
`CARGO_TARGET_DIR`, `KLEIS_BIN`, `KLEIS_ROOT` and `KLEIS_TIMEOUT_SECS`.
