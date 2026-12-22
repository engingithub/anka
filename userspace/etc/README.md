# Guest configuration

This directory is reserved for future guest configuration payloads. It
contains no active configuration files. An intended logical `/etc` name is
not an authority source.

Host-selected configuration and deployment credentials remain outside the
guest source tree. In particular, enrollment, provider permission, runtime
activation and boot admission cannot be restored from saved guest JSON or
inferred from a file path.

See [SETUP.md](../../SETUP.md) for hosted installation, the repository
[config](../../config) directory for reference build/runtime policies, and the
[userspace guide](../README.md) for logical namespace boundaries.

Historical context: [previous README](../../docs/history/readme-2026-12-22/userspace__etc.md).
