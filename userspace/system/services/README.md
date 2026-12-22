# Guest system services

Services are protected compositions, not implicitly privileged processes.
Their publication and launch require explicit authority and bounded resources.

- [net](net/README.md): reference network protocol modules, frame service,
  socket HTTP and replay examples.

Native events, process control, operation cancellation and session authority
are protocol-independent trusted-runtime facilities. Terminal, HTTP and future
window services can use the same authority model rather than defining kernel
semantics around a presentation protocol. See
[NE147](../../../docs/NATIVE_EVENTS_RUNTIME.md),
[SM149](../../../docs/SESSION_AUTHORITY_RUNTIME.md) and the
[SA148 adapter](../../../docs/SIGNAL_ADAPTER_RUNTIME.md).
The separate [anka-wland](https://github.com/engingithub/anka-wland) project
explores future window/display services; no implemented wlandd is claimed here.

For hosted installation and external enrollment authority, use
[SETUP.md](../../../SETUP.md). For scope and evidence, see
[architecture](../../../ARCHITECTURE.md) and
[acceptance records](../../../docs/ACCEPTANCE.md).

Historical context: [previous README](../../../docs/history/readme-2026-12-22/userspace__system__services.md).

The [SA148 trusted terminal reference integration](../../../docs/SIGNAL_TERMINAL_RUNTIME.md)
uses SM149 authority and the existing native ABI; physical frontend service
wiring remains separate from the accepted [reference runtime](../../../docs/SIGNAL_TERMINAL_ACCEPTANCE.md).
