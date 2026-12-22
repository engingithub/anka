# Hosted boot dependency diagnostics (BR110)

These scripts support an operator-selected hosted dependency observation
profile. Readiness checks do not enroll an installation, consume a live boot
attempt or grant permission. These diagnostic facilities are distinct from
the subsequently accepted hosted boot path.

## Diagnostic operation

Use the example [manifest](manifest.example.json) and
[enrollment input](enrollment.example.json) only as nonfunctional templates.
Replace paths and digests from independently trusted operator inputs;
review the full transitive runtime/helper/crypto closure.

With a developer-built reference executable:

```bash
"$CARGO_TARGET_DIR/release/anka" boot-readiness \
  --manifest /absolute/canonical/private/manifest.json \
  --manifest-sha256 TRUSTED_LOWERCASE_SHA256 \
  --python /absolute/path/to/trusted/python3
```

Arguments are ordered as shown. The diagnostic returns exit 1 with
`status: not_ready`; malformed choices return exit 2, help returns exit 0.
An observed row is a bounded observation, not a reusable authority receipt.
The report never claims live admission, boot authorization or attempt
consumption. A digest obtained alongside an untrusted manifest is not
authentication.

`readiness.py` and `enrollment.py` implement the bounded reference worker
paths. The launcher, OS/loader and selected Python executable are trusted
host inputs. These checks do not establish secure native hardware boot or
discover an unlisted dynamic dependency closure.

## Acceptance and installed-state preservation

From the repository root:

```bash
bash scripts/check-anka110-boot-readiness.sh --python-only
```

On the developer laptop, the same gate without `--python-only` includes
Rust compilation and CLI checks. Do not overwrite enrolled executables.
The current hosted installation has accepted initial guest launch,
fresh host-process launch and revoked-run denial (HB117/RM118); boot is
deliberately revoked after the witness. Preserve enrolled installation state
and independent provider authority. Normal boot does not administer Keycloak,
issue credentials or compile guest programs.

Use the [setup runbook](../../SETUP.md#hosted-boot-accepted) for operational
instructions, the [setup scripts](../setup/README.md) for separation of
operator actions, and [acceptance evidence](../../docs/ACCEPTANCE.md#hb117-live-accepted).

The [previous guide](../../docs/history/readme-2026-12-22/scripts__boot.md)
preserves the full BR110 manifest/trust-boundary explanation and historical
diagnostics.
