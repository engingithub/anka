#!/usr/bin/env python3
"""Focused TC140 Rust continuation. Run on the laptop after the Rust build."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TESTS = (
    'anka64::compiler_adapter::protected_modules::tests::p108_module_publication_keeps_admission_roles_separate',
    'anka64::compiler_adapter::protected_modules::tests::p108_module_publication_runner_rejects_modified_request_controls',
    'anka64::compiler_adapter::tests::failed_attempts_preserve_prior_artifact_and_receipt',
    'anka64::compiler_adapter::tests::publication_allocation_failure_and_epoch_exhaustion_are_atomic',
    'anka64::compiler_adapter::tests::publication_binds_exact_source_profile_and_fresh_read_only_object',
    'anka64::guest_compiler::canonical_source::extended_call_fixup_tests::extended_ccb_capacity_rejection_never_patches_unemitted_slots',
    # These also consume the repaired shared publication fixture.
    'anka64::compiler_adapter::tests::real_bridge_checks_source_controls_completion_and_return_status',
    'anka64::compiler_adapter::tests::tc135_stage3_publication_rejects_different_runtime_policy',
)


def exact_pass(log, name):
    """Cargo returns zero for an empty filter; that is not acceptance."""
    return (re.search(r'^running 1 test\s*$', log, re.M) is not None
            and re.search(r'^test ' + re.escape(name) + r' \.\.\.', log, re.M) is not None
            and re.search(r'^test result: ok\. 1 passed; 0 failed; 0 ignored; 0 measured; '
                          r'\d+ filtered out; finished in [0-9.]+s\s*$', log, re.M) is not None)


def run_cases(root=ROOT, runner=subprocess.run):
    directory = root / 'target/static-storage-acceptance/regression-fixes'
    directory.mkdir(parents=True, exist_ok=True)
    failures = []
    for index, name in enumerate(TESTS, 1):
        log = directory / ('%02d-%s.log' % (index, name.rsplit('::', 1)[1]))
        # Do not let a previous successful log certify an interrupted new run.
        if log.exists():
            log.unlink()
        command = [sys.executable, str(root / 'scripts/run-anka-debug.py'), '--log', str(log),
                   '--', 'cargo', 'test', '--release', '--lib', name, '--',
                   '--exact', '--nocapture', '--test-threads=1']
        print('TC140 focused regression %d/%d: %s' % (index, len(TESTS), name), flush=True)
        result = runner(command, cwd=str(root))
        text = log.read_text(errors='replace') if log.exists() else ''
        if result.returncode != 0 or not exact_pass(text, name):
            failures.append(name)
            print('FAIL: %s (exit=%d; require exactly one named passing test)' %
                  (name, result.returncode), flush=True)
    if failures:
        print('TC140 focused regressions failed:\n' + '\n'.join(failures), file=sys.stderr)
        return 1
    print('TC140 focused regressions: %d/%d passed. ABI-2 and the full suite were not rerun.' %
          (len(TESTS), len(TESTS)), flush=True)
    return 0


if __name__ == '__main__':
    if len(sys.argv) != 1:
        raise SystemExit('Usage: python3 scripts/anka_static_storage_regressions.py')
    raise SystemExit(run_cases())
