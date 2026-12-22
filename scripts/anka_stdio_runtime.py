#!/usr/bin/env python3
"""TC145 build-first acceptance; exact guest fixed point remains mandatory."""
from __future__ import annotations
import argparse,hashlib,json,os,re,subprocess,sys,time
from pathlib import Path
from anka_static_storage_regressions import exact_pass
from anka_unions_locale_runtime import guest_environment
ROOT=Path(__file__).resolve().parents[1]
MOD='anka64::userspace_rebuild::stdio_tests::'
GUEST=MOD+'tc145_guest_fixed_point_and_both_compilers'
FOCUSED=(
 'anka64::compiler_adapter::tests::tc145_publication_fixture_geometry_covers_every_stdio_module',
 'anka64::compiler_adapter::tests::tc145_publication_fixture_preserves_return_authority_and_adapter_geometry',
 'anka64::compiler_adapter::tests::tc144_publication_fixture_crosses_immediate_boundary_without_truncation',
 'anka64::dev_runner::tests::tc145_resource_envelope_failure_reclaims_transient_placement',
 'anka64::dev_runner::run_config::tests::tc145_application_trace_policy_is_configurable_and_checked',
 'anka64::fabric::application_trace_tests::tc145_application_trace_retires_completed_history_and_preserves_ids',
 'anka64::fabric::application_trace_tests::tc145_application_trace_refusal_preserves_live_work_faults_and_profile',
 'anka64::fabric::application_trace_tests::tc145_application_trace_selected_capacity_and_invalid_policy_fail_closed',
 'anka64::os::application_run::tests::tc145_application_trace_policy_reaches_each_dispatch',
 'anka64::os::compiler_retry::publication::consumer::published::execution::tests::tc145_application_trace_selected_storage_is_charged_before_launch',
 'anka64::os::stdio::tests::tc145_stdio_policy_strict_and_every_limit_bound',
 'anka64::os::stdio::tests::tc145_stdio_leases_refuse_foreign_stale_and_over_budget_without_mutation',
 'anka64::os::stdio::tests::tc145_stdio_count_and_cleanup_keep_pending_leases_charged',
 'anka64::os::guest_files::tests::tc145_stdio_public_close_private_retirement_and_owner_custody',
 'anka64::os::guest_files::tests::tc145_file_queries_and_seek_reuse_authenticated_snapshot_operations',
 'anka64::authority_persistence::ordinary_file::snapshots::tests::tc145_stream_query_and_seek_authenticate_snapshot_and_preserve_failed_position',
 'anka64::compiler_adapter::producer::prepared::tests::tc140_producer_reuse_policy_checks_effective_values',
 MOD+'tc145_stdio_storage_and_current_module_preflight',
 'anka64::compiler_adapter::protected_modules::tests::stdio_execution_tests::tc145_close_control_passes_and_retired_stream_reuse_faults',
 'anka64::compiler_adapter::protected_modules::tests::stdio_execution_tests::tc145_native_modules_link_and_execute_with_fresh_protected_file_grants',
 'anka64::compiler_adapter::resources::tests::tc138_request_and_publication_plan_bind_the_same_current_profile',
 'anka64::compiler_adapter::resources::tests::c3_workspace_retry_all_seven_roles_preserve_other_counts_and_function_frames',
 'anka64::compiler_adapter::resources::tests::c3_workspace_retry_requires_work_and_retry_fuel_without_reset',
 'anka64::compiler_adapter::resources::tests::c3_workspace_retry_hard_representation_limit_stays_terminal',
 'anka64::compiler_adapter::resources::tests::c3_workspace_retry_rejects_legacy_and_forged_reply_fields',
 'anka64::compiler_adapter::resources::growth::workspace::tc138_tests::tc138_workspace_above_one_mib_uses_and_preserves_selected_ceiling',
 'anka64::compiler_adapter::tests::real_bridge_checks_source_controls_completion_and_return_status',
)
REGRESSION_CHECKS=()
P107='anka64::userspace_rebuild::tests::p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address'
OUTPUT_PREFLIGHT='test_anka110_compiler_output_retry.py'
WORKSPACE_PREFLIGHT='test_anka110_compiler_workspace_retry.py'
PREFLIGHTS=(OUTPUT_PREFLIGHT,WORKSPACE_PREFLIGHT)
NATIVE=PREFLIGHTS+('test_anka110_stdio.py','test_anka110_stdio_runtime.py','test_anka110_stdio_runner.py',
        'test_anka110_bootstrap_source.py','test_anka110_compiler_output_bounds.py','test_anka110_calls_runtime.py',
        'test_anka110_publication_fixture.py')
