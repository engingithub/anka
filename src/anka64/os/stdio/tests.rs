use super::*;
fn setup()->(Kernel,usize,Instance){
    let (mut k,_,_)=crate::anka64::os::compiler_retry::service::realm().unwrap();
    let idx=k.compiler_candidate_custodian().unwrap().process.slot;
    let s=k.stdio_instance(idx).unwrap();(k,idx,s)
}
#[test]
fn tc145_stdio_policy_strict_and_every_limit_bound(){
    let text=include_str!("../../../../config/stdio.conf");let p=StdioLimits::parse(text).unwrap();
    for bad in [text.replace("streams=128","streams=0"),text.replace("version=1","version=2"),
        text.replace("retained=33554432","retained=1"),format!("{text}\nunknown=1\n"),format!("{text}\nwork=1\n"),
        text.replace("work=100000000","work=18446744073709551615"),text.replace("pushback=16\n","")] {
        assert!(StdioLimits::parse(&bad).is_err(),"{bad}");
    }
    assert!(StdioLimits::parse(&text.replace("buffer=65536","buffer=0").replace("output=8388608","output=0")).is_ok());
    let run=crate::anka64::compiler_run_config::CompilerRunConfig::from_environment().unwrap();
    let shapes=crate::anka64::structures::StructureLimits::default();
    let locale=crate::anka64::os::locales::LocaleLimits::selected().unwrap();
    let binding=|p|crate::anka64::compiler_adapter::profile_bytes_for_policy(shapes,run.source_policy(),run,locale,p);
    let published=|p|crate::anka64::os::compiler_retry::publication::publication_profile(shapes,run.source_policy(),run,locale,p);
    for i in 0..p.values.len(){let mut changed=p;changed.values[i]+=1;assert_ne!(binding(p),binding(changed));assert_ne!(published(p),published(changed));}
}
#[test]
fn tc145_stdio_leases_refuse_foreign_stale_and_over_budget_without_mutation(){
    let(mut k,idx,mut s)=setup();let base=s.used;
    let token=k.stdio_ref(idx,&mut s,None,None,6,17).unwrap().unwrap();assert_eq!(s.used,base+17);
    let before=s.used;s.limits.values[7]=before;
    assert_eq!(k.stdio_ref(idx,&mut s,None,None,6,1),Err(()));assert_eq!(s.used,before);
    let foreign=k.fabric.scoped_pointers.issue_opaque(AllocationOwner{context:s.owner.context+1,..s.owner}).unwrap();
    assert_eq!(k.stdio_value(idx,&mut s,Some(foreign),None,6,0),Err(()));assert_eq!(s.used,before);
    assert_eq!(k.stdio_value(idx,&mut s,Some(token),None,6,0),Ok(0));assert_eq!(s.used,base);
    assert_eq!(k.stdio_value(idx,&mut s,Some(token),None,6,0),Err(()));assert_eq!(s.used,base);
    let owner=s.owner;let storage=s.storage;k.stdio_instances.push(s);k.discard_stdio_owned_by(owner);
    assert!(k.fabric.scoped_pointers.check_host_storage(storage,owner,k.fabric.scoped_pointers.revision()).is_err());
}
#[test]
fn tc145_stdio_count_and_cleanup_keep_pending_leases_charged(){
    let(mut k,idx,mut s)=setup();s.limits.values[10]=1;
    let token=k.stdio_ref(idx,&mut s,None,None,6,29).unwrap().unwrap();let used=s.used;
    assert_eq!(k.stdio_ref(idx,&mut s,None,None,6,0),Err(()));assert_eq!(s.used,used);
    assert_eq!(k.stdio_value(idx,&mut s,None,None,7,0),Ok(used));
    assert_eq!(k.stdio_value(idx,&mut s,None,None,0,10),Ok(1));
    let owner=s.owner;k.stdio_instances.push(s);k.discard_stdio_owned_by(owner);
    assert!(k.fabric.scoped_pointers.opaque_owner(token).is_none());
    k.discard_stdio_owned_by(owner);assert!(k.stdio_instances.is_empty());
}
