# FM150 developer-laptop acceptance

December 22, 2026 — selected FM150 formal, runtime, protected guest and
ordinary regression acceptance complete, based on developer-provided evidence.
This documentation closure does not modify runtime, compiler, configuration,
theories, file records, or AOM/publication admission. Merge remains a
developer repository operation.

## Evidence

| Gate | Result |
|---|---|
| Formal generation and Kleis | 315 positive / 315 explicit hostile disproofs, seven Python runner checks (developer transcript) |
| Remote native diagnostics | Three FM150 compiler/projection checks, 19 target-header and six nano-target regressions, seven formal Python checks; no remote Rust compilation or tests |
| FM150 focused runtime | All six exact selected Rust tests, including storage preflight, passed |
| Exact compiler fixed point and protected guest | Complete AOM and linked-image byte equality, 770,520-byte AOM / 500,208-byte image, fresh Stage-3 and ABI-2 launches exit 42, 666.36 s |
| Ordinary full Rust regression | 2,589 passed, 0 failed, 51 ignored, 0 measured, 0 filtered out, 2,921.19 s; host watchdog exit 0 |
| Pinned dependency diagnostics | 16 nano units advance to curses.h; regex reaches stdcountof.h |

The separately selected guest witness is intentionally ignored by the
ordinary regression. Compared with the previously accepted integrated
TC146/NE147/SA148/SM149 ordinary result (2,583 passed, 50 ignored), FM150 adds
six passing tests and one ignored witness, with no failures.

Focused tests in [complete laptop transcript](FILE_METADATA_LAPTOP_FOCUSED_GUEST.log):
`fm150_path_missing_denial_and_unknown_time`,
`fm150_pinned_exact_version_guarded_save_and_type`,
`fm150_rejects_short_or_typed_output_and_write_only_handle`,
`fm150_resource_work_exhaustion_has_no_disclosure`,
`fm150_clock_binding_exact_field_and_view`, and `fm150_storage_preflight`.
The same transcript contains the explicit fixed-point sizes, two successful
fresh launches through each compiler path as checked by the witness, and
zero transient storage at completion. The full ordinary result is the
[developer-provided terminal excerpt](FILE_METADATA_LAPTOP_REGRESSION_SUMMARY.log),
not a copy of the entire regression log or runner JSON. The runner recorded
its full results locally under `target/file-metadata-acceptance/`.

The delivered runtime overlay was recovered by its exact SHA-256. The
developer's uploaded post-guest source archive matches all 1,885 source
hashes in the earlier native diagnostic evidence, with no omissions or
mismatches. This authenticates the uploaded archive against the delivered
source set; the subsequent full-regression report is supplied by the
developer, not a separately reproduced run in the work environment.
See [machine-readable closure](FILE_METADATA_LAPTOP_VERIFICATION.json) and
[original delivery evidence](FILE_METADATA_RUNTIME_VERIFICATION.json).

## Scope and next task

FM150 reuses the ordinary-file and snapshot contracts, scoped directories
and path resolution, protected output spans, immutable AOM receipts and
publication/storage admission. Configurable resource profiles remain in
force. The native kernel acquires no POSIX credentials, ownership changes,
mode-based authorization or ambient descriptor semantics.

Selected sys/stat.h projection requires truthful field-specific, version-bound
clock evidence. Production clock-record provisioning and the port's use of
exact-version save expectations are still open. No claim of complete POSIX
or nano runtime support is made; unsupported ownership/time setters remain
unselected or refused.

The [pinned audit](FILE_METADATA_DEPENDENCY_AUDIT.md) remains the basis for the
next task: checked array-count support (`stdcountof.h`) in Kleis and both
AnkaCC paths, then re-audit. Generated gettext/libiconv configuration,
real library builds, curses and guest interactive nano acceptance remain
separate.
