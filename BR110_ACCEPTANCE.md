# BR110 hosted readiness acceptance — 2026-11-29

The hosted diagnostic slice passed the developer's laptop gate. This is acceptance
of bounded readiness diagnostics, not production boot readiness or authorization.
The implementation retains missing production suppliers and disabled live/boot
admission. The developer subsequently confirmed merge to `main`.

| Check | Observed result |
| --- | --- |
| Kleis contract, earlier laptop Podman run | 239 positive witnesses; 239/239 hostile witnesses explicitly disproved |
| Initial Python attempt | 1 failure and 10 errors; group-writable Python rejected before an initial snapshot was established |
| Full release library suite | 2100 passed, 0 failed, 22 ignored in 411.82s; includes all 20 BR110 Rust tests |
| System-Python file diagnostic | All four fixture file roles accepted; Python mode 0755, OpenSSL mode 0555 |
| Focused Python worker/file/crypto/mTLS checks | 20 passed in 1.782s |
| Gate-runner checks | 9 passed in 0.166s |
| Focused Rust owner/transport checks | 20 passed, 0 failed in 0.90s |
| Release binary build | Completed; reported duration 7.38s |
| Compiled CLI acceptance | All five checks printed PASS |

The five compiled checks were:

- `br110_real_rust_worker_files_and_required_supplier_gap`
- `br110_wrong_manifest_pin_denies_before_positive_observations`
- `br110_invalid_arguments_redacted`
- `br110_help_entrypoint`
- `br110_sigterm_reaps_stalled_private_worker`

## Interpreter issue and accepted command

The first interpreter had mode **0775**. Ownership, canonical path, regular-file
shape and size passed; group-write permission correctly failed the unchanged
readiness policy. Downstream `Refused: 1` errors followed because no valid initial
snapshot existed. This was not a Rust test failure or a reason to relax the check.
The source archive matched the delivered implementation.

The diagnostic then passed with `/usr/bin/python3`. The focused gate completed with:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-boot-readiness.sh
```

No installed permissions, source checks or semantic deadlines were changed.
The PATH override applies only to that invocation and selects system tools ahead
of the group-writable interpreter. Selecting tools this way is not production
installation enrollment, manifest authentication or complete dependency provenance.

The full-suite command, run earlier on the same delivered source, was:

```bash
cargo test --release --locked --lib -- --test-threads=1
```

The 22 ignored tests were not run by that command. Focused counts overlap the full
suite and are not additive. Compiler warnings were present; they did not prevent
build or test completion. No automated `cargo fix` or unrelated warning cleanup
was performed. No Rust compilation/tests were run in the delivery environment.

## Scope and next gate

The tests cover the actual Rust-to-embedded-Python-to-file diagnostic path, exact
manifest/input bindings, deliberate missing-provider denial, argument redaction,
help and SIGTERM cleanup. The Python crypto/network fixtures use local real
RSA/mTLS endpoints; this is not a fresh BR110 acceptance against deployed Keycloak.
Prior LK110 real-Keycloak/guest/file acceptance remains a separate checkpoint.

The public diagnostic still returns `not_ready` and cannot emit boot permission,
consume an attempt or launch a guest. Production artifact-service registration,
independent rollback-resistant attempt readiness and complete installation recovery
suppliers remain unimplemented. The accepted CLI checks deliberately require that
denial. Native/FPGA boot, enrollment, final admission and remote TLS storage remain
separate work; no profiling or performance improvement is claimed.

The subsequent [IE110 formal slice](INSTALLATION_ENROLLMENT.md) specifies installation
enrollment, authenticated trust selection and machine-credential provisioning,
rotation and recovery. IE110 formal acceptance passed on the developer laptop and
PR #48 is merged. Its hosted owner/inspection adapter subsequently passed the
laptop gate, including all BR110 regressions, and the full release library suite
(2128/0/22 in 270.84s); [IE110 evidence](INSTALLATION_ENROLLMENT.md#accepted-laptop-evidence-2026-11-30)
records the exact scope. Hosted changes are now merged by user confirmation; production enrollment
providers remain absent. Local boot policy, independent attempt consumption/crash reconciliation
and final admission follow. Broad guest compiler enrichment remains after boot
completion. IE110 does not alter the BR110 acceptance results above.

## Evidence and delivery records

Acceptance was read from the supplied terminal archives:

- `test-output-bood-readiness-2.txt.zip` — earlier formal Podman acceptance.
- `test-output-boot-readiness-hosted.txt.zip` — initial Python failure and complete
  passing full-library run.
- `test-output-boot-readiness-diagnostics.txt.zip` — successful system-Python
  diagnostic and complete focused gate including five compiled CLI checks.

The earlier `BR110_HOSTED_DELIVERY.md` and generated `*_FILES.json` manifests describe
what was known at delivery time; this document supersedes their pending-validation
notes. They are handoff records rather than runtime inputs. Temporary diagnostics,
ZIP files, delivery manifests and Python caches need not be staged for this PR.

## Subsequent EP110 reference checkpoint

The [EP110 formal contract](ENROLLMENT_PROVIDER.md) passed 125/125 on the laptop
and is merged. Its [hosted reference runtime](scripts/enrollment_provider/README.md)
now has 104 passing delivery Python checks, including the existing BR110 worker and
runner regressions. This adds actual local TLS/durable-store/crash mechanics, with
laptop runtime confirmation pending. It does not alter BR110's accepted evidence,
register production suppliers, prove independent retention or enable boot.
