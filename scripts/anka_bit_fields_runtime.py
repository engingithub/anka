#!/usr/bin/env python3
"""TC156 acceptance: native diagnostics, laptop-only Rust and exact guest witness."""
from __future__ import annotations
import argparse,hashlib,json,os,re,subprocess,sys
from pathlib import Path
from anka_static_storage_regressions import exact_pass
from anka_stdio_runtime import refresh_build_inputs
from anka_unions_locale_runtime import guest_environment
from anka_terminal_runtime import run_mirrored
from anka_regex_audit import limits
ROOT=Path(__file__).resolve().parents[1]
MOD='anka64::userspace_rebuild::bit_fields_tests::'
FOCUSED=MOD+'tc156_storage_preflight'
GUEST=MOD+'tc156_guest_fixed_point_and_both_compilers'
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
 'ANKA_TC156_ACCEPTANCE_CONFIG':'bit-fields-acceptance.json',
}
NATIVE=('test_anka110_bit_fields.py','test_anka110_bit_fields_compiler.py',
        'test_anka110_structures_compiler.py','test_anka110_unions_locale_compiler.py',
        'test_anka110_byte_access_compiler.py','test_anka110_checked_integer_compiler.py',
        'test_anka110_static_storage.py','test_anka110_bootstrap_tables.py')
CORE='anka64::core::tests::structures::'
PROTECTION=(CORE+'tc156_masked_access_and_copy_preserve_initialization_and_padding',
            CORE+'tc156_denials_preserve_tags_payload_and_checked_arithmetic',
            CORE+'tc135_late_leaf_denial_preserves_entire_destination_and_tags',
            CORE+'tc135_confidentiality_zero_fill_does_not_initialize_automatic_members',
            CORE+'tc135_shape_rejects_malformed_partial_and_overlapping_pointer_leaves',
            'anka64::core::tests::unions::tc142_union_byte_overwrite_destroys_null_marker_and_copy_denial_is_atomic',
            'anka64::compiler_adapter::interfaces::tests::tc156_bit_field_metadata_version_geometry_and_exact_compatibility',
            'anka64::calls::tests::tc144_call_contract_mutations_and_limits_fail_closed')
MODES=('--native','--rust','--focused-only','--guest-only','--full-regression')

def selection(mode):
    if mode not in MODES:raise ValueError('select exactly one TC156 mode')
    work=[]
    if mode in ('--native','--rust'):
        work.extend((name[:-3],[sys.executable,'scripts/'+name],None) for name in NATIVE)
    if mode=='--native':return work
    if mode=='--guest-only':
        # Cheap exact-fixture PP136/producer/link preflight before Cargo or
        # the expensive protected fixed-point/application sequence.
        name=NATIVE[1]
        work.append((name[:-3],[sys.executable,'scripts/'+name],None))
    work.append(('build',['cargo','test','--release','--lib','--no-run'],None))
    for i,test in enumerate((FOCUSED,)+PROTECTION):
        work.append((f'focused-{i}',['cargo','test','--release','--lib',test,'--','--exact','--nocapture','--test-threads=1'],test))
    if mode in ('--rust','--guest-only'):
        work.append(('guest',['cargo','test','--release','--lib',GUEST,'--','--exact','--ignored','--nocapture','--test-threads=1'],GUEST))
    elif mode=='--full-regression':
        work.append(('regression',['cargo','test','--release','--lib','--','--nocapture','--test-threads=1'],'FULL'))
    return work

