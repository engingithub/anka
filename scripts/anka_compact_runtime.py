#!/usr/bin/env python3
"""TC143: preflight and short conformance checks precede expensive guest builds."""
from __future__ import annotations
import argparse, hashlib, json, os, re, subprocess, sys
from pathlib import Path
from anka_static_storage_regressions import exact_pass
from anka_unions_locale_runtime import guest_environment
ROOT=Path(__file__).resolve().parents[1]
MODES=('--native-only','--focused-only','--fixed-point-only','--abi2-only','--guest-only','--full-regression','--regression-fixes-only')
REGRESSION_CHECKS=(
 'anka64::os::compiler_retry::producer_tests::entry_tests::tc143_producer_fixture_loads_complete_sealed_image_before_dispatch',
 'anka64::os::compiler_retry::producer_tests::publication_tests::tc143_publication_fixture_reuses_complete_image_with_disjoint_stacks',
 'anka64::os::compiler_retry::admission::tests::lifetime::tc138_compiler_lifetime_dispatch_renews_retires_and_resumes_the_saved_frame',
 'anka64::os::compiler_retry::admission::tests::lifetime::tc138_compiler_lifetime_dispatch_keeps_uninitialized_and_stale_reads_denied',
 'anka64::os::compiler_retry::admission::tests::lifetime::tc138_compiler_lifetime_dispatch_rejects_invalid_selectors_and_other_aggregate_modes',
 'anka64::dev_compiler::virtual_layout_tests::tc135_linked_launcher_checks_actual_call_range_and_alignment',
 'anka64::os::compiler_retry::capture::tests::tc134_literal_capture_rejects_bad_tail_and_keeps_full_validation',
 'anka64::os::compiler_retry::producer_tests::entry_tests::p108_producer_entry_compiler_profile_runs_nested_frames_and_preserves_arguments',
 'anka64::os::compiler_retry::producer_tests::entry_tests::p108_producer_entry_old_fixture_exhausts_before_any_frame_write',
 'anka64::os::compiler_retry::producer_tests::entry_tests::p108_producer_output_capture_crosses_read_boundaries_without_widening_fabric',
 'anka64::os::compiler_retry::producer_tests::entry_tests::p108_producer_output_capture_rejects_retired_owner_even_for_empty_output',
 'anka64::os::compiler_retry::producer_tests::entry_tests::p108_producer_trace_collection_preserves_every_instruction_and_heap_arguments',
 'anka64::os::compiler_retry::producer_tests::entry_tests::p108_producer_trace_collection_refuses_live_work_and_non_cpu_agents',
 'anka64::userspace_rebuild::malloc_tests::p107_concurrent_fixture_bounds_trace_with_increasing_work',
 'anka64::ankald_tests::p104_real_stage3_modules_link_inside_anka_and_patch_exact_call',
 'anka64::ankald_tests::p108_protected_link_guest_rejects_bad_frame_and_relocation_slots',
 'anka64::compiler_adapter::protected_modules::tests::p108_module_publication_binds_order_identity_tools_and_exact_image',
)
FAST=(
 'anka64::dev_compiler::seed_source_tests::tc143_active_seed_encoding_preflight',
 'anka64::dev_compiler::seed_source_tests::tc143_seed_patch_guards_execute_at_zero_and_relocated',
 'anka64::dev_compiler::virtual_layout_tests::tc143_seed_layout_relocates_growth_without_moving_fixed_data',
 'anka64::dev_compiler::seed_source_tests::tc143_seed_image_policy_refuses_before_execution',
 'anka64::compiler_run_config::tests::tc143_large_application_budget_is_required_and_independent',
 'anka64::ankald::run_config_tests::tc143_linker_profile_uses_the_passed_selection',
 'anka64::compact_tests::tc143_four_byte_modules_and_rebased_metadata_validate_in_both_orders',
 'anka64::compact_tests::tc143_wire_version_width_and_alignment_are_not_backward_compatible',
 'anka64::compact_tests::tc143_linked_call_neighbor_gap_and_frame_corruption_are_refused',
 'anka64::compact_tests::tc143_compact_format_and_large_budget_are_bound_to_producer_identity',
 'anka64::core::tests::strings::tc143_literal_admission_uses_aligned_metadata_after_odd_instruction_count',
 'anka64::core::tests::static_storage::tc143_static_admission_uses_aligned_metadata_after_odd_instruction_count',
 'anka64::cc2_fixed_point::tests::p106_fixed_point_requires_bytes_and_all_execution_geometry',
 'anka64::dev_compiler::seed_source_tests::pp136_bootstrap_selected_source_preflight',
 'anka64::userspace_rebuild::target_headers_tests::th141_target_headers_storage_preflight',
 'anka64::compiler_adapter::protected_modules::tests::unions_locale_execution_tests::tc142_native_fixture_modules_pass_protected_admission',
) + REGRESSION_CHECKS
SEED='anka64::dev_compiler::seed_source_tests::tc142_active_seed_arithmetic_and_exact_ccb_bootstrap'
FIXED='anka64::cc2_fixed_point::tests::p106_concrete_cc2_generation_chain_closes_fixed_point'
P107='anka64::userspace_rebuild::tests::p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address'
GUEST='anka64::userspace_rebuild::unions_locale_tests::tc142_guest_compilers_unions_locales'
NATIVE=('test_anka110_compact_runtime.py','test_anka110_compact_regressions.py','test_anka110_compact_runner.py',
 'test_anka110_bootstrap_source.py','test_anka110_main_entry.py','test_anka110_compiler_output_bounds.py',
 'test_anka110_compiler_output_retry.py','test_anka110_short_circuit.py','test_anka110_division_remainder.py',
 'test_anka110_types.py','test_anka110_control_flow.py','test_anka110_structures_compiler.py',
 'test_anka110_subscript.py','test_anka110_strings_compiler.py','test_anka110_static_storage.py',
 'test_anka110_unions_locale_compiler.py','test_anka110_unions_locale_runtime.py')
