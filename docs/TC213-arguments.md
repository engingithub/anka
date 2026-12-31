# TC213 protected application arguments

An application can define `int main(int argc, char **argv)`. The build uses
the PP136 predefinition in [anka_arguments.py](../scripts/anka_arguments.py)
for the application's translation units. It names the function
`anka_application_main`. Compile [startup](../userspace/startup/arguments.c)
and [getopt.c](../userspace/lib/getopt.c) separately without this predefinition.
Reserve the alias for this build mode. Existing zero-argument applications
continue to link without startup.

## Entry contract

Profile 3 still enters a protected `int main(void)` with no invented pointer
registers. Startup calls the application using the normal protected C ABI.
The linker checks the declaration against the application's definition.
The signature has result 1, arity 2 and parameter codes 1 and 2002. The probe
also checks the entry address with startup linked last. Raw two-argument
entry without startup still fails with status 8. The producer profile, ISA,
AOM representation and both compilers are unchanged.

## Provision and transfer

The caller of `run_accounted_c_application_with_arguments` passes an optional
`ArgumentAuthority::provision(args, max_args, max_bytes)` grant. The issuer
selects both limits. Include a nonempty program name and budget one NUL per
argument. Embedded NULs are rejected. Empty subsequent arguments and arbitrary
nonzero bytes are valid. The issuer copies only the specified byte strings.
There is no implicit host command line, environment, shell parsing, filesystem
access or standard input grant.

One application realm accepts one writer of the launch data. The runner binds
the grant to a running protected child before its first instruction. The
kernel checks the slot and generation on each request. A different caller
cannot advance the owner's cursor. A malformed owner request consumes the
grant. The last byte releases the payload and leaves a spent binding to
prevent replay or rebinding. Exit, fault and reclaim remove the binding.

Protected syscall 45 accepts untagged R0 through R3. R1 selects an operation.
R3 must be zero. R2 must be zero for operations 1 and 2. The only valid
sequence is 1 for count, 2 for byte length and then 3 for each consecutive
zero-based byte offset in R2. A refused scalar request returns -1. Tagged
arguments fault. Socket policy is unchanged.

## Resources and failure

For N arguments and B bytes including terminators, issuance reserves B bytes
of payload subject to the selected byte limit. Checked arithmetic covers
the signed 64-bit C lengths and 16 × (N + 1) bytes of protected pointer slots.
Guest startup performs B + 2 scalar transport calls and two heap allocations
under existing heap and execution policies. Launch policy should allow for
the loops and allocator overhead. No application-wide limit was raised.

The TC188 decoder verifies the packed data, populates writable pointer slots
and installs argv[argc] as null. The argument strings share one writable
byte allocation. The program may change text and reorder slots. It must not
free either allocation. Startup retains both original bases through the call,
frees them on return and propagates the result. Missing authority, invalid
transfer or allocation failure returns 125 without calling the application.
That status alone cannot distinguish startup failure from an application
that explicitly returns 125.

## Acceptance

Run `bash scripts/check-anka110-arguments-runtime.sh` with one option.

* `--native` runs host controls, paired Stage3/ABI2 compilation, negative
  links and the three-module protected link reference.
* `--probe` adds four Rust kernel tests, protected guest link equality and
  five launches. D has only stdin and exits 125. X gets one argument without
  stdin and exits 37. P gets five arguments and independent stdin and exits
  42. DXPPD checks fresh process state, option permutation and isolation.
* `--formal` runs 24 local Kleis examples and their negations.
* `--gnu` checks the pinned nano graph and startup binding.
* `--all` combines these with TC212 kernel regressions and a qemu-kernel
  build check.

The direct graph resolves 903 of 1,123 imports. Eleven editor units build
directly. With diagnostic changes in chars, files, rcfile, text and winio,
all 1,728 imports resolve across 81 modules. Native profile 3 now returns
status 0. Emission reuses the type comparison workspace, so the per-edge
audit reloads the modules with an absent entry to stop before emission.
The diagnostic image stays in memory and is never launched. Both machines
still need the five direct builds, an integrated launcher and interactive
terminal and storage acceptance.