def run(mode,root=ROOT,environment=None):
    work=selection(mode)
    env=dict(os.environ if environment is None else environment)
    for key,name in POLICIES.items():env.setdefault(key,str(root/'config'/name))
    env.setdefault('CARGO_TARGET_DIR',str(root/'target/integer-header-build'))
    directory=root/'target/bit-fields-acceptance';directory.mkdir(parents=True,exist_ok=True)
    policies={key:{'path':env[key],'sha256':hashlib.sha256(Path(env[key]).read_bytes()).hexdigest()} for key in POLICIES}
    deadline=guest_environment(env,json.loads(Path(env['ANKA_TC156_ACCEPTANCE_CONFIG']).read_text()))
    formal=json.loads((root/'docs/BIT_FIELDS_PREDECESSORS.json').read_text())
    pins={**formal['predecessors'],**formal['immutable_evidence_sha256']}
    for path,expected in pins.items():
        if hashlib.sha256((root/path).read_bytes()).hexdigest()!=expected:
            raise ValueError('changed TC156 predecessor: '+path)
    # Historical TC156 source observations remain immutable; runtime refinements
    # are authorized by the separate exact source ledger.
    refinement=json.loads((root/'docs/BIT_FIELDS_RUNTIME_SOURCE_PINS.json').read_text())
    formal_path=root/'docs/BIT_FIELDS_PREDECESSORS.json'
    if hashlib.sha256(formal_path.read_bytes()).hexdigest()!=refinement['formal_manifest_sha256']:
        raise ValueError('changed TC156 formal manifest')
    observed=json.loads(formal_path.read_text())['historical_source_observations_sha256']
    for path,change in refinement['refinements'].items():
        if observed.get(path)!=change['formal_sha256']:raise ValueError('changed TC156 historical pin: '+path)
        observed[path]=change['runtime_sha256']
    observed.update(refinement['new_runtime_sources_sha256'])
    for path,expected in observed.items():
        if hashlib.sha256((root/path).read_bytes()).hexdigest()!=expected:
            raise ValueError('changed TC156 runtime source: '+path)
    sources={}
    for folder in ('src','userspace','config','scripts','theories'):
        for p in sorted((root/folder).rglob('*')):
            if p.is_file() and p.suffix in ('.rs','.c','.h','.conf','.json','.py','.sh','.aom','.kleis'):
                sources[str(p.relative_to(root))]=hashlib.sha256(p.read_bytes()).hexdigest()
    for name in ('Cargo.toml','Cargo.lock','build.rs'):
        if (root/name).is_file():sources[name]=hashlib.sha256((root/name).read_bytes()).hexdigest()
    evidence={'task':'TC156','selection':mode,'predecessors_verified':len(pins),'policies':policies,'source_sha256':sources,'checks':[],
              'selected_checks_passed':False,'guest_fixed_point_passed':False,'full_regression_passed':False,'bit_fields_guest_ready':False,
              'guest_phase_timeout_secs':int(deadline['ANKA_DEBUG_TIMEOUT_SECS']),
              'policy_overrides':{k:v for k,v in sorted(env.items()) if k.startswith(('ANKA_PP_','ANKA_TH_','ANKA_REGEX_AUDIT_')) and k not in POLICIES}}
    if mode!='--native':
        evidence['future_build_input_timestamps_refreshed']=refresh_build_inputs(root,sources)
    report=directory/('result-'+mode[2:]+'.json')
    def save():report.write_text(json.dumps(evidence,indent=2)+'\n')
    save()
    for label,command,expected in work:
        log=directory/(label+'.log');log.unlink(missing_ok=True)
        print('TC156 '+label+': '+' '.join(command),flush=True)
        if command[0]=='cargo':
            args=[sys.executable,str(root/'scripts/run-anka-debug.py'),'--log',str(log),'--']+command
            result=subprocess.run(args,cwd=str(root),env=deadline if label=='guest' else env)
        else:
            result=run_mirrored(command,log=log,cwd=root,env=env,timeout=limits()['worker_timeout_seconds'])
        text=log.read_text(errors='replace') if log.exists() else ''
        valid=result.returncode==0 and bool(text)
        if label.startswith('test_'):
            valid=valid and re.search(r'^Ran [1-9][0-9]* tests? in [0-9.]+s$',text,re.M) is not None and re.search(r'^OK$',text,re.M) is not None
        if label=='test_anka110_bit_fields_compiler':
            valid=valid and re.search(r'^Ran 9 tests in [0-9.]+s$',text,re.M) is not None and re.search(r'^OK$',text,re.M) is not None
        if expected=='FULL':
            summary=re.search(r'^test result: ok\. (\d+) passed; 0 failed; (\d+) ignored;',text,re.M)
            valid=valid and summary is not None and int(summary[1])>=2595 and int(summary[2])>=55
        elif expected:
            valid=valid and exact_pass(text,expected)
        if label=='guest':
            valid=valid and 'TC156 guest acceptance passed: complete-byte fixed point' in text
            evidence['guest_fixed_point_passed']=valid
            evidence['bit_fields_guest_ready']=valid
        if label=='regression':evidence['full_regression_passed']=valid
        evidence['checks'].append({'name':label,'test':expected,'command':command,'exit':result.returncode,
                    'passed':bool(valid),'log':str(log.relative_to(root)),'sha256':hashlib.sha256(text.encode()).hexdigest()})
        save()
        if not valid:
            print(text[-5000:],file=sys.stderr);return 1
        print(text[-1000:],flush=True)
    evidence['selected_checks_passed']=True;save()
    print('Selected TC156 checks passed:',mode,report)
    if mode=='--native':print('Native evidence only. No Rust build, exact guest fixed point, or guest execution claimed.')
    print('Formal Kleis proof, native diagnostics, guest acceptance and full regression are distinct selections.')
    return 0

def main():
    p=argparse.ArgumentParser(description=__doc__)
    args=sys.argv[1:]
    if len(args)>1 or (args and args[0] not in MODES):p.error('select one of '+', '.join(MODES))
    try:return run(args[0] if args else '--native')
    except (OSError,ValueError) as e:print('TC156 configuration refused: '+str(e),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
