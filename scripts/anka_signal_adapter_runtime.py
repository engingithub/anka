#!/usr/bin/env python3
"""SA148 acceptance: native diagnostics, laptop-only Rust and exact guest witness."""
from __future__ import annotations
import argparse,hashlib,json,os,re,subprocess,sys
from pathlib import Path
from anka_static_storage_regressions import exact_pass
from anka_stdio_runtime import refresh_build_inputs
from anka_unions_locale_runtime import guest_environment
from anka_regex_audit import limits
ROOT=Path(__file__).resolve().parents[1]
MOD='anka64::userspace_rebuild::signal_adapter_tests::'
FOCUSED=MOD+'sa148_storage_preflight'
GUEST=MOD+'sa148_guest_fixed_point_and_both_compilers'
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
 'ANKA_SA148_ACCEPTANCE_CONFIG':'signal-adapter-acceptance.json',
}
NATIVE=('test_anka110_signal_adapter_runtime.py','test_anka110_bootstrap_source.py')
MODES=('--native','--guest','--guest-only','--full-regression')

def selection(mode):
    if mode not in MODES:raise ValueError('select exactly one SA148 mode')
    work=[]
    if mode in ('--native','--guest'):
        work.extend((name[:-3],[sys.executable,'scripts/'+name],None) for name in NATIVE)
    if mode=='--native':return work
    work.append(('build',['cargo','test','--release','--lib','--no-run'],None))
    work.append(('focused',['cargo','test','--release','--lib',FOCUSED,'--','--exact','--nocapture','--test-threads=1'],FOCUSED))
    if mode in ('--guest','--guest-only'):
        work.append(('guest',['cargo','test','--release','--lib',GUEST,'--','--exact','--ignored','--nocapture','--test-threads=1'],GUEST))
    else:
        work.append(('regression',['cargo','test','--release','--lib','--','--nocapture','--test-threads=1'],'FULL'))
    return work

def run(mode,root=ROOT,environment=None,runner=subprocess.run):
    work=selection(mode)
    env=dict(os.environ if environment is None else environment)
    for key,name in POLICIES.items():env.setdefault(key,str(root/'config'/name))
    env.setdefault('CARGO_TARGET_DIR',str(root/'target/signal-adapter-build'))
    directory=root/'target/signal-adapter-acceptance';directory.mkdir(parents=True,exist_ok=True)
    policies={key:{'path':env[key],'sha256':hashlib.sha256(Path(env[key]).read_bytes()).hexdigest()} for key in POLICIES}
    deadline=guest_environment(env,json.loads(Path(env['ANKA_SA148_ACCEPTANCE_CONFIG']).read_text()))
    sources={}
    for folder in ('src','userspace','config','scripts','theories'):
        for p in sorted((root/folder).rglob('*')):
            if p.is_file() and p.suffix in ('.rs','.c','.h','.conf','.json','.py','.sh','.aom','.kleis'):
                sources[str(p.relative_to(root))]=hashlib.sha256(p.read_bytes()).hexdigest()
    for name in ('Cargo.toml','Cargo.lock','build.rs'):
        if (root/name).is_file():sources[name]=hashlib.sha256((root/name).read_bytes()).hexdigest()
    evidence={'task':'SA148','selection':mode,'policies':policies,'source_sha256':sources,'checks':[],
              'selected_checks_passed':False,'guest_fixed_point_passed':False,'full_regression_passed':False,
              'guest_phase_timeout_secs':int(deadline['ANKA_DEBUG_TIMEOUT_SECS'])}
    if mode!='--native':
        evidence['future_build_input_timestamps_refreshed']=refresh_build_inputs(root,sources)
    report=directory/('result-'+mode[2:]+'.json')
    def save():report.write_text(json.dumps(evidence,indent=2)+'\n')
    save()
    for label,command,expected in work:
        log=directory/(label+'.log');log.unlink(missing_ok=True)
        print('SA148 '+label+': '+' '.join(command),flush=True)
        if command[0]=='cargo':
            args=[sys.executable,str(root/'scripts/run-anka-debug.py'),'--log',str(log),'--']+command
            result=runner(args,cwd=str(root),env=deadline if label=='guest' else env)
        else:
            with log.open('w') as output:
                result=runner(command,cwd=str(root),env=env,stdout=output,stderr=subprocess.STDOUT,timeout=limits()['worker_timeout_seconds'])
        text=log.read_text(errors='replace') if log.exists() else ''
        valid=result.returncode==0 and bool(text)
        if expected=='FULL':
            valid=valid and re.search(r'^test result: ok\. [1-9][0-9]* passed; 0 failed;',text,re.M) is not None
        elif expected:
            valid=valid and exact_pass(text,expected)
        if label=='guest':
            valid=valid and 'SA148 guest acceptance passed: exact complete fixed point' in text
            evidence['guest_fixed_point_passed']=valid
        if label=='regression':evidence['full_regression_passed']=valid
        evidence['checks'].append({'name':label,'test':expected,'command':command,'exit':result.returncode,
                    'passed':bool(valid),'log':str(log.relative_to(root)),'sha256':hashlib.sha256(text.encode()).hexdigest()})
        save()
        if not valid:
            print(text[-5000:],file=sys.stderr);return 1
        print(text[-1000:],flush=True)
    evidence['selected_checks_passed']=True;save()
    print('Selected SA148 checks passed:',mode,report)
    if mode=='--native':print('Native evidence only. No Rust build, exact guest fixed point, or guest execution claimed.')
    return 0

def main():
    p=argparse.ArgumentParser(description=__doc__)
    args=sys.argv[1:]
    if len(args)>1 or (args and args[0] not in MODES):p.error('select one of '+', '.join(MODES))
    try:return run(args[0] if args else '--native')
    except (OSError,ValueError,subprocess.TimeoutExpired) as e:print('SA148 configuration refused: '+str(e),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