POLICIES={
 'ANKA_STDIO_CONFIG':'stdio.conf','ANKA_LOCALE_CONFIG':'locale.conf','ANKA_STRUCTURES_CONFIG':'structures.conf',
 'ANKA_PREPROCESSING_CONFIG':'preprocessing.conf','ANKA_COMPILER_RUN_CONFIG':'compiler-run.conf',
 'ANKA_APPLICATION_RUN_CONFIG':'application-run.conf','ANKA_LINKER_MEMORY_CONFIG':'linker-memory.conf',
 'ANKA_COMPILER_MEMORY_CONFIG':'compiler-memory.conf',
 'ANKA_COMPILER_SERVICE_MEMORY_CONFIG':'compiler-service-memory.conf',
 'ANKA_COMPILER_STORAGE_CONFIG':'compiler-storage-large.conf','ANKA_TC145_ACCEPTANCE_CONFIG':'stdio-acceptance.json',
}
MODES=('--native','--rust','--focused-only','--guest-only','--full-regression','--regression-fixes-only')
def selection(mode):
    if mode not in MODES:raise ValueError('select exactly one TC145 mode')
    work=[]
    if mode in ('--native','--rust'):
        work.extend(('native-'+p[:-3],[sys.executable,'scripts/'+p],None) for p in NATIVE)
        work.append(('fixtures',[sys.executable,'scripts/generate-anka110-stdio-execution.py','--check'],None))
    else:
        work.extend(('native-'+p[:-3],[sys.executable,'scripts/'+p],None) for p in PREFLIGHTS)
    if mode not in ('--native','--rust'):
        work.append(('fixtures',[sys.executable,'scripts/generate-anka110-stdio-execution.py','--check'],None))
    if mode=='--native':return work
    work.append(('build',['cargo','test','--release','--lib','--no-run'],None))
    for i,test in enumerate(FOCUSED):
        work.append(('focused-%02d'%(i+1),['cargo','test','--release','--lib',test,'--','--exact','--nocapture','--test-threads=1'],test))
    if mode in ('--rust','--guest-only'):
        work.append(('guest',['cargo','test','--release','--lib',GUEST,'--','--exact','--ignored','--nocapture','--test-threads=1'],GUEST))
    if mode=='--regression-fixes-only':
        work.append(('regression-p107',['cargo','test','--release','--lib',P107,'--','--exact','--nocapture','--test-threads=1'],P107))
    if mode=='--full-regression':
        work.append(('regressions',['cargo','test','--release','--lib','--','--nocapture','--test-threads=1'],'FULL'))
    return work

def selected_environment(root,environment):
    env=dict(environment)
    for key,file in POLICIES.items():env.setdefault(key,str(root/'config'/file))
    env.setdefault('CARGO_TARGET_DIR',str(root/'target/stdio-build'))
    return env

def refresh_build_inputs(root,sources,now_ns=None):
    """An overlaid ZIP has no timezone; future mtimes can rebuild every test.

    Preserve all contents. Refresh future inputs and the compilation root once,
    so this invocation builds the overlay even when extracted mtimes are older.
    """
    now_ns=time.time_ns() if now_ns is None else now_ns
    refreshed=[]
    for name in sources:
        path=root/name;stamp=path.stat()
        if stamp.st_mtime_ns>now_ns:
            os.utime(path,ns=(stamp.st_atime_ns,now_ns));refreshed.append(name)
    entry=root/'src/lib.rs'
    if entry.is_file():
        stamp=entry.stat();os.utime(entry,ns=(stamp.st_atime_ns,now_ns))
    return refreshed

