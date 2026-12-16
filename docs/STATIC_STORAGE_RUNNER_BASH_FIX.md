# TC140 regression runner: macOS Bash compatibility

The reported continuation stopped in its own Python selector tests before any
Rust build or test. Both regression-resume selectors assigned `checks=()` and
then expanded `${checks[@]}` under `set -u`. macOS Bash 3.2 reports that empty
array expansion as an unbound variable; the Linux Bash 5.2 check did not.

The runner now skips the entire native-check block for those two selectors.
It never assigns an empty `checks` array, and only expands the nonempty native
selection inside that block. Strict error handling remains enabled. The focused
Rust selection, failure collection and previously accepted ABI-2 evidence are
unchanged. There are no Rust/C, configuration or compiler changes in this patch.

The Python selector tests now explicitly use `/bin/bash`, so macOS tests cover
the system shell even when Homebrew Bash precedes it in PATH. `ANKA_TEST_BASH`
can select another executable for testing. An added case checks that the short
native entry selection still runs its two native suites and the entry tests.

Verification here: eight Python continuation tests passed on Linux Bash 5.2.37,
and shell syntax plus Python 3.9 grammar checks passed. Bash 3.2 is not installed
in this workspace; no direct Bash 3.2 or Rust execution is claimed. The prior
seven-test result and code hashes in `STATIC_STORAGE_REGRESSION_FIX.json` identify
the earlier patch, before this compatibility correction.

Apply over the already-unpacked regression correction and resume:

```sh
unzip -o "$HOME/Downloads/anka110-static-storage-bash-fix.zip" \
  -d /Users/enginatik/git/cee/anka &&
cd /Users/enginatik/git/cee/anka &&
bash scripts/check-anka110-static-storage-runtime.sh --regression-fixes-only
```

This still skips the hour-long ABI-2 run. The subsequent Mac continuation passed
all eight Python selector checks, 14 watchdog tests and eight exact Rust checks.
[Acceptance by run](STATIC_STORAGE_REGRESSION_ACCEPTANCE.md) records the results
without treating them as a new full-suite run.
