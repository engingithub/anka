# TC188 — GNU nano command-line parsing

## Inventory

[The pinned inventory](../scripts/fixtures/getopt/nano.json) records each
source location, option spelling, return value, argument requirement,
selected switch handler and source digest for the 9.3 diagnostic profile.
The audit checks 16 C files and two shared headers, with shared sites
counted once. PP136 selects source markers under nano's feature guards.
A second pass processes the original full units with the target headers.

Only src/nano.c includes getopt.h (line 28). Its automatic const option
table starts at line 1744. The single getopt_long call at lines 1881–1882
uses a null long-index pointer. The active code contains 13 optarg references
and 17 optind references. It does not call getopt or getopt_long_only.

| Option property | Selected result |
| --- | --- |
| Short spellings | 59 |
| Long spellings | 60 plus the null sentinel |
| Active switch handlers | 59 |
| Required values | 10 short forms and their long equivalents |
| Optional values | None |
| Shared return value | multibuffer and newbuffer both return F |
| Long only | whitespacedisplay returns 204 |
| Disabled | magic and the ! handler require libmagic. The short string still contains ! |

The required pairs are C/backupdir, J/guidestripe, Q/quotestr, T/tabsize,
X/wordchars, Y/syntax, f/rcfile, o/operatingdir, r/fill and s/speller.
Nano reads argv[0] before scanning to select restricted mode. After scanning
it interprets +line,column, search prefixes, a lone dash and filenames.
The parser preserves their relative order.

## Interface

[The target header](../userspace/include/getopt.h) declares struct option,
getopt_long, optarg, optind and optopt. The process-local implementation
accepts clustered short options, attached and separate values, exact or
unambiguous long names, the double dash delimiter and a leading colon for
missing values. It accepts optional attached values and flag destinations.
It returns errors to the caller without printing host diagnostics. It does
not inspect POSIXLY_CORRECT, provide opterr or implement the other GNU entry
points. Set optind to zero to restart. Use one active scan per process.

Supply a mutable argument vector and valid terminated strings. The long
table ends in a row with a null name. Stable rotation uses typed pointer
assignments and constant scratch space. The worst case for alternating
operands and options is quadratic in vector length. No option-count limit
is hardcoded. optarg borrows argument storage until the next call.

[anka_argv_decode](../userspace/include/anka/argv.h) builds an argv vector
inside the guest from a caller-owned sequence of NUL-terminated byte strings.
It requires a nonempty program name and space for a null pointer after the
last argument. It rejects malformed framing and insufficient slots before
publishing any pointers. Embedded empty arguments are valid. Each pointer
refers into the same protected byte buffer. Keep it and the vector live.
The probe uses the existing separately authorized finite input channel.
The 256-byte read buffer and 14 slots are fixture sizes. There is no new
syscall or implicit main(argc, argv) startup ABI.

## Compiler change

The original automatic const struct option array produced status 9 on
both emitters. Using an explicit array length produced the same failure.
The aggregate layout walker and initializer were comparing the qualified
type ID to the record range. Stage3 and ABI2 now look up the underlying
layout with qtbare at those two points. The declared object type retains
its qualifiers. Native tests require both compilers to reject assignment
through the const array and through its pointer-to-const member.
The guest probe uses all 60 active rows with automatic storage.

## Verification

Run `bash scripts/check-anka110-getopt-runtime.sh` with one mode.

| Mode | Coverage |
| --- | --- |
| --gnu | Recreate the inventory, compare it byte for byte, then run the complete nano unit audit |
| --formal | Check 46 Kleis examples and disprove their negations |
| --native | Check target headers, host scan, both compiler outputs, table initialization, qualifier refusals, PP136 output boundaries and native links |
| --probe | Add guest linking, input authority refusal and three fresh protected launches with expected exits 42, 2, 42 |
| --all | Include the preceding checks, TC182 native regressions, exact CC2 fixed point and a guest rebuild through Stage3 and ABI2 |

The host test checks every selected spelling. On glibc it also compares
all 119 individual and 256 mixed vectors against GNU getopt_long. The
sanitizer flags in TC188_HOST_FLAGS apply to the host probe. The full
protected probe exercises malformed framing between two valid launches.
The separate guest rebuild uses a smaller input-free consumer and tests
both module orders. Kleis covers decision predicates and rotation examples.

Use ANKA_NANO_ARCHIVE for a nonstandard archive location. KLEIS_BIN selects
the executable and KLEIS_ROOT contains stdlib/prelude.kleis. The runner
prints the evidence directory. Protected execution and compiler convergence
require the laptop run.

## Remaining work

Twelve of 16 units pass preprocessing. Both compilers stop in nano.c at
line 263 on exit(final_status). The other first header refusals are libgen.h
in files.c, glob.h in rcfile.c and time.h in search.c and text.c. Three
units still emit matching objects. Actual editor launch with separately
provisioned arguments, stdin, filesystem and terminal remains open.