def run(mode,root=ROOT,runner=subprocess.run,environment=None):
    work=selection(mode);env=selected_environment(root,os.environ if environment is None else environment)
    directory=root/'target/stdio-acceptance';directory.mkdir(parents=True,exist_ok=True)
    policies={}
    for key in POLICIES:
        if not env[key]:raise ValueError(key+' must name a policy file')
        policies[key]={'path':env[key],'sha256':hashlib.sha256(Path(env[key]).read_bytes()).hexdigest()}
    deadline=guest_environment(env,json.loads(Path(env['ANKA_TC145_ACCEPTANCE_CONFIG']).read_text()))
    sources={}
    for folder in ('src','userspace','config','scripts','theories'):
        for p in sorted((root/folder).rglob('*')):
            if p.is_file() and p.suffix in ('.rs','.c','.h','.conf','.json','.py','.sh','.aom','.kleis'):
                sources[str(p.relative_to(root))]=hashlib.sha256(p.read_bytes()).hexdigest()
    for name in ('Cargo.toml','Cargo.lock','build.rs'):
        if (root/name).is_file():sources[name]=hashlib.sha256((root/name).read_bytes()).hexdigest()
    evidence={'task':'TC145','selection':mode,'policies':policies,'source_sha256':sources,'checks':[],
              'selected_checks_passed':False,'guest_fixed_point_passed':False,'full_regression_passed':False,
              'guest_phase_timeout_secs':int(deadline['ANKA_DEBUG_TIMEOUT_SECS'])}
    if mode!='--native':
        evidence['future_build_input_timestamps_refreshed']=refresh_build_inputs(root,sources)
        print('TC145 build preparation: refreshed compilation root and {} future-dated inputs; source bytes unchanged'.format(
            len(evidence['future_build_input_timestamps_refreshed'])),flush=True)
    report=directory/('result-'+mode[2:]+'.json')
    report.write_text(json.dumps(evidence,indent=2)+'\n')
    failed=[]
    for label,command,expected in work:
        if failed and label in ('guest','regression-p107','regressions'):
            print('TC145 focused failures; expensive continuation skipped: '+', '.join(failed),file=sys.stderr)
            return 1
        log=directory/(label+'.log');log.unlink(missing_ok=True)
        print('TC145 '+label+': '+' '.join(command),flush=True)
        if command[0]=='cargo':
            args=[sys.executable,str(root/'scripts/run-anka-debug.py'),'--log',str(log),'--']+command
            result=runner(args,cwd=str(root),env=deadline if label in ('guest','regression-p107') else env)
        else:
            with log.open('w') as output:result=runner(command,cwd=str(root),env=env,stdout=output,stderr=subprocess.STDOUT)
        text=log.read_text(errors='replace') if log.exists() else ''
        valid=result.returncode==0 and bool(text)
        if expected=='FULL':valid=valid and re.search(r'^test result: ok\. [1-9][0-9]* passed; 0 failed;',text,re.M) is not None
        elif expected:valid=valid and exact_pass(text,expected)
        evidence['checks'].append({'name':label,'test':expected,'command':command,'exit':result.returncode,
                                  'passed':valid,'log':str(log.relative_to(root)),'sha256':hashlib.sha256(text.encode()).hexdigest()})
        if label=='guest':evidence['guest_fixed_point_passed']=valid
        if label=='regressions':evidence['full_regression_passed']=valid
        report.write_text(json.dumps(evidence,indent=2)+'\n')
        if not valid:
            print(text[-3000:],file=sys.stderr)
            if label.startswith('focused-'):
                failed.append(expected)
                print('TC145 failed '+label+'; collecting other independent checks: '+str(log),file=sys.stderr)
                continue
            print('TC145 failed '+label+'; stopped before later stages: '+str(log),file=sys.stderr)
            return result.returncode or 1
        print(text[-800:],flush=True)
    if failed:
        print('TC145 focused failures: '+', '.join(failed),file=sys.stderr);return 1
    evidence['selected_checks_passed']=True;report.write_text(json.dumps(evidence,indent=2)+'\n')
    print('Selected TC145 checks completed ('+mode+'). Retain logs and '+str(report)+' with this source revision.')
    if mode=='--native':print('Native checks only: Rust, protected execution and exact guest fixed point remain pending.')
    return 0

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    args=sys.argv[1:]
    if len(args)>1 or (args and args[0] not in MODES):parser.error('select one of '+', '.join(MODES))
    try:return run(args[0] if args else '--rust')
    except (OSError,ValueError) as error:print('TC145 configuration refused: '+str(error),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
