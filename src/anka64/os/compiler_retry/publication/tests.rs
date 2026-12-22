use super::*;
use super::super::capture::tests::{aom,captured};
use super::super::loader::tests::{budget,client_report};
use super::super::tests::{machine,quiet};
use crate::anka64::aom::AOM_MAGIC;
use crate::anka64::compiler_adapter::resources::COMPILER_RESOURCE_MAGIC;

fn sealed(k: &mut Kernel, bytes: &[u8]) -> LinkedArtifactKey {
    let owner = k.compiler_candidate_custodian().unwrap();
    let object = k.fabric.alloc_object("publication-input",bytes.len() as u64,ObjectKind::Memory);
    k.fabric.place_object(object,0x40000+object.0*4096);
    assert!(k.fabric.initialize_object(object,0,bytes));
    assert!(k.fabric.seal_object(object));
    assert!(k.fabric.grant(owner.domain,object,0,bytes.len() as u64,Permissions::READ).is_some());
    LinkedArtifactKey { object, generation:k.fabric.objects[&object].generation }
}

// Real loader/ISA transport, not a C compiler or self-host lineage witness.
pub(crate) fn setup(k: &mut Kernel) -> (CompilerOutputAttempt,PublicationInputs,Vec<u8>) {
    setup_bytes(k, aom(false,1), 16384)
}
pub(super) fn setup_bytes(k: &mut Kernel, bytes: Vec<u8>, capacity: u64)
    -> (CompilerOutputAttempt,PublicationInputs,Vec<u8>) {
    setup_bytes_layout(k,bytes,capacity,None)
}
pub(super) fn setup_bytes_layout(k: &mut Kernel,bytes: Vec<u8>,capacity: u64,
    directory: Option<crate::anka64::compiler_adapter::resources::growth::workspace::WorkspaceDirectory>)
    -> (CompilerOutputAttempt,PublicationInputs,Vec<u8>) {
    let directory=Some(directory.unwrap_or_else(crate::anka64::compiler_adapter::resources::growth::workspace::WorkspaceDirectory::compiler));
    let report = [COMPILER_RESOURCE_MAGIC,2,10,1,0,0,0,bytes.len() as u64,8,0,21,22,23,24,25,0];
    let key = client_report(k,10,1,capacity,Some(report));
    let b = budget(10,capacity,8);
    let plan: Vec<u8> = b.publication_plan_words().into_iter()
        .chain(directory.into_iter().flat_map(|d|d.binding_words())).flat_map(u64::to_le_bytes).collect();
    let attempt = k.load_compiler_request_layout(key,b,&AOM_MAGIC,directory).unwrap();
    for (i, chunk) in bytes.chunks(4096).enumerate() {
        let pointer = k.fabric.scoped_pointers.add_heap_pointer(
            attempt.output, attempt.owner, (i * 4096) as i64).unwrap();
        k.fabric.write_heap_bytes(attempt.owner, attempt.agent, pointer, chunk).unwrap();
    }
    let (_,object,generation,_,_) = k.processes[key.slot].core.compiler_publication_entry(&k.fabric).unwrap();
    let compiler = LinkedArtifactKey { object,generation };
    let owner = k.compiler_candidate_custodian().unwrap();
    assert!(k.fabric.grant(owner.domain,object,0,k.fabric.objects[&object].size,Permissions::READ).is_some());
    let profile=publication_profile(attempt.structure_policy.unwrap(),attempt.source_policy.unwrap(),attempt.run_policy.unwrap(),attempt.locale_policy.unwrap(),attempt.stdio_policy.unwrap());
    let inputs = PublicationInputs { bundle:sealed(k,b"frozen bundle"), source:sealed(k,&AOM_MAGIC),
        compiler, preprocessor:sealed(k,b"selected preprocessor"), linker:sealed(k,b"selected linker"),
        profile:sealed(k,&profile), plan:sealed(k,&plan),
        dependencies:vec![sealed(k,b"first dependency"),sealed(k,b"second dependency")] };
    (attempt,inputs,bytes)
}
pub(super) fn freeze(k:&mut Kernel, a:&mut CompilerOutputAttempt,i:&PublicationInputs) -> PublicationKey {
    k.freeze_compiler_publication(a,i,RebuildAdmissionRole::RelocatableModule,
        k.compiler_publication_epoch(),Some(&RebuildPublicationAuthority::provision())).unwrap()
}
pub(super) fn retain(k:&mut Kernel,a:&mut CompilerOutputAttempt) -> CompilerCandidateHandle {
    captured(k,a,RebuildAdmissionRole::RelocatableModule).retain().unwrap()
}
pub(super) fn ready(k:&mut Kernel,h:&CompilerCandidateHandle) {
    for _ in 0..2000 { if k.poll_compiler_candidate(h).unwrap() { return; } }
    panic!("cleanup did not release producer");
}
pub(super) fn publish(k:&mut Kernel,h:&CompilerCandidateHandle) -> Result<u64,PublicationError> {
    k.publish_compiler_candidate(h,k.compiler_publication_epoch(),Some(&RebuildPublicationAuthority::provision()))
}

