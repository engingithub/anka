use super::*;
fn setup()->(Kernel,usize,Instance){
    let (mut k,_,_)=crate::anka64::os::compiler_retry::service::realm().unwrap();
    let index=k.compiler_candidate_custodian().unwrap().process.slot;
    let state=k.create_locale_instance(index).unwrap();(k,index,state)
}
fn request(op:u64,handle:Option<ScopedPointer>,arg:Option<ScopedPointer>)->([u64;16],[Option<ScopedPointer>;6]){
    let mut w=[0;16];let mut k=[None;6];w[0]=34;w[1]=op;
    for (reg,p) in [(2,handle),(4,arg)] {if let Some(p)=p{w[reg..reg+2].copy_from_slice(&p.words());k[reg/2]=Some(p);}}
    (w,k)
}
#[test]
fn tc142_locale_policy_is_explicit_validated_and_publication_bound(){
    let text=include_str!("../../../../config/locale.conf");let policy=LocaleLimits::parse(text).unwrap();
    for bad in [text.replace("handles=256","handles=0"),format!("{text}\nhandles=12\n"),format!("{text}\nunknown=1\n"),text.replace("default_locale=C","default_locale=host")] {assert!(LocaleLimits::parse(&bad).is_err());}
    let shapes=crate::anka64::structures::StructureLimits::default();let run=crate::anka64::compiler_run_config::CompilerRunConfig::from_environment().unwrap();
    let bind=|p|crate::anka64::compiler_adapter::profile_bytes_for_policy(shapes,run.source_policy(),run,p,crate::anka64::os::stdio::StdioLimits::selected().unwrap());
    let before=bind(policy);let mut changed=policy;changed.work_steps+=1;assert_ne!(before,bind(changed));
    changed=policy;changed.table_bytes+=1;assert_ne!(before,bind(changed));changed=policy;changed.default_utf8=true;assert_ne!(before,bind(changed));
}
#[test]
fn tc142_locale_handles_are_owned_immutable_consumed_and_bounded(){
    let (mut k,idx,mut s)=setup();assert_eq!(s.profile(None),Ok(0));
    let name=k.locale_snapshot(idx,&mut s,b"C.UTF-8\0",&[]).unwrap();
    let (w,t)=request(1+(63<<8),None,Some(name));let first=k.locale_reference(idx,&mut s,&w,&t).unwrap().unwrap();
    assert_eq!(s.profile(Some(first)),Ok(63));let (w,t)=request(2,Some(first),None);
    let copy=k.locale_reference(idx,&mut s,&w,&t).unwrap().unwrap();assert_ne!(first,copy);
    let (w,t)=request(3,Some(copy),None);assert_eq!(k.locale_reference(idx,&mut s,&w,&t),Ok(Some(s.global)));assert_eq!(s.profile(None),Ok(63));
    let (w,t)=request(4,Some(copy),None);assert_eq!(k.locale_reference(idx,&mut s,&w,&t),Err(4));
    let (w,t)=request(3,Some(s.global),None);k.locale_reference(idx,&mut s,&w,&t).unwrap();
    let (w,t)=request(1,Some(first),None);let next=k.locale_reference(idx,&mut s,&w,&t).unwrap().unwrap();
    assert_ne!(first,next);assert!(k.fabric.scoped_pointers.opaque_owner(first).is_none());assert_eq!(s.profile(Some(next)),Ok(63));
    let (w,t)=request(2,Some(first),None);assert_eq!(k.locale_reference(idx,&mut s,&w,&t),Err(4));
    let foreign=k.fabric.scoped_pointers.issue_opaque(AllocationOwner{context:s.owner.context+1,..s.owner}).unwrap();
    let (w,t)=request(2,Some(foreign),None);assert_eq!(k.locale_reference(idx,&mut s,&w,&t),Err(4));
    s.limits.handles=s.handles.len();let (w,t)=request(2,Some(next),None);assert_eq!(k.locale_reference(idx,&mut s,&w,&t),Err(5));assert_eq!(s.profile(Some(next)),Ok(63));
    let owner=s.owner;let lease=s.storage;k.locale_instances.push(s);k.discard_locales_owned_by(owner);
    assert!(k.fabric.scoped_pointers.opaque_owner(next).is_none());assert!(k.fabric.scoped_pointers.check_host_storage(lease,owner,k.fabric.scoped_pointers.revision()).is_err());
}
#[test]
fn tc142_locale_query_is_readonly_revoked_and_failed_update_preserves_selection(){
    let (mut k,idx,mut s)=setup();let first=k.locale_snapshot(idx,&mut s,b"C\0",&[]).unwrap();
    assert!(k.fabric.check_heap_string_span(s.owner,k.processes[idx].core.agent,first,1,false).is_ok());
    assert!(k.fabric.check_heap_string_span(s.owner,k.processes[idx].core.agent,first,1,true).is_err());
    let next=k.locale_snapshot(idx,&mut s,b"C.UTF-8\0",&[]).unwrap();assert_ne!(first,next);
    assert!(k.fabric.check_heap_string_span(s.owner,k.processes[idx].core.agent,first,1,false).is_err());
    s.limits.table_bytes=identity::UNICODE_TABLE_BYTES-1;let (w,t)=request(7+(6<<8),None,Some(next));
    assert_eq!(k.locale_reference(idx,&mut s,&w,&t),Err(5));assert_eq!(s.selection,0);
    assert!(k.fabric.check_heap_string_span(s.owner,k.processes[idx].core.agent,next,1,false).is_ok());
    let owner=s.owner;k.locale_instances.push(s);k.discard_locales_owned_by(owner);
}
