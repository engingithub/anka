# TC145 protected stdio and checked formatting implementation

**Functional acceptance complete, 2026-12-22.** The supplied laptop log passes
the Rust build, all 27 focused checks, exact compiler fixed point, and two fresh
file-backed launches from each of Stage-3 and ABI-2, all returning 42. The guest
witness took 2,016.39 seconds and ended with zero transient storage. The developer
subsequently supplied the ordinary regression summary: **2,543 passed, zero
failed, 47 ignored in 2,839.62 seconds**, watchdog exit zero.
[The acceptance record](STDIO_FORMATTING_ACCEPTANCE.md) binds the source archive
and distinguishes the complete guest log from the reported full-suite summary.
The implementation is based on main `d311576a38933d12feac3b43d2faf12f953e7d4f`;
acceptance precedes its feature commit and merge. Nano remains the priority.

## Implementation

`userspace/lib/stdio.c` implements opaque owner-bound `FILE` streams; explicit
standard-stream binding; reads, writes, complete-item counts; EOF/error flags;
line input; pushback; checked positioning; buffering and recursive owner locks.
`userspace/lib/format.c` implements the complete checked plan parser and the
printf/sprintf/snprintf/fprintf families, including their `v` forms. Both units
are real AnkaCC sources, linked with `dirent.c`, `errno.c` and `locale.c`.

Formatting supports d/i/u/o/x/X, c/s/lc/ls, opaque p, staged n and literal %%;
hh/h/l/ll/j/z/t, flags, dynamic width/precision and positional arguments. Plans
snapshot the format, argument values, locale profile and source strings before
output. Validation rejects mixed or missing positional operands, incompatible
reused arguments, bad ranks, invalid Unicode and unsafe overlap. `snprintf`
returns the full count even on truncation, accepts a null destination at size
zero, and still performs a legitimate `%n` store at size zero. `%n` needs the
exact writable signed target kind; const targets and narrow overflow refuse.
`%p` emits `(nil)` or `<protected>`; it never serializes an address or token.

`inttypes.h` makes the reviewed `intmax_t=long` and `uintmax_t=unsigned long`
choice. It is a deliberately partial header: PRI/SCN macros and the complete
stdint/inttypes API remain open. Same-rank corresponding signed/unsigned
format arguments are permitted only when their value fits both types. Ordinary
TC144 `va_arg` rules are unchanged. C and C.UTF-8 follow the existing TC142
locale selection; no host locale is imported.

## Reuse and security boundaries

Path opening uses TC139's `anka_path_open`. File reads, writes, receipt queries,
observation and close use the existing DR132/GF130/FS129 services. GF130 IO
operations 22 and 23 expose authenticated pinned-handle metadata and the
existing snapshot seek operation. They do not create a new backend.

| IO operation | Input | Result |
| --- | --- | --- |
| 22 | Handle; null buffer; field 0/1/2/3/4 | Current rights / position / pinned length / pinned revision / lower transfer window |
| 23 | Handle; null buffer; checked absolute position | Existing FS129 seek, within the pinned extent |

Both routes check the current owner, live handle and backend evidence; a pending
uncertain write prevents position changes. `fseek` preflights signed arithmetic
and the logical extent before flushing. The low-level failed seek preserves its
position. A flush that commits some windows and then fails is not rolled back.

A FILE token is an opaque capability, not a pointer to its fields or an integer
descriptor. Public close retires that token first. The library retains internal
state, the exact request ID, bytes, revision and charge while a write is
uncertain. `anka_stdio_observe()` resolves the original receipt, never resubmits
under another ID, and completes deferred close once. An external `setvbuf`
buffer is copied into charged private storage before an uncertain effect can
outlive the caller's buffer. Process exit discards the owner registry before
closing its existing heap account.

`fclose` snapshots which standard streams refer to its live FILE token before
retiring that token. It clears those bindings after successful retirement and
keeps private cleanup state while a write is uncertain. Failed retirement
preserves the bindings. The retired token is never read again inside `fclose`.
A caller must not reuse a closed FILE alias: Anka's protected pointer transport
may fault before a second library call is entered. The separate close control
and hostile probe cover this distinction; stale-token use is not a successful
stdio operation that must return EOF.

