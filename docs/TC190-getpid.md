# TC190 — GNU nano process identity

## Pinned inventory

The [inventory](../scripts/fixtures/getpid/nano.json) records source lines,
archive and member hashes, target switches and PP136 selection for the
16 nano 9.3 translation units and two shared headers. Feature selection
uses the TC186 marker projection. The separate compiler audit uses the
original translation units with the Anka headers.

| Location | Selected use |
| --- | --- |
| nano.c line 332 | emergency_save calls getpid() to format nano.%u for an unnamed buffer |
| files.c lines 930 and 932 | Two static pid_t variables initialized to -1 |
| files.c lines 254–304 | Read a four-byte lock PID at offsets 24–27 and format it for the prompt |

The only other getpid() call is in files.c line 151. The lock writer
requires HAVE_PWD_H and HAVE_GETEUID. Its PID encoding at lines 211–214
is inactive. Seven fork, six waitpid, one wait and three kill calls are
also inactive. The target selects no user or group lookup calls. A
separate header test compiles the two static declarations while the
original files.c still awaits libgen.h.

## Interface and authority

Include unistd.h and link userspace/lib/getpid.c. The target sys/types.h
defines pid_t as unsigned int, a 64-bit Anka C type matching %u exactly.
This preserves the full kernel number, including zero. A maximum-width
decimal name uses five prefix bytes, twenty digits and one NUL, fitting
nano's 28 bytes. The existing kernel increments next_pid with checked
arithmetic before completing a spawn. Its last assignable value is
18446744073709551614. PID allocation and exhaustion behavior are unchanged.

The ordinary protected application gate admits SYS_GETPID (42). The kernel
uses the issuing context's saved syscall image. The generic C syscall ABI
supplies R0 through R3. R1 through R3 must be zero and both register pairs
must be untagged. Other temporaries are outside this request. Malformed
requests fault. The result returns through the saved scalar R0 path and
normal event return. The provider performs one trap, allocates no memory
and leaves errno alone.

The value identifies the caller within one kernel instance. Reclaimed
slots receive fresh PIDs on reuse. Separate kernels can repeat numbers.
A PID conveys no lifecycle handle, generation, pointer, permission or
host identity. Socket application policy, compiler admission and raw
syscall dispatch are unchanged.

## Compatibility limits

The existing lock reader displays 32-bit metadata only. Before enabling
the writer, specify how to handle PIDs above 4294967295 without silent
truncation. The two inactive command variables use the unsigned all-ones
sentinel. Revisit signed error comparisons before enabling fork or
signal-based cancellation. This interface makes no POSIX process-control
or cross-boot uniqueness guarantee.

## Verification

Run bash scripts/check-anka110-getpid-runtime.sh with one selection.

| Selection | Coverage |
| --- | --- |
| --formal | Kleis request, reply, allocation, name and lock-width examples and their negations |
| --gnu | Pinned projection, full source audit and compiler capacity checks |
| --native | Header and provider checks, seven matching modules, reference link, missing-provider rejection, TC187 and TC145 diagnostics |
| --probe | Native checks, saved trap tests, protected guest link and two fresh application runs |
| --all | All selections plus TC145 fixture and protected regressions |

The native diagnostic traces only the leaf provider's emitted instructions
and checks the TC145 formatter with synthetic unsigned arguments. The
laptop tests cover actual trap handling, slot reuse and the exact C
sprintf call. Each application must exit 42 after checking repeated
identity reads, errno and every digit of the generated name.

Both compilers reach strerror(errnumber) at nano.c line 872. Twelve
units preprocess and three produce identical objects. The remaining
build work applies to both MCPUR2 and standalone QEMU. Interactive
acceptance on each machine remains open.
