#!/usr/bin/env python3
"""FM150 native/focused/guest/full acceptance; Rust modes are laptop-only."""
from __future__ import annotations
import hashlib,json,os,re,sys
from pathlib import Path
from anka_static_storage_regressions import exact_pass
from anka_stdio_runtime import refresh_build_inputs
from anka_terminal_runtime import run_mirrored
from anka_unions_locale_runtime import guest_environment
from anka_regex_audit import limits
from subprocess import run
ROOT=Path(__file__).resolve().parents[1]
MOD='anka64::os::guest_directories::tests::'
REBUILD='anka64::userspace_rebuild::file_metadata_tests::'
FOCUSED=tuple(MOD+n for n in (
    'fm150_path_missing_denial_and_unknown_time',
    'fm150_pinned_exact_version_guarded_save_and_type',
    'fm150_rejects_short_or_typed_output_and_write_only_handle',
    'fm150_resource_work_exhaustion_has_no_disclosure',
    'fm150_clock_binding_exact_field_and_view',
))+(REBUILD+'fm150_storage_preflight',)
GUEST=REBUILD+'fm150_guest_fixed_point_and_both_compilers'
POLICIES={
 'ANKA_COMPILER_RUN_CONFIG':'compiler-run.conf',
 'ANKA_STRUCTURES_CONFIG':'structures.conf',
 'ANKA_PREPROCESSING_CONFIG':'preprocessing.conf',
 'ANKA_APPLICATION_RUN_CONFIG':'application-run.conf',
 'ANKA_COMPILER_MEMORY_CONFIG':'compiler-memory.conf',
 'ANKA_LINKER_MEMORY_CONFIG':'linker-memory.conf',
 'ANKA_COMPILER_SERVICE_MEMORY_CONFIG':'compiler-service-memory.conf',
 'ANKA_COMPILER_STORAGE_CONFIG':'compiler-storage-large.conf',
 'ANKA_NANO_ADAPTERS_CONFIG':'nano-adapters.conf',
 'ANKA_FM150_ACCEPTANCE_CONFIG':'file-metadata-acceptance.json',
}
MODES=('--native','--focused-only','--guest-only','--full-regression')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def phases(mode):
    if mode not in MODES:raise ValueError('select exactly one FM150 mode')
    if mode=='--native':
        return [('native',[sys.executable,'scripts/test_anka110_file_metadata_compiler.py'],None)]
    steps=[('build',['cargo','test','--release','--lib','--no-run'],None)]
    if mode=='--focused-only':
        steps += [('focused-'+str(i+1),['cargo','test','--release','--lib',name,'--','--exact','--nocapture','--test-threads=1'],name) for i,name in enumerate(FOCUSED)]
    elif mode=='--guest-only':
        steps.append(('guest',['cargo','test','--release','--lib',GUEST,'--','--exact','--ignored','--nocapture','--test-threads=1'],GUEST))
    else:
        steps.append(('regression',['cargo','test','--release','--lib','--','--nocapture','--test-threads=1'],'FULL'))
    return steps
def main(mode):
    env=dict(os.environ)
    for k,v in POLICIES.items():env.setdefault(k,str(ROOT/'config'/v))
    env.setdefault('CARGO_TARGET_DIR',str(ROOT/'target/file-metadata-build'))
    guest=guest_environment(env,json.loads(Path(env['ANKA_FM150_ACCEPTANCE_CONFIG']).read_text()))
    pins=json.loads((ROOT/'docs/FILE_METADATA_PREDECESSORS.json').read_text())['predecessors']
    for file,digest in pins.items():
        if sha(ROOT/file)!=digest:raise ValueError('changed FM150 predecessor: '+file)
    sources={}
    for folder in ('src','userspace','config','scripts','theories'):
        for file in sorted((ROOT/folder).rglob('*')):
            if file.is_file() and file.suffix in ('.rs','.c','.h','.conf','.json','.py','.sh','.aom','.kleis'):
                sources[str(file.relative_to(ROOT))]=sha(file)
    for file in ('Cargo.toml','Cargo.lock','build.rs'):
        if (ROOT/file).is_file():sources[file]=sha(ROOT/file)
    directory=ROOT/'target/file-metadata-acceptance';directory.mkdir(parents=True,exist_ok=True)
    report=directory/('result-'+mode[2:]+'.json')
    evidence={'task':'FM150','selection':mode,'predecessor_pins':len(pins),'source_sha256':sources,
        'policies':{k:{'path':env[k],'sha256':sha(Path(env[k]))} for k in POLICIES},
        'checks':[],'selected_checks_passed':False,'guest_fixed_point_passed':False,'full_regression_passed':False}
    def save():report.write_text(json.dumps(evidence,indent=2)+'\n')
    if mode!='--native':
        evidence['future_build_input_timestamps_refreshed']=refresh_build_inputs(ROOT,sources)
    save()
    for label,cmd,expected in phases(mode):
        log=directory/(label+'.log');log.unlink(missing_ok=True)
        print('FM150 '+label+': '+' '.join(cmd),flush=True)
        if cmd[0]=='cargo':
            # Existing watchdog, configurable deadlines, mirrored stdout.
            proc=run([sys.executable,str(ROOT/'scripts/run-anka-debug.py'),'--log',str(log),'--']+cmd,
                     cwd=ROOT,env=guest if label=='guest' else env)
        else:
            proc=run_mirrored(cmd,log=log,cwd=ROOT,env=env,timeout=limits()['worker_timeout_seconds'])
        data=log.read_text(errors='replace') if log.exists() else ''
        valid=proc.returncode==0 and bool(data)
        if label=='native':
            valid=valid and re.search(r'^Ran 3 tests in [0-9.]+s$',data,re.M) is not None and re.search(r'^OK$',data,re.M) is not None
        if expected=='FULL':
            summary=re.search(r'^test result: ok\. (\d+) passed; 0 failed; (\d+) ignored;',data,re.M)
            valid=valid and summary is not None and int(summary[1])>=2583+len(FOCUSED) and int(summary[2])>=51
            evidence['full_regression_passed']=bool(valid)
        elif expected:valid=valid and exact_pass(data,expected)
        if label=='guest':
            valid=valid and re.search(r'FM150 exact fixed point: AOM=770520 image=500208 bytes',data) is not None and 'FM150 guest acceptance passed: exact complete fixed point, Stage-3=42, ABI-2=42, fresh file-backed launches' in data
            evidence['guest_fixed_point_passed']=bool(valid)
        evidence['checks'].append({'phase':label,'command':cmd,'exit':proc.returncode,'passed':bool(valid),'log_sha256':sha(log) if log.exists() else None})
        save()
        if not valid:raise SystemExit('FM150 refused incomplete/failed '+label+'; see '+str(log))
    evidence['selected_checks_passed']=True;save()
    print('Selected FM150 runtime checks passed: '+mode+' '+str(report),flush=True)
if __name__=='__main__':
    if len(sys.argv)>2 or (len(sys.argv)==2 and sys.argv[1] not in MODES):raise SystemExit('select '+', '.join(MODES))
    main(sys.argv[1] if len(sys.argv)==2 else '--native')
