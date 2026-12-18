# TC142 build correction: cast before comparison

2026-12-17. The laptop build stopped before tests because Rust parsed the `<`
after `length as usize` as the start of generic arguments. The correction wraps
the cast in parentheses and formats the overlap condition on separate lines.
The numerical condition and pointer-tag clearing behavior are unchanged.

The supplied `Archive 2.zip` contains the exact source from the implementation
ZIP. Only that one source expression changes. The other files in this correction
record the failure and validation. Existing native results remain evidence for
the earlier snapshot; this correction does not claim Rust or guest acceptance.

A scan of all Rust source files in the supplied archive found no other direct
cast-before-`<` occurrences after the fix. This pattern scan is not a Rust build.
No Rust compiler or formatter is available in this workspace.
[Exact hashes and scan scope](UNIONS_LOCALE_BUILD_FIX.json) identify the change.

Resume with the same focused selection; it builds the entire Rust test target
before any focused or expensive guest test:

```sh
bash scripts/check-anka110-unions-locale-runtime.sh --focused-only
```

After it passes, continue with `--guest-only`, then `--full-regression` as described
in [TC142 runtime acceptance](UNIONS_LOCALE_RUNTIME.md). The reported unused-import
warnings did not cause this build failure.
