# Hosted reference enrollment provider (EP110)

This is a bounded reference provider for independently checked installation
authority. It is not a Keycloak realm administrator or a production fleet
service. The current hosted composition also implements separate boot
authority, durable live intent and reviewed runtime migration.

Read [ENROLLMENT_PROVIDER.md](../../ENROLLMENT_PROVIDER.md) and
[SETUP.md](../../SETUP.md) before selecting or changing provider state.

## Components

| Source | Responsibility |
| --- | --- |
| `server.py` | Strict request parsing, authenticated mTLS callers, bounded connections |
| `store.py` | Durable reservation, authority checks, baseline CAS, outcome commit, revocation and recovery fencing |
| `client.py` | Pinned server, finite owner, retained intent, replay/uncertainty checks |
| `verifier.py`, `identity_inputs.py` | Separate trusted verification role and preprovisioned identity inputs |
| `common.py` | Strict encoding, full-width identities/digests, private files and deadlines |
| `boot_authority.py`, `live_authority.py`, `runtime_policy.py` | Later authority and reviewed boot/runtime composition |
| `integration.py`, `acceptance.py` | Reference integration and acceptance harnesses |

Each service/database selects one installation in the original EP110 scope.
The provider distinguishes installation root administrator, verifier, client
and other explicitly configured roles. Identity proof is not ambient
permission. Reservation, durable completion and outcome recovery are distinct
actions. A provider or supervisor is not granted enrollment authority merely
because it has storage access.

## Isolated tests

From the repository root:

```bash
PATH="/usr/bin:/bin:/usr/sbin:/sbin:$PATH" \
  bash scripts/check-anka110-enrollment-provider.sh
```

This gate uses Python, SQLite, OpenSSL, private temporary files and loopback
TLS; it does not run Cargo or require deployed Keycloak. The unchanged
formal gate can be selected with a local Kleis installation:

```bash
python3 scripts/check-anka109-gates.py \
  --kleis "$HOME/.cargo/bin/kleis" \
  --kleis-root "$HOME/git/cee/kleis" \
  --only-enrollment-provider --timeout 1800
```

The reference acceptance does not prove hardware flush, rollback-resistant
storage, independent retention or availability under host compromise.

## Existing installations

Example [service](service.example.json) and [identity](identity.example.json)
configuration are not live authority. Initialize a database only as part of
an explicitly authorized new installation. For an existing enrolled instance,
retain the database, keys, live provider records and selected runtime; do not
run `init` or recreate the realm. Hosted live boot and revocation have
accepted reference evidence; follow the [current runbook](../../SETUP.md#hosted-boot-accepted)
for provider operation and [migration](../../SETUP.md#runtime-migration).

See the [previous provider README](../../docs/history/readme-2026-12-22/scripts__enrollment_provider.md)
for the detailed protocol, configuration and historical gate descriptions,
and [acceptance records](../../docs/ACCEPTANCE.md) for current evidence.
