# TC146 — protected checked integer guest acceptance

**2026-12-22:** the developer's supplied console log confirms the focused
and dedicated guest acceptance. Full ordinary Rust regression evidence
has not been supplied. This is not a claim that upstream regex,
gettext/libiconv or nano build, or that TC146 has been merged.

| Evidence | Result |
| --- | --- |
| Previously accepted Kleis contracts | 342 positive, 342 hostile explicitly disproved; 8 Python formal tests |
| Laptop focused Rust prerequisite | 1 passed, 0 failed in 0.03s |
| Complete-byte compiler fixed point | AOM 759,880 bytes; executable image 490,704 bytes, matching CC2_1/CC2_2 |
| Stage-3 and ABI-2 | Both real protected guest compiler paths passed fresh arithmetic/effect execution and expected faults for null, one-past and retired-during-operand destinations |
| Dedicated ignored guest witness | 1 passed, 0 failed in 594.84s; selected runner `--guest-only` passed |
| Ordinary full regression | Not shown by supplied log; 2,591 filtered-out tests are not passes |

Retained raw log: [CHECKED_INTEGER_GUEST_ACCEPTANCE.log](CHECKED_INTEGER_GUEST_ACCEPTANCE.log).
Its SHA-256 is
`93fa4ecfa420588f3e8965df6dccf3c42ca88cf15c9d62e7d54dd1ba76ee4cf7`.
The repeated tail summaries are not additional tests.

The supplied `Archive(20261222-135006).zip` (snapshot, no Git revision)
has SHA-256
`4deb2df91eb916c45998f496dd1a8f8af45386404fd93ece49aff293532870ec`.
All 1,728 source digests and eleven selected policy digests in the earlier
[TC146 native record](CHECKED_INTEGER_NATIVE_VERIFICATION.json) match the
original supplied snapshot. This check is of the supplied source, not
an independently acquired copy of the developer's run-time manifest.
The local log records the exact fixed-point equality and successful
dedicated acceptance; preserve the developer's original
`target/checked-integer-acceptance/result-guest-only.json` as additional
execution provenance.

To close the outstanding ordinary regression locally:

```sh
bash scripts/check-anka110-checked-integer-runtime.sh --full-regression
```

No Rust compilation or tests were run remotely in this documentation/formal
session. The proof/implementation docket continues with
[NE147 native event/process control contracts](NATIVE_EVENTS.md), separate
from `signal.h`. The existing [pinned audit](CHECKED_INTEGER_DEPENDENCY_AUDIT.md)
still reaches `stdcountof.h` in regex and `signal.h` in all 16 nano units.
