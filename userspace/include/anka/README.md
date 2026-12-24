# Anka guest headers

`metadata.h` adds FM150 native exact-view observations and guarded-save expectations over delegated file/directory carriers; see [FM150 runtime](../../../docs/FILE_METADATA_RUNTIME.md).

These headers describe native and internal guest interfaces. Authorization
is enforced by the protected runtime; including a declaration does not grant
a capability.

| Header | Responsibility |
| --- | --- |
| [file.h](file.h), [directory.h](directory.h) | Ordinary file and directory interfaces |
| [file_tools.h](file_tools.h), [path.h](path.h) | File-tool and path helpers |
| [locale_types.h](locale_types.h) | Canonical locale type definitions shared by wchar.h and TC154 [uchar.h](../uchar.h), including char32_t and mbstate_t |
| [native_event.h](native_event.h) | Selected native-event ABI declarations |
| [signal_adapter.h](signal_adapter.h), [signal_internal.h](signal_internal.h) | User-space signal adapter/implementation boundary |
| [terminal.h](terminal.h) | Trusted terminal descriptor, safe points and scalar read results |
| [stdio_internal.h](stdio_internal.h) | Internal stdio implementation declarations |

## Target C headers

The parent [include directory](..) provides selected C23 and compatibility
interfaces: `ctype.h`, `dirent.h`, `errno.h`, `inttypes.h`, `langinfo.h`,
`libintl.h`, `limits.h`, `locale.h`, `signal.h`, `stdarg.h`, `stdckdint.h`,
`stddef.h`, `stdint.h`, `stdio.h`, `stdlib.h`, `string.h`, `strings.h`,
`sys/types.h`, `wchar.h` and `wctype.h`.

AnkaCC is a C23 compiler under development with documented protection-related
restrictions. Headers are not assertions of complete C23 or POSIX coverage.
The current `malloc(int bytes)` declaration differs from the ISO `size_t`
signature. Checked integer macros use typed compiler support; ordinary
function calls alone would not enforce all their destination-type requirements.
TC152 `stdint.h` exports exact 8/16/64, least/fast and maximum-width types;
exact 32-bit and pointer-integer aliases are intentionally absent.
TC153 `libintl.h` declares nine selected protected gettext routes, not a
translation runtime; see [interface checkpoint](../../../docs/NLS_RUNTIME.md).
See the [C23 convergence policy](../../../docs/C_COMPILER_CONVERGENCE.md),
[checked integer contract](../../../docs/CHECKED_INTEGER.md) and
[library guide](../../lib/README.md).

Native events do not encode POSIX signals. `signal.h` is a user-space adapter;
trusted session/terminal provenance and cancellation are separate integration
work under [NE147](../../../docs/NATIVE_EVENTS.md),
[SA148](../../../docs/SIGNAL_ADAPTER.md) and
[SM149](../../../docs/SESSION_AUTHORITY.md).

Headers must be selected by an authorized source bundle; the rebuild CLI does
not search the host C library. See the [compiler guide](../../system/compiler/README.md)
for inclusion, build and resource policy.

Earlier API checkpoint descriptions: [previous README](../../../docs/history/readme-2026-12-22/userspace__include__anka.md).
