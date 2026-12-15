# TC139: retire the obsolete multidimensional-array rejection

Earlier follow-up checkpoint: **2026-12-15**. That laptop continuation stopped at
`userspace_rebuild/subscript_tests.rs:78`, after 471.87 seconds, because TC124's
`INVALID` list still contained a declaration TC139 now supports:

```c
int main(){int a[2][2];return 0;}
```

The compiler accepted it and emitted a 1,000-byte module. This is the intended
TC139 behavior. The test's expectation was obsolete; compiler/type protection
must not be weakened to preserve that expectation.

**Final acceptance:** the corrected P107 passed in **510.11 s**, with watchdog
exit 0. [Acceptance by run](NANO_ADAPTERS_ACCEPTANCE.md) records the supplied
source and complete successful log separately from this earlier failure.

## What the earlier run establishes

The supplied tail records the completed TC122/TC123 stages and the later TC124
assertion. P107's fixed call order places these after the producer/publication
retry checks, so the earlier output-retry stopping point was passed. The tail
does not include those earlier trace lines. [Retained excerpts](NANO_ADAPTERS_ARRAY_FIX_LAPTOP.log)
and [source/log hashes](NANO_ADAPTERS_ARRAY_FIX.json) identify this run separately
from the previous full-library run and successful TC139 guest suites.

| Evidence | Result |
|---|---|
| Earlier TC139 Stage-3 and ABI-2 guest suites | Both passed |
| Earlier full library | 2,438 passed, one output-retry failure, 38 ignored |
| Earlier focused P107 continuation | Reached obsolete TC124 rejection; 0 passed, 1 failed, 471.87 s |
| Current native gate | 262 passed in 19 suites |
| Final corrected P107 guest run | Passed on the laptop in 510.11 s |

## Correction and prevention

`subscript_tests.rs` now includes a two-dimensional matrix in the positive
probe, checks its 32-byte extent and verifies reads/writes in both rows. The
shared probe runs through P107's ordinary/protected paths and the existing
ABI-2 service language suite. The old negative case is replaced with an invalid
zero inner bound, `int a[2][0]`. All other malformed/type/lifetime cases remain.

The earlier native test named `test_exact_laptop_fixtures_compile_in_both_compilers`
checked the main probe and protected cases but omitted the Rust `INVALID` list.
That omission allowed a stale expectation to survive the cheap checks. The
native suite now reads the actual Rust sources and checks:

- All 54 negative cases across subscripting, unary minus, comparisons and
  division/remainder, after actual PP136 preprocessing, through raw Stage-3,
  protected Stage-3 and ABI-2 compilation. A retry response cannot count as a
  source/type rejection.
- All 11 later inline P107 pointer, integer-literal and typed-I/O refusals,
  preserving the diagnostic expected by the Rust assertion and its compilation
  route.
- The exact formerly-rejected multidimensional declaration as a positive
  control in all three profiles, plus execution of emitted raw matrix accesses
  in the native diagnostic interpreter.

The remaining P107 initialization/lifetime fixtures retain their existing
preprocess/compile/link preflight. Native results establish source acceptance
and rejection, not protected guest execution or Fabric behavior.

**No compiler, ISA, Fabric, adapter or resource-policy implementation changes
are included.** This correction changes the shared Rust fixture and native test
coverage. The [previous output-capacity correction](NANO_ADAPTERS_OUTPUT_RETRY_FIX.md)
remains unchanged. The [complete native log](NANO_ADAPTERS_ARRAY_FIX_NATIVE.log)
records 262 passing tests in 19 suites. No Rust build or test ran here.

```sh
bash scripts/check-anka110-nano-adapters-runtime.sh --p107-only
```

The existing command runs native preflight, Rust compilation and the full P107
witness, saving `target/nano-adapters-acceptance/p107.log`. It does not rerun the
already-passed TC139 ABI-2 guest suite. The supplied successful result closes the
reported P107 regression. It does not constitute a new complete library sweep.

The lesson is operational: after expanding language support, test every actual
negative fixture consumed by the long witness. A test that checks only positive
fixtures cannot support a claim that the whole fixture set was audited.