POLICIES={
 'ANKA_COMPILER_RUN_CONFIG':'compiler-run.conf','ANKA_STRUCTURES_CONFIG':'structures.conf',
 'ANKA_PREPROCESSING_CONFIG':'preprocessing.conf','ANKA_APPLICATION_RUN_CONFIG':'application-run.conf',
 'ANKA_LINKER_MEMORY_CONFIG':'linker-memory.conf','ANKA_LOCALE_CONFIG':'locale.conf',
 'ANKA_COMPILER_SERVICE_MEMORY_CONFIG':'compiler-service-memory.conf',
 'ANKA_COMPILER_STORAGE_CONFIG':'compiler-storage-large.conf',
 'ANKA_TC143_ACCEPTANCE_CONFIG':'compact-acceptance.json',
}
def exact(name,ignored=False):
    return ['cargo','test','--release','--lib',name,'--','--exact']+(['--ignored'] if ignored else [])+['--nocapture','--test-threads=1']
def selection(mode):
    if mode not in MODES:raise ValueError('unknown TC143 selection '+mode)
    work=[]
    natives=NATIVE if mode=='--native-only' else ('test_anka110_compact_runtime.py','test_anka110_compact_regressions.py','test_anka110_compiler_output_retry.py')
    work.extend(('native-'+p[:-3],[sys.executable,'scripts/'+p],None) for p in natives)
    work.append(('preflight',[sys.executable,'scripts/preflight-anka110-compact.py'],None))
    if mode=='--native-only':
        for label,script in [('static-fixtures','generate-anka110-static-storage-execution.py'),
            ('compact-fixtures','generate-anka110-compact-fixtures.py'),('union-fixtures','generate-anka110-unions-locale-execution.py')]:
            work.append((label,[sys.executable,'scripts/'+script,'--check'],None))
        return work
    work.append(('build',['cargo','test','--release','--lib','--no-run'],None))
    work.extend(('focused-%02d'%(i+1),exact(name),name) for i,name in enumerate(FAST))
    if mode=='--focused-only':return work
    if mode=='--regression-fixes-only':
        work.append(('p107',exact(P107),P107))
        return work
    work.append(('seed',exact(SEED),SEED))
    if mode=='--fixed-point-only':work.append(('fixed-point',exact(FIXED),FIXED))
    elif mode=='--abi2-only':work.append(('p107',exact(P107),P107))
    elif mode=='--guest-only':work.append(('guest',exact(GUEST,True),GUEST))
    elif mode=='--full-regression':work.append(('regressions',['cargo','test','--release','--lib','--','--nocapture','--test-threads=1'],'FULL'))
    return work
