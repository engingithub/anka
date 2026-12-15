#!/usr/bin/env python3
"""Audit pinned nano target decisions and actual C parser/emitter gaps, natively.
Exit zero reproduces the recorded baseline, including known failures. Not guest
acceptance. Does not modify nano, invoke configure, build Rust, or create stubs.
"""
import argparse
import collections
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile

from anka_nano_target import ROOT, ARCHIVE_SHA, load_profile, header, configuration_slots


def sha(data):
    return hashlib.sha256(data).hexdigest()


def dump(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def inventory(archive_path, profile):
    payload = archive_path.read_bytes()
    if sha(payload) != ARCHIVE_SHA:
        raise ValueError('archive SHA-256 does not match pinned nano 9.3')
    with tarfile.open(archive_path) as archive:
        files = {e.name[len('nano-9.3/'):]: archive.extractfile(e).read()
                 for e in archive if e.isfile() and e.name.startswith('nano-9.3/')}
    slots = configuration_slots(files['config.h.in'].decode(), profile)
    include_sites = []
    for name, data in sorted(files.items()):
        if not name.startswith('src/') or not name.endswith(('.c', '.h')):
            continue
        for line, text in enumerate(data.decode().splitlines(), 1):
            m = re.match(r'\s*#\s*include\s*([<"])([^>\"]+)[>\"]', text)
            if not m:
                continue
            spelling = m[2]
            if spelling == 'config.h':
                state = 'partial generated diagnostic configuration'
            elif spelling == 'revision.h':
                state = 'empty release-tarball generated header'
            elif m[1] == '"' and 'src/' + spelling in files:
                state = 'pinned nano source header'
            elif (ROOT / 'userspace/include' / spelling).is_file():
                state = 'current Anka header; complete nano API conformance unproved'
            elif ('lib/' + spelling) in files or ('lib/' + spelling.replace('.h', '.in.h')) in files:
                state = 'bundled gnulib source/template; target selection/generation required'
            else:
                state = 'not supplied by current Anka headers or direct bundled header/template'
            include_sites.append(dict(file=name, line=line, delimiter=m[1], header=spelling, status=state))
    gnulib = files['lib/Makefile.am'].decode()
    imported = gnulib[gnulib.index('#  canonicalize-lgpl'):gnulib.index('AUTOMAKE_OPTIONS')]
    modules = re.findall(r'^#  ([\w-]+)', imported, re.M)
    configured_inputs = ['configure.ac', 'config.h.in', 'src/Makefile.am', 'lib/Makefile.am', 'm4/gnulib-comp.m4']
    return dict(
        archive_sha256=ARCHIVE_SHA, source_input_sha256={n: sha(files[n]) for n in configured_inputs},
        scope='All literal include sites, including inactive/platform branches; not an active dependency graph.',
        configuration_slot_counts=dict(collections.Counter(slots.values())), configuration_slots=slots,
        include_sites=include_sites, gnulib_imports=modules,
        gnulib_object_selection='unresolved; all lib C files are not automatically required',
        source_bytes={n: len(b) for n,b in sorted(files.items()) if n.startswith('src/') and n.endswith('.c')})


def compiler_probes():
    # Reuse the existing checked-in native adapters of both actual C compilers.
    from test_anka110_short_circuit import NativeLogic, execute
    from test_anka110_subscript import AbiCompiler
    NativeLogic.setUpClass()
    stage = NativeLogic('test_truth_tables_precedence_and_normalization')
    abi = AbiCompiler()
    result = []
    try:
        for probe in json.loads((ROOT / 'config/nano-target-probes.json').read_text()):
            print('native compiler probe: ' + probe['id'], file=sys.stderr, flush=True)
            a, _ = stage.compile(probe['source'], 1048576, protected=True)
            b, _ = abi.compile(probe['source'])
            row = {**probe, 'stage3_status': a, 'abi2_status': b,
                   'matches_recorded_status': [a,b] == probe['expected_current_status']}
            if 'expected_current_raw_value' in probe:
                status, code = stage.compile(probe['source'], protected=False)
                row['raw_diagnostic_value'] = execute(code) if status == 0 else None
                row['matches_recorded_status'] &= row['raw_diagnostic_value'] == probe['expected_current_raw_value']
                row['required_c_value_matches'] = row.get('required_c_value') == row['raw_diagnostic_value']
            result.append(row)
    finally:
        abi.close()
        NativeLogic.doClassCleanups()
    return result


def markdown(result):
    rows = result['compiler_probes']
    lines = ['# Nano target audit results', '',
             'Native diagnostics of the actual Anka preprocessor and compiler sources.',
             'No Rust build or guest execution. Exit zero reproduces known gaps.', '',
             'Anka base: `' + result['anka_revision'] + '`.', '',
             '| Probe | Stage-3 status | ABI-2 status |', '|---|---:|---:|']
    lines += ['| ' + r['id'] + ' | ' + str(r['stage3_status']) + ' | ' + str(r['abi2_status']) + ' |' for r in rows]
    lines += ['', 'Status 0 means parser/emitter acceptance only. Nonzero values are actual',
              'compiler diagnostics, not a claim of a protection violation. Inputs and source',
              'references are in `config/nano-target-probes.json`; controls explicitly isolate',
              'features and are not claimed to be complete upstream translation units.', '',
              'TC137 scalar diagnostics report `0644` as **420** and reject invalid `09`.',
              'Required values are checked against the recorded probes.',
              'Hexadecimal `0x2a` yields 42. These raw scalar diagnostics do not replace',
              'protected guest acceptance.', '',
              'Full upstream translation-unit diagnostics:', '',
              '| Unit | Status | First diagnostic |', '|---|---:|---|',
              *['| '+u['file']+' | '+str(u.get('status','error'))+' | '+
                str((u.get('failure') or {}).get('directive',u.get('error','none')))+' |'
                for u in result['preprocessing']['translation_units']], '',
              'No successful full translation unit, compiler stage, link or execution is claimed.', '',
              'The JSON contains the complete config.h.in decision inventory and all-branch',
              'header sites. Unresolved values are not interpreted as successful configure probes.', '']
    return '\n'.join(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive', type=Path)
    p.add_argument('--target-config', type=Path, default=ROOT / 'config/nano-target.json')
    p.add_argument('--output', type=Path, default=ROOT / 'target/nano-target')
    p.add_argument('--timeout', type=float, help='per native preprocessing unit, including adapter compilation')
    p.add_argument('--probe-timeout', type=float, help='complete small compiler-probe batch, including adapter compilation')
    p.add_argument('--output-capacity', type=int, help='native preprocessing output reservation')
    p.add_argument('--compiler-worker', action='store_true', help=argparse.SUPPRESS)
    args = p.parse_args()
    if args.compiler_worker:
        print(json.dumps(compiler_probes()))
        return 0
    profile = load_profile(args.target_config)
    defaults = profile['native_diagnostics']
    timeout = args.timeout if args.timeout is not None else defaults['per_unit_timeout_seconds']
    probe_timeout = args.probe_timeout if args.probe_timeout is not None else defaults['compiler_probe_timeout_seconds']
    capacity = args.output_capacity if args.output_capacity is not None else defaults['output_capacity_bytes']
    if any(not math.isfinite(t) or t <= 0 for t in (timeout, probe_timeout)) or capacity <= 0:
        p.error('timeouts must be finite and positive; capacity must be positive')
    if args.archive is None:
        p.error('--archive is required')
    data = inventory(args.archive, profile)
    args.output.mkdir(parents=True, exist_ok=True)
    generated = header(profile)
    (args.output / 'config.h').write_bytes(generated)
    baseline = subprocess.run([sys.executable, str(ROOT / 'scripts/baseline-anka110-nano.py'),
        '--archive', str(args.archive), '--target-config', str(args.target_config),
        '--output', str(args.output / 'preprocessing'), '--timeout', str(timeout),
        '--output-capacity', str(capacity)])
    if baseline.returncode:
        return baseline.returncode
    run = subprocess.run([sys.executable, str(Path(__file__).resolve()), '--compiler-worker'],
                         capture_output=True, text=True, timeout=probe_timeout)
    print(run.stderr, end='', file=sys.stderr)
    if run.returncode:
        print(run.stdout, file=sys.stderr)
        return run.returncode
    rows = json.loads(run.stdout)
    from anka_preprocessing_native import policy
    inputs = ['config/nano-target.json', 'config/nano-target-probes.json',
              'scripts/anka_nano_target.py', 'scripts/audit-anka110-nano-target.py',
              'scripts/baseline-anka110-nano.py', 'scripts/anka_preprocessing_native.py',
              'scripts/test_anka110_short_circuit.py', 'scripts/test_anka110_subscript.py',
              'scripts/test_anka110_bootstrap_tables.py', 'scripts/test_anka110_compiler_comments.py',
              'userspace/system/compiler/ankapp.c', 'userspace/system/compiler/ankacc2_stage3.c',
              'userspace/system/compiler/ankacc2_abi2.c', 'config/preprocessing.conf',
              'config/compiler-run.conf', 'config/application-run.conf', 'config/structures.conf',
              'userspace/include/dirent.h', 'userspace/include/anka/path.h', 'userspace/lib/dirent.c']
    result = dict(schema=1, anka_revision=profile['anka_revision'], evidence_kind='native diagnostics only',
                  profile_sha256=sha(args.target_config.read_bytes()), header_sha256=sha(generated),
                  toolchain_sha256={n:sha((ROOT / n).read_bytes()) for n in inputs},
                  native_limits=dict(per_unit_timeout=timeout, compiler_probe_timeout=probe_timeout, output_capacity=capacity),
                  preprocessing_policy=policy(), compiler_probes=rows, inventory=data,
                  preprocessing=json.loads((args.output / 'preprocessing/results.json').read_text()))
    dump(args.output / 'audit.json', result)
    (args.output / 'audit.md').write_text(markdown(result))
    matched = all(r['matches_recorded_status'] for r in rows)
    print('Recorded %d paired compiler probes and 16 full source preprocessing diagnostics; nano remains blocked.' % len(rows))
    return 0 if matched else 2


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (ValueError, KeyError, subprocess.TimeoutExpired) as error:
        print('target audit refused: ' + str(error), file=sys.stderr)
        raise SystemExit(2)
