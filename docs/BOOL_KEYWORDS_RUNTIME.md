# TC158 · C23 Boolean keywords

The [Kleis gate](BOOL_KEYWORDS.md) passed on the developer laptop. The first
full regression reported 2,602 passes, one TC127 failure and 60 ignored tests.
The TC127 correction passed the full laptop regression on 2026-12-25.

## Implementation

* ankapp expands macros before interpreting remaining identifiers in conditional
  expressions. The exact token `true` yields 1. Other residual identifiers yield
  0. The existing `defined` and `#ifdef` paths query macro bindings. The target
  `<stdbool.h>` exposes the compatibility marker without defining keyword macros.
  TH141 and nano include the header under the same explicit source authority as
  the other reviewed target headers.
* Both Stage-3 and ABI-2 recognize complete, case-sensitive words in q7.
  `bool` uses the existing `_Bool` specifier (61). `true` and `false` use typed
  literal token 4 with kind 5 and value 1 or 0. This keeps scalar size, rank,
  qualifiers, one-bit fields, integer promotions and ATY1 identity consistent.
  In protected code, the literal zero and `false` carry the null pointer
  marker through parentheses and unary minus (including `-(-0)`, TC125).
  Negation preserves the marker only when its operand already carries it. An ordinary Boolean variable holding zero
  cannot serve as a null pointer constant.
* The assignment path in q42 converts a pointer to Boolean with the existing
  paired truth operation. Casts use the same operation. Pointer comparisons
  query q42 only for two pointers. Stores and returns normalize integers before
  narrowing. Protected reads and returned Boolean words use the existing
  noncanonical representation fault path. Register conversion in place keeps
  a previously loaded pointer pair intact.
* ankald resolves the callable declaration from the validated interface, checks
  arity, fixed argument kinds, pointer depths and qualifier words, and admits
  only promoted scalar kinds or pointers for variadic tails and va_arg.
  Fixed Boolean arguments retain kind 5. Tail Booleans use int, kind 1.
  The normal structural type comparison, Rust metadata admission, target
  checks, packet validation, private snapshots and return stack remain in force.
  The CPU rejects scalar Boolean arguments outside 0 and 1 before committing
  a call, whether delivered by register or packet. No wire version changed.

## TC127 regression

TC158 initially recomputed the null pointer marker from the folded value in
both binary expression parsers. This admitted `int *p=0; p=1>2;` under Anka's
narrower TC127 rules. Both parsers now keep the numeric result for constant
folding and clear the marker when a binary operator consumes its operands.
The original TC127 rejection case also runs in the TC158 protected guest suite.

## Laptop acceptance

`bash scripts/check-anka110-bool-runtime.sh --full-regression` passed.
The Rust library suite recorded 2,605 passes, zero failures and 61 ignored
tests in 2,928.16 seconds. This includes the previously failing
`p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address`.
The local run directory is
`target/bool-runtime-acceptance/20261225-185550-23986/`.

For a focused rerun, use `bash scripts/check-anka110-bool-runtime.sh --tc127`.
It runs the TC127 native rejection test, the TC158 native pointer cases and
the exact Rust test that reported the failure.

Run `bash scripts/check-anka110-bool-runtime.sh --all` after installation.
Native diagnostics cover preprocessing, target facts, both C producers, cross-
producer links, mutated TC144 sites, policy boundaries and bootstrap geometry.
Focused Rust tests run before the ignored protected guest test. The latter
requires equal complete compiler AOMs and equal linked images, including code
size, literal boundary and entry. It runs 17 cases through each producer with
the real guest preprocessor and linker. Multi-module cases run in both orders.
Rejected requests must leave publication epochs unchanged. ABI-2 checks
reservation stability on repeated runs and transient storage reclamation.

Use `--native` for native checks alone, `--focused-only` for focused Rust checks,
or `--guest-only` for focused Rust checks and guest acceptance. The
`--full-regression` mode extends the complete run with the TC144, TC156 and
TC157 guest suites and ordinary Rust library tests. The previous formal run can
be repeated separately with `bash scripts/check-anka110-bool.sh --with-predecessors`.

The runner honors ANKA_COMPILER_RUN_CONFIG, ANKA_COMPILER_MEMORY_CONFIG,
ANKA_COMPILER_SERVICE_MEMORY_CONFIG, ANKA_LINKER_MEMORY_CONFIG,
ANKA_COMPILER_STORAGE_CONFIG, ANKA_STRUCTURES_CONFIG, ANKA_PREPROCESSING_CONFIG,
ANKA_TARGET_HEADERS_CONFIG, CARGO_TARGET_DIR and ANKA_DEBUG_TIMEOUT_SECS.
The development storage fallback is config/compiler-storage-large.conf.
The diagnostic timeout defaults to 1200 seconds. No production policy default
or compiler table layout changed. Source, work, storage and output refusals
remain failures under the selected limits.

The dynarray case models the declaration and sentinel comparison at the
reported GNU site. A fresh pinned GNU audit is needed to locate the next
diagnostic. No complete dependency build or nano acceptance is claimed.
