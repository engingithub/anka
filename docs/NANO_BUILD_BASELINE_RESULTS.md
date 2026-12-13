# Nano 9.3 build baseline

Native diagnostic baseline; no guest build or execution was performed.

| Translation unit | Bytes | Preprocessor status | First rejected directive |
|---|---:|---:|---|
| src/browser.c | 22255 | 6 | src/definitions.h:22 `#ifdef HAVE_CONFIG_H` |
| src/chars.c | 15589 | 6 | src/definitions.h:22 `#ifdef HAVE_CONFIG_H` |
| src/color.c | 12292 | 6 | src/definitions.h:22 `#ifdef HAVE_CONFIG_H` |
| src/cut.c | 23657 | 6 | src/definitions.h:22 `#ifdef HAVE_CONFIG_H` |
| src/files.c | 76650 | 6 | src/definitions.h:22 `#ifdef HAVE_CONFIG_H` |
| src/global.c | 60938 | 6 | src/definitions.h:22 `#ifdef HAVE_CONFIG_H` |
| src/help.c | 19864 | 6 | src/definitions.h:22 `#ifdef HAVE_CONFIG_H` |
| src/history.c | 17899 | 6 | src/definitions.h:22 `#ifdef HAVE_CONFIG_H` |
| src/move.c | 22527 | 6 | src/definitions.h:22 `#ifdef HAVE_CONFIG_H` |
| src/nano.c | 73494 | 6 | src/definitions.h:22 `#ifdef HAVE_CONFIG_H` |
| src/prompt.c | 23995 | 6 | src/definitions.h:22 `#ifdef HAVE_CONFIG_H` |
| src/rcfile.c | 48748 | 6 | src/definitions.h:22 `#ifdef HAVE_CONFIG_H` |
| src/search.c | 32184 | 6 | src/definitions.h:22 `#ifdef HAVE_CONFIG_H` |
| src/text.c | 95354 | 6 | src/definitions.h:22 `#ifdef HAVE_CONFIG_H` |
| src/utils.c | 14298 | 6 | src/definitions.h:22 `#ifdef HAVE_CONFIG_H` |
| src/winio.c | 114000 | 6 | src/definitions.h:22 `#ifdef HAVE_CONFIG_H` |

Both Stage-3 and ABI-2 are blocked before compilation. Status 6 means an
unsupported preprocessor directive, not a resource limit or a protection conflict.
The first diagnostic is recorded during the actual recursive include traversal.
The output prefix is diagnostic only and is never compiled or published.

The build intent and unresolved target dependencies are in
`config/nano-baseline.json`. No host-generated config.h is presented as an Anka header.
See `NANO_BUILD_BASELINE.md` for reproducibility, limitations and next work.
