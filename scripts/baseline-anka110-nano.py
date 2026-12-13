#!/usr/bin/env python3
"""Pinned nano source baseline using actual Anka preprocessing bodies, natively.
No Rust build, host preprocessing, header stubs, or guest acceptance claims.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import platform
import subprocess
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_SHA = 'a9affc52c9596ee0682bcdd4ceb3c0b235eb221d83d733dfd9b0dff45897cb0d'

def sha(data):
    return hashlib.sha256(data).hexdigest()

def units(makefile):
    match = re.search(r'^nano_SOURCES\s*=\s*((?:.*\\\n)*[^\n]*)', makefile, re.M)
    if not match:
        raise ValueError('nano_SOURCES not found')
    return [x for x in match[1].replace('\\\n', ' ').split() if x.endswith('.c')]

def worker(source, capacity, target_config=None):
    from anka_preprocessing_native import Engine,policy
    pre=Engine()
    try:
        members={p.name:p.read_bytes() for p in sorted(source.parent.glob('*.h'))}
        root=source.name
        # Explicit exact quoted-header bindings. The source archive supplies no
        # target config.h: HAVE_CONFIG_H selects that real missing dependency.
        bindings=[(a,34,b,b) for a in [root,*members] for b in members]
        predefines=b'#define HAVE_CONFIG_H 1\n'
        profile=None
        if target_config is not None:
            from anka_nano_target import load_profile,bundle
            profile=load_profile(target_config)
            members,bindings,predefines=bundle(source,profile)
        result=pre.run(source.read_bytes(),members.items(),root=root,bindings=bindings,
                       predefines=predefines,capacity=capacity)
        items={root:source.read_bytes(),**members,'@predefines':predefines}
        failure=None
        if result.status and result.member is not None:
            data=items[result.member];offset=result.offset
            start=data.rfind(b'\n',0,offset)+1
            failure={'file':result.member if result.member.startswith('@') else 'src/'+result.member,'line':data[:offset].count(b'\n')+1,
                     'byte_offset':offset,'directive':data[start:].splitlines()[0].decode(),
                     'parser_status':result.status}
        return {'phase':'preprocessing','status':result.status,'failure':failure,
                'emitted_prefix_bytes':result.partial_bytes,'source_bytes':len(items[root]),
                'bundle_source_bytes':sum(map(len,items.values())),
                'source_sha256':sha(items[root]),'effective_limits':policy(),
                'work_steps':result.work,'workspace_peak_bytes':result.workspace_peak,
                'output_capacity_bytes':capacity,'predefines':profile['predefines'] if profile else {'HAVE_CONFIG_H':'1'},
                'authorized_bindings':bindings if profile else None,
                'bundle_member_sha256':{name:sha(data) for name,data in sorted(items.items())},
                'direct_includes_all_branches':re.findall(r'^\s*#\s*include\s+([<\"][^>\"]+[>\"])',items[root].decode(),re.M),
                'stage3':'not reached: shared preprocessing blocked' if result.status else 'not attempted',
                'abi2':'not reached: shared preprocessing blocked' if result.status else 'not attempted',
                'guest_execution':'not run'}
    finally:
        pre.close()

def report_md(report):
    lines = ['# Nano 9.3 build baseline', '',
        'Native diagnostic baseline; no guest build or execution was performed.', '',
        '| Translation unit | Bytes | Preprocessor status | First rejected directive |',
        '|---|---:|---:|---|']
    for row in report['translation_units']:
        f = row.get('failure')
        location = f"{f['file']}:{f['line']} `{f['directive']}`" if f else row.get('error', 'none')
        lines.append(f"| {row['file']} | {row.get('source_bytes', '?')} | {row.get('status', 'error')} | {location} |")
    lines += ['', 'Both Stage-3 and ABI-2 are blocked before compilation. Status 2 means a',
        'missing authorized target header. Conditional preprocessing now passes the old blocker.',
        'The first diagnostic is recorded during the actual recursive include traversal.',
        'The output prefix is diagnostic only and is never compiled or published.', '',
        'The optional target profile is diagnostic and incomplete; it supplies only',
        'reviewed feature choices and existing headers, with no unresolved-header stubs.', '',
        'The build intent and unresolved target dependencies are in',
        '`config/nano-baseline.json`. No host-generated config.h is presented as an Anka header.',
        'See `NANO_BUILD_BASELINE.md` for reproducibility, limitations and next work.', '']
    return '\n'.join(lines)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path)
    parser.add_argument('--output', type=Path, default=ROOT/'target/nano-baseline')
    parser.add_argument('--timeout', type=float, default=60, help='seconds per native TU process, including adapter build')
    parser.add_argument('--output-capacity', type=int, default=1048576)
    parser.add_argument('--target-config', type=Path, help='reviewed partial target profile for diagnostics')
    parser.add_argument('--worker', type=Path, help=argparse.SUPPRESS)
    args = parser.parse_args()
    if not 0 < args.timeout < float('inf') or args.output_capacity < 1:
        parser.error('timeout must be positive and finite; output capacity must be positive')
    if args.worker:
        try:
            print(json.dumps(worker(args.worker, args.output_capacity,args.target_config)))
        except (ValueError, AssertionError) as error:
            print(json.dumps({'error': str(error), 'phase': 'native adapter admission'}))
            return 2
        return 0
    if args.archive is None:
        parser.error('--archive is required')
    payload = args.archive.read_bytes()
    if sha(payload) != ARCHIVE_SHA:
        parser.error('archive SHA-256 does not match pinned nano 9.3; no source attempted')
    profile = json.loads((ROOT/'config/nano-baseline.json').read_text())
    target=None
    if args.target_config:
        from anka_nano_target import load_profile
        target=load_profile(args.target_config)
    result = {'schema': 1, 'archive_sha256': ARCHIVE_SHA, 'build_intent': profile,
              'evidence_kind': 'native Anka preprocessing bodies; not guest acceptance',
              'timeout_seconds_per_unit': args.timeout, 'translation_units': [],
              'target_configuration': target,
              'toolchain_sha256': {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in [
                  ROOT/'userspace/system/compiler/ankapp.c',
                  ROOT/'userspace/system/compiler/ankacc2_stage3.c',
                  ROOT/'userspace/system/compiler/ankacc2_abi2.c',
                  ROOT/'scripts/anka_preprocessing_native.py', ROOT/'config/preprocessing.conf']}}
    if target:
        result['toolchain_sha256']['scripts/anka_nano_target.py']=sha((ROOT/'scripts/anka_nano_target.py').read_bytes())
        result['target_profile_sha256']=sha(args.target_config.read_bytes())
    cc = shlex.split(os.environ.get('CC', 'cc'))
    version = subprocess.run(cc + ['--version'], capture_output=True, text=True, timeout=args.timeout, check=True)
    result['native_host'] = {'platform': platform.platform(), 'cc': cc, 'cc_version': version.stdout.splitlines()[0]}
    failed = False
    with tempfile.TemporaryDirectory(prefix='anka-nano-baseline-') as directory:
        base = Path(directory)
        with tarfile.open(args.archive) as archive:
            # Read only pinned regular src inputs: no extraction of links or paths
            # supplied by the archive into arbitrary filesystem locations.
            for entry in archive:
                parts = Path(entry.name).parts
                if len(parts) == 3 and parts[:2] == ('nano-9.3', 'src') and entry.isfile():
                    destination = base/'src'/parts[-1]
                    destination.parent.mkdir(exist_ok=True)
                    destination.write_bytes(archive.extractfile(entry).read())
        selected = units((base/'src/Makefile.am').read_text())
        if len(selected) != len(set(selected)) or not selected:
            raise ValueError('empty or duplicate nano source list')
        for name in selected:
            print('native preprocessing: src/' + name, flush=True)
            command = [sys.executable, str(Path(__file__).resolve()), '--worker', str(base/'src'/name),
                       '--output-capacity', str(args.output_capacity)]
            if target:
                command += ['--target-config',str(args.target_config.resolve())]
            try:
                run = subprocess.run(command, capture_output=True, text=True, timeout=args.timeout)
                row = json.loads(run.stdout) if run.stdout.strip() else {'error': run.stderr[-4000:]}
                if run.returncode:
                    failed = True
                    row['process_returncode'] = run.returncode
            except subprocess.TimeoutExpired:
                row = {'error': f'native probe exceeded {args.timeout}s', 'phase': 'timeout'}
                failed = True
            # A changed semantic result requires review; it is not automatic success.
            expected=target['expected_first_blocker'] if target else {'status':2,'file':'src/definitions.h','line':23,'directive':'#include <config.h>'}
            failure=row.get('failure') or {}
            if row.get('status') != expected['status'] or any(failure.get(k)!=expected[k] for k in ('file','line','directive')):
                failed = True
            result['translation_units'].append({'file': 'src/' + name, **row})
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output/'results.json').write_text(json.dumps(result, indent=2) + '\n')
    (args.output/'results.md').write_text(report_md(result))
    print(f"Recorded {len(result['translation_units'])} units in {args.output}; nano build remains blocked.")
    return 2 if failed else 0

if __name__ == '__main__':
    raise SystemExit(main())
