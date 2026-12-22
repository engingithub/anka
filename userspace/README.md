# Anka64 userspace

This directory contains guest C sources, target headers, native libraries and
system-service implementations. AnkaCC is a self-hosting C23 compiler under
development, with documented protection-related restrictions; see the
[C23 roadmap](../docs/C_COMPILER_CONVERGENCE.md).

## Source tree and namespace

| Directory | Purpose |
| --- | --- |
| [bin](bin/README.md) | Example programs, file tools and acceptance probes |
| [include/anka](include/anka/README.md) | Anka API and internal headers |
| [include](include) | Target C and selected compatibility headers |
| [lib](lib/README.md) | Guest library implementations |
| [etc](etc/README.md) | Reserved guest configuration area |
| [system](system/README.md) | Toolchain and service sources |
| [system/compiler](system/compiler/README.md) | AnkaCC, preprocessing and linking |
| [system/services](system/services/README.md) | Service composition |

The source layout mirrors intended logical guest paths such as `/bin`,
`/lib` and `/system`. A host source filename, a guest logical name, a stored
ArtifactKey and an execution capability are different things. The tree is not
automatically a mounted filesystem or an installed ISO C library.

## Building and running programs

Use a developer build directory separate from installed/enrolled executables
(see the [root guide](../README.md)). For example, from the repository root:

```bash
export CARGO_TARGET_DIR="$PWD/target/development-build"
cargo run --release --locked -- rebuild --run userspace/bin/protected_pointer_probe.c
```

The protected rebuild route constructs authorized source bundles, compiles
and links the module, and publishes and admits it before execution. Use
`--include FILE` to explicitly bind a header by its basename for this CLI;
there is no implicit host-system header search or host compiler fallback.
Other source-bundle interfaces support explicitly authorized bindings.
Use `--storage-profile FILE` to select a reviewed compiler storage profile;
see [compiler storage profiles](../docs/COMPILER_STORAGE_PROFILES.md).

The development monitor also supports `compile bin/hello.c` and
`run /bin/hello`. Monitor demonstrations and protected rebuild/launch
acceptance are distinct paths. Callable protected `main` has checked return
and exit handling; a raw standalone entry uses its explicit process-exit ABI.

## Guest interfaces

Guest pointers are protected references, not forgeable host addresses.
Typed memory operations, allocation and reclamation preserve bounds, rights,
lifetime and custody. Ordinary file and directory operations require
capabilities; logical names alone confer no authority. File snapshot and
replacement operations provide the foundation for saving edited files.

Target headers and library functions are listed in the
[header guide](include/anka/README.md) and [library guide](lib/README.md).
The local `signal.h` adapter is a userspace compatibility layer over the
native event model; trusted reference-terminal/session routing and actual
wait cancellation passed [integrated acceptance](../docs/SIGNAL_TERMINAL_ACCEPTANCE.md). Anka64 is not defined as a POSIX kernel.

For persistent artifacts and stored restart, refer to the
[architecture](../ARCHITECTURE.md) and [acceptance records](../docs/ACCEPTANCE.md).
For the active application milestone, see the
[nano roadmap](../docs/NANO_MILESTONE_ROADMAP.md).

Earlier rebuild details and historical checkpoints are preserved in the
[previous README](../docs/history/readme-2026-12-22/userspace.md).
