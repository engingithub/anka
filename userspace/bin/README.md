# Guest programs and probes

`bit_fields_probe.c` is the TC156 positive witness for packed scalar fields, signed/unsigned conversion, single evaluation, typed copy with protected pointers, static storage and nested union common-prefix reads. Native compilation/linking and protected execution passed in both paths (exit 42) ([runtime](../../docs/BIT_FIELDS_RUNTIME.md)).

`file_metadata_probe.c` is the FM150 laptop guest witness for projected metadata, pinned versions and guarded saves (both compiler paths accepted, exit 42; [FM150 acceptance](../../docs/FILE_METADATA_ACCEPTANCE.md)).

These sources exercise Anka64 guest execution, native services, and the
AnkaCC C23 compiler under development. Source presence does not establish
that a program is installed in a particular guest.

| Area | Programs |
| --- | --- |
| Basic monitor and networking | `hello.c`, `socket_echo.c` |
| Protected memory and I/O | `pointer_probe.c`, `protected_pointer_probe.c`, `byte_pointer_probe.c`, `typed_input_probe.c`, `typed_output_probe.c`, `malloc_probe.c`, `local_initialization_probe.c` |
| C language | `structure_probe.c`, `types_probe.c`, `control_flow_probe.c`, `calls_probe.c`, `checked_integer_probe.c`, `array_count_probe.c` ([TC151 guest acceptance](../../docs/ARRAY_COUNT_ACCEPTANCE.md) passed) |
| TC152 integer header | `integer_header_probe.c` ([implementation](../../docs/INTEGER_HEADER_RUNTIME.md); [laptop acceptance passed](../../docs/INTEGER_HEADER_ACCEPTANCE.md)) |
| TC154 C32 interface | uchar_probe.c ([runtime and laptop acceptance](../../docs/UCHAR_ACCEPTANCE.md)) |
| Target library | `string_probe.c`, `target_headers_probe.c`, `nano_adapter_probe.c`, `unions_locale_probe.c`, `stdio_probe.c`, `stdio_close_probe.c`, `signal_adapter_probe.c`, `terminal_adapter_probe.c` |
| File and directory tools | `cat.c`, `wc.c`, `file_lifecycle.c`, `file_readback.c`, `directory_lifecycle.c` |
| Storage and execution | `storage_select.c`, `storage_upload.c`, `storage_download.c`, [protected_modules](protected_modules) |

Use the protected rebuild route from the repository root (developer machine):

```bash
export CARGO_TARGET_DIR="$PWD/target/development-build"
cargo run --release --locked -- rebuild --run userspace/bin/protected_pointer_probe.c
```

The protected module probes test source construction, linking, publication,
fresh launch and cleanup; the monitor demonstrations are separate. A callable
C `main` returns through the protected entry ABI; raw entry programs must
explicitly exit through their own ABI. See the
[compiler guide](../system/compiler/README.md).

The file tools use bounded buffers and protected ordinary file operations;
they do not imply a complete POSIX command environment. Their dedicated gate
is [check-anka110-file-tools-runtime.sh](../../scripts/check-anka110-file-tools-runtime.sh).
See [file tools](../../docs/FILE_TOOLS_RUNTIME.md),
[directories](../../docs/DIRECTORIES_RUNTIME.md) and
[guest files](../../docs/GUEST_FILE_RUNTIME.md).

The local signal adapter probe establishes ordinary local dispatch, not
trusted terminal signal delivery or POSIX process semantics. See
[SA148 acceptance](../../docs/SIGNAL_ADAPTER_ACCEPTANCE.md).

For per-probe evidence, including real guest/fixed-point acceptance, consult
[acceptance records](../../docs/ACCEPTANCE.md). Historical program results
are preserved in the [previous README](../../docs/history/readme-2026-12-22/userspace__bin.md).

### BA155 byte-access probe

`byte_access_probe.c` is a focused guest acceptance witness for protected
byte checks, single evaluation, unsigned bytes, and TC134 scan/copy
behavior. See [BA155 runtime](../../docs/BYTE_ACCESS_RUNTIME.md).