#[test]
fn c25_publication_atomically_exposes_exact_read_only_artifact_and_receipt() {
    let mut k=machine();let(mut a,i,bytes)=setup(&mut k);let job=freeze(&mut k,&mut a,&i);
    let h=retain(&mut k,&mut a);assert!(k.compiler_publication_receipt(1).is_none());ready(&mut k,&h);
    // A real executed tool necessarily fails the output-only no-FETCH policy.
    // Its terminal fetches must not disqualify immutable provenance inputs.
    assert!(k.fabric.compiler_provenance_quiescent());
    assert!(!k.fabric.compiler_trace_safe(i.compiler.object));
    let custodian=k.compiler_candidate_custodian().unwrap();
    assert_eq!(sealed_length(&k.fabric,custodian.domain,i.compiler),
        Ok(k.fabric.objects[&i.compiler.object].size));
    assert_eq!(publish(&mut k,&h),Ok(1));
    let r=k.compiler_publication_receipt(1).unwrap();
    assert_eq!((r.epoch,r.abi,r.source_offset,r.length),(1,2,0,bytes.len() as u64));
    assert_eq!(r.permissions,Permissions::READ);assert!(r.heap_generation>0);
    assert_eq!(r.producer,a.owner);assert_eq!(r.context.output_capacity(),16384);
    assert_eq!(r.role,RebuildAdmissionRole::RelocatableModule);assert!(!r.admission.is_empty());
    assert_eq!(r.inputs.len(),9);assert_eq!(r.inputs[7].key,i.dependencies[0]);assert_eq!(r.inputs[8].key,i.dependencies[1]);
    assert_eq!(r.inputs[1].bytes,AOM_MAGIC);
    let mut actual=vec![0;bytes.len()];k.read_compiler_publication(1,0,&mut actual).unwrap();assert_eq!(actual,bytes);
    let p=&k.compiler_publications.records[&1];let(owner,pointer)=(p.job.key.custodian,p.pointer);
    let agent=k.processes[owner.process.slot].core.agent;
    assert!(k.fabric.write_heap_bytes(owner,agent,pointer,&[0]).is_err());
    assert!(k.compiler_candidate(&h).is_err());assert!(k.cancel_compiler_publication(job).is_err());
    assert!(k.read_compiler_publication(1,bytes.len() as u64,&mut [0]).is_err());
    assert!(k.read_compiler_publication(1,0,&mut [0;4097]).is_err());
}

#[test]
fn c25_publication_rejects_success_without_preexecution_provenance() {
    let mut k=machine();let(mut a,_,_)=setup(&mut k);let h=retain(&mut k,&mut a);ready(&mut k,&h);
    assert_eq!(publish(&mut k,&h),Err(PublicationError::Binding));
    assert_eq!(k.compiler_publication_epoch(),0);assert!(k.compiler_candidate(&h).unwrap().is_some());
}

