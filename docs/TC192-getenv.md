# TC192 — GNU nano process environment

## Inventory

The [pinned inventory](../scripts/fixtures/getenv/nano.json) records all
direct calls and arguments in nano 9.3's 16 translation units and two
shared headers. The TC186 PP136 marker projection selects sites despite
missing unrelated headers. The compiler audit uses the original sources.

| Site | Operation | Purpose |
| --- | --- | --- |
| nano.c 939 | getenv("NANO_NOCATCH") | Presence controls crash handler setup |
| nano.c 2165 | getenv("TERM") | Check for terminal configuration |
| nano.c 2166 | putenv("TERM=vt220") | Fallback only if TERM is absent |
| nano.c 2178 | getenv("NO_COLOR") | Suppress default colors when present |
| nano.c 2369 | getenv("SPELL") | Alternate spelling command |
| files.c 1421 | getenv("TMPDIR") | Temporary directory candidate |
| history.c 218 | getenv("XDG_DATA_HOME") | History location |
| rcfile.c 1733 | getenv("XDG_CONFIG_HOME") | Configuration location |
| utils.c 36 | getenv("HOME") | Home directory |
| files.c 1000 | getenv("SHELL") | Disabled by external command guards |

There are eight selected reads and one selected write. The projection
finds no direct environ, envp, setenv, unsetenv or clearenv dependency.
Selection alone does not imply reachability during a particular session.

## Launch contract

The default process starts with no environment. For an explicit grant use
`dev_runner::run_accounted_c_application_with_environment` with execution
and environment authorities. Standard input requires its own authority.
The launcher never consults the host's environment for guest values.
A supplied directory or command string grants no file or execution rights.

The launcher accepts a byte image of NUL-terminated NAME=VALUE records
in strictly increasing bytewise name order, followed by an empty record.
For example, the Rust byte literal `b"HOME=/guest\0NO_COLOR=\0TERM=ansi\0\0"`
provides three entries. The explicit empty image is `b"\0"`. Empty names,
missing separators, duplicate or unsorted names, interior empty records
and incomplete framing are rejected before launch. Values can contain
additional equals signs. Validation needs one scan and no auxiliary index.

The environment and separately supplied stdin share the existing
65,536-byte application input budget. After ordinary spawn and before the
first child instruction, the kernel verifies the live process key, context
and domain and charges one private snapshot to its application heap.
The TC142 publication primitive initializes the allocation with read-only
rights and no pointer cells. Only a bounded non-root view is returned.
The entire image is readable by that process. The allocation is retired
with its owner. No environment entries are stored in the tokenizer cursor.

## C interface

Include stdlib.h and link getenv.c and errno.c. getenv performs exact,
case-sensitive name matching. Missing, null, empty and equals-containing
queries return null. A present empty value returns a pointer to a NUL.
Lookups preserve errno and allocate nothing. Values remain readable until
process retirement, even after replacement.

The putenv subset accepts a complete NAME=VALUE string literal at its
original address. It rejects malformed assignments and writable or
temporary storage with EINVAL. This restriction supports nano's literal
fallback and avoids a dangling or writable borrow. Each distinct override
uses one process heap node. Replacement reuses that node. Allocation
failure reports ENOMEM without changing prior values. No update reaches
the parent, a sibling or a later launch. General POSIX mutable-buffer
putenv semantics and environment inheritance are outside this subset.

The protected string-state operation 2 accepts a null pointer and returns
only the caller's bound snapshot. Byte-check mode 5 authenticates a pointer
and reports whether it is an exact process literal start. The C provider
performs all name searches and updates. Existing syscall allowlists,
compiler code, heap limits and pointer registry rules are unchanged.

## Acceptance

Run bash scripts/check-anka110-getenv-runtime.sh with one selection.

| Selection | Coverage |
| --- | --- |
| --formal | Kleis decisions and negated examples for framing, budget, authority, lookup and updates |
| --gnu | Pinned inventory, original source audit and compiler capacity checks |
| --native | Host transport doubles, allocation failure, header and library regressions, dual compiler output, arity and missing provider refusal |
| --probe | Native checks, Rust framing boundaries, authority checks, guest link and eight launches |
| --all | All selections plus TC145 fixture validation and protected regressions |

The guest sequence is D, R, W, L, F, E, R, D. Default D, provisioned R
and explicitly empty E must exit 42. W writes to a launch value, L writes
to a retained literal and F attempts to free the launch snapshot. Each
must fault. The final launches check isolation after those faults. Native
doubles exercise algorithms only. The guest checks enforce provenance.

Adding declarations to stdlib.h changes TC145 object metadata. The checked-in
fixtures and manifest were regenerated. Twelve nano units preprocess and
three emit matching objects. Both compilers now reach SA_RESETHAND at
nano.c line 944, getline at history.c line 280 and strtol at utils.c line
117. The remaining source gaps affect both MCPUR2 and standalone QEMU.
Interactive nano and environment integration with a complete shell launch
remain separate milestones.
