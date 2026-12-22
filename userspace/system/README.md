# Guest system components

This tree groups source for the intended logical `/system` namespace.
It is not a mounted privileged filesystem; identity, publication, admission
and authority are established separately.

- [compiler](compiler/README.md): the Anka preprocessor, self-hosting C23
  compiler under development and linker, protected construction paths and
  exact compiler fixed-point acceptance.
- [services](services/README.md): bounded protected services and composition,
  including the reference network stack.

The native event and process-control model and shared session authority are
trusted-runtime facilities. They do not derive authority from a service path
or adopt terminal, HTTP, window-system or POSIX policy in the kernel. See
[NE147](../../docs/NATIVE_EVENTS_RUNTIME.md) and
[SM149](../../docs/SESSION_AUTHORITY_RUNTIME.md).

See the [architecture](../../ARCHITECTURE.md), [userspace guide](../README.md)
and [acceptance records](../../docs/ACCEPTANCE.md) for current scope.
Historical context: [previous README](../../docs/history/readme-2026-12-22/userspace__system.md).