#[test]
fn c25_publication_freeze_checks_actual_source_compiler_profile_and_plan() {
    for field in 0..4 {
        let mut k=machine();let(mut a,mut i,_)=setup(&mut k);let wrong=sealed(&mut k,b"wrong");
        match field {0=>i.source=wrong,1=>i.compiler=wrong,2=>i.profile=wrong,_=>i.plan=wrong};
        assert!(matches!(k.freeze_compiler_publication(&mut a,&i,RebuildAdmissionRole::RelocatableModule,0,
            Some(&RebuildPublicationAuthority::provision())),Err(PublicationError::Binding)));
        assert!(a.publication.is_none());assert!(k.compiler_publications.jobs.is_empty());
    }
}

#[test]
fn c25_publication_requires_current_authority_and_exact_owner_release() {
    let mut k=machine();let(mut a,i,_)=setup(&mut k);
    assert_eq!(k.freeze_compiler_publication(&mut a,&i,RebuildAdmissionRole::RelocatableModule,0,None),Err(PublicationError::Authority));
    freeze(&mut k,&mut a,&i);let h=retain(&mut k,&mut a);
    assert_eq!(publish(&mut k,&h),Err(PublicationError::NotReady));ready(&mut k,&h);
    assert_eq!(k.publish_compiler_candidate(&h,0,None),Err(PublicationError::Authority));
    assert_eq!(publish(&mut k,&h),Ok(1));
}

#[test]
fn c25_publication_rechecks_every_sealed_dependency_and_tool_byte() {
    for index in 0..9 {
        let mut k=machine();let(mut a,i,_)=setup(&mut k);freeze(&mut k,&mut a,&i);
        let h=retain(&mut k,&mut a);ready(&mut k,&h);
        let key=i.keys().nth(index).unwrap();let at=k.fabric.translate(key.object,0).unwrap();
        let old=k.fabric.read_physical(at,1)[0];k.fabric.write_physical(at,&[old^1]);
        assert_eq!(publish(&mut k,&h),Err(PublicationError::Binding));
        assert_eq!(k.compiler_publication_epoch(),0);assert!(k.compiler_publication_receipt(1).is_none());
        k.fabric.write_physical(at,&[old]);assert_eq!(publish(&mut k,&h),Ok(1));
    }
}

#[test]
fn c25_publication_revoked_read_grant_blocks_commit() {
    let mut k=machine();let(mut a,i,_)=setup(&mut k);let job=freeze(&mut k,&mut a,&i);
    let h=retain(&mut k,&mut a);ready(&mut k,&h);
    k.fabric.domains.get_mut(&job.custodian.domain).unwrap().capabilities.clear();
    assert_eq!(publish(&mut k,&h),Err(PublicationError::Binding));
    assert_eq!(k.compiler_publication_epoch(),0);
}

#[test]
fn c25_publication_stale_and_exhausted_epochs_preserve_prior_record() {
    let mut k=machine();let(mut a,i,bytes)=setup(&mut k);freeze(&mut k,&mut a,&i);
    let h=retain(&mut k,&mut a);ready(&mut k,&h);publish(&mut k,&h).unwrap();
    let(mut b,j,_)=setup(&mut k);freeze(&mut k,&mut b,&j);let next=retain(&mut k,&mut b);ready(&mut k,&next);
    assert_eq!(k.publish_compiler_candidate(&next,0,Some(&RebuildPublicationAuthority::provision())),Err(PublicationError::Epoch));
    k.compiler_publications.epoch=u64::MAX;
    assert_eq!(publish(&mut k,&next),Err(PublicationError::Exhausted));
    let mut actual=vec![0;bytes.len()];k.read_compiler_publication(1,0,&mut actual).unwrap();assert_eq!(actual,bytes);
}

#[test]
fn c25_publication_artifact_quota_denial_preserves_candidate_and_can_retry() {
    let mut k=machine();let(mut a,i,bytes)=setup(&mut k);let job=freeze(&mut k,&mut a,&i);
    let h=retain(&mut k,&mut a);ready(&mut k,&h);
    let account=k.fabric.scoped_pointers.heap_account(job.custodian).unwrap();
    let held=k.fabric.scoped_pointers.account_reserved_bytes(account).unwrap();
    let filler=k.fabric.scoped_pointers.reserve_heap(account,1024*1024-held,k.fabric.scoped_pointers.revision()).unwrap();
    assert!(matches!(publish(&mut k,&h),Err(PublicationError::Heap(_))));
    assert_eq!(k.compiler_candidate(&h).unwrap().unwrap().bytes,bytes);
    k.fabric.scoped_pointers.abort_heap(filler).unwrap();assert_eq!(publish(&mut k,&h),Ok(1));
}

