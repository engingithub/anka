# FM150 pinned GNU dependency audit

December 22, 2026. Actual PP136 and native Stage-3/ABI-2 diagnostic adapters
were run on the archive of accepted main
`3aebc72e9a5003da0626dcbf43fe14af2d939141`, with FM150 formal and runtime
overlays; the source archive does not contain Git metadata. Exact input,
policy, tool and archive identities and the complete source-level evidence
are in [JSON](FILE_METADATA_DEPENDENCY_AUDIT.json) and
[detailed report](FILE_METADATA_DEPENDENCY_AUDIT_DETAILS.md).

| Package | Units | PP136 blocked | Compiler reached | Stage-3 / ABI-2 accepted |
|---|---:|---:|---:|---:|
| GNU gettext | 125 | 81 | 41 | 9 / 9 |
| GNU libiconv | 3 | 2 | 1 | 0 / 0 |
| GNU regex | 47 | 34 | 13 | 0 / 0 |
| GNU Unicode | 16 | 0 | 16 | 16 / 16 |
| nano with regex header | 16 | 16 | 0 | 0 / 0 |

All 16 pinned nano translation units now pass the `sys/stat.h` include and
stop at **`src/definitions.h:71: #include <curses.h>`**. This advances the
post-session baseline at line 66; it does not imply that part of the
translation units was compiled or that nano can run. The first selected
GNU regex source still stops at `lib/regex_internal.h:31: #include
<stdcountof.h>`. The next small compiler-library compatibility slice can address
checked array counting (the GNU portability header is not a C23 standard
header), independently of the substantially larger curses
port. Gettext still selects `varargs.h` under its incomplete configuration;
libiconv still needs its generated `iconv.h` and reviewed portability
selections. Other listed candidate units have additional gaps.

The audit selects header presence, not complete POSIX functionality.
`HAVE_FCHOWN` and `HAVE_FCHMOD` are explicitly unselected for nano.
The unguarded backup timestamp setter, chmod callers, UID/GID, future
trusted clock provisioning and exact-version save integration require
audited user-space port decisions. No host configure cache was imported.
No Rust build/test, guest dependency build, final library link or
interactive acceptance was performed.
