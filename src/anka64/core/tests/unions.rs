//! TC142 real fabric/core checks; native emitter fixtures are separate.
use super::*;
use crate::anka64::scoped_pointers::ScopedPointer;
fn descriptor()->Vec<u8>{
    let rows=[[0,32,2],[0,8,3],[0,8,0],[0,0,4],[0,16,3],[0,16,1],[0,0,4],[0,0,5]];
    let mut b=Vec::new();for v in [142u64,32,rows.len() as u64]{b.extend(v.to_le_bytes());}
    for row in rows{for v in row{b.extend((v as u64).to_le_bytes());}}b.push(0);b
}
fn setup_union()->(Fabric,Anka64Core,ScopedPointer,ScopedPointer,ScopedPointer){
    let (mut f,_,_,domain,mut c)=setup();f.register_agent(c.agent,AgentKind::Cpu(CoreId(0)),domain);
    let scope=f.scoped_pointers.enter_scope_for(c.context_id).unwrap();
    c.register_local_pointer(&mut f,scope,R4,0x8000,32,true).unwrap();
    let root=c.captured_pointer(R4).unwrap().unwrap();let region=c.aggregate_region(&f,root,32,false).unwrap();
    f.register_aggregate(root,domain,c.context_id,region).unwrap();
    let scalar=f.union_view(root,domain,c.context_id,region,&descriptor(),0).unwrap();
    let ptr=f.union_view(root,domain,c.context_id,region,&descriptor(),1).unwrap();(f,c,root,scalar,ptr)
}
#[test]
fn tc142_union_zero_scalar_never_forges_typed_null(){
    let (mut f,mut c,_,scalar,ptr)=setup_union();
    c.install_pointer(R4,Some(scalar)).unwrap();c.pointer_write(&mut f,R4,Width::Double,vec![0;8]).unwrap();
    assert!(f.check_union_access(ptr,16,false,true).is_err());
    c.install_pointer(R6,Some(ptr)).unwrap();c.install_pointer(R8,None).unwrap();
    c.pointer_store_indirect(&mut f,R8,R6,0).unwrap();
    c.pointer_load_indirect(&mut f,R10,R6,0).unwrap();assert_eq!(c.captured_pointer(R10).unwrap(),None);
    assert!(f.check_union_access(scalar,8,false,false).is_err());
}
#[test]
fn tc142_union_byte_overwrite_destroys_null_marker_and_copy_denial_is_atomic(){
    let (mut f,mut c,root,scalar,ptr)=setup_union();
    c.install_pointer(R6,Some(ptr)).unwrap();c.install_pointer(R8,None).unwrap();c.pointer_store_indirect(&mut f,R8,R6,0).unwrap();
    c.string_byte(&mut f,ptr,Some(0)).unwrap();assert!(f.check_union_access(ptr,16,false,true).is_err());
    let scope=f.scoped_pointers.enter_scope_for(c.context_id).unwrap();c.register_local_pointer(&mut f,scope,R4,0x8040,32,true).unwrap();
    let dst=c.captured_pointer(R4).unwrap().unwrap();let to=c.aggregate_region(&f,dst,32,true).unwrap();let from=c.aggregate_region(&f,root,32,false).unwrap();
    let old=f.read_physical(0x10040,32).to_vec();
    assert!(f.union_aggregate_copy(dst,c.domain,c.context_id,to,Some(from),&descriptor()).is_err());
    assert_eq!(f.read_physical(0x10040,32),old);
    c.install_pointer(R4,Some(scalar)).unwrap();c.pointer_write(&mut f,R4,Width::Double,42u64.to_le_bytes().to_vec()).unwrap();
    f.union_aggregate_copy(dst,c.domain,c.context_id,to,Some(from),&descriptor()).unwrap();
    let v=f.union_view(dst,c.domain,c.context_id,to,&descriptor(),0).unwrap();c.install_pointer(R4,Some(v)).unwrap();
    assert_eq!(c.pointer_read(&mut f,R4,Width::Double).unwrap(),42u64.to_le_bytes());
}
#[test]
fn tc142_union_resource_refusal_never_changes_bytes(){
    let (mut f,mut c,root,_,_)=setup_union();let region=c.aggregate_region(&f,root,32,false).unwrap();
    let before=f.read_physical(0x10000,32).to_vec();let scratch=f.structure_limits.scratch_bytes;f.structure_limits.scratch_bytes=1;
    assert!(f.union_aggregate_copy(root,c.domain,c.context_id,region,None,&descriptor()).is_err());
    assert_eq!(f.read_physical(0x10000,32),before);
    // One aggregate, one union state and two member views consume four records.
    // A later ordinary aggregate must see that same combined admission count.
    f.structure_limits.scratch_bytes=scratch;f.structure_limits.tracked_objects=4;
    let scope=f.scoped_pointers.enter_scope_for(c.context_id).unwrap();
    c.register_local_pointer(&mut f,scope,R4,0x8040,32,true).unwrap();
    let next=c.captured_pointer(R4).unwrap().unwrap();let area=c.aggregate_region(&f,next,32,false).unwrap();
    assert!(f.register_aggregate(next,c.domain,c.context_id,area).is_err());
    c.retire_all_pointer_frames(&mut f);
}

#[test]
fn tc168_order_checks_active_ancestry_without_reading_a_value() {
    let (mut f, mut c, _, scalar, ptr) = setup_union();
    c.install_pointer(R4, Some(scalar)).unwrap();
    c.pointer_write(&mut f, R4, Width::Double, vec![0;8]).unwrap();
    assert_eq!(c.protected_pointer_order(&f, 11, scalar, scalar), Ok(1));
    assert!(c.protected_pointer_order(&f, 11, ptr, ptr).is_err());
    c.install_pointer(R6, Some(ptr)).unwrap();
    c.install_pointer(R8, None).unwrap();
    c.pointer_store_indirect(&mut f, R8, R6, 0).unwrap();
    assert!(c.protected_pointer_order(&f, 11, scalar, scalar).is_err());
    assert_eq!(c.protected_pointer_order(&f, 10, ptr, ptr), Ok(0));
}

#[test]
fn tc169_difference_requires_active_ancestry() {
    let (mut f, mut c, _, scalar, ptr) = setup_union();
    c.install_pointer(R4, Some(scalar)).unwrap();
    c.pointer_write(&mut f, R4, Width::Double, vec![0;8]).unwrap();
    assert_eq!(c.protected_pointer_difference(&f, scalar, scalar, 8), Ok(0));
    assert!(c.protected_pointer_difference(&f, ptr, ptr, 16).is_err());
    c.install_pointer(R6, Some(ptr)).unwrap();
    c.install_pointer(R8, None).unwrap();
    c.pointer_store_indirect(&mut f, R8, R6, 0).unwrap();
    assert!(c.protected_pointer_difference(&f, scalar, scalar, 8).is_err());
    assert_eq!(c.protected_pointer_difference(&f, ptr, ptr, 16), Ok(0));
}
