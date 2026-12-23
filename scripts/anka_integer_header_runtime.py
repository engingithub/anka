#!/usr/bin/env python3
"""TC152 acceptance: native diagnostics, laptop-only Rust and exact guest witness."""
from __future__ import annotations
import argparse,hashlib,json,os,re,subprocess,sys
from pathlib import Path
from anka_static_storage_regressions import exact_pass
from anka_stdio_runtime import refresh_build_inputs
from anka_unions_locale_runtime import guest_environment
from anka_terminal_runtime import run_mirrored
from anka_regex_audit import limits
ROOT=Path(__file__).resolve().parents[1]
MOD='anka64::userspace_rebuild::integer_header_tests::'
FOCUSED=MOD+'tc152_storage_preflight'
GUEST=MOD+'tc152_guest_fixed_point_and_both_compilers'
POLICIES={
 'ANKA_COMPILER_RUN_CONFIG':'compiler-run.conf',
 'ANKA_STRUCTURES_CONFIG':'structures.conf',
 'ANKA_PREPROCESSING_CONFIG':'preprocessing.conf',
 'ANKA_APPLICATION_RUN_CONFIG':'application-run.conf',
 'ANKA_COMPILER_MEMORY_CONFIG':'compiler-memory.conf',
 'ANKA_LINKER_MEMORY_CONFIG':'linker-memory.conf',
 'ANKA_COMPILER_SERVICE_MEMORY_CONFIG':'compiler-service-memory.conf',
 'ANKA_COMPILER_STORAGE_CONFIG':'compiler-storage-large.conf',
 'ANKA_STDIO_CONFIG':'stdio.conf',
 'ANKA_LOCALE_CONFIG':'locale.conf',
 'ANKA_TARGET_HEADERS_CONFIG':'target-headers.conf',
 'ANKA_REGEX_AUDIT_CONFIG':'regex-audit.json',
 'ANKA_TC152_ACCEPTANCE_CONFIG':'integer-header-acceptance.json',
}
PREFLIGHT='preflight-anka110-integer-header.py'
NATIVE=('test_anka110_integer_header.py','test_anka110_integer_header_compiler.py','test_anka110_bootstrap_source.py',
        'test_anka110_types.py','test_anka110_preprocessing.py','test_anka110_target_configuration.py',
        'test_anka110_nano_target.py','test_anka110_stdio_runtime.py','test_anka110_checked_integer_compiler.py',
        'test_anka110_array_count_compiler.py','test_anka110_regex_audit.py')
MODES=('--native','--rust','--guest-only','--full-regression')

def selection(mode):
    if mode not in MODES:raise ValueError('select exactly one TC152 mode')
    work=[('preflight',[sys.executable,'scripts/'+PREFLIGHT],None)]
    if mode in ('--native','--rust'):
        work.extend((name[:-3],[sys.executable,'scripts/'+name],None) for name in NATIVE)
    if mode=='--native':return work
    work.append(('build',['cargo','test','--release','--lib','--no-run'],None))
    work.append(('focused',['cargo','test','--release','--lib',FOCUSED,'--','--exact','--nocapture','--test-threads=1'],FOCUSED))
    if mode in ('--rust','--guest-only'):
        work.append(('guest',['cargo','test','--release','--lib',GUEST,'--','--exact','--ignored','--nocapture','--test-threads=1'],GUEST))
    else:
        work.append(('regression',['cargo','test','--release','--lib','--','--nocapture','--test-threads=1'],'FULL'))
    return work

