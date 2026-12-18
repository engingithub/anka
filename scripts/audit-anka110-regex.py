#!/usr/bin/env python3
"""Pin and diagnose regex/NLS sources using PP136 and both actual AnkaCC sources.

Exit 0 means a complete diagnostic record, including explicitly blocked builds.
It never means the regex library or nano is accepted. No Rust is built or run.
"""
import argparse
import collections
import dataclasses
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time

from anka_regex_audit import (ROOT, Compilers, acquire, diagnostic_config, dump,
                             limits, make_bundle, read_archive, sha, uncomment,
                             selected_policy, selected_port_sources)


def source_site(data, offset):
    if not 0 <= offset <= len(data):
        return None
    start = data.rfind(b'\n', 0, offset) + 1
    line = data[start:].split(b'\n', 1)[0].decode('utf-8', 'replace')
    return dict(offset=offset, line=data[:offset].count(b'\n')+1, text=line)


def worker(job):
    from anka_preprocessing_native import Engine, policy
    selected = job['limits']
    pre = Engine()
    compilers = None
    rows = []
    dependency_generation=None;generated_headers=None
    try:
        if job['kind'] == 'probes':
            compilers = Compilers(selected)
            for probe in json.loads((ROOT / 'config/regex-probes.json').read_text()):
                raw = probe['source'].encode()
                result = pre.run(raw, root=probe['id'] + '.c', bindings=[])
                row = dict(probe, preprocessing_status=result.status, source_sha256=sha(raw))
                if result.status == 0:
                    row['compiler'] = compilers.compile(result.output)
                    for item in row['compiler'].values():
                        if 'cursor' in item: item['site'] = source_site(result.output,item['cursor'])
                else:
                    row['compiler'] = 'not reached'
                rows.append(row)
        else:
            recipe = job['recipe']
            files = selected_port_sources(read_archive(job['archive_path'], job['pin'], selected),recipe,job['pin'])
            if recipe.get('generated_headers'):
                from anka_dependency_headers import generate_dependency_headers,package_members
                generated,dependency_generation=generate_dependency_headers(job['dependency_archives'])
                generated_headers=package_members(generated,dependency_generation,recipe['package'])
            for unit in recipe['translation_units']:
                name = unit['file']
                if sha(files[name]) != unit['sha256']:
                    raise ValueError('source/recipe mismatch: ' + name)
                config = None
                predefines = b'#define ANKA_REGEX_CONFIGURATION_AUDIT 1\n#define HAVE_CONFIG_H 1\n'
                if job['kind'] == 'nano-headers':
                    from anka_nano_target import header, load_profile
                    target = load_profile(ROOT/'config/nano-target.json')
                    config = header(target)
                    predefines = ''.join('#define '+k+' '+v+'\n' for k,v in sorted(target['predefines'].items())).encode()
                    files = dict(files, **{'src/revision.h':b''})
                members, bindings, missing = make_bundle(files,name,recipe,config,
                    generated_headers=generated_headers,generation=dependency_generation)
                row = dict(unit, bundle_bytes=sum(map(len,members.values())),
                           bundle_members=len(members), bindings=len(bindings),
                           member_sha256={n:sha(b) for n,b in sorted(members.items())},
                           missing_includes_all_branches=missing,
                           target_configuration_complete=False, guest_execution='not run')
                start = time.monotonic()
                try:
                    result = pre.run(members.pop(name),members.items(),root=name,
                                     bindings=bindings,predefines=predefines)
                    row['preprocessing'] = {k:v for k,v in dataclasses.asdict(result).items() if k not in ('output','locations','logical_names')}
                    row['preprocessing']['location_records']=len(result.locations)
                    row['preprocessing']['logical_name_bytes']=len(result.logical_names)
                    row['preprocessing']['category'] = ('accepted_partial_config' if result.status==0 else
                        'missing_authorized_header' if result.status==2 else
                        'resource' if result.status in (5,7,14,15,16,17,18,19,20,25,26) else 'preprocessing_diagnostic')
                    if result.member:
                        data = files[name] if result.member==name else members.get(result.member,predefines)
                        row['preprocessing']['site'] = source_site(data,result.offset)
                    if result.status:
                        row['compiler'] = 'not reached: PP136 refused input'
                    elif not uncomment(result.output).strip():
                        row['compiler'] = 'not attempted: empty under incomplete configuration'
                    else:
                        if compilers is None: compilers = Compilers(selected)
                        row['compiler'] = compilers.compile(result.output)
                        row['preprocessed_sha256'] = sha(result.output)
                        row['preprocessed_bytes'] = len(result.output)
                        for item in row['compiler'].values():
                            if 'cursor' in item: item['site'] = source_site(result.output,item['cursor'])
                except ValueError as error:
                    row['preprocessing'] = dict(status=None,category='resource_or_configuration_refusal',error=str(error))
                    row['compiler'] = 'not reached'
                row['diagnostic_seconds'] = time.monotonic()-start
                rows.append(row)
                print('%s: %s -> %s' % (job['package'],name,row['preprocessing'].get('status')),file=sys.stderr,flush=True)
        from anka_target_headers import generate
        _,generation=generate()
        return dict(rows=rows,target_header_generation=generation,dependency_header_generation=dependency_generation,preprocessing_policy=policy(),
                    compiler_policy=selected_policy('ANKA_COMPILER_RUN_CONFIG','compiler-run.conf'),
                    structures_policy=selected_policy('ANKA_STRUCTURES_CONFIG','structures.conf'),
                    partial_config_sha256=sha(config if job['kind']=='nano-headers' else diagnostic_config()))
    finally:
        pre.close()
        if compilers: compilers.close()