def selected_environment(root,environment):
    env=dict(environment)
    for key,name in POLICIES.items():env.setdefault(key,str(root/'config'/name))
    return env
def sources(root):
    result={}
    for directory in ('src','userspace','config','scripts'):
        for path in sorted((root/directory).rglob('*')):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix in ('.rs','.c','.h','.aom','.json','.conf','.py','.sh'):
                result[str(path.relative_to(root))]=hashlib.sha256(path.read_bytes()).hexdigest()
    return result
def run(mode,root=ROOT,runner=subprocess.run,environment=None):
    work=selection(mode);env=selected_environment(root,os.environ if environment is None else environment)
    policies={}
    for key in POLICIES:
        if not env[key]:raise ValueError(key+' must name a file')
        policies[key]={'path':env[key],'sha256':hashlib.sha256(Path(env[key]).read_bytes()).hexdigest()}
    env=guest_environment(env,json.loads(Path(env['ANKA_TC143_ACCEPTANCE_CONFIG']).read_text()))
    folder=root/'target/compact-acceptance';folder.mkdir(parents=True,exist_ok=True)
    result={'task':'TC143','selection':mode,'policies':policies,'sources':sources(root),
        'guest_phase_timeout_secs':int(env['ANKA_DEBUG_TIMEOUT_SECS']),'checks':[],'selected_checks_passed':False,
        'full_acceptance':False}
    report=folder/('result-'+mode[2:]+'.json')
    def save():report.write_text(json.dumps(result,indent=2)+'\n')
    save()
    for label,command,expected in work:
        if expected in (SEED,FIXED,P107,GUEST,'FULL') and any(not row['passed'] for row in result['checks']):
            print('TC143 focused checks failed; expensive suites were not started.',file=sys.stderr)
            return 1
        log=folder/(label+'.log');log.unlink(missing_ok=True)
        print('TC143 '+label+': '+' '.join(command),flush=True)
        if command[0]=='cargo':
            invocation=[sys.executable,str(root/'scripts/run-anka-debug.py'),'--log',str(log),'--']+command
            completed=runner(invocation,cwd=str(root),env=env)
        else:
            with log.open('w') as output:completed=runner(command,cwd=str(root),env=env,stdout=output,stderr=subprocess.STDOUT)
        text=log.read_text(errors='replace') if log.exists() else ''
        valid=completed.returncode==0 and bool(text)
        if expected=='FULL':valid=valid and re.search(r'^test result: ok\. [1-9][0-9]* passed; 0 failed;',text,re.M) is not None
        elif expected:valid=valid and exact_pass(text,expected)
        result['checks'].append({'label':label,'test':expected,'command':command,'exit':completed.returncode,
            'passed':valid,'log':str(log.relative_to(root)),'sha256':hashlib.sha256(text.encode()).hexdigest()});save()
        if not valid:
            print(text[-5000:],file=sys.stderr);print('TC143 failed '+label+': '+str(log),file=sys.stderr)
            if expected in REGRESSION_CHECKS:
                print('Collecting the remaining independent short regressions.',file=sys.stderr)
                continue
            return completed.returncode or 1
        if command[0]!='cargo':print(text[-650:],flush=True)
    if sources(root)!=result['sources']:
        result['error']='source or configuration changed while checks ran';save();return 1
    if any(not row['passed'] for row in result['checks']):return 1
    result['selected_checks_passed']=True;save()
    print('Selected TC143 checks passed: '+str(report))
    if mode=='--native-only':print('Native evidence only. Rust build, exact guest fixed point and execution remain pending.')
    else:print('Keep this evidence with the same source revision; full acceptance also requires the other selected suites.')
    return 0
def main():
    args=sys.argv[1:]
    if len(args)>1 or (args and args[0] not in MODES):
        argparse.ArgumentParser(description=__doc__).error('select one of '+', '.join(MODES))
    try:return run(args[0] if args else '--native-only')
    except (OSError,ValueError) as error:print('TC143 configuration refused: '+str(error),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
