# TH141 storage checks: Rust module boundary correction

**Follow-up:** [laptop acceptance](TARGET_HEADERS_ACCEPTANCE.md) passes the corrected
build, 37 focused tests and ABI-2 continuation. Full ordinary regression also
passes on 2026-12-17: 2,468 passed, zero failed, 42 ignored. The correction history
below describes the earlier failure.

Prepared 2026-12-16 against `Archive(20261217-030414).zip`. All 1493 comparable
archive files matched the workspace before this correction.

The laptop passed four runner tests, then compilation stopped after 5.556
seconds. No new Rust test or guest bootstrap ran. Three E0624 errors came from
calling `Kernel::compiler_candidate_account` in `userspace_rebuild` even though
it is `pub(super)` inside `os::heap_application`. A fourth E0596 error came from
calling that mutable method through an immutable `k` in a service test.

The account method can initialize custodian storage on first use, so its
`&mut self` requirement is intentional. Its visibility and implementation are
unchanged. The correction:

- Moves the existing preflight accounting into test-only
  `os::compiler_retry::service::storage_checks`, inside the authorized Rust
  module boundary. The caller passes the same three source bundles and profile.
- Adds a test-only service checkpoint that logs usage and returns only the live
  transient byte count. Account handles remain inside the OS service.
- Makes the service test's kernel binding mutable.

The selected quotas, accounting formulas, compiler sources, source-map checks,
fresh execution checks and ABI-2 continuation are unchanged. Every preflight
reservation/refund assertion and the final zero-transient assertion remains.

Validation here: all four runner tests pass; all 33 Rust files referring to
`compiler_candidate_account` are inside `src/anka64/os/`; its original private
signature is unchanged; diff whitespace checks pass. This reference audit is
not a Rust type check. **No Rust build/test was run in delivery.**

After extracting this patch over the matching source:

```sh
cd /Users/enginatik/git/cee/anka &&
touch src/lib.rs &&
bash scripts/check-anka110-target-headers-runtime.sh --abi2-only
```

The runner compiles all Rust tests before fast checks or guest execution. It
retains the existing build cache and still skips the already-passed Stage-3
probes. The continuation requires a new validated in-process compiler lineage.
[Source identities and diagnostic counts](TARGET_HEADERS_STORAGE_BUILD_FIX.json)
record this correction separately from previous acceptance evidence.