def run(mode,root=ROOT,environment=None):
    work=selection(mode)
    env=dict(os.environ if environment is None else environment)
    for key,name in POLICIES.items():env.setdefault(key,str(root/'config'/name))
    env.setdefault('CARGO_TARGET_DIR',str(root/'target/integer-header-build'))
    directory=root/'target/integer-header-acceptance';directory.mkdir(parents=True,exist_ok=True)
    policies={key:{'path':env[key],'sha256':hashlib.sha256(Path(env[key]).read_bytes()).hexdigest()} for key in POLICIES}
    deadline=guest_environment(env,json.loads(Path(env['ANKA_TC152_ACCEPTANCE_CONFIG']).read_text()))
    pins=json.loads((root/'docs/INTEGER_HEADER_PREDECESSORS.json').read_text())['predecessors']
    for path,expected in pins.items():
        if hashlib.sha256((root/path).read_bytes()).hexdigest()!=expected:
            raise ValueError('changed TC152 predecessor: '+path)
    sources={}
    for folder in ('src','userspace','config','scripts','theories'):
        for p in sorted((root/folder).rglob('*')):
            if p.is_file() and p.suffix in ('.rs','.c','.h','.conf','.json','.py','.sh','.aom','.kleis'):
                sources[str(p.relative_to(root))]=hashlib.sha256(p.read_bytes()).hexdigest()
    for name in ('Cargo.toml','Cargo.lock','build.rs'):
        if (root/name).is_file():sources[name]=hashlib.sha256((root/name).read_bytes()).hexdigest()
    evidence={'task':'TC152','selection':mode,'predecessors_verified':len(pins),'policies':policies,'source_sha256':sources,'checks':[],
              'selected_checks_passed':False,'guest_fixed_point_passed':False,'full_regression_passed':False,
              'guest_phase_timeout_secs':int(deadline['ANKA_DEBUG_TIMEOUT_SECS']),
              'policy_overrides':{k:v for k,v in sorted(env.items()) if k.startswith(('ANKA_PP_','ANKA_TH_','ANKA_REGEX_AUDIT_')) and k not in POLICIES}}
    if mode!='--native':
        evidence['future_build_input_timestamps_refreshed']=refresh_build_inputs(root,sources)
    report=directory/('result-'+mode[2:]+'.json')
    def save():report.write_text(json.dumps(evidence,indent=2)+'\n')
    save()
    for label,command,expected in work:
        log=directory/(label+'.log');log.unlink(missing_ok=True)
        print('TC152 '+label+': '+' '.join(command),flush=True)
        if command[0]=='cargo':
            args=[sys.executable,str(root/'scripts/run-anka-debug.py'),'--log',str(log),'--']+command
            result=subprocess.run(args,cwd=str(root),env=deadline if label=='guest' else env)
        else:
            result=run_mirrored(command,log=log,cwd=root,env=env,timeout=limits()['worker_timeout_seconds'])
        text=log.read_text(errors='replace') if log.exists() else ''
        valid=result.returncode==0 and bool(text)
        if label.startswith('test_'):
            valid=valid and re.search(r'^Ran [1-9][0-9]* tests? in [0-9.]+s$',text,re.M) is not None and re.search(r'^OK$',text,re.M) is not None
        if label=='test_anka110_integer_header_compiler':
            valid=valid and re.search(r'^Ran 7 tests in [0-9.]+s$',text,re.M) is not None and re.search(r'^OK$',text,re.M) is not None
        if expected=='FULL':
            summary=re.search(r'^test result: ok\. (\d+) passed; 0 failed; (\d+) ignored;',text,re.M)
            valid=valid and summary is not None and int(summary[1])>=2591 and int(summary[2])>=53
        elif expected:
            valid=valid and exact_pass(text,expected)
        if label=='guest':
            valid=valid and 'TC152 guest acceptance passed: complete-byte fixed point' in text
            evidence['guest_fixed_point_passed']=valid
        if label=='regression':evidence['full_regression_passed']=valid
        evidence['checks'].append({'name':label,'test':expected,'command':command,'exit':result.returncode,
                    'passed':bool(valid),'log':str(log.relative_to(root)),'sha256':hashlib.sha256(text.encode()).hexdigest()})
        save()
        if not valid:
            print(text[-5000:],file=sys.stderr);return 1
        print(text[-1000:],flush=True)
    evidence['selected_checks_passed']=True;save()
    print('Selected TC152 checks passed:',mode,report)
    if mode=='--native':print('Native evidence only. No Rust build, exact guest fixed point, or guest execution claimed.')
    return 0

def main():
    p=argparse.ArgumentParser(description=__doc__)
    args=sys.argv[1:]
    if len(args)>1 or (args and args[0] not in MODES):p.error('select one of '+', '.join(MODES))
    try:return run(args[0] if args else '--native')
    except (OSError,ValueError) as e:print('TC152 configuration refused: '+str(e),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