#[test]
fn c25_publication_failure_after_sealing_keeps_epoch_and_cleanup_obligation() {
    let mut k=machine();let(mut a,i,_)=setup(&mut k);let job=freeze(&mut k,&mut a,&i);
    let h=retain(&mut k,&mut a);ready(&mut k,&h);
    let account=k.fabric.scoped_pointers.heap_account(job.custodian).unwrap();
    let held=k.fabric.scoped_pointers.account_reserved_bytes(account).unwrap();
    k.compiler_publications.fail_before_commit=true;
    assert_eq!(publish(&mut k,&h),Err(PublicationError::Storage));
    assert_eq!(k.compiler_publication_epoch(),0);assert!(k.compiler_publication_receipt(1).is_none());
    assert!(k.fabric.scoped_pointers.account_reserved_bytes(account).unwrap()>held);
    assert!(k.compiler_candidate(&h).unwrap().is_some());quiet(&mut k);
    assert_eq!(k.fabric.scoped_pointers.account_reserved_bytes(account).unwrap(),held);
    k.compiler_publications.fail_before_commit=false;assert_eq!(publish(&mut k,&h),Ok(1));
}

#[test]
fn c25_publication_cancelled_or_late_freeze_cannot_authorize_candidate() {
    let mut k=machine();let(mut a,i,_)=setup(&mut k);let job=freeze(&mut k,&mut a,&i);
    k.cancel_compiler_publication(job).unwrap();let h=retain(&mut k,&mut a);ready(&mut k,&h);
    assert_eq!(publish(&mut k,&h),Err(PublicationError::Binding));
    assert!(k.freeze_compiler_publication(&mut a,&i,RebuildAdmissionRole::RelocatableModule,0,
        Some(&RebuildPublicationAuthority::provision())).is_err());
}

#[test]
fn c25_publication_shutdown_releases_artifact_and_receipt_charges() {
    let mut k=machine();let(mut a,i,_)=setup(&mut k);let job=freeze(&mut k,&mut a,&i);
    let h=retain(&mut k,&mut a);ready(&mut k,&h);publish(&mut k,&h).unwrap();
    let account=k.fabric.scoped_pointers.heap_account(job.custodian).unwrap();
    assert!(k.fabric.scoped_pointers.account_reserved_bytes(account).unwrap()>0);
    k.stop_heap_service();assert!(k.compiler_publications.records.is_empty());
    assert!(k.fabric.scoped_pointers.heap_account(job.custodian).is_none());
    assert!(k.compiler_publication_receipt(1).is_none());
}

#[path = "oversized_tests.rs"]
mod oversized_tests;

