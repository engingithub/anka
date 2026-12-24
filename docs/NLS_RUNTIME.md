# TC153 — selected target gettext declarations and truthful configuration

2026-12-23. This is the **interface implementation checkpoint**, not the
implementation of the GNU gettext runtime. The developer laptop passed
all 227 positive and 227 explicitly disproved hostile [Kleis witnesses](NLS.md)
and ten supporting Python checks. The runtime packet preserves the formal
theories and 20 exact transitive predecessor pins.

## Implementation

- `userspace/include/libintl.h` declares the nine selected GNU-compatible
  functions, including `unsigned long` plural count and `int` category.
  The public names are object-like macro aliases to the actual
  `libintl_*` symbol names; there is no argument substitution, repeated
  evaluation, host assembly redirect or invented version macro. Include
  the existing target `locale.h` for LC_MESSAGES (5) and its authorized
  locale type header. No pointer representation, language rank, kernel
  feature, or native event/session/file contract changes.
- TH141 target fact revision 6 recognizes exactly the reviewed
  declaration bytes and pinned locale/type provider bytes. Its generated
  `HAVE_LIBINTL_H=1` is a **header availability** fact only. Generation
  receipts bind the header, canonical verifier and existing provider
  identities, input policy and binding edges. The nano diagnostic
  configuration enables NLS and UTF-8 and removes the stale absent-header
  decision. The real generated GNU libgnuintl.h and iconv.h selections,
  gettext implementation, and production configuration remain unresolved;
  no `HAVE_GETTEXT` or GNU runtime/version marker is fabricated.
- The native test exercises the exact target header through PP136 and
  both actual AnkaCC sources. It compares entire AOM bytes for both
  consumer and provider test modules (40,632 and 37,200 bytes under the
  observed default selection). The fixture checks all nine external
  symbol routes and the actual target argument types, using distinct
  sentinel strings, maximum-width counts and a single-evaluation call.
  A separate fixture module under `scripts/` is **test-only**: it is not
  installed as a library, included in pinned dependency recipes or
  presented as translation capability. The native ankald rejects absent
  provider imports with status 4 and zero image bytes, and links the
  explicitly supplied fixture. The protected guest admission path checks
  unresolved typed imports before guest linking (InvalidProtectedLayout).
  The laptop witness checks no epoch advancement, then explicitly links
  both modules, runs twice per route with exit 42 and no output, and
  checks zero ABI-2 transient retention. This is not a catalog/provider
  acceptance test.
- Wrong canonical count/category ranks, incorrect call arity, pointer
  round-trip, missing authorized header edges, and too-small work policy
  are rejected by focused native checks. No compiler or linker changes
  were needed. The old formal source inventory remains the historical
  pin of the pre-interface profile; its test verifies that record against
  the original formal evidence and checks that current NLS/UTF-8 intent
  remains selected.

## Resource and change-impact audit

Existing PP136, target-header generation, compiler, linker, compiler
service/custody and pinned audit policies are selected without changing
any capacity. Header facts, table sizes and names are representation
facts, not quota overrides. The actual header and fixture compilation
run under the existing compiler/audit selected profiles; refusal tests
use explicitly selected small work and header binding controls. No new
production allocation, cache or catalog storage is introduced. The
selected laptop runner uses the existing large compiler custody
profile by default, respects its override and reuses the existing
TC152 Cargo target directory, unless overridden. New watchdog selection
is `config/nls-acceptance.json` (inherited 1200-second default, override
via `ANKA_TC153_ACCEPTANCE_CONFIG` or `ANKA_DEBUG_TIMEOUT_SECS`).

The [change-impact policy](DEVELOPMENT_METHODOLOGY.md#change-impact-based-testing-effective-2026-12-23)
classifies this as target header/configuration work plus test-only code.
All canonical compiler/preprocessor/linker C inputs and existing runtime
sources are byte-identical to the accepted source snapshot; the only
Rust changes are a test registration and new witness. No fixed-point
equality assertion is weakened. The actual accepted TC152 compiler
lineage is historical evidence, not a fresh TC153 guest pass; because
the complete laptop artifact/receipt identities are not supplied here,
the selected laptop witness rebuilds and compares the complete AOM
and linked image of successive generations under one exact lineage.
It never accepts matching file sizes alone. A full ordinary regression was deferred for TC153 alone under the
change-impact policy. The subsequent broad-impact BA155 change
required it and passed on the combined working tree (2,595 passed,
0 failed, 55 ignored; see [BA155 laptop acceptance](BYTE_ACCESS_ACCEPTANCE.md)).
This does not establish GNU dependency integration or actual catalog lookup.

## Verification and selected laptop acceptance

The developer reported all formal witnesses passed. The 2026-12-23
laptop guest selection also passed: complete-byte fixed point
(777,896-byte AOM / 506,448-byte linked image), both compiler paths,
missing-provider refusals and separate test-only linkage. The guest
test took 642.07s. Neither that selection nor the subsequent combined
BA155 regression establishes actual gettext translation-provider readiness. The six selected
native suites passed 55 supporting tests (10 formal-integrity, 7 new
header/linkage, 8 target-generation, 6 nano configuration, 17 audit
transport and 7 prior integer header tests). Native compiler/linker
diagnostics are not protected execution. See [native verification](NLS_NATIVE_VERIFICATION.json)
and [native log](NLS_NATIVE.log). No remote Rust compile/test or guest
execution occurred.

```sh
bash scripts/check-anka110-nls-runtime.sh --guest-only
```

This selection runs the Rust release library test build, cheap storage
preflight and exact ignored guest witness; it does not repeat the six
native suites or run the full ordinary Rust regression. `--native`
reruns the six native suites without Cargo; `--rust` includes both;
`--full-regression` is retained as an explicit integration selection,
not the routine TC153 command. Outputs and exact selected evidence are
in `target/nls-acceptance/`. The actual GNU source compile audit is
separate; see [TC153 dependency audit](NLS_DEPENDENCY_AUDIT.md).

Real catalog acquisition, parsing (including plural evaluator and
UTF-8 checks), file/session authority, protected lifetimes, cleanup,
codeset conversion, and the actual gettext/libiconv/regex link must
still be implemented and exercised before NLS runtime readiness.
