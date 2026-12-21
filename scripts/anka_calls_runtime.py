#!/usr/bin/env python3
"""TC144 build-first acceptance; exact guest fixed point remains mandatory."""
from __future__ import annotations
import argparse,hashlib,json,os,re,subprocess,sys,time
from pathlib import Path
from anka_static_storage_regressions import exact_pass
from anka_unions_locale_runtime import guest_environment
ROOT=Path(__file__).resolve().parents[1]
MOD='anka64::userspace_rebuild::calls_tests::'
GUEST=MOD+'tc144_guest_fixed_point_and_both_compilers'
CALLS='anka64::calls::tests::'
FOCUSED=(
 'anka64::dev_compiler::memory::tests::tc144_compiler_memory_policy_is_complete_strict_and_representable',
 'anka64::dev_compiler::memory::tests::tc144_compiler_memory_accounts_every_object_and_both_process_stacks',
 'anka64::dev_compiler::memory::tests::tc144_compiler_virtual_growth_reaches_tables_and_preserves_call_range',
 'anka64::dev_compiler::virtual_layout_tests::tc135_linked_launcher_checks_actual_call_range_and_alignment',
 'anka64::dev_compiler::virtual_layout_tests::tc144_linked_producer_uses_selected_memory_and_relative_call',
 'anka64::compiler_adapter::producer::prepared::tests::tc140_producer_reuse_policy_checks_effective_values',
 'anka64::ankald::memory::tests::tc140_linker_memory_config_is_complete_strict_and_representable',
 'anka64::compiler_run_config::tests::tc144_call_policy_is_independent_exact_and_never_clamped',
 MOD+'tc144_call_storage_preflight',
 CALLS+'tc144_layout_register_boundary_sticky_spill_and_selected_capacity',
 CALLS+'tc144_retained_call_budget_is_checked_without_mutation',
 CALLS+'tc144_all_native_modules_pass_actual_rust_admission',
 CALLS+'tc144_call_contract_mutations_and_limits_fail_closed',
 CALLS+'tc144_cursor_lease_retirement_preserves_other_calls_and_revokes_aliases',
 'anka64::os::compiler_retry::publication::tests::tc144_publication_binds_every_selected_call_limit',
 'anka64::desc::tests::tc133_generated_isa_theory_is_current',
 'anka64::compiler_adapter::protected_modules::tests::calls_execution_tests::tc144_native_emitted_protected_calls_execute_in_fresh_protected_instances',
)
# Ordinary-regression boundaries must run before another long acceptance.
REGRESSION_CHECKS=(
 'anka64::ankald_tests::p108_compiler_producer_link_accepts_large_tool_without_widening_applications',
 'anka64::ankald_tests::p108_protected_link_merges_frames_and_resolves_both_call_directions',
 'anka64::ankald_tests::tc140_linker_memory_real_producer_exceeds_former_physical_and_virtual_limits',
 'anka64::ankald_tests::typed::c35_typed_guest_and_host_reject_tag_and_complete_layout_conflicts',
 'anka64::ankald_tests::typed::c35_typed_guest_links_opaque_consumer_and_complete_provider',
 'anka64::ankald_tests::typed::c35_typed_guest_rejects_malformed_trailer_before_reference_traversal',
 'anka64::ankald_tests::typed::c35_typed_objects_bind_exact_symbols_and_reject_tail_or_downgrade',
 'anka64::aom_tests::p103_parser_rejects_unknown_version_and_bad_relocation_bounds',
 'anka64::aom_tests::p103_public_struct_signature_uses_canonical_evidence_not_local_ordinal',
 'anka64::compact_tests::tc143_four_byte_modules_and_rebased_metadata_validate_in_both_orders',
 'anka64::compiler_adapter::interfaces::tests::c34_interfaces_call_lanes_keep_existing_protected_abi',
 'anka64::compiler_adapter::protected_modules::tests::p108_module_publication_binds_order_identity_tools_and_exact_image',
 'anka64::compiler_adapter::protected_modules::tests::unions_locale_execution_tests::tc142_native_emitted_unions_locales_execute_in_fresh_protected_instances',
 'anka64::compiler_adapter::resources::tests::tc138_request_and_publication_plan_bind_the_same_current_profile',
 'anka64::os::compiler_retry::capture::tests::tc134_literal_capture_accepts_current_literal_and_literal_free_manifests',
 'anka64::os::compiler_retry::capture::tests::tc134_literal_capture_rejects_bad_tail_and_keeps_full_validation',
 'anka64::os::compiler_retry::loader::tests::c23_exact_five_region_directory_and_authentic_self_reference',
 'anka64::os::compiler_retry::loader::tests::c31_loader_installs_read_only_directory_and_charges_full_workspace',
 'anka64::pointer_frames::tests::protected_module_checks_export_and_import_argument_lanes',
 'anka64::pointer_frames::tests::protected_module_rejects_truncated_oversized_and_unsupported_aom',
 'anka64::compiler_adapter::tests::tc144_publication_fixture_crosses_immediate_boundary_without_truncation',
 'anka64::compiler_adapter::tests::real_bridge_checks_source_controls_completion_and_return_status',
 'anka64::compiler_adapter::tests::publication_binds_exact_source_profile_and_fresh_read_only_object',
 'anka64::os::compiler_retry::producer_tests::geometry::tc144_producer_fixture_geometry_checks_current_image_stack_and_selected_bounds',
 'anka64::os::compiler_retry::producer_tests::tc144_producer_output_policy_preserves_selected_capacity_retries_and_work',
 'anka64::os::compiler_retry::producer_tests::entry_tests::tc143_producer_fixture_loads_complete_sealed_image_before_dispatch',
 'anka64::os::compiler_retry::producer_tests::entry_tests::p108_producer_entry_old_fixture_exhausts_before_any_frame_write',
 'anka64::os::compiler_retry::producer_tests::entry_tests::p108_producer_entry_compiler_profile_runs_nested_frames_and_preserves_arguments',
 'anka64::os::compiler_retry::producer_tests::entry_tests::p108_producer_output_capture_crosses_read_boundaries_without_widening_fabric',
 'anka64::os::compiler_retry::producer_tests::entry_tests::p108_producer_output_capture_rejects_retired_owner_even_for_empty_output',
)
FOCUSED=FOCUSED+REGRESSION_CHECKS
P107='anka64::userspace_rebuild::tests::p107_concrete_cc2_rebuild_runs_typed_pointer_and_rejects_raw_address'
OUTPUT_PREFLIGHT='test_anka110_compiler_output_retry.py'
NATIVE=(OUTPUT_PREFLIGHT,'test_anka110_compiler_memory.py','test_anka110_bootstrap_tables.py','test_anka110_calls.py','test_anka110_calls_runtime.py','test_anka110_calls_runner.py','test_anka110_calls_preflight.py',
        'test_anka110_extended_calls.py','test_anka110_compact_runtime.py','test_anka110_compiler_output_bounds.py',
        'test_anka110_subscript.py','test_anka110_static_storage.py','test_anka110_unions_locale_compiler.py')