#[test]
fn c31_publication_binds_actual_workspace_directory_into_sealed_plan() {
    use crate::anka64::compiler_adapter::resources::growth::workspace::WorkspaceDirectory;
    let d=WorkspaceDirectory::new([128,256,64,64,16,128,128],1<<20).unwrap();
    let mut k=machine();let(mut a,i,expected)=setup_bytes_layout(&mut k,aom(false,1),16384,Some(d));
    freeze(&mut k,&mut a,&i);let h=retain(&mut k,&mut a);ready(&mut k,&h);assert_eq!(publish(&mut k,&h),Ok(1));
    let r=k.compiler_publication_receipt(1).unwrap();assert_eq!(r.inputs[6].bytes.len(),(22+35)*8);
    let actual:Vec<u64>=r.inputs[6].bytes[22*8..].chunks_exact(8).map(|b|u64::from_le_bytes(b.try_into().unwrap())).collect();
    assert_eq!(actual,d.binding_words());assert_eq!(r.length,expected.len()as u64);
}
#[test]
fn c31_publication_rejects_directory_substitution_even_with_same_base_budget() {
    use crate::anka64::compiler_adapter::resources::growth::workspace::WorkspaceDirectory;
    for omit in [true,false] {
        let d=WorkspaceDirectory::new([128,256,64,64,16,128,128],1<<20).unwrap();
        let other=WorkspaceDirectory::new([256,256,64,64,16,128,128],1<<20).unwrap();
        let mut k=machine();let(mut a,mut i,_)=setup_bytes_layout(&mut k,aom(false,1),16384,Some(d));
        let mut plan:Vec<u8>=a.budget.as_ref().unwrap().publication_plan_words().into_iter().flat_map(u64::to_le_bytes).collect();
        if !omit {plan.extend(other.binding_words().into_iter().flat_map(u64::to_le_bytes));}
        i.plan=sealed(&mut k,&plan);
        assert_eq!(k.freeze_compiler_publication(&mut a,&i,RebuildAdmissionRole::RelocatableModule,0,
            Some(&RebuildPublicationAuthority::provision())),Err(PublicationError::Binding));
        assert_eq!(k.compiler_publication_epoch(),0);assert!(a.publication.is_none());
    }
}

#[test]
fn c35_publication_preserves_typed_evidence_through_cleanup_and_sealing() {
    let mut k=machine();
    let bytes=super::super::capture::tests::typed_aom();
    let(mut a,i,bytes)=setup_bytes(&mut k,bytes,16384);
    freeze(&mut k,&mut a,&i);let h=retain(&mut k,&mut a);ready(&mut k,&h);
    assert!(k.fabric.compiler_heap_owner_released(a.owner));
    let epoch=publish(&mut k,&h).unwrap();let receipt=k.compiler_publication_receipt(epoch).unwrap();
    assert_eq!(receipt.length,bytes.len() as u64);
    assert_eq!(receipt.permissions,Permissions::READ);
    assert_eq!(receipt.role,RebuildAdmissionRole::RelocatableModule);
    let mut actual=vec![0;bytes.len()];k.read_compiler_publication(epoch,0,&mut actual).unwrap();
    assert_eq!(actual,bytes);
    assert_eq!(crate::anka64::aom::AomModule::parse(&actual).unwrap().interface,
        crate::anka64::aom::AomModule::parse(&bytes).unwrap().interface);
}

#[test]
fn tc124_compiler_trace_repeated_provenance_rechecks_leave_execution_headroom() {
    let mut k=machine();let(mut attempt,inputs,_)=setup(&mut k);
    let job=freeze(&mut k,&mut attempt,&inputs);
    for _ in 0..8192 {k.recheck_compiler_job_pin(job,None).unwrap();}
    // The previous execute_read path retained all 9+ input reads per recheck,
    // grew the Vec beyond 4096 and caused the first guest slice to be refused.
    assert!(k.fabric.collect_admitted_compiler_trace());
    assert_eq!(k.compiler_publication_epoch(),0);
    k.cancel_compiler_publication(job).unwrap();
}

