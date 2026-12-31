# TC210 — protected sscanf

Based on TC209 at `3dadf26`. The [pinned GNU nano 9.3 scan](../scripts/fixtures/sscanf/nano.json)
finds one active call in rcfile.c at line 1066. After checking the spelling
has four bytes and starts with a hash, nano scans `#%1hX%1hX%1hX` into
three unsigned shorts. It uses the result only when all three assignments
succeed. The target stdio header supplies the declaration. This call needs
no change to the upstream C.

## Target profile

The scanner supports literal bytes, ASCII whitespace, %%, decimal field
widths, assignment suppression, d, i, u, o, x, X and byte c and s.
Integer lengths are hh, h, the default rank, l and ll. The i conversion
recognizes decimal, octal and hexadecimal input. Width includes a sign
and prefix, excludes skipped whitespace and excludes the terminator of s.
The c conversion requires its complete width and adds no terminator.
Floating point, wide characters, scansets, pointer conversion, positional
arguments, %n and other lengths are outside this subset. Unsupported
conversions give EINVAL.

The TC144 cursor lives for one call. TC145 operations 10 and 11 check the
argument kind and obtain the original pointer. For example, %hX needs
kind 265 and two writable bytes. Typed stores follow the writable span
check. Formats and input bytes are checked for readable plain storage.
As in C, supply disjoint input, format and output objects. Misuse of a
capability can still cause an architectural protection fault.

Earlier assignments survive later failure. An ordinary mismatch returns
the assignment count. Input exhaustion before a completed conversion
returns EOF. Suppressed fields take no argument and add no assignment.
A missing or mismatched output, invalid span or invalid format gives
EINVAL. The scanner rejects magnitudes outside the destination range
with ERANGE before committing the field. Negative unsigned values use
modular negation after the magnitude check. Errors return EOF before
any completed conversion and the prior assignment count thereafter.

No allocation or recursion is required. The scanner uses the selected
stdio format limit including NUL, field count, argument count and work
allowance. It charges format validation, input inspection and text copy.
Overflowing widths and exhausted budgets give E2BIG. A width never
selects a larger policy. No new syscall, transport type or limit is added.

## Evidence and laptop acceptance

The host diagnostic uses the TC145 typed transport double, including all
4,096 RGB values, short input, type errors, integer endpoints, span checks
and reduced limits. The 20 Kleis cases cover hex decoding, destination
admission, assignment counting and the unsigned short cutoff. Their
negations must be disproved. These local decisions do not prove the full
scanner. The protected probe compares a guest link against seven paired
Stage3 and ABI2 objects and requires exit 42 twice with fresh instances.

```sh
bash scripts/check-anka110-sscanf-runtime.sh --probe
bash scripts/check-anka110-sscanf-runtime.sh --all
```

Use the same nano archive and Kleis settings as TC209. The new stdio
declaration changes the nano.c object fingerprint. Omitting that one
preprocessed declaration reproduces the TC209 fingerprint on both paths.
The TC199 projection resolves 1,718 of 1,720 imports across 78 modules.
The scanner imports si_limit, si_span, si_fail and __anka_errno_location.
Only curscr and time lack providers. Ten of sixteen editor units compile
directly. The rcfile.c build reaches SYSCONFDIR at line 1729. Its
diagnostic configuration string remains excluded from runtime use.
