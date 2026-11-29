#!/usr/bin/env python3
"""Laptop acceptance for the compiled Rust CLI plus embedded Python/file path."""
import argparse
import hashlib
import importlib.util
import json
import os
import shlex
import signal
import time
from pathlib import Path
import subprocess
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--binary', required=True)
    args = parser.parse_args()
    binary = Path(args.binary).resolve(strict=True)
    spec = importlib.util.spec_from_file_location('br110_fixtures', Path(__file__).with_name('test_readiness.py'))
    fixtures = importlib.util.module_from_spec(spec); spec.loader.exec_module(fixtures)
    f = fixtures.Checks(); f.setUp()
    try:
        f.runtime = binary
        f.m['files'][0].update(path=str(binary), sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
                               uid=binary.stat().st_uid)
        # No identity config: exercise actual runtime/Python/OpenSSL/clock/entropy
        # then require the credential gap. No network or Keycloak admin needed.
        f.m['age_seconds'] = 300
        f.m['timeout_seconds'] = 300
        f.save()
        base = [str(binary), 'boot-readiness']
        def run(extra):
            result = subprocess.run(base+extra, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, timeout=330)
            assert len(result.stdout) <= 16384 and result.stderr == b'', 'unexpected output'
            return result
        opts = ['--manifest', str(f.path), '--manifest-sha256', f.pin.hex(),
                '--python', str(Path(sys.executable).resolve())]
        result = run(opts)
        report = json.loads(result.stdout)
        assert result.returncode == 1 and report['status'] == 'not_ready', report
        assert [r['status'] for r in report['roles'][:5]] == ['observed']*5, report
        assert report['roles'][5]['status'] == 'unsupported_supplier', report
        assert report['roles'][10]['status'] == 'unsupported_supplier', report
        assert report['remaining_work'] == 13, report  # 5 pairs + begin/failure
        assert report['boot_authorized'] is False and report['live_admission'] is False
        assert report['attempt_consumed'] is False
        assert str(f.path).encode() not in result.stdout
        print('PASS: br110_real_rust_worker_files_and_required_supplier_gap')
        wrong = list(opts); wrong[3] = '44'*32
        denied = run(wrong)
        assert denied.returncode == 1 and all(r['status'] != 'observed' for r in json.loads(denied.stdout)['roles'])
        print('PASS: br110_wrong_manifest_pin_denies_before_positive_observations')
        bad = run(['--token', 'private-secret-do-not-echo'])
        assert bad.returncode == 2 and b'private-secret-do-not-echo' not in bad.stdout
        assert json.loads(bad.stdout)['boot_authorized'] is False
        print('PASS: br110_invalid_arguments_redacted')
        help_result = run(['--help'])
        assert help_result.returncode == 0 and b'--manifest-sha256' in help_result.stdout
        print('PASS: br110_help_entrypoint')
        # Isolate OS cancellation in an actual CLI process. The selected helper
        # stalls before validating anything, so it can never supply authority.
        pidfile = f.root / 'blocked-worker.pid'
        helper = f.root / 'blocked-python'
        helper.write_text('#!/bin/sh\nprintf "%s\\n" "$$" > ' + shlex.quote(str(pidfile)) + '\nsleep 30\n')
        helper.chmod(0o700)
        stalled = list(opts); stalled[-1] = str(helper)
        child = subprocess.Popen(base+stalled, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            until = time.monotonic()+5
            while not pidfile.exists() and child.poll() is None and time.monotonic() < until:
                time.sleep(0.01)
            assert pidfile.exists(), 'supervised worker did not start'
            pid = int(pidfile.read_text())
            child.send_signal(signal.SIGTERM)
            out, err = child.communicate(timeout=5)
            assert child.returncode == 1 and err == b'' and json.loads(out)['status'] == 'not_ready'
            try:
                os.kill(pid, 0)
            except ProcessLookupError:
                pass
            else:
                raise AssertionError('cancelled worker was not reaped')
            print('PASS: br110_sigterm_reaps_stalled_private_worker')
        finally:
            if child.poll() is None:
                child.kill(); child.wait()

    finally:
        f.doCleanups()


if __name__ == '__main__':
    main()