#[test]
fn tc135_publication_binds_loaded_policy_before_and_after_commit() {
    use crate::anka64::compiler_adapter::resources::growth::workspace::WorkspaceDirectory;
    let d=WorkspaceDirectory::new([128,256,64,64,16,128,128],1<<20).unwrap();
    let mut k=machine();let(mut a,mut inputs,bytes)=setup_bytes_layout(&mut k,aom(false,1),16384,Some(d));
    let policy=k.fabric.structure_limits;
    assert_eq!(a.structure_policy,Some(policy));
    let good=inputs.profile;
    // Old unbound profile bytes are hostile inputs, never a supported mode.
    inputs.profile=sealed(&mut k,&[2u64,2,0].into_iter().flat_map(u64::to_le_bytes).collect::<Vec<_>>());
    assert_eq!(k.freeze_compiler_publication(&mut a,&inputs,RebuildAdmissionRole::RelocatableModule,0,
        Some(&RebuildPublicationAuthority::provision())),Err(PublicationError::Binding));
    assert!(k.compiler_publications.jobs.is_empty());assert!(a.publication.is_none());
    let mut wrong=policy;wrong.nesting+=1;
    let wrong_profile=publication_profile(wrong,k.fabric.compiler_source_policy,k.fabric.compiler_run_config,k.fabric.locale_limits,k.fabric.stdio_limits);
    inputs.profile=sealed(&mut k,&wrong_profile);
    assert_eq!(k.freeze_compiler_publication(&mut a,&inputs,RebuildAdmissionRole::RelocatableModule,0,
        Some(&RebuildPublicationAuthority::provision())),Err(PublicationError::Binding));
    assert!(k.compiler_publications.jobs.is_empty());assert!(a.publication.is_none());
    inputs.profile=good;
    // Same geometry with a changed runtime budget is also a changed selection.
    k.fabric.structure_limits.scratch_bytes+=1;
    assert_eq!(k.freeze_compiler_publication(&mut a,&inputs,RebuildAdmissionRole::RelocatableModule,0,
        Some(&RebuildPublicationAuthority::provision())),Err(PublicationError::Binding));
    k.fabric.structure_limits=policy;
    let job=freeze(&mut k,&mut a,&inputs);
    k.fabric.structure_limits.compiler_live_locals+=1;
    assert_eq!(k.recheck_compiler_job_pin(job,None),Err(PublicationError::Binding));
    k.fabric.structure_limits=policy;
    let h=retain(&mut k,&mut a);ready(&mut k,&h);
    k.fabric.structure_limits.call_depth+=1;
    assert_eq!(k.refresh_compiler_publication_epoch(&h,0,Some(&RebuildPublicationAuthority::provision())),Err(PublicationError::Binding));
    assert_eq!(publish(&mut k,&h),Err(PublicationError::Binding));
    assert_eq!(k.compiler_publication_epoch(),0);
    k.fabric.structure_limits=policy;
    let epoch=publish(&mut k,&h).unwrap();
    assert!(k.compiler_publication_receipt(epoch).is_some());
    k.fabric.structure_limits.tracked_objects+=1;
    assert!(k.compiler_publication_receipt(epoch).is_none());
    let mut out=vec![0xa5;bytes.len()];
    assert_eq!(k.read_compiler_publication(epoch,0,&mut out),Err(PublicationError::Binding));
    assert_eq!(out,vec![0xa5;bytes.len()]);
    k.fabric.structure_limits=policy;
    k.read_compiler_publication(epoch,0,&mut out).unwrap();assert_eq!(out,bytes);
}

#[test]
fn tc137_publication_binds_source_and_execution_policy_from_load_through_receipt() {
    for change_run in [false,true] {
        let mut k=machine();let(mut a,i,bytes)=setup(&mut k);
        let source=k.fabric.compiler_source_policy;let run=k.fabric.compiler_run_config;
        if change_run {k.fabric.compiler_run_config.compile_dispatches+=1;}
        else {k.fabric.compiler_source_policy.application+=1;}
        assert_eq!(k.freeze_compiler_publication(&mut a,&i,RebuildAdmissionRole::RelocatableModule,0,
            Some(&RebuildPublicationAuthority::provision())),Err(PublicationError::Binding));
        assert_eq!(k.compiler_publication_epoch(),0);assert!(a.publication.is_none());
        k.fabric.compiler_source_policy=source;k.fabric.compiler_run_config=run;
        let job=freeze(&mut k,&mut a,&i);
        if change_run {k.fabric.compiler_run_config.link_dispatches+=1;}
        else {k.fabric.compiler_source_policy.service+=1;}
        assert_eq!(k.recheck_compiler_job_pin(job,None),Err(PublicationError::Binding));
        k.fabric.compiler_source_policy=source;k.fabric.compiler_run_config=run;
        let h=retain(&mut k,&mut a);ready(&mut k,&h);
        if change_run {k.fabric.compiler_run_config.application_output_bytes+=4096;}
        else {k.fabric.compiler_source_policy.bootstrap+=1;}
        assert_eq!(publish(&mut k,&h),Err(PublicationError::Binding));
        assert_eq!(k.compiler_publication_epoch(),0);
        k.fabric.compiler_source_policy=source;k.fabric.compiler_run_config=run;
        let epoch=publish(&mut k,&h).unwrap();
        if change_run {k.fabric.compiler_run_config.bootstrap_functions+=1;}
        else {k.fabric.compiler_source_policy.producer+=1;}
        assert!(k.compiler_publication_receipt(epoch).is_none());
        let mut out=vec![0xa5;bytes.len()];
        assert_eq!(k.read_compiler_publication(epoch,0,&mut out),Err(PublicationError::Binding));
        assert_eq!(out,vec![0xa5;bytes.len()]);
        k.fabric.compiler_source_policy=source;k.fabric.compiler_run_config=run;
        k.read_compiler_publication(epoch,0,&mut out).unwrap();assert_eq!(out,bytes);
    }
}