POLICIES={
 'ANKA_LOCALE_CONFIG':'locale.conf','ANKA_STRUCTURES_CONFIG':'structures.conf',
 'ANKA_PREPROCESSING_CONFIG':'preprocessing.conf','ANKA_COMPILER_RUN_CONFIG':'compiler-run.conf',
 'ANKA_APPLICATION_RUN_CONFIG':'application-run.conf','ANKA_LINKER_MEMORY_CONFIG':'linker-memory.conf',
 'ANKA_COMPILER_MEMORY_CONFIG':'compiler-memory.conf',
 'ANKA_COMPILER_SERVICE_MEMORY_CONFIG':'compiler-service-memory.conf',
 'ANKA_COMPILER_STORAGE_CONFIG':'compiler-storage-large.conf','ANKA_TC144_ACCEPTANCE_CONFIG':'calls-acceptance.json',
}
MODES=('--native','--rust','--focused-only','--guest-only','--full-regression','--regression-fixes-only')
def selection(mode):
    if mode not in MODES:raise ValueError('select exactly one TC144 mode')
    work=[]
    if mode in ('--native','--rust'):
        work.extend(('native-'+p[:-3],[sys.executable,'scripts/'+p],None) for p in NATIVE)
        work.append(('fixtures',[sys.executable,'scripts/generate-anka110-calls-execution.py','--check'],None))
        work.append(('preflight',[sys.executable,'scripts/preflight-anka110-calls.py'],None))
    else:
        work.append(('native-'+OUTPUT_PREFLIGHT[:-3],[sys.executable,'scripts/'+OUTPUT_PREFLIGHT],None))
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
    env.setdefault('CARGO_TARGET_DIR',str(root/'target/calls-build'))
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
    directory=root/'target/calls-acceptance';directory.mkdir(parents=True,exist_ok=True)
    policies={}
    for key in POLICIES:
        if not env[key]:raise ValueError(key+' must name a policy file')
        policies[key]={'path':env[key],'sha256':hashlib.sha256(Path(env[key]).read_bytes()).hexdigest()}
    deadline=guest_environment(env,json.loads(Path(env['ANKA_TC144_ACCEPTANCE_CONFIG']).read_text()))
    sources={}
    for folder in ('src','userspace','config','scripts','theories'):
        for p in sorted((root/folder).rglob('*')):
            if p.is_file() and p.suffix in ('.rs','.c','.h','.conf','.json','.py','.sh','.aom','.kleis'):
                sources[str(p.relative_to(root))]=hashlib.sha256(p.read_bytes()).hexdigest()
    for name in ('Cargo.toml','Cargo.lock','build.rs'):
        if (root/name).is_file():sources[name]=hashlib.sha256((root/name).read_bytes()).hexdigest()
    evidence={'task':'TC144','selection':mode,'policies':policies,'source_sha256':sources,'checks':[],
              'selected_checks_passed':False,'guest_fixed_point_passed':False,'full_regression_passed':False,
              'guest_phase_timeout_secs':int(deadline['ANKA_DEBUG_TIMEOUT_SECS'])}
    if mode!='--native':
        evidence['future_build_input_timestamps_refreshed']=refresh_build_inputs(root,sources)
        print('TC144 build preparation: refreshed compilation root and {} future-dated inputs; source bytes unchanged'.format(
            len(evidence['future_build_input_timestamps_refreshed'])),flush=True)
    report=directory/('result-'+mode[2:]+'.json')
    report.write_text(json.dumps(evidence,indent=2)+'\n')
    failed=[]
    for label,command,expected in work:
        if failed and label in ('guest','regression-p107','regressions'):
            print('TC144 focused failures; expensive continuation skipped: '+', '.join(failed),file=sys.stderr)
            return 1
        log=directory/(label+'.log');log.unlink(missing_ok=True)
        print('TC144 '+label+': '+' '.join(command),flush=True)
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
                print('TC144 failed '+label+'; collecting other independent checks: '+str(log),file=sys.stderr)
                continue
            print('TC144 failed '+label+'; stopped before later stages: '+str(log),file=sys.stderr)
            return result.returncode or 1
        print(text[-800:],flush=True)
    if failed:
        print('TC144 focused failures: '+', '.join(failed),file=sys.stderr);return 1
    evidence['selected_checks_passed']=True;report.write_text(json.dumps(evidence,indent=2)+'\n')
    print('Selected TC144 checks completed ('+mode+'). Retain logs and '+str(report)+' with this source revision.')
    if mode=='--native':print('Native checks only: Rust, protected execution and exact guest fixed point remain pending.')
    return 0

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    args=sys.argv[1:]
    if len(args)>1 or (args and args[0] not in MODES):parser.error('select one of '+', '.join(MODES))
    try:return run(args[0] if args else '--rust')
    except (OSError,ValueError) as error:print('TC144 configuration refused: '+str(error),file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
