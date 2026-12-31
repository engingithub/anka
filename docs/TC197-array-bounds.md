# TC197 — constant array bounds with sizeof

Based on Anka main `cf7bcca`. Both AnkaCC producers stopped with diagnostic
33 at the first active declaration below in each translation unit. The
[reviewed inventory](../scripts/fixtures/array-bounds/nano.json) uses PP136
selection markers on the pinned 16 nano 9.3 units and two shared headers.
It tracks the bracket-leading sizeof idiom and its flags declaration and
definition. It is a source scan, not a census of arbitrary macro expansions.

| Site | Declaration | Selected |
| --- | --- | --- |
| prototypes.h 71 | extern unsigned flags[4] | yes |
| global.c 110 | unsigned flags[4] | yes |
| nano.c 2208 | unsigned flags_cmdline[sizeof(flags) / sizeof(flags[0])] | yes |
| help.c 405 | unsigned stash[sizeof(flags) / sizeof(flags[0])] | yes |
| text.c 2361 | unsigned stash[sizeof(flags) / sizeof(flags[0])] | no |

## Compiler change

The integer constant expression parser previously asked for the value of
flags as an integer constant. It only needs its type. Both Stage3 and ABI2
now route parenthesized sizeof operands through the existing countof
parser's unevaluated context. Token 23 selects byte size. The expression
parser keeps the array type and bit-field flag until validation. A complete
type supplies its Anka layout size before temporary compiler state is
restored. The result uses the existing unsigned size type. The usual
constant folder handles division and the declarator checks the count and
storage limits. On Anka64, 32 bytes divided by 8 gives four elements.

String literals retain their fast path. The countof path still requires
an array. This change introduces no VLA support, runtime bounds calculation,
new compiler budget or nano source edit. It does not claim general ISO C
expression coverage.

## Verification and remaining work

Use `bash scripts/check-anka110-array-bounds-runtime.sh` with these modes.

* `--formal` checks 48 bounded layout, ratio and admission examples and
  their negations. The model assumes type evidence and does not prove
  parser correctness.
* `--native` compares both producers and a literal-bound reference for
  every accepted case, including an uninitialized array and an index
  with a post-increment. No extra code or relocation may survive. Seven
  invalid cases must fail before publication. Bootstrap source, countof
  and checked arithmetic regressions run here.
* `--gnu` recomputes the inventory, checks the TC195 cumulative port and
  runs the stock sweep separately. Both ported help.c objects match.
  Both compilers reach diagnostic 9 at nano.c 2351 on NANO_REG_EXTENDED.
  The pinned GNU regex header defines REG_EXTENDED. Selecting the target
  configure value and diagnosing the remaining end-of-input error are
  separate work.
* `--probe` checks guest linking against native reference images. Each of
  two runs should exit 42 for the nano example and fault on an index of
  four into a four-element array in the negative control.
* `--all` adds the exact guest compiler fixed point and both guest
  compilation paths for the same 16 cases. Run on the laptop after the probe.

The two guest modes require separate runtime evidence. Interactive nano
acceptance on MCPUR2 and standalone QEMU remains open.