`stdin`, `stdout` and `stderr` start null in each fresh launch. A caller supplies
an authorized FILE with `anka_stdio_bind`. Terminal/descriptor provisioning is
not invented here. `fdopen` takes an existing protected handle, not an integer.
`fopen` supports existing-file r/r+ (and b); w/w+ and a/a+ refuse. `fdopen(...,
"w")` attaches an already writable handle without truncating it. Seek-plus-write
is not atomic append, and `fflush` is not fsync or durability.

The Rust bridge adds SYS36/SYS37 for registry custody, selected policy, byte
span validation and read-only inspection of TC144's authenticated immutable
variadic snapshot. It never parses format text or implements printf on the
host. Cursor inspection validates the owner, live invocation lease, current
sealed code identity and canonical type. Capability-bearing bytes cannot be
read or overwritten through the plain-byte operations. Owner locks have bounded
recursion; this does not add a guest thread scheduler or fairness protocol.

## Resource selection and evidence

`ANKA_STDIO_CONFIG` selects a complete strict `config/stdio.conf`. Missing,
unknown, duplicate, invalid or overflowing values refuse; no implicit clamp or
retry increases them. All thirteen values are bound to the compiler profile,
prepared producer, loader attempt, frozen publication and launch validation.
Registry metadata uses checked count/size products and the existing owner/global
host-storage account; guest buffers/plans also use the existing protected heap.

| Key | Default | Consumer |
| --- | ---: | --- |
| streams | 128 | Open and closing FILE registry entries |
| buffer | 65,536 | Default buffer and setvbuf maximum; zero is an explicit refusal profile |
| format | 1,048,576 | Format snapshot including terminator |
| output | 8,388,608 | Rendered count, field width/precision and per-transfer byte total |
| args | 1,024 | Referenced variadic positions; TC144 has its independent selected call limit |
| fields | 65,536 | Parsed conversion entries, including literal %% |
| work | 100,000,000 | Logical scans, argument/table preparation, rendering and stream work |
| retained | 33,554,432 | Registry, stream state, buffers, plans, copied strings and pending payloads |
| locks | 4,096 | Recursive owner-lock depth |
| pushback | 16 | Per-stream pushback storage |
| leases | 4,096 | Concurrent charged private allocations |
| transfer | 4,096 | Maximum submitted window, intersected with the actual lower file window |
| instances | 64 | Concurrent owner registries in one Kernel |

These are ceilings, not up-front guest allocations. The registry is reserved on
first use. Current/peak retained usage is available through IO operation 7
(fields 0/1); the probe checks that all library charges return to that registry
baseline after streams and plans close. Heap and host accounting remain
independent lower checks. Old/new setvbuf storage coexist and are charged before
replacement. Work is not refunded on failure; cleanup can still release leases.
The work counter counts logical algorithm steps, not CPU cycles. Existing
compiler/application dispatch limits and watchdog deadlines bound execution.

`ANKA_APPLICATION_RUN_CONFIG` also selects `trace_records` in
`config/application-run.conf` (default 16,384, unchanged from the old constant).
The value is checked before placement, reserved exactly at the CPU-only phase
handoff, and stored in the application envelope for every dispatch check.
Accounted publication/stored launches charge the selected transaction directory
and CPU payload allowance before constructing the isolated realm. Invalid or
unaffordable selections refuse; they are never clamped or increased on retry.
The handoff replaces completed linker history only after checking quiescence,
CPU-only agents, no timer, no retained faults and no installed compiler trace
profile. Transaction IDs remain monotonic. The supplied laptop's focused checks
passed this handoff; details are in `STDIO_FORMATTING_TRACE_HANDOFF_FIX.md`.

The 64-byte digit array, four-byte UTF-8 array, two-word protected values,
96-byte canonical type records and signed 64-bit result range are representation
bounds. They are not tunable resource ceilings. Mode parsing's four-byte bound
comes from r/w plus at most one `+` and `b` and a terminator. The fixed policy
schema accepts at most 4096 bytes of configuration text.

