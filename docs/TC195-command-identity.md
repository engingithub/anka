# TC195 — protected nano command identity

Base revision `5e25b20`. The same pinned nano 9.3 port applies to MCPUR2
and standalone QEMU. Full editor linking and interactive acceptance remain open.

## Stock inventory

[Exact locations and expressions](../scripts/fixtures/command-identity/nano.json)
cover the 16 pinned translation units plus definitions.h and prototypes.h.
The audit strips comments and literals, counts each comparison independently,
and projects the relevant source markers through PP136. It distinguishes
command parameters from FILE and list pointers. The member digests bind
the reviewed spellings and scope of each variable to this release.

All six incompatible casts convert `implant`, declared as
`void (const char *)` at prototypes.h line 608, to `functionptrtype`,
defined at line 204 as `void (*)(void)`.

| Unit | Active equality or inequality operations | Incompatible casts |
|---|---:|---|
| browser.c | 23 | 636 compare |
| files.c | 13 | |
| global.c | 1 | |
| help.c | 21 | 494 compare |
| nano.c | 48 | 1666 compare |
| prompt.c | 41 | 547 compare |
| rcfile.c | 19 | 810 store, 845 compare |
| search.c | 7 | |
| Total | 173 | 6 |

The 173 operations comprise 165 equalities and eight inequalities, including
the five comparisons with the cast. Seven additional comparisons in
text.c are inactive behind the fork and waitpid guard. Seven command
truth tests and seven indirect calls are recorded separately.
Browser and help find an expansion via first_sc_for. The editor and prompt
use the current shortcut. All four call implant directly with its string.

## Protected representation

[The source variant](../scripts/anka_nano_command_port.py) checks the
stock hashes, applies TC193 and substitutes the six cast expressions with
the same external symbol. It declares the marker next to implant inside
the existing ENABLE_NANORC guard and adds
[one provider](../userspace/lib/nano_command.c) as src/anka_nano_command.c.
Link that member once. Each string binding keeps its own expansion.
The marker has the exact command signature. A generic call to it aborts.
The four typed expansion calls stay byte-for-byte intact, and ordinary
commands retain the existing protected indirect call path.

The variant also spells three direct command nulls at prompt.c lines
449, 468 and 594 as `(functionptrtype)0` for return, assignment and
initialization. TC194 continues to handle conditional NULL arms. There
are no compiler, kernel, ABI, target configuration or resource limit changes.

## Verification and remaining gaps

Run `bash scripts/check-anka110-command-identity-runtime.sh --probe` and
then `bash scripts/check-anka110-command-identity-runtime.sh --all`.

* --native compares emitted objects, tests both module orders, requires
  missing-provider link refusal and eight compiler rejections, and runs the
  host dispatch fixture plus TC180 and TC172 regressions.
* --formal checks 116 Kleis examples and their negations for command
  storage, identity, dispatch and accidental invocation. This is a model
  check independent of protected execution.
* --gnu checks the stock inventory and sweep and the five edited C units
  with PP136, Stage3 and ABI2. The variant produces an identical 493,160-byte
  prompt.c object. Browser still stops at qsort, help at the stash array
  bound and rcfile at glob.h. Those sites have fixture coverage only.
* --probe compares guest links against native references. It runs each
  fixture twice, expecting Exited(42) for dispatch, Aborted for accidental
  marker invocation and ProtectionFault for a null call.
* --all also verifies the compiler fixed point and all 12 shared guest cases
  through both compilers. The Rust checks run on the developer laptop.

The variant reaches nano.c line 1870 in both compilers. The target leaves
LOCALEDIR unresolved. A diagnostic-only PP136 definition of LOCALEDIR as
"/tc195-diagnostic" moved both stops to the flags_cmdline array bound at
line 2208. The diagnostic path is absent from the target configuration.
Locale directory selection and actual catalog access remain separate tasks.
