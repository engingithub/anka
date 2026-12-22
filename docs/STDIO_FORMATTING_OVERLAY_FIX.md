# TC145 gate overlay correction

The supplied `Archive(20261222-025037).zip` contains the TC145 theories,
generator, runner, tests and documentation, but its shared gate runner remains
the pre-TC145 version. All 47 other entries in the delivered formal packet match
exactly. The 17 imported contract files also match the verified baseline.

The old runner lacks both `STDIO_FORMATTING_PAIRS` and `--only-stdio`, causing
the eight Python test errors before any Kleis proof is attempted. This failure
does not come from Kleis, a compiler resource limit or a Rust build cache.

This correction supplies the intended `scripts/check-anka109-gates.py` from
the original TC145 packet, byte for byte. It adds the ten stdio/formatting pairs,
their exclusive selector and their single registration in the default sweep.
No theory, assertion, timeout or proof-acceptance predicate is changed.

| File state | SHA-256 |
| --- | --- |
| Old gate in the supplied source archive | `69bcdd6070551acdc4ca15cfd99bdd3e4e2c11cf290f40f2f898f653b81f80a2` |
| Correct gate in this ZIP and the original TC145 ZIP | `4182a8a570378aed98e4557808ec6c99d2973576f7da2785ab6a731a8c41f8d3` |

The archive proves the file mismatch; it does not establish why that file was
not replaced or whether it was later restored. Extract with an explicit
overwrite, then run the formal check from the Anka repository:

```sh
unzip -o "$HOME/Downloads/anka110-stdio-gate-fix.zip" \
  -d /Users/enginatik/git/cee/anka &&
cd /Users/enginatik/git/cee/anka &&
bash scripts/check-anka110-stdio.sh
```

No `touch`, Rust build, full Rust regression or cache removal is needed.
This is the formal-contract check; runtime stdio implementation remains separate.
