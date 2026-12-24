#!/usr/bin/env python3
"""TC154 acceptance: native diagnostics, laptop-only Rust and exact guest witness."""
from __future__ import annotations
import argparse,hashlib,json,os,re,subprocess,sys
from pathlib import Path
from anka_static_storage_regressions import exact_pass
from anka_stdio_runtime import refresh_build_inputs
from anka_unions_locale_runtime import guest_environment
from anka_terminal_runtime import run_mirrored
from anka_regex_audit import limits
ROOT=Path(__file__).resolve().parents[1]
MOD='anka64::userspace_rebuild::uchar_tests::'
FOCUSED=MOD+'tc154_storage_preflight'
GUEST=MOD+'tc154_guest_fixed_point_and_both_compilers'
CONTINUATION=MOD+'tc154_guest_abi2_continuation'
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
 'ANKA_TC154_ACCEPTANCE_CONFIG':'uchar-acceptance.json',
}
NATIVE=('test_anka110_uchar.py','test_anka110_uchar_compiler.py','test_anka110_uchar_library.py',
        'test_anka110_unions_locale_library.py','test_anka110_target_configuration.py',
        'test_anka110_nano_target.py','test_anka110_regex_audit.py','test_anka110_nls_compiler.py','test_anka110_uchar_storage_repair.py')
MODES=('--native','--rust','--focused-only','--guest-only','--abi2-continuation','--full-regression')

CONTINUATION_CASES={'C32 conversion probe':'Exited(42)', 'readonly-state':'ProtectionFault',
                    'one-past-input':'ProtectionFault', 'overlap-encode':'ProtectionFault',
                    'short-state':'ProtectionFault'}

def continuation_evidence(text):
    if 'TC154 ABI-2 continuation passed: complete-byte fixed point' not in text:
        return False
    if not re.search(r'^TC154 exact fixed point: AOM=[1-9][0-9]* image=[1-9][0-9]* bytes$',text,re.M):
        return False
    results=re.findall(r'^TC154 ABI-2 (.*): (Exited\(42\)|ProtectionFault)$',text,re.M)
    if len(results)!=len(CONTINUATION_CASES) or dict(results)!=CONTINUATION_CASES:
        return False
    refunds=re.findall(r'^TC154 ABI-2 (.*): link reclaimed ([1-9][0-9]*) retained bytes$',text,re.M)
    return len(refunds)==len(CONTINUATION_CASES) and set(n for n,_ in refunds)==set(CONTINUATION_CASES)

def verify_partial_prefix(root,sources):
    """Preserve the supplied earlier evidence; only the two test harness files changed."""
    prior=json.loads((root/'docs/UCHAR_LAPTOP_PARTIAL_VERIFICATION.json').read_text())
    for name,expected in [('UCHAR_LAPTOP_PARTIAL.log',prior['log_sha256']),
                          ('UCHAR_NATIVE_VERIFICATION.json',prior['original_native_verification_sha256'])]:
        if hashlib.sha256((root/'docs'/name).read_bytes()).hexdigest()!=expected:
            raise ValueError('changed TC154 partial evidence: '+name)
    old=json.loads((root/'docs/UCHAR_NATIVE_VERIFICATION.json').read_text())['source_sha256']
    exceptions={'src/anka64/userspace_rebuild/uchar_tests.rs',
                'src/anka64/os/compiler_retry/service/storage_checks.rs'}
    def relevant(p):
        return p not in exceptions and (p.startswith(('src/','userspace/','theories/','scripts/fixtures/'))
                                        or p in ('Cargo.toml','Cargo.lock','build.rs'))
    if {p:h for p,h in old.items() if relevant(p)}!={p:h for p,h in sources.items() if relevant(p)}:
        raise ValueError('TC154 prior production/witness sources changed; use --guest-only instead')
    return {'log_sha256':prior['log_sha256'],'prefix_completed':prior['completed'],
            'pending_abi2':prior['pending_abi2'],'unchanged_prior_source_count':sum(relevant(p) for p in old)}