def markdown(report):
    lines = ['# Regex dependency diagnostics', '',
        'PP136 and actual AnkaCC C sources executed through native diagnostic adapters.',
        '**No Rust build, guest execution, library link or complete nano build.**', '',
        'Source selections are pinned; generated target configuration remains incomplete.',
        'Unresolved configure decisions are not reported as false target features.', '',
        '| Package | Units audited | PP136 blockers | Compiler reached | Empty under partial configuration |',
        '|---|---:|---:|---:|---:|']
    for name, run in report['packages'].items():
        rows = run.get('rows',[])
        lines.append('| %s | %d | %d | %d | %d |' % (name,len(rows),
            sum(r['preprocessing']['status']!=0 for r in rows),
            sum(isinstance(r['compiler'],dict) for r in rows),
            sum(r['compiler'].startswith('not attempted: empty') for r in rows if isinstance(r['compiler'],str))))
    lines += ['', 'Required library sources and conservative conditional support candidates are',
        'separately identified in each build recipe and JSON row. The candidate inventory',
        'does not claim every platform helper belongs in the eventual Anka link.', '',
        '## First preprocessing blockers', '', '| Package | Member and physical line | Diagnostic | Units |', '|---|---|---|---:|']
    for name, run in report['packages'].items():
        counts = collections.Counter()
        for row in run.get('rows',[]):
            p = row['preprocessing']
            if p['status'] != 0:
                site = p.get('site') or {}
                counts[(str(p.get('member')),str(site.get('line','')),site.get('text',p.get('error','')).strip())] += 1
        for (member,line,text),count in counts.items():
            lines.append('| %s | %s:%s | `%s` | %d |' % (name,member,line,text.replace('|','\\|'),count))
    lines += ['', '## Minimized compiler diagnostics', '',
        'These use separately identified source-derived forms and controls. They do',
        'not bypass missing headers in the full-source attempts above.', '',
        '| Probe | Stage-3 | ABI-2 | Source relationship |', '|---|---:|---:|---|']
    for row in report['probes'].get('rows',[]):
        c = row.get('compiler')
        lines.append('| %s | %s | %s | %s |' % (row['id'],
            c['stage3']['status'] if isinstance(c,dict) else 'not reached',
            c['abi2']['status'] if isinstance(c,dict) else 'not reached',row['origin']))
    lines += ['', 'Zero is native parser/emitter acceptance, not linked or guest-executed correctness.',
        'Nonzero is an observed diagnostic; source snippets and cursor locations are in the JSON.',
        'A missing library declaration/header is distinct from unsupported C and a protection refusal.', '']
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archives-dir',type=Path,default=ROOT/'third_party/distfiles')
    parser.add_argument('--nano-archive',type=Path)
    parser.add_argument('--fetch',action='store_true',help='download missing hash-pinned archives')
    parser.add_argument('--output',type=Path,help='new output directory (must not exist)')
    parser.add_argument('--config',type=Path)
    parser.add_argument('--worker',type=Path,help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        print(json.dumps(worker(json.loads(args.worker.read_text()))))
        return 0
    selected = limits(args.config)
    lock_path = ROOT/'third_party/dependencies.lock.json'
    lock = json.loads(lock_path.read_text())
    nano_sha = json.loads((ROOT/'config/nano-baseline.json').read_text())['source_sha256']
    if lock['schema']!=1 or lock['archives']['nano']['sha256']!=nano_sha:
        raise ValueError('lock does not match the existing nano source pin')
    archives = {key: (args.nano_archive if key=='nano' and args.nano_archive else
                acquire(pin,args.archives_dir,selected,args.fetch)) for key,pin in lock['archives'].items()}
    # Validate every archive and recipe before constructing native adapters.
    recipes = {}
    for name, package in lock['packages'].items():
        recipe_path = ROOT/package['build_recipe']
        if sha(recipe_path.read_bytes()) != package['build_recipe_sha256']:
            raise ValueError('recipe digest mismatch: '+name)
        recipes[name] = json.loads(recipe_path.read_text())
    for name, path in archives.items(): read_archive(path,lock['archives'][name],selected)
    if args.output:
        args.output.mkdir(parents=True,exist_ok=False);output=args.output
    else:
        parent=ROOT/'target/regex-audit';parent.mkdir(parents=True,exist_ok=True)
        output=Path(tempfile.mkdtemp(prefix='run-',dir=parent))
    inputs = [lock_path,*[ROOT/p['build_recipe'] for p in lock['packages'].values()]]
    inputs += sorted((ROOT/'scripts').glob('*.py'))
    inputs += sorted((ROOT/'userspace/system/compiler').glob('*.c'))
    inputs += sorted((ROOT/'userspace/include').rglob('*.h'))
    inputs += sorted((ROOT/'config').rglob('*'))
    inputs += sorted((ROOT/'userspace/lib').rglob('*.c'))
    policy_files=[Path(os.environ.get(env,ROOT/'config'/name)) for env,name in
        [('ANKA_COMPILER_RUN_CONFIG','compiler-run.conf'),('ANKA_STRUCTURES_CONFIG','structures.conf'),
         ('ANKA_PREPROCESSING_CONFIG','preprocessing.conf')]]
    policy_files.append(Path(args.config or os.environ.get('ANKA_REGEX_AUDIT_CONFIG',ROOT/'config/regex-audit.json')))
    policy_files.append(Path(os.environ.get('ANKA_TARGET_HEADERS_CONFIG',ROOT/'config/target-headers.conf')))
    before={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in inputs if p.is_file()}
    policy_before={str(p.resolve()):sha(p.read_bytes()) for p in policy_files}
    report=dict(schema=1,status='diagnostics in progress',libraries_buildable=False,
        native_diagnostics_only=True,platform=platform.platform(),python=sys.version,
        selected_limits=selected,source_sha256=before,archives=lock['archives'],packages={},probes={},
        scope='All selected library sources plus separately labelled conditional candidates; target configure/guest acceptance remain open')
    environment={k:v for k,v in os.environ.items() if k.startswith(('ANKA_PP_','ANKA_REGEX_AUDIT_','ANKA_TH_')) or
                 k in ('ANKA_PREPROCESSING_CONFIG','ANKA_COMPILER_RUN_CONFIG','ANKA_STRUCTURES_CONFIG','ANKA_TARGET_HEADERS_CONFIG','CC')}
    report['environment']=environment
    report['selected_policy_sha256']=policy_before
    header_recipe = dict(recipes['gnu-regex'],include_directories=['src','lib'],
                         translation_units=recipes['gnu-regex']['nano_header_probe_units'])
    recipes['nano-with-regex-header'] = header_recipe
    for name,kind in [*[(n,'nano-headers' if n=='nano-with-regex-header' else 'package') for n in recipes],('probes','probes')]:
        job=dict(kind=kind,package=name,limits=selected)
        if kind!='probes':
            key='nano' if kind=='nano-headers' else lock['packages'][name]['archive']
            job.update(recipe=recipes[name],pin=lock['archives'][key],archive_path=str(archives[key].resolve()))
            if recipes[name].get('generated_headers'):
                job['dependency_archives']={k:str(v.resolve()) for k,v in archives.items() if k in ('gettext','libiconv')}
        job_path=output/(name+'-request.json');dump(job_path,job)
        destination=output/(name+'.json');log=output/(name+'.log')
        print('Running '+name+' native diagnostics...',flush=True)
        try:
            with destination.open('w') as out,log.open('w') as err:
                run=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--worker',str(job_path)],
                                   stdout=out,stderr=err,timeout=selected['worker_timeout_seconds'])
            if run.returncode:raise RuntimeError('%s worker exit %s; see %s'%(name,run.returncode,log))
            result=json.loads(destination.read_text())
        except (subprocess.TimeoutExpired,RuntimeError,json.JSONDecodeError) as error:
            result=dict(error=str(error),rows=[])
        if kind!='probes':report['packages'][name]=result
        else:report['probes']=result
        dump(output/'results.json',report)
    report['source_stable']=(before=={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in inputs if p.is_file()}
        and policy_before=={str(p.resolve()):sha(p.read_bytes()) for p in policy_files})
    complete=report['source_stable'] and all(not r.get('error') for r in [*report['packages'].values(),report['probes']])
    report['status']='diagnostics complete; library builds blocked' if complete else 'diagnostic harness failed'
    dump(output/'results.json',report);(output/'results.md').write_text(markdown(report))
    print(report['status']+': '+str(output))
    return 0 if complete else 2


if __name__=='__main__':
    try:raise SystemExit(main())
    except (ValueError,OSError,KeyError) as error:
        print('regex audit refused: '+str(error),file=sys.stderr)
        raise SystemExit(2)
