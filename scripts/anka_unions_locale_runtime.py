#!/usr/bin/env python3
"""TC142 acceptance selections. Rust execution belongs on the developer machine."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from anka_static_storage_regressions import exact_pass
ROOT=Path(__file__).resolve().parents[1]
MOD='anka64::userspace_rebuild::unions_locale_tests::'
SEED_CHECK='anka64::dev_compiler::seed_source_tests::tc142_active_seed_arithmetic_and_exact_ccb_bootstrap'
PROGRESS_CHECK='anka64::os::compiler_retry::jobs::tests::tc142_job_diagnostics_follow_current_attempt_without_advancing_work'
ORDER_CHECK=MOD+'tc142_library_build_order_preserves_link_inputs'
OVERSIZED='anka64::os::compiler_retry::publication::tests::oversized_tests::'
REGRESSION_CHECKS=tuple(OVERSIZED+name for name in (
 'tc142_oversized_capture_global_boundary_preserves_owner_and_refunds_stage',
 'c26_oversized_capture_does_not_admit_linked_image_role',
 'c26_oversized_capture_quota_denial_preserves_previous_publication',
 'c26_oversized_capture_still_validates_last_symbol_and_refunds_stage',
 'c26_oversized_closed_capture_excludes_unused_arena_tail',
 'c26_oversized_publication_exact_bytes_independent_capacities_and_read_only',
))
FOCUSED=(
 MOD+'tc142_locale_storage_preflight',
 PROGRESS_CHECK,ORDER_CHECK,
 *REGRESSION_CHECKS,
 'anka64::os::compiler_retry::capture::tests::tc142_capture_preflight_accepts_current_union_wire_and_rejects_old_static_wire',
 'anka64::core::tests::unions::tc142_union_zero_scalar_never_forges_typed_null',
 'anka64::core::tests::unions::tc142_union_byte_overwrite_destroys_null_marker_and_copy_denial_is_atomic',
 'anka64::core::tests::unions::tc142_union_resource_refusal_never_changes_bytes',
 'anka64::os::locales::tests::tc142_locale_policy_is_explicit_validated_and_publication_bound',
 'anka64::os::locales::tests::tc142_locale_handles_are_owned_immutable_consumed_and_bounded',
 'anka64::os::locales::tests::tc142_locale_query_is_readonly_revoked_and_failed_update_preserves_selection',
 'anka64::compiler_adapter::protected_modules::tests::unions_locale_execution_tests::tc142_native_fixture_modules_pass_protected_admission',
 'anka64::compiler_adapter::protected_modules::tests::unions_locale_execution_tests::tc142_native_emitted_unions_locales_execute_in_fresh_protected_instances',
 'anka64::compiler_adapter::protected_modules::tests::static_storage_execution_tests::tc140_entry_all_native_emitted_cases_execute_before_fixed_point',
)
NATIVE=(
 'test_anka110_bootstrap_comparisons.py','test_anka110_bootstrap_tables.py',
 'test_anka110_bootstrap_source.py',
 'test_anka110_unions_locale.py', 'test_anka110_unions_locale_compiler.py',
 'test_anka110_unions_locale_library.py', 'test_anka110_unions_locale_runtime.py',
 'test_anka110_static_storage.py', 'test_anka110_structures_compiler.py',
 'test_anka110_compiler_foundations.py', 'test_anka110_target_configuration.py',
 'test_anka110_target_headers_runtime.py', 'test_anka110_nano_target.py',
 'test_anka110_regex_audit.py',
)
POLICIES={
 'ANKA_LOCALE_CONFIG':'locale.conf','ANKA_STRUCTURES_CONFIG':'structures.conf',
 'ANKA_PREPROCESSING_CONFIG':'preprocessing.conf','ANKA_COMPILER_RUN_CONFIG':'compiler-run.conf',
 'ANKA_APPLICATION_RUN_CONFIG':'application-run.conf','ANKA_LINKER_MEMORY_CONFIG':'linker-memory.conf',
 'ANKA_COMPILER_SERVICE_MEMORY_CONFIG':'compiler-service-memory.conf',
 'ANKA_COMPILER_STORAGE_CONFIG':'compiler-storage-large.conf',
 'ANKA_TC142_ACCEPTANCE_CONFIG':'unions-locale-acceptance.json',
}
MODES=('--native','--rust','--focused-only','--guest-only','--stage3-only','--abi2-only','--regression-fixes-only','--full-regression')
def selection(mode):
    if mode not in MODES:raise ValueError('unknown TC142 selection '+mode)
    work=[]
    if mode in ('--native','--rust'):
        work.extend(('native-'+p[:-3],[sys.executable,'scripts/'+p],None) for p in NATIVE)
        work.append(('fixture-check',[sys.executable,'scripts/generate-anka110-unions-locale-execution.py','--check'],None))
        work.append(('compiler-preflight',[sys.executable,'scripts/preflight-anka110-static-storage.py','--output','target/unions-locale-acceptance/preflight.json'],None))
    if mode=='--native':return work
    work.append(('build',['cargo','test','--release','--lib','--no-run'],None))
    if mode not in ('--full-regression','--regression-fixes-only'):
        work.append(('seed-bootstrap',['cargo','test','--release','--lib',SEED_CHECK,'--','--exact','--nocapture','--test-threads=1'],SEED_CHECK))
    if mode in ('--rust','--focused-only'):names=FOCUSED
    elif mode in ('--full-regression','--regression-fixes-only'):names=REGRESSION_CHECKS
    else:names=(FOCUSED[0],PROGRESS_CHECK,ORDER_CHECK)+REGRESSION_CHECKS
    for i,name in enumerate(names):work.append(('focused-%02d'%(i+1),['cargo','test','--release','--lib',name,'--','--exact','--nocapture','--test-threads=1'],name))
    guest={'--rust':'tc142_guest_compilers_unions_locales','--guest-only':'tc142_guest_compilers_unions_locales',
           '--stage3-only':'tc142_stage3_unions_locales','--abi2-only':'tc142_abi2_unions_locales'}.get(mode)
    if guest:work.append(('guest', ['cargo','test','--release','--lib',MOD+guest,'--','--exact','--ignored','--nocapture','--test-threads=1'],MOD+guest))
    if mode=='--full-regression':work.append(('regressions',['cargo','test','--release','--lib','--','--nocapture','--test-threads=1'],'FULL'))
    return work

def selected_environment(root,env):
    out=dict(env)
    for key,name in POLICIES.items():out.setdefault(key,str(root/'config'/name))
    out.setdefault('CARGO_TARGET_DIR',str(root/'target/unions-locale-build'))
    return out

def guest_environment(env,policy):
    if (not isinstance(policy,dict) or set(policy)!={'version','guest_phase_timeout_secs'}
        or type(policy['version']) is not int or policy['version']!=1):
        raise ValueError('TC142 acceptance policy requires version 1 and guest_phase_timeout_secs')
    seconds=policy['guest_phase_timeout_secs']
    if type(seconds) is not int or not 0<seconds<=(1<<64)-1:
        raise ValueError('guest_phase_timeout_secs must be a positive 64-bit integer')
    out=dict(env)
    # This is a wall-clock allowance for the selected guest build, not guest
    # instruction fuel. Keep explicit operator overrides, including zero.
    out.setdefault('ANKA_DEBUG_TIMEOUT_SECS',str(seconds))
    value=out['ANKA_DEBUG_TIMEOUT_SECS']
    if re.fullmatch(r'[0-9]+',value) is None or int(value)>(1<<64)-1:
        raise ValueError('ANKA_DEBUG_TIMEOUT_SECS must be a nonnegative 64-bit integer')
    return out

def run(mode,root=ROOT,runner=subprocess.run,environment=None):
    work=selection(mode);env=selected_environment(root,os.environ if environment is None else environment)
    directory=root/'target/unions-locale-acceptance';directory.mkdir(parents=True,exist_ok=True)
    policies={}
    for key in POLICIES:
        value=env[key]
        if not value:raise ValueError(key+' must name a policy file')
        data=Path(value).read_bytes();policies[key]={'path':value,'sha256':hashlib.sha256(data).hexdigest()}
    guest_env=guest_environment(env,json.loads(Path(env['ANKA_TC142_ACCEPTANCE_CONFIG']).read_text()))
    sources={}
    for folder,patterns in (('src',('*.rs',)),('userspace',('*.c','*.h')),('config',('*.conf','*.json'))):
        for pattern in patterns:
            for path in sorted((root/folder).rglob(pattern)):sources[str(path.relative_to(root))]=hashlib.sha256(path.read_bytes()).hexdigest()
    evidence={'task':'TC142','selection':mode,'policies':policies,'source_sha256':sources,'checks':[],'accepted':False,
              'guest_phase_timeout_secs':int(guest_env['ANKA_DEBUG_TIMEOUT_SECS']),
              'guest_phase_timeout_source':'environment' if 'ANKA_DEBUG_TIMEOUT_SECS' in env else 'ANKA_TC142_ACCEPTANCE_CONFIG'}
    report=directory/('result-'+mode[2:]+'.json');report.write_text(json.dumps(evidence,indent=2)+'\n')
    for label,command,expected in work:
        log=directory/(label+'.log')
        if log.exists():log.unlink()
        print('TC142 '+label+': '+' '.join(command),flush=True)
        if command[0]=='cargo':
            invocation=[sys.executable,str(root/'scripts/run-anka-debug.py'),'--log',str(log),'--']+command
            step_env=guest_env if label=='guest' else env
            if label=='guest':print('TC142 guest phase deadline: '+step_env['ANKA_DEBUG_TIMEOUT_SECS']+'s',flush=True)
            result=runner(invocation,cwd=str(root),env=step_env)
        else:
            with log.open('w') as output:result=runner(command,cwd=str(root),env=env,stdout=output,stderr=subprocess.STDOUT)
        text=log.read_text(errors='replace') if log.exists() else ''
        valid=result.returncode==0 and bool(text)
        if expected=='FULL':valid=valid and re.search(r'^test result: ok\. [1-9][0-9]* passed; 0 failed;',text,re.M) is not None
        elif expected:valid=valid and exact_pass(text,expected)
        evidence['checks'].append({'name':label,'test':expected,'command':command,'exit':result.returncode,'passed':valid,
                                   'log':str(log.relative_to(root)),'sha256':hashlib.sha256(text.encode()).hexdigest()})
        report.write_text(json.dumps(evidence,indent=2)+'\n')
        if not valid:
            print(text[-6000:],file=sys.stderr);print('TC142 failed '+label+'; stopped before later stages. '+str(log),file=sys.stderr)
            return result.returncode if result.returncode else 1
        print(text[-800:],flush=True)
    evidence['accepted']=True;report.write_text(json.dumps(evidence,indent=2)+'\n')
    print('Selected TC142 checks completed ('+mode+'). Retain logs and '+str(report)+' with this source revision.')
    if mode=='--native':print('Native compiler/linker checks only; Rust, protected execution and guest compiler acceptance remain pending.')
    return 0

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('mode',nargs='?',default='--native',choices=MODES)
    # The selection is itself an option, kept compatible with other Anka runners.
    args=sys.argv[1:]
    if len(args)>1 or (args and args[0] not in MODES):p.error('select exactly one of '+', '.join(MODES))
    try:return run(args[0] if args else '--native')
    except (OSError,ValueError) as e:print('TC142 configuration refused: '+str(e),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
