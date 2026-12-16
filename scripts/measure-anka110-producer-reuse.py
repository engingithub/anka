#!/usr/bin/env python3
"""Run focused TC140 reuse acceptance on the laptop and retain measured evidence."""
from datetime import datetime, timezone
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import tempfile
import time

from anka_static_storage_regressions import exact_pass

ROOT = Path(__file__).resolve().parents[1]
GUEST = 'anka64::os::compiler_retry::service::static_storage_tests::tc140_static_storage_real_service'
FOCUSED = (
    'anka64::compiler_adapter::producer::prepared::tests::tc140_producer_reuse_policy_checks_effective_values',
    'anka64::os::compiler_retry::service::tests::c5_service_boot_quota_is_retained_and_realms_are_distinct',
    'anka64::os::compiler_retry::service::tests::tc138_selected_job_table_reserves_before_allocation_and_refunds_after_drop',
    'anka64::os::compiler_retry::admission::tests::c2_admission_quota_denial_precedes_objects_and_processes',
    'anka64::os::compiler_retry::admission::tests::c2_admission_capacity_and_authority_fail_without_touching_live_peer',
)
POLICIES = {
    'ANKA_COMPILER_RUN_CONFIG': 'config/compiler-run.conf',
    'ANKA_STRUCTURES_CONFIG': 'config/structures.conf',
    'ANKA_APPLICATION_RUN_CONFIG': 'config/application-run.conf',
    'ANKA_NANO_ADAPTERS_CONFIG': 'config/nano-adapters.conf',
    'ANKA_PREPROCESSING_CONFIG': 'config/preprocessing.conf',
    'ANKA_LINKER_MEMORY_CONFIG': 'config/linker-memory.conf',
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def source_identity(root):
    paths = [root / 'Cargo.toml', root / 'Cargo.lock', root / 'docs/STATIC_STORAGE_SOURCE_CASES.json']
    for directory in ('src', 'userspace', 'config', 'scripts', 'theories'):
        paths.extend(p for p in (root / directory).rglob('*')
                     if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc')
    files = {str(p.relative_to(root)): digest(p.read_bytes()) for p in sorted(paths)}
    return {'sha256': digest(json.dumps(files, sort_keys=True).encode()), 'files': files}


def selected_environment(root, original):
    env = dict(original)
    selected = {}
    for name, default in POLICIES.items():
        env.setdefault(name, str(root / default))
        if not env[name]:
            raise ValueError('%s must name a policy file' % name)
        path = Path(env[name]).resolve()
        env[name] = str(path)
        data = path.read_bytes()
        selected[name] = {'path': str(path), 'sha256': digest(data), 'text': data.decode('utf-8')}
    env.setdefault('CARGO_TARGET_DIR', str(root / 'target/compiler-strings-build'))
    env.setdefault('ANKA_DEBUG_TIMEOUT_SECS', '900')
    env.setdefault('ANKA_PRODUCER_TIMEOUT_SECS', '900')
    # Preserve overrides. These affect diagnostics/resources, never guest authority.
    prefixes = ('ANKA_SERVICE_REGISTRY_', 'ANKA_COMPILER_REGISTRY_', 'ANKA_PP_', 'ANKA_DEBUG_')
    for name in sorted(env):
        if name.startswith(prefixes) or name in ('ANKA_SERVICE_TRACE_RECORDS',
                'ANKA_PRODUCER_TIMEOUT_SECS', 'ANKA_EXECUTION_DEBUG'):
            selected[name] = env[name]
    return env, selected


def one(pattern, text, label):
    matches = re.findall(pattern, text, re.M)
    if len(matches) != 1:
        raise ValueError('expected exactly one %s, got %d' % (label, len(matches)))
    return matches[0]


def parse_measurement(text, expected_cases):
    if not exact_pass(text, GUEST):
        raise ValueError('the exact TC140 guest test did not pass once')
    one(r'^\[producer-build\] begin source_bytes=([0-9]+)$', text, 'producer build start')
    build = one(r'^\[producer-build\] complete seconds=([0-9.]+) image_bytes=([0-9]+) '
                r'code_size=([0-9]+) lit_start=([0-9]+) entry=([0-9]+)$', text, 'producer build completion')
    count = int(one(r'^\[TC140 reuse\] workload cases=([0-9]+)$', text, 'workload declaration'))
    total = one(r'^\[TC140 reuse\] complete cases=([0-9]+) realms=([0-9]+) seconds=([0-9.]+)$', text, 'completed workload')
    if count != expected_cases or tuple(map(int, total[:2])) != (count, count):
        raise ValueError('case/realm count differs from the complete TC140 source manifest')
    one(r'^\[TC140 reuse\] isolation passed realms=2$', text, 'isolation control')
    admissions = re.findall(r'^\[TC140 reuse\] admission index=([0-9]+) seconds=([0-9.]+) reserved_bytes=([0-9]+)$', text, re.M)
    cases = re.findall(r'^\[TC140 reuse\] case index=([0-9]+) seconds=([0-9.]+)$', text, re.M)
    for label, rows in [('admissions', admissions), ('cases', cases)]:
        if [int(row[0]) for row in rows] != list(range(1, count + 1)):
            raise ValueError('missing, duplicated or reordered %s' % label)
    if len({row[2] for row in admissions}) != 1 or int(admissions[0][2]) == 0:
        raise ValueError('fresh realm accounting differs')
    lineage = one(r'^\[TC140 reuse\] lineage seconds=([0-9.]+)$', text, 'lineage measurement')
    rust = one(r'^test result: ok\. 1 passed; 0 failed; 0 ignored; 0 measured; '
               r'\d+ filtered out; finished in ([0-9.]+)s$', text, 'Rust duration')
    seconds = float(total[2])
    timings = [seconds, float(rust), float(lineage), float(build[0])]
    timings += [float(row[1]) for row in admissions + cases]
    if any(not math.isfinite(n) or n < 0 for n in timings) or seconds <= 0 or float(rust) <= 0:
        raise ValueError('invalid measured runtime')
    return {
        'producer_builds': 1, 'cases': count, 'workload_realms': count, 'isolation_realms': 2,
        'test_seconds': seconds, 'rust_seconds': float(rust), 'lineage_seconds': float(lineage),
        'producer_build_seconds': float(build[0]), 'producer_image_bytes': int(build[1]),
        'producer_geometry': list(map(int, build[2:])),
        'fresh_admission_reserved_bytes': int(admissions[0][2]),
        'admission_seconds': [float(row[1]) for row in admissions],
        'case_seconds': [float(row[1]) for row in cases],
        'note': 'Case times include admission. Total includes lineage, producer and isolation; do not sum overlapping phases.',
    }


def run(root=ROOT, directory=None, runner=subprocess.run, original_env=None):
    root = root.resolve()
    env, policies = selected_environment(root, os.environ if original_env is None else original_env)
    if directory is None:
        parent = root / 'target/producer-reuse-acceptance'
        parent.mkdir(parents=True, exist_ok=True)
        directory = Path(tempfile.mkdtemp(prefix=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ-'), dir=str(parent)))
    else:
        directory = directory.resolve()
        directory.mkdir(parents=True, exist_ok=False)
    report = {'schema': 1, 'status': 'running', 'platform': platform.platform(),
              'source': source_identity(root), 'policies': policies, 'commands': [],
              'cargo_target_dir': env['CARGO_TARGET_DIR'], 'measurement': None}
    path = directory / 'result.json'

    def save():
        path.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n')

    def command(label, name=None, ignored=False):
        log = directory / (label + '.log')
        cargo = ['cargo', 'test', '--release', '--lib']
        if name is None:
            cargo += ['--no-run']
        else:
            cargo += [name, '--', '--exact', '--nocapture', '--test-threads=1']
            if ignored:
                cargo += ['--ignored']
        args = [sys.executable, str(root / 'scripts/run-anka-debug.py'), '--log', str(log), '--'] + cargo
        print('TC140 reuse: %s; log=%s' % (label, log), flush=True)
        started = time.monotonic()
        result = runner(args, cwd=str(root), env=env)
        text = log.read_text(errors='replace') if log.exists() else ''
        passed = result.returncode == 0 and bool(text) and (name is None or exact_pass(text, name))
        report['commands'].append({'name': label, 'argv': cargo, 'exit': result.returncode,
                                   'wall_seconds': time.monotonic() - started, 'passed': passed,
                                   'log': log.name, 'log_sha256': digest(text.encode())})
        save()
        return passed, text

    save()
    try:
        # ZIP extraction can preserve old mtimes for include_bytes inputs. Only
        # invalidate this crate, retaining the dependency/build cache.
        (root / 'src/lib.rs').touch()
        if not command('build')[0]:
            raise ValueError('Rust build failed; guest test was not started')
        checks = [command('focused-%02d' % index, name)[0] for index, name in enumerate(FOCUSED, 1)]
        if not all(checks):
            raise ValueError('focused checks failed; guest test was not started')
        passed, text = command('tc140-reuse', GUEST, ignored=True)
        if not passed:
            raise ValueError('TC140 guest failed; no speedup accepted')
        manifest = json.loads((root / 'docs/STATIC_STORAGE_SOURCE_CASES.json').read_text())
        # Four existing controls: two valid reads and two protected-access faults.
        report['measurement'] = parse_measurement(text, len(manifest['cases']) + 4)
        if source_identity(root) != report['source']:
            raise ValueError('source changed during the run')
        if selected_environment(root, env)[1] != policies:
            raise ValueError('selected policies changed during the run')
        report['historical_comparison'] = {
            'source': 'docs/STATIC_STORAGE_REGRESSION_FIX.json',
            'baseline_seconds': 3547.45, 'baseline_producer_builds': 25,
            'wall_time_ratio': 3547.45 / report['measurement']['rust_seconds'],
            'qualification': 'Historical laptop baseline, not a same-session controlled benchmark; reuse adds two isolation realms.',
        }
        report['status'] = 'passed'
    except Exception as error:
        report['status'] = 'failed'
        report['error'] = str(error)
    finally:
        save()
    print('TC140 reuse %s: %s' % (report['status'], path), flush=True)
    if report['status'] == 'passed':
        print('Measured %.2fs; one producer build; %d cases; fresh admission and isolation checks passed.' %
              (report['measurement']['rust_seconds'], report['measurement']['cases']), flush=True)
    else:
        print(report.get('error', 'incomplete run'), file=sys.stderr)
    return 0 if report['status'] == 'passed' else 1


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, help='new directory; existing paths are refused')
    args = parser.parse_args()
    try:
        raise SystemExit(run(directory=args.output_dir))
    except (OSError, ValueError) as error:
        parser.exit(2, 'TC140 measurement setup: %s\n' % error)
