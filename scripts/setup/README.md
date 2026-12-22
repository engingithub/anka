# Hosted installation and enrollment

The authoritative operator runbook is [SETUP.md](../../SETUP.md). Identity
deployment and backups are documented in
[KEYCLOAK_DEPLOYMENT.md](../../KEYCLOAK_DEPLOYMENT.md).
These scripts perform distinct operator, holder, provider, issuer and boot
operations; a successful login or staged configuration does not authorize
a live boot.

## Script families

| Purpose | Scripts |
| --- | --- |
| Local lab preparation | `podman_lab.py`, `prepare_enrollment_lab.py`, `provider_lab.py`, `keycloak_enrollment.py`, `diagnose_keycloak_upgrade.py` |
| Identity and credential acquisition | `login.py`, `holder_login.py`, `credential.py`, `issuer.py`, `issuance.py`, `issue_store.py` |
| Installation, enrollment and handoff | `hosted.py`, `enrollment.py`, `enrollment_pipe.py`, `handoff.py`, `handoff_operator.py`, `permit_operator.py`, `local_permit.py` |
| Publication and checkpoint | `publication.py`, `publication_operator.py`, `checkpoint.py`, `checkpoint_operator.py` |
| Live connection and boot | `hosted_connection.py`, `hosted_live.py`, `boot_operator.py`, `boot_worker.py`, `boot_acceptance.py` |
| Runtime replacement | `runtime_migration.py` |
| Backup | `backup_keycloak.py` |

Use each script only with the prerequisites, selected state and credentials
in the runbook. Templates, fixture state and a report of browser login are
not equivalent to retained authority.

## Existing installed reference

The accepted HB117/RM118 sequence includes initial real guest exit 42,
fresh host-process guest exit 42 with a different consumed attempt, and
denied boot after revocation. The installed permission was deliberately
revoked. Preserve the three selected runtime binaries, instance-02 state,
retained provider/issuer/login material and the accepted
`target/hosted-runtime-04/acceptance` evidence.

Do not rerun installation initialization, recreate identities, overwrite
selected executable files, or replay completed migration plans. Future
runtime changes use a new separately built candidate and reviewed migration
plan. `runtime_migration.py stage/status/authorize/accept` separates local
inspection from operator installation and exact provider authorization.
An uncertain started operation is fenced instead of blindly replayed.

Read the [accepted-operation runbook](../../SETUP.md#hosted-boot-accepted)
and [runtime migration runbook](../../SETUP.md#runtime-migration).
Normal boot does not perform Keycloak administration, issuer enrollment or
compilation. Native/FPGA boot and production deployment remain separate.

## Backup and recovery

`backup_keycloak.py` creates private logical database/role, lab-state and
pinned-image archives with checksums, metadata and recovery notes. Its
default backup destination is outside the repository under
`~/AnkaBackups`; `--verify` checks an existing backup. Real laptop backup
and file-integrity verification passed; a complete restore drill is still
untested. See the [backup runbook](../../KEYCLOAK_DEPLOYMENT.md#back-up-the-upgraded-keycloak-and-postgresql-lab).

Run Rust acceptance on the developer machine, using appropriate distinct
build and state directories. Consult [acceptance records](../../docs/ACCEPTANCE.md).
Historical procedures and earlier acceptance slices remain in the
[previous setup README](../../docs/history/readme-2026-12-22/scripts__setup.md).