def selection(mode):
    if mode not in MODES:raise ValueError('select exactly one TC154 mode')
    work=[]
    if mode in ('--native','--rust'):
        work.extend((name[:-3],[sys.executable,'scripts/'+name],None) for name in NATIVE)
    if mode=='--native':return work
    work.append(('build',['cargo','test','--release','--lib','--no-run'],None))
    work.append(('focused',['cargo','test','--release','--lib',FOCUSED,'--','--exact','--nocapture','--test-threads=1'],FOCUSED))
    if mode in ('--rust','--guest-only'):
        work.append(('guest',['cargo','test','--release','--lib',GUEST,'--','--exact','--ignored','--nocapture','--test-threads=1'],GUEST))
    elif mode=='--abi2-continuation':
        work.append(('abi2-continuation',['cargo','test','--release','--lib',CONTINUATION,'--','--exact','--ignored','--nocapture','--test-threads=1'],CONTINUATION))
    elif mode=='--full-regression':
        work.append(('regression',['cargo','test','--release','--lib','--','--nocapture','--test-threads=1'],'FULL'))
    return work

def run(mode,root=ROOT,environment=None):
    work=selection(mode)
    env=dict(os.environ if environment is None else environment)
    for key,name in POLICIES.items():env.setdefault(key,str(root/'config'/name))
    env.setdefault('CARGO_TARGET_DIR',str(root/'target/integer-header-build'))
    directory=root/'target/uchar-acceptance';directory.mkdir(parents=True,exist_ok=True)
    policies={key:{'path':env[key],'sha256':hashlib.sha256(Path(env[key]).read_bytes()).hexdigest()} for key in POLICIES}
    deadline=guest_environment(env,json.loads(Path(env['ANKA_TC154_ACCEPTANCE_CONFIG']).read_text()))
    formal_path=root/'docs/UCHAR_PREDECESSORS.json'
    formal=json.loads(formal_path.read_text())
    pins=formal['predecessors']
    for path,expected in pins.items():
        if hashlib.sha256((root/path).read_bytes()).hexdigest()!=expected:
            raise ValueError('changed TC154 predecessor: '+path)
    ledger=json.loads((root/'docs/UCHAR_RUNTIME_SOURCE_PINS.json').read_text())
    if hashlib.sha256(formal_path.read_bytes()).hexdigest()!=ledger['formal_manifest_sha256']:
        raise ValueError('changed TC154 formal manifest')
    observed=dict(formal['source_observations_sha256'])
    for path,change in ledger['refinements'].items():
        if observed.get(path)!=change['formal_sha256']:raise ValueError('changed TC154 historical pin: '+path)
        observed[path]=change['runtime_sha256']
    observed.update(ledger['new_runtime_sources_sha256'])
    for path,expected in observed.items():
        if hashlib.sha256((root/path).read_bytes()).hexdigest()!=expected:
            raise ValueError('changed TC154 runtime source: '+path)
    sources={}
    for folder in ('src','userspace','config','scripts','theories'):
        for p in sorted((root/folder).rglob('*')):
            if p.is_file() and p.suffix in ('.rs','.c','.h','.conf','.json','.py','.sh','.aom','.kleis'):
                sources[str(p.relative_to(root))]=hashlib.sha256(p.read_bytes()).hexdigest()
    for name in ('Cargo.toml','Cargo.lock','build.rs'):
        if (root/name).is_file():sources[name]=hashlib.sha256((root/name).read_bytes()).hexdigest()
    evidence={'task':'TC154','selection':mode,'predecessors_verified':len(pins),'runtime_source_pins_verified':len(observed),'policies':policies,'source_sha256':sources,'checks':[],
              'selected_checks_passed':False,'guest_fixed_point_passed':False,'abi2_continuation_passed':False,'full_regression_passed':False,'uchar_runtime_ready':False,'gnu_replacement_ready':False,
              'guest_phase_timeout_secs':int(deadline['ANKA_DEBUG_TIMEOUT_SECS']),
              'policy_overrides':{k:v for k,v in sorted(env.items()) if k.startswith(('ANKA_PP_','ANKA_TH_','ANKA_REGEX_AUDIT_')) and k not in POLICIES}}
    if mode=='--abi2-continuation':
        evidence['prior_partial_evidence']=verify_partial_prefix(root,sources)
    if mode!='--native':
        evidence['future_build_input_timestamps_refreshed']=refresh_build_inputs(root,sources)
    report=directory/('result-'+mode[2:]+'.json')
    def save():report.write_text(json.dumps(evidence,indent=2)+'\n')
    save()
    for label,command,expected in work:
        log=directory/(label+'.log');log.unlink(missing_ok=True)
        print('TC154 '+label+': '+' '.join(command),flush=True)
        if command[0]=='cargo':
            args=[sys.executable,str(root/'scripts/run-anka-debug.py'),'--log',str(log),'--']+command
            result=subprocess.run(args,cwd=str(root),env=deadline if label in ('guest','abi2-continuation') else env)
        else:
            result=run_mirrored(command,log=log,cwd=root,env=env,timeout=limits()['worker_timeout_seconds'])
        text=log.read_text(errors='replace') if log.exists() else ''
        valid=result.returncode==0 and bool(text)
        if label.startswith('test_'):
            valid=valid and re.search(r'^Ran [1-9][0-9]* tests? in [0-9.]+s$',text,re.M) is not None and re.search(r'^OK$',text,re.M) is not None
        if label=='test_anka110_uchar_compiler':
            valid=valid and re.search(r'^Ran 6 tests in [0-9.]+s$',text,re.M) is not None and re.search(r'^OK$',text,re.M) is not None
        if expected=='FULL':
            summary=re.search(r'^test result: ok\. (\d+) passed; 0 failed; (\d+) ignored;',text,re.M)
            valid=valid and summary is not None and int(summary[1])>=2595 and int(summary[2])>=55
        elif expected:
            valid=valid and exact_pass(text,expected)
        if label=='guest':
            valid=valid and 'TC154 guest acceptance passed: complete-byte fixed point' in text
            evidence['guest_fixed_point_passed']=valid
        if label=='abi2-continuation':
            valid=valid and continuation_evidence(text)
            evidence['abi2_continuation_passed']=bool(valid)
            evidence['guest_fixed_point_passed']=bool(valid)
        if label=='regression':evidence['full_regression_passed']=valid
        evidence['checks'].append({'name':label,'test':expected,'command':command,'exit':result.returncode,
                    'passed':bool(valid),'log':str(log.relative_to(root)),'sha256':hashlib.sha256(text.encode()).hexdigest()})
        save()
        if not valid:
            print(text[-5000:],file=sys.stderr);return 1
        print(text[-1000:],flush=True)
    evidence['selected_checks_passed']=True;
    evidence['uchar_runtime_ready']=evidence['guest_fixed_point_passed'] and mode!='--abi2-continuation';save()
    print('Selected TC154 checks passed:',mode,report)
    if mode=='--native':print('Native evidence only. No Rust build, exact guest fixed point, or guest execution claimed.')
    if mode=='--abi2-continuation':print('Continuation evidence only; earlier Stage-3 and ABI-2 prefix must be accounted separately.')
    print('Selected native C32 interface only; GNU replacement semantics and dependency builds not accepted.')
    return 0

def main():
    p=argparse.ArgumentParser(description=__doc__)
    args=sys.argv[1:]
    if len(args)>1 or (args and args[0] not in MODES):p.error('select one of '+', '.join(MODES))
    try:return run(args[0] if args else '--native')
    except (OSError,ValueError) as e:print('TC154 configuration refused: '+str(e),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
