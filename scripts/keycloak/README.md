# Keycloak identity verification and test labs

These scripts implement identity preflight, holder/verifier integration and
isolated Keycloak test labs. The ordinary Anka provider authorization path is
separate from Keycloak's realm administration. Credentials remain outside
guest memory; verified identity evidence is not by itself enrollment, file,
launch or boot authority.

The operational deployment and existing-realm upgrade runbooks are
[KEYCLOAK_DEPLOYMENT.md](../../KEYCLOAK_DEPLOYMENT.md) and
[SETUP.md](../../SETUP.md). The KC110/LK110 test lab is distinct from the
browser setup/enrollment installation. Do not reset or recreate existing
realms, identities or provider state.

## Components

- `preflight.py` and `diagnostics.py`: bounded identity observations and
  classified diagnostics.
- `adapter.py`, `holder.py`: ordinary-client verifier bridge and holder
  boundaries.
- `lab.py`: isolated Podman lab operations with explicit state selection.
- `control.py`: bounded coordinator-to-Podman test control.
- `bridge_acceptance.py`: real credential and protected guest/file witness.
- `repair_server_certificate.py`: explicit reviewed test-lab certificate
  repair, never routine production or boot operation.

Run Python/OpenSSL from the trusted selected host context. The preflight
CLI's build-checkout worker must remain available where that profile requires
it. Test credentials and authorized runtime credentials are kept separate.

## Developer acceptance

From the repository root:

```bash
bash scripts/check-anka110-keycloak-preflight.sh
bash scripts/check-anka110-keycloak-bridge.sh --python-only
```

The historical real LK110 witness passed real credentials, strict TLS and
guest/file acceptance. The later existing-realm upgrade, enrolled hosted
boot, fresh-process restart and revoked-run denial also passed in their
respective scopes. Consult [acceptance records](../../docs/ACCEPTANCE.md) for
evidence; no production deployment or complete restore drill is implied.

<a id="recovery-for-the-first-laptop-run"></a>
## Recover or inspect an existing test lab

For the historical KC110 test state, run read-only diagnosis first:

```bash
python3 scripts/keycloak/lab.py doctor --state target/keycloak-preflight-01
```

If the report and reviewed lab runbook establish that recovery is appropriate
for that **same test state**, the `resume` operation attempts recovery
without recreating the identity state. Use the corresponding already-built
test binary for `check`:

```bash
python3 scripts/keycloak/lab.py resume --state target/keycloak-preflight-01
python3 scripts/keycloak/lab.py check \
  --state target/keycloak-preflight-01 --binary target/debug/anka
```

These are historical test-lab paths, not current hosted installation
selection. On macOS, the Podman machine must be available. See the
[detailed diagnostic and recovery procedure](../../docs/history/readme-2026-12-22/scripts__keycloak.md#recovery-for-the-first-laptop-run).
Do not replace the selected enrolled runtime with a developer build, reuse
production state as a fixture, or run certificate repair against an unrelated
installation.

<a id="ac110-control-probe"></a>
## AC110 control probe

The coordinator-to-Podman control probe is separate from credential checking
and guest authority. The
[historical AC110 lab guide](../../docs/history/readme-2026-12-22/scripts__keycloak.md#ac110-coordinator-to-podman-control-probe)
records the exact isolated real gate and recovery/trust boundaries.
Running it can modify the chosen test lab; inspect the selection first.
It does not administer an enrolled hosted deployment.

Earlier LK110, LG110, LA110, LT110, BR110 and enrollment checkpoints remain
in the [previous Keycloak README](../../docs/history/readme-2026-12-22/scripts__keycloak.md).
