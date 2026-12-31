# TC211 — protected time and clock authority

Anka base `7d3028e`. The [pinned scan](../scripts/fixtures/time/nano.json)
finds three selected time(NULL) calls in GNU nano 9.3 search.c at lines
188, 273 and 276. The search loop polls for keyboard cancellation when
time advances. A frozen clock or a permanently denied clock can prevent
that poll. A launcher running this workload needs a progressing grant.
The text.c calls and TIMEIT clock() diagnostics are inactive.

## Research and design

| Precedent | Decision for Anka |
| --- | --- |
| [QEMU instruction counting](https://github.com/qemu/qemu/blob/master/docs/devel/tcg-icount.rst) and [RTC options](https://github.com/qemu/qemu/blob/master/qemu-options.hx) distinguish virtual time from host time. Instruction counting gives a reproducible timebase with a fixed conversion rate. | Use the existing commit boundary shared by the reference core and stepped application driver. Do not claim hardware cycle accuracy. |
| [xv6 sys_uptime](https://github.com/mit-pdos/xv6-riscv/blob/riscv/kernel/sysproc.c) reads elapsed kernel ticks. | Supply an explicit Unix epoch. An elapsed count alone cannot answer a calendar query. |
| WASI separates [wall](https://github.com/WebAssembly/wasi-clocks/blob/main/wit/wall-clock.wit) and [monotonic](https://github.com/WebAssembly/wasi-clocks/blob/main/wit/monotonic-clock.wit) clocks. | Host time may move backwards. No deadlines or scheduler budgets depend on this API. |
| [Linux time](https://github.com/torvalds/linux/blob/master/kernel/time/time.c) returns one seconds sample and optionally copies it to the caller. | Return one scalar to protected C. Validate the destination before sampling and use a typed store in the caller. |

## Authority and lifetime

The trusted launcher supplies an optional ClockAuthority. Ordinary entry
points retain no clock by default. The runner locates the exact spawned
child by parent and artifact, then installs its grant before the first
instruction. Input and directory grants are independent. A binding stores
the full slot and generation, requires a live protected process, cannot
be replaced and is cleared at finish and reclaim. Both fresh and reused
slots start empty. Children acquire no clock from their parent. Guest
arguments cannot select a source, set an epoch or change the rate.

* `virtual_wall(epoch, ticks_per_second)` requires a nonnegative i64
  epoch and nonzero u64 rate. After N committed instructions of the bound
  process it returns epoch + floor(N / rate). The clock starts at launch.
  Continue and committed HALT boundaries include a successful trap
  instruction. A fault, a pre-fetch interrupt, other processes and host
  pauses spend no ticks. A countdown reloads at each second, so a total
  instruction counter cannot wrap. Exceeding i64::MAX latches overflow.
  This is a process-local virtual clock. It stops while the guest is idle.
* `host_wall()` explicitly authorizes a SystemTime sample on each read.
  Whole seconds since UNIX_EPOCH are checked against i64::MAX. Pre-epoch
  samples fail. Host wall time can jump. No host fallback exists.

The grant occupies fixed space in a process slot. No per-read allocation
is needed by the clock. Existing TC145 span validation uses the selected
stdio policy. No timer interrupt, clock device, writable clock, global
tick history or scheduler change is needed. Scheduler dispatch quotas,
debug timeouts and authority expiry continue to use their existing rules.

FM150 file times also use nonnegative seconds, but require a request,
field, source, sample identity and verdict for a specific file view.
A clock read cannot establish when a file was accessed or modified.
TC211 leaves those checks intact and grants no metadata access.

## ABI and projection

Protected SYS_TIME (43) accepts a saved scalar request with R1 through R3
zero and the R0/R1 and R2/R3 pairs untagged. R4 and higher remain caller
temporaries. A malformed request faults. The ordinary application gate
admits the query. Socket restrictions and raw syscall dispatch stay unchanged.

Include time.h and link time.c and errno.c. The time_t and timespec guard
matches sys/stat.h. The API covers time(), without clock(), clock_gettime(),
calendar conversion or a monotonic guest API. A non-null output must be
plain writable storage for an aligned time_t. TC145 checks the eight-byte
span. On success the return and optional output are identical and errno
is preserved. Epoch zero and seconds beyond 2038 are valid.

| Condition | Wire value | C result | errno |
| --- | --- | --- | --- |
| No matching authority | -1 | -1 | EACCES |
| Overflow | -2 | -1 | EOVERFLOW |
| Host before Unix epoch | -3 | -1 | EIO |
| Refused destination | no clock query | -1 | EINVAL |

Failure leaves valid caller storage unchanged. Invalid capabilities remain
subject to ordinary architectural protection.

## Laptop acceptance

Use the TC210 archive and Kleis settings in the Anka checkout.

```bash
bash scripts/check-anka110-time-runtime.sh --probe
bash scripts/check-anka110-time-runtime.sh --all
```

The native stage runs 36 host receipt checks, compiles three paired
Stage3/ABI2 modules and checks the reference link and missing provider.
The laptop gate checks kernel authority and slot reuse, then requires
guest link equality before execution. The sequence D Z V O M H V D
exercises denial, zero, progressing virtual time past 2038, overflow,
malformed arguments, host time, replay and denial again. M must produce
ProtectionFault. The other seven runs must exit 42. Both V outputs must
match byte for byte. The one-tick rate in V is a boundary fixture only.
The full suite adds 21 Kleis examples with disproved negations, TC190
regressions, QEMU-feature compilation and the GNU inventory. The Kleis
model covers local decisions. It does not certify a hardware clock.

The native TC199 projection has 79 modules and 1,720 resolved imports
among 1,721 with zero ABI conflicts. Search.c becomes the eleventh direct
editor unit of sixteen. Only curscr lacks a provider. Diagnostic objects
remain excluded from application execution. Interactive nano acceptance
is still open on both machines.

## Optional standalone Anka-QEMU test

The companion patch targets anka-qemu `e39013b`. It switches only the
linked development application bridge to the additive clock-aware runner.
The operator policy freezes ANKA_QEMU_HOST_TIME at startup. Unset or 0
denies access, 1 authorizes host wall time, and other values reject the
configuration. This is separate from QEMU's own RTC and icount options.
Run after the Anka probe with the patched Anka worktree still selected.
Use a clean QEMU worktree. The commands assume the default results root.

```bash
cd ~/git/cee/anka-qemu
git apply --check ~/Downloads/TC211-anka-qemu.patch
git apply ~/Downloads/TC211-anka-qemu.patch
export ANKA_SRC=~/git/cee/anka
./build.sh
run=$(ls -td "$ANKA_SRC"/target/time-acceptance/run-*/inputs | head -1)
(cd "$run" && shasum -a 256 -c inputs.sha256)
printf D | ANKA_QEMU_HOST_TIME=0 ./run.sh --application --input - "$run"/{0,1,2}.aom
printf H | ANKA_QEMU_HOST_TIME=1 ./run.sh --application --input - "$run"/{0,1,2}.aom
```

Each probe expects guest exit 42. Building the Anka feature alone does
not run the standalone emulator or test its bridge.
