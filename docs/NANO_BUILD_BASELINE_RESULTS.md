# Nano 9.3 build baseline

Native diagnostic baseline; no guest build or execution was performed.

| Translation unit | Bytes | Preprocessor status | First rejected directive |
|---|---:|---:|---|
| src/browser.c | 22255 | 2 | src/definitions.h:23 `#include <config.h>` |
| src/chars.c | 15589 | 2 | src/definitions.h:23 `#include <config.h>` |
| src/color.c | 12292 | 2 | src/definitions.h:23 `#include <config.h>` |
| src/cut.c | 23657 | 2 | src/definitions.h:23 `#include <config.h>` |
| src/files.c | 76650 | 2 | src/definitions.h:23 `#include <config.h>` |
| src/global.c | 60938 | 2 | src/definitions.h:23 `#include <config.h>` |
| src/help.c | 19864 | 2 | src/definitions.h:23 `#include <config.h>` |
| src/history.c | 17899 | 2 | src/definitions.h:23 `#include <config.h>` |
| src/move.c | 22527 | 2 | src/definitions.h:23 `#include <config.h>` |
| src/nano.c | 73494 | 2 | src/definitions.h:23 `#include <config.h>` |
| src/prompt.c | 23995 | 2 | src/definitions.h:23 `#include <config.h>` |
| src/rcfile.c | 48748 | 2 | src/definitions.h:23 `#include <config.h>` |
| src/search.c | 32184 | 2 | src/definitions.h:23 `#include <config.h>` |
| src/text.c | 95354 | 2 | src/definitions.h:23 `#include <config.h>` |
| src/utils.c | 14298 | 2 | src/definitions.h:23 `#include <config.h>` |
| src/winio.c | 114000 | 2 | src/definitions.h:23 `#include <config.h>` |

Both Stage-3 and ABI-2 are blocked before compilation. Status 2 means a
missing authorized target header. Conditional preprocessing now passes the old blocker.
The first diagnostic is recorded during the actual recursive include traversal.
The output prefix is diagnostic only and is never compiled or published.

The build intent and unresolved target dependencies are in
`config/nano-baseline.json`. No host-generated config.h is presented as an Anka header.
See `NANO_BUILD_BASELINE.md` for reproducibility, limitations and next work.