#[test]
fn tc138_publication_rejects_changed_control_and_workspace_policy() {
    let mut k=machine();let (mut a,i,bytes)=setup(&mut k);
    let selected=k.fabric.compiler_run_config;
    k.fabric.compiler_run_config.control_depth+=1;
    assert_eq!(k.freeze_compiler_publication(&mut a,&i,RebuildAdmissionRole::RelocatableModule,0,
        Some(&RebuildPublicationAuthority::provision())),Err(PublicationError::Binding));
    k.fabric.compiler_run_config=selected;
    let job=freeze(&mut k,&mut a,&i);
    k.fabric.compiler_run_config.workspace_bytes+=4096;
    assert_eq!(k.recheck_compiler_job_pin(job,None),Err(PublicationError::Binding));
    k.fabric.compiler_run_config=selected;
    let h=retain(&mut k,&mut a);ready(&mut k,&h);
    k.fabric.compiler_run_config.control_work+=1;
    assert_eq!(publish(&mut k,&h),Err(PublicationError::Binding));
    assert_eq!(k.compiler_publication_epoch(),0);
    k.fabric.compiler_run_config=selected;let epoch=publish(&mut k,&h).unwrap();
    k.fabric.compiler_run_config.service_retries+=1;
    let mut out=vec![0xa5;bytes.len()];
    assert_eq!(k.read_compiler_publication(epoch,0,&mut out),Err(PublicationError::Binding));
    assert_eq!(out,vec![0xa5;bytes.len()]);
    k.fabric.compiler_run_config=selected;
    k.read_compiler_publication(epoch,0,&mut out).unwrap();assert_eq!(out,bytes);
}

#[test]
fn tc144_publication_binds_every_selected_call_limit(){
    let mut k=machine();let(mut a,i,bytes)=setup(&mut k);
    let selected=k.fabric.compiler_run_config;
    k.fabric.compiler_run_config.call_arguments+=1;
    assert_eq!(k.freeze_compiler_publication(&mut a,&i,RebuildAdmissionRole::RelocatableModule,0,
        Some(&RebuildPublicationAuthority::provision())),Err(PublicationError::Binding));
    k.fabric.compiler_run_config=selected;let job=freeze(&mut k,&mut a,&i);
    k.fabric.compiler_run_config.call_packet_bytes+=16;
    assert_eq!(k.recheck_compiler_job_pin(job,None),Err(PublicationError::Binding));
    k.fabric.compiler_run_config=selected;let h=retain(&mut k,&mut a);ready(&mut k,&h);
    k.fabric.compiler_run_config.call_signature_bytes+=8;
    assert_eq!(publish(&mut k,&h),Err(PublicationError::Binding));assert_eq!(k.compiler_publication_epoch(),0);
    k.fabric.compiler_run_config=selected;let epoch=publish(&mut k,&h).unwrap();
    k.fabric.compiler_run_config.call_validation_steps+=1;
    let mut out=vec![0xa5;bytes.len()];assert!(k.compiler_publication_receipt(epoch).is_none());
    assert_eq!(k.read_compiler_publication(epoch,0,&mut out),Err(PublicationError::Binding));
    assert_eq!(out,vec![0xa5;bytes.len()]);k.fabric.compiler_run_config=selected;
    k.read_compiler_publication(epoch,0,&mut out).unwrap();assert_eq!(out,bytes);
}
