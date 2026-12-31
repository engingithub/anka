# TC201 — protected integer conversions for nano 9.3

Starting from main 97fc351, the [inventory](../scripts/fixtures/strtol/nano.json)
records source lines in the pinned archive, their PP136 selection and the
function names checked across all 16 units and both shared headers.

| Interface | Active locations in src/ | Purpose |
|---|---|---|
| atoi | global.c 415 | Function key number after F |
| atoi | history.c 379, 438, 439 | History number, line and column |
| strtol | utils.c 117 | Decimal conversion with an end pointer |
| sscanf | rcfile.c 1066 | Three hexadecimal color components, still open |
| parse_num | nano.c 1925, 1971, 2075, rcfile.c 1616, 1666, 1671, utils.c 142, 144, 152 | Editor option and position parsing |
| parse_line_column | nano.c 2553, 2589, search.c 803 | Command line and search positions |

The three strtol calls at text.c 2740, 2741 and 2753 are inactive.
The two parsing helpers belong to nano. In utils.c, parse_num clears
errno before calling strtol and rejects ERANGE, empty input and trailing
characters. Five active library calls to atoi and strtol form three
module-level edges.

## Target behavior

[stdlib.h](../userspace/include/stdlib.h) declares both functions.
[strtol.c](../userspace/lib/strtol.c) uses ordinary protected C loads and
a typed pointer store. The input cursor stays relative to its original
object, including when the caller supplies an interior pointer.
A null endptr suppresses publication. A valid destination receives the
original input pointer on no conversion, or the first unconsumed byte.
The caller retains the input object's permissions and lifetime.

The parser accepts ASCII whitespace, one optional sign, and bases 2
through 36. Base 0 selects decimal, octal, hexadecimal or C23 binary.
An explicit base 16 or 2 also accepts its corresponding prefix. A prefix
requires a following valid digit. Invalid bases set EINVAL, return zero
and publish the original pointer. Success and no conversion preserve errno.

The unsigned magnitude limit is 2^63 for negative input and 2^63−1
otherwise. Quotient and remainder checks precede multiplication. Overflow
stops accumulation while scanning continues to the first invalid byte.
The result saturates with ERANGE. Exact LONG_MIN avoids signed negation
of that value. Anka int and long are both signed 64-bit, so atoi uses
base 10 with the same defined saturation behavior. No host libc or new
syscall enters the target implementation.

## Acceptance

| TC199 measure | TC200 | TC201 |
|---|---:|---:|
| Direct editor units | 6 | 8 |
| Direct compatible / total imports | 377 / 759 | 660 / 873 |
| Projected compatible / total imports | 1,684 / 1,705 | 1,688 / 1,706 |
| Projected missing references | 21 | 18 |
| Distinct missing providers | 16 | 14 |
| ABI conflicts | 0 | 0 |

global.c and utils.c now compile directly. history.c still needs getline.
The numeric provider adds one edge to __anka_errno_location. Eight
diagnostic editor copies remain in the projection. The full editor
still refuses linking with status 4. The public header change also
updates TC145 fixtures, the nano main digest and GNU regex checks.
The TC192 host harness prefixes both new symbols to isolate host types.

The host algorithm checks 1,308 conversions, including exhaustive base
coverage at both signed limits. The 74 Kleis examples check scalar
contracts for accumulation, result, errno and pointer publication.
These tests do not establish runtime pointer enforcement.

Run the native, formal and pinned inventory checks with
`bash scripts/check-anka110-strtol-runtime.sh` and the corresponding
`--native`, `--formal` or `--gnu` argument. The Rust-equipped laptop
can use the following commands.

```bash
bash scripts/check-anka110-strtol-runtime.sh --probe
bash scripts/check-anka110-strtol-runtime.sh --all
bash scripts/check-anka110-nano-inventory.sh --all
```

The protected probe requires exit 42, three protection faults and a fresh
exit 42. It checks a write through an end pointer into a literal, a
one-byte unterminated input and a one-past endptr destination. The full
run adds the existing protected stdio regressions.
