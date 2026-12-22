# SA148 protected C fixture admission correction

Baseline: Archive(20261222-182254).zip and developer laptop output
[test log](SIGNAL_TERMINAL_LAPTOP_INITIAL.log).

## Observed on the laptop

The native diagnostic passed, all 91 pins matched, Cargo built the library
test binary, and all nine selected terminal tests passed (one separately
selected protected C witness ignored). The separate protected C witness
then failed at initial process admission, before the guest executed:
the expected Running state was actually Zombie. The runner correctly
stopped before the predecessor acceptance.

## Cause and correction

The trusted callable-entry selector binds the actual linked C entry to
the exact sealed image, its generation, size and metadata geometry.
The ordinary ProcessImageDesc must carry entry=0 in this selected mode.
The existing kernel selected_application_startup guard deliberately
rejects a nonzero descriptor entry. The terminal test passed its
nonzero linked entry both to the selector and to the descriptor, so the
guest could not be admitted.

The correction changes only the ignored test fixture. It retains the
exact linked entry in the trusted selection, uses entry=0 in the spawn
descriptor, checks the real CALL launcher target against the linked entry,
and checks Running state and PC at the selected launcher after admission.
The kernel entry guard, actual C fixture, compiler/linker sources,
verification comparator, all policies and all NE147/SM149 contracts
remain unchanged.

## Remote evidence

The native compiler/linker diagnostic was rerun without Rust. The
whole native fixture is byte-identical to the original diagnostic:

- Image 187648 bytes, code 39628 bytes, literal/metadata start 39632.
- Actual linked entry 36656, not zero.
- Fixture SHA-256 (including header):
  c3df91a845868941fd2b0c4e10ddd5ecb855bddce14104426c4e49952752ebd2.
- All 91 predecessor pins still match. Comparing the original and new
  native verification inventories shows only terminal/tests.rs changed
  among runtime and build inputs.

See [native log](SIGNAL_TERMINAL_FIX_NATIVE.log) and
[native verification](SIGNAL_TERMINAL_FIX_NATIVE_VERIFICATION.json).
The observed admission refusal is explained by the existing exact-entry
guard; protected execution of the corrected source subsequently passed on
the laptop (see [integrated acceptance](SIGNAL_TERMINAL_ACCEPTANCE.md)). No resource ceiling was raised and no Rust compilation,
type-check or tests were executed remotely.

## Laptop continuation

    bash scripts/check-anka110-terminal-runtime.sh --focused

This uses the existing selected profiles and build cache, rebuilds the
changed test fixture, reruns the short focused set and protected C
witness, then continues into SM149/NE147 and storage acceptance. Exact
fixed-point and full regression selections remain separate:

    bash scripts/check-anka110-terminal-runtime.sh --guest-only
    bash scripts/check-anka110-terminal-runtime.sh --full-regression
