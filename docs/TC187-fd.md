# TC187 — nano descriptor subset

The reference implementation uses the delegated DR132 namespace, FS129
snapshot pins and TC145 stream tokens. No host descriptor enters a guest
register. Run acceptance against a fresh test namespace.

## GNU nano 9.3 inventory

The audit hashes the pinned archive and 16 C units and counts two shared
headers once. PP136 selects markers for a reviewed vocabulary under the
diagnostic target profile. The report retains each file and line, repeated
sites, selected guards, header includes and source digests. It counts direct
source calls, including those inside functions that may never execute.
A separate pass uses the original complete units with the target headers.

| Call | Active sites | Source lines |
| --- | ---: | --- |
| open | 5 | files.c 259, 866, 1608, 1805 and nano.c 842 |
| close | 5 | files.c 269, 884, 1453, 1831 and nano.c 847 |
| fdopen | 5 | files.c 880, 951, 1449, 1612, 1827 |
| isatty | 4 | files.c 758 and nano.c 862, 2161, 2635 |
| fcntl | 2 | nano.c 1855, 1857 |
| dup2 | 1 | nano.c 844 |
| read | 1 | files.c 267 |
| mkstemps | 1 | files.c 1447 |
| mkstemp | 1 | files.c 1684 |
| futimens | 1 | files.c 1662 |

The two fcntl sites raise the count from 24 to 26 when F_GETFL and F_SETFL
are defined. Nano erases fsync and its fileno argument when HAVE_FSYNC is
absent. The flush at files.c line 1904 remains active. The six pipe sites
are disabled by the process feature guards. File content writes go through
stdio. The report separates path, stream and process calls from direct
descriptor calls. It includes the ten unlink sites in the path group.

## Semantics and boundaries

- Numbers start at 3, increase monotonically and refuse signed overflow.
  TC145 stream and lease accounting, directory capabilities and FS129
  handle counts independently bound concurrent use. A present number
  selects a stream in this process. The OS validates the actual protected
  reference and current authority for each operation.
- Include fcntl.h to select the two and three argument open wrappers and
  integer fdopen adapter. Existing stdio-only clients retain the protected
  handle ABI. A successful fdopen transfers ownership to the FILE stream.
  Close it with fclose. A second attachment, raw read or raw close after
  transfer fails. A failed attachment leaves the descriptor available.
- Names resolve relative to the supplied scope. A leading slash starts at
  its delegated root. Final names use the DR132 128-byte component limit.
  Create and unlink use a refreshed revision and scoped mutation. Exclusive
  creation never opens an existing file. A committed create can leave an
  empty file if a later open or stream allocation fails. Mode bits up to
  0777 are compatibility hints and grant no permissions.
- Temporary names use a six-digit base-36 sequence. Collisions advance
  only on EEXIST, bounded by the work budget and sequence space. The names
  are predictable. Use a private delegated directory for private content.
- Directory file I/O operation 27 publishes an empty successor after a
  writable current-head check and explicit Truncate evidence. It rejects
  armed checked saves, pending uncertainties and byte payloads. FS129
  reserves the version before publication and retains old reader pins.
  Catalog mutation tag 2 distinguishes truncation from ordinary tag 1
  writes. Older readers reject records retaining tag 2. Keep older runtimes
  away from namespaces written with this feature.
- Append flushes position at the pinned end. A concurrent head change
  causes a conflict. There is no silent rebase. Truncation and later
  buffered writes are separate publications. A failed save can leave an
  empty or partial new version. This interface provides no atomic whole-file
  replacement. Each flush window consumes a version under the selected
  retention policy. The default FS129 profile allows 16 versions per file
  with a 4096-byte transfer window, so large saves need separate work on
  retention and provisioning.
- The session adapter in anka/fd.h handles the exact /dev/tty spelling,
  membership queries, blocking flags and reconnecting stdin. It requires
  a provisioned driver. The probe uses a deterministic driver. General
  duplication, arbitrary terminal reads and browser wiring remain open.
  futimens returns ENOTSUP for a live descriptor because FM150 provides
  observations without trusted timestamp mutation. Nano explicitly ignores
  this result. The partial unistd.h does not implement access or chdir.

## Acceptance

Run `bash scripts/check-anka110-fd-runtime.sh` with one mode.

| Mode | Checks |
| --- | --- |
| --gnu | Pinned inventory, complete source audit and compiler function limits |
| --formal | Kleis decision examples and their negations |
| --native | Header selection, host algorithms, both native compiler paths and native link |
| --probe | Native checks, snapshot tests, guest link and two protected launches |
| --all | All modes plus regenerated TC145 fixture comparison and protected stdio regression |

Set ANKA_NANO_ARCHIVE if nano-9.3.tar.xz is outside third_party/distfiles
and ~/Downloads. KLEIS_BIN selects the executable. KLEIS_ROOT contains
stdlib/prelude.kleis. Each run prints the evidence directory.

The host double uses a two-byte window, two stream slots and a single
in-memory file with independent pins. It checks stream ownership, truncation,
old-reader visibility, append after seek, stale writer refusal, EOF,
exclusive creation, cleanup, temporary files and terminal callbacks.
Only the laptop probe exercises the Rust service, catalog recovery,
actual pointer enforcement and fresh protected process bindings.
The Kleis examples check decision predicates, not the full implementation.