| Unit | Source bytes | PP136 bytes | AOM bytes, each compiler |
| --- | ---: | ---: | ---: |
| stdio | 14,610 | 17,561 | 275,024 |
| format | 19,091 | 22,951 | 328,240 |
| dirent | 3,169 | 4,124 | 52,624 |
| errno | 336 | 336 | 5,224 |
| locale | 1,660 | 3,286 | 62,248 |
| probe | 2,753 | 10,279 | 167,952 |

All six AOM pairs are byte-identical. Both module link orders pass the real
linker C implementation through its native adapter. Each linked image is
627,488 bytes with 175,052 code bytes; different module orders correctly
have different layout/entry bytes. No fixed-point comparison uses these linked
image hashes. The fixture manifest records all source/output/workspace/table
measurements, source cursors and call/control work counters.

The focused close control and hostile variant additionally compile to 77,616
and 77,952 bytes. Each uses the same five library modules. Both AnkaCC paths
agree exactly, and both native link orders pass. The fixture generator checks
all eight AOM inputs and all six resulting native link outputs.

The diagnostic compiler reservation is 1,048,576 output bytes and 16,777,216
host backing bytes. These are the existing selected audit profiles. Actual
resource use is recorded separately; native RSS is not a guest heap quota.
`STDIO_FORMATTING_PREFLIGHT.json` records the effective profiles and measured
fixture geometry. No larger defaults were needed for this slice.

ABI-2 now reports type-record and field-table exhaustion through the existing
workspace-growth protocol, including whole signature and nested-field
reservations. The coordinator retains the selected `workspace_bytes`, retry
count and cumulative execution budget. The new native preflight starts with
the service's real seven table capacities; all eight stdio library/probe sources
complete within those budgets and reproduce the checked-in AOMs exactly.
The 4,096-entry encoding bound remains terminal; it is not a tunable quota.

## Checks and laptop acceptance

Already run here: the original 70 native/Python checks plus five publication-fixture
diagnostics and a repeat of the ten runner checks, the ten Kleis families (328 positive
and 328 explicitly disproved hostile witnesses), target configuration/audit
harness checks, six real compiler pairs, both native link orders and the pinned
207-unit dependency audit. The host C algorithm harness uses explicit typed
argument and file-receipt doubles; it is not protected Rust/Fabric execution.

Both laptop acceptance selections below have passed. These commands document
reproduction for future relevant changes; this documentation-only update does
not require another run. The supplied guest selection was `--guest-only`;
the combined native-plus-guest selection is:

```bash
bash scripts/check-anka110-stdio-runtime.sh --rust
```

This runs native checks and read-only fixture freshness, then one Rust no-run
build, all focused admission/ownership/file tests, actual protected execution
of the native-emitted fixtures, and the ignored guest witness. That witness
rebuilds the exact compiler fixed point, builds all six modules with the guest
Stage-3 and ABI-2 compilers, and runs two fresh directory-backed launches of each
linked program. Each must return 42, with no ambient output or retained transient
storage. Exact `CC2_1 == CC2_2` AOM and image bytes remain mandatory; the existing
code size, literal boundary and entry comparator is not changed.

The accepted ordinary regression selection is:

```bash
bash scripts/check-anka110-stdio-runtime.sh --full-regression
```

`--focused-only` stops before the slow witness; `--guest-only` includes all
focused prerequisites and the witness; `--native` runs no Rust. An empty or
wrong test selection is failure. Build/native failure stops before guest work;
independent focused failures are collected before deciding whether to continue.
Logs and per-selection source/policy identities go to `target/stdio-acceptance`.
The runner refreshes the compilation root's timestamp for ZIP overlays, so no
manual `touch` is needed. Its shell entry is Bash 3.2 compatible; Python annotations
are postponed for Python 3.9. Native AOM fixtures are intentionally committed
inputs for fast protected execution, reproducible with the generator's `--check`.

The accepted workspace correction's `--guest-only` run checks native output
and workspace growth, compiles and links the changed producer natively, checks
all fixture freshness, builds Rust once, and runs all 27 focused tests. Five
existing workspace tests cover role validation, selected byte ceilings, encoding
bounds and cumulative retry/work accounting. The exact guest witness starts
only after every prerequisite passes. It passed on the laptop, followed by the
reported full regression. Current native evidence is in
`STDIO_FORMATTING_WORKSPACE_FIX.json` and `STDIO_FORMATTING_WORKSPACE_CHECKS.log`.
