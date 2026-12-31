# Anka target libraries

`stat.c` projects FM150 exact native metadata with provisioned clock evidence, implements scoped stat/lstat and mkdir, and refuses unsupported mode mutation; see [FM150 runtime](../../docs/FILE_METADATA_RUNTIME.md).

AnkaCC targets C23 under development with documented protection-related
restrictions. Libraries implement selected standard and compatibility
interfaces against Anka64's native protected facilities, not against host libc.

| Source | Scope |
| --- | --- |
| [arguments.c](../startup/arguments.c) and [getopt.c](getopt.c) | [TC213 protected main and argument authority](../../docs/TC213-arguments.md) |
| [curses.c](curses.c) and [screen_output.c](screen_output.c) | [TC212 protected curscr and terminal screen authority](../../docs/TC212-curscr.md) |
| [time.c](time.c) | [TC211 protected time and clock authority](../../docs/TC211-time.md) |
| [sscanf.c](sscanf.c) | [TC210 protected sscanf](../../docs/TC210-sscanf.md) |
| [glob.c](glob.c) | [TC209 protected glob and globfree](../../docs/TC209-glob.md) |
| [fd.c](fd.c) | [TC208 protected working directory](../../docs/TC208-chdir.md) |
| [fd.c](fd.c) | [TC207 delegated realpath](../../docs/TC207-realpath.md) |
| [qsort.c](qsort.c) | [TC206 protected sorting](../../docs/TC206-qsort.md) |
| [mbconv.c](mbconv.c) | [TC205 protected mbstowcs and wctomb](../../docs/TC205-multibyte.md) |
| [libgen.c](libgen.c) | [TC204 protected basename and dirname](../../docs/TC204-libgen.md) |
| [fd.c](fd.c) | [TC203 protected access checks](../../docs/TC203-access.md) |
| [stdio.c](stdio.c) | [TC202 protected getline and caller-owned buffers](../../docs/TC202-getline.md) |
| [strtol.c](strtol.c) | [TC201 protected integer conversions](../../docs/TC201-strtol.md) |
| [getenv.c](getenv.c) | [TC192 protected process environment and literal putenv](../../docs/TC192-getenv.md) |
| [strerror.c](strerror.c) | [TC191 protected error messages](../../docs/TC191-strerror.md) |
| [getpid.c](getpid.c) | [TC190 protected process identity](../../docs/TC190-getpid.md) |
| [exit.c](exit.c) | [TC189 process termination and stream cleanup](../../docs/TC189-exit.md) |
| [getopt.c](getopt.c) | [TC188 option parsing and protected argument vectors](../../docs/TC188-getopt.md) |
| [fd.c](fd.c), [stdio.c](stdio.c) | [TC187 nano file descriptors and snapshot truncation](../../docs/TC187-fd.md) |
| [curses.c](curses.c), [screen_terminal.c](screen_terminal.c) | [TC186 nano screen interface and dependency inventory](../../docs/TC186-curses.md) |
| [string.c](string.c) | Protected string and byte operations |
| [ctype.c](ctype.c), [wctype.c](wctype.c), [locale.c](locale.c), [multibyte.c](multibyte.c), [unicode](unicode) | Character classes, selected locale and multibyte interfaces, generated Unicode tables |
| [btowc.c](btowc.c) | [TC176 protected btowc and gnulib btoc32](../../docs/TC176-btowc.md) |
| [c32_case.c](c32_case.c) | [TC164 protected C32 single-character case conversion](../../docs/TC164-runtime.md) |
| [c32_class.c](c32_class.c), [c32_lookup.c](c32_lookup.c), [c32_name.c](c32_name.c), [c32_apply.c](c32_apply.c) | [TC163 protected C32 callbacks and provider selection](../../docs/TC163-runtime.md) |
| [uchar.c](uchar.c) | TC154 C32 restartable conversion over TC142; [native and both protected guest paths accepted](../../docs/UCHAR_ACCEPTANCE.md) |
| [errno.c](errno.c) | Protected error-state access |
| [dirent.c](dirent.c) | Directory adapter |
| [terminal.c](terminal.c) | SM149-provisioned terminal receipt polling, safe-point dispatch and selected scalar read |
| [stdio.c](stdio.c), [format.c](format.c) | Protected streams, checked formatting and file operations |
| [gettext.c](gettext.c) | [TC196](../../docs/TC196-nano-catalog.md) linked UTF-8 MO lookup and immutable anka:/locale binding |
| [nano_command.c](nano_command.c) | [TC195](../../docs/TC195-command-identity.md) shared identity for nano string bindings, aborts on generic invocation |
| [nano_signals.c](nano_signals.c), [nano_terminal.c](nano_terminal.c) | [TC193](../../docs/TC193-nano-signals.md) scoped Ctrl-C, resize mask and trusted terminal startup |
| [signal.c](signal.c), [signal_native.c](signal_native.c) | Ordinary user-space signal adapter and native-event bridge |

The supported locale profiles include C/POSIX and C.UTF-8, with 16 generated
Unicode 17.0.0 units accepted through the guest paths. This does not establish
a complete localization or encoding library. See
[TC142](../../docs/UNIONS_LOCALE_ACCEPTANCE.md).

Protected stdio and checked formatting have both compiler-path, exact
fixed-point and regression acceptance under
[TC145](../../docs/STDIO_FORMATTING_ACCEPTANCE.md). C23 checked integer
operations use [target header/compiler intrinsics](../../docs/CHECKED_INTEGER_RUNTIME.md),
not a separate C library routine.

The target `stdlib.h` declares [TC175](../../docs/TC175-abort.md)
`void abort(void);` as a direct protected intrinsic. It terminates the
calling process without invoking a signal handler or flushing stdio.

Allocation uses protected heap services. The target `stdlib.h` declares
`malloc(int bytes)`, `free(void *)` and the [TC162 replacement
intrinsic](../../docs/TC162-runtime.md) with an unsigned long byte count.
[TC171 calloc](../../docs/TC171-calloc.md) checks both unsigned factors
before requesting zeroed storage. The Anka profile returns null for a zero product. Full ISO C library
conformance remains open.

The [SA148 local adapter](../../docs/SIGNAL_ADAPTER_ACCEPTANCE.md) has
both guest-path and exact fixed-point acceptance. The native bridge source
does not by itself establish trusted session-origin delivery or cancellation.
The kernel event model stays separate from signal numbering, handlers and
user-space policy. See [native events](../../docs/NATIVE_EVENTS_RUNTIME.md)
and [common session authority](../../docs/SESSION_AUTHORITY_RUNTIME.md).

Every library component must be built with explicit authorized source/header
bindings and appropriate configurable resource policy. Do not substitute host
headers or link host implementations. See the [C23 roadmap](../../docs/C_COMPILER_CONVERGENCE.md)
and [third-party dependency recipes](../../third_party/README.md).

Earlier checkpoint descriptions: [previous README](../../docs/history/readme-2026-12-22/userspace__lib.md).
