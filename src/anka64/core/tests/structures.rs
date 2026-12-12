//! TC135 failure atomicity and provenance, independent of the guest compiler.
use super::*;
use crate::anka64::{fabric::AggregateShape,scoped_pointers::ScopedPointer};
fn shape(size:u64,leaves:&[(u64,u64,u64)])->AggregateShape {
    let mut bytes=vec![];
    for word in [135,size,leaves.len() as u64] {bytes.extend(word.to_le_bytes());}
    for &(offset,length,kind) in leaves {for word in [offset,length,kind] {bytes.extend(word.to_le_bytes());}}
    bytes.push(0);AggregateShape::decode(&bytes,crate::anka64::structures::StructureLimits::default()).unwrap()
}
fn locals()->(Fabric,Anka64Core,ScopedPointer,ScopedPointer) {
    let (mut f,_,_,domain,mut c)=setup();f.register_agent(c.agent,AgentKind::Cpu(CoreId(0)),domain);
    let scope=f.scoped_pointers.enter_scope_for(c.context_id).unwrap();
    c.register_local_pointer(&mut f,scope,R4,0x8000,32,true).unwrap();
    let a=c.captured_pointer(R4).unwrap().unwrap();
    c.register_local_pointer(&mut f,scope,R6,0x8040,32,true).unwrap();
    let b=c.captured_pointer(R6).unwrap().unwrap();(f,c,a,b)
}
#[test]
fn tc135_member_view_preserves_identity_and_cannot_widen() {
    let (mut f,mut c,a,_)=locals();let view=c.aggregate_view(&f,a,8,8).unwrap();
    assert_eq!(view.words()[0],a.words()[0]);assert_eq!(view.words()[1],8);
    assert!(c.aggregate_view(&f,view,0,16).is_err());
    assert!(f.scoped_pointers.add(view,c.domain.0,-1).is_err());
    assert!(f.scoped_pointers.add(view,c.domain.0,9).is_err());
    let end=f.scoped_pointers.add(view,c.domain.0,8).unwrap();
    c.install_pointer(R4,Some(end)).unwrap();assert!(c.pointer_read(&mut f,R4,Width::Byte).is_err());
    c.install_pointer(R4,Some(view)).unwrap();c.pointer_write(&mut f,R4,Width::Double,42u64.to_le_bytes().to_vec()).unwrap();
    assert_eq!(f.read_physical(0x10008,8),42u64.to_le_bytes());
}
#[test]
fn tc135_late_leaf_denial_preserves_entire_destination_and_tags() {
    let (mut f,mut c,a,b)=locals();let layout=shape(32,&[(0,8,0),(16,16,1)]);
    let src=c.aggregate_region(&f,a,32,false).unwrap();let dst=c.aggregate_region(&f,b,32,true).unwrap();
    f.write_physical(0x10040,&[0xa5;32]);f.write_physical(0x10000,&[0;32]);
    f.write_physical(0x10000,&42u64.to_le_bytes());f.write_physical(0x10010,&[1;16]);
    c.install_pointer(R8,Some(a)).unwrap();c.pointer_store(&mut f,R8,0x8050).unwrap();
    let before=f.read_physical(0x10040,32).to_vec();
    assert!(f.aggregate_copy(dst,Some(src),&layout).is_err());assert_eq!(f.read_physical(0x10040,32),before);
    c.pointer_load(&mut f,R10,0x8050).unwrap();assert_eq!(c.captured_pointer(R10).unwrap(),Some(a));
    f.write_physical(0x10010,&[0;16]);f.aggregate_copy(dst,Some(src),&layout).unwrap();
    assert_eq!(f.read_physical(0x10040,8),42u64.to_le_bytes());
    assert_eq!(f.read_physical(0x10048,8),[0xa5;8]); // padding is not a member
    assert_eq!(f.read_physical(0x10050,16),[0;16]);
}
#[test]
fn tc135_confidentiality_zero_fill_does_not_initialize_automatic_members() {
    let (mut f,c,a,b)=locals();let layout=shape(32,&[(0,8,0),(16,16,1)]);
    let src=c.aggregate_region(&f,a,32,false).unwrap();let dst=c.aggregate_region(&f,b,32,true).unwrap();
    f.register_aggregate(a,c.domain,c.context_id,src).unwrap();
    assert!(f.aggregate_copy(dst,Some(src),&layout).is_err());
    f.write_physical(0x10000,&42u64.to_le_bytes());assert!(f.aggregate_copy(dst,Some(src),&layout).is_err());
    f.write_physical(0x10010,&[0;16]);f.aggregate_copy(dst,Some(src),&layout).unwrap();
    f.aggregate_copy(src,Some(src),&layout).unwrap();
    f.structure_limits.scratch_bytes=1;let before=f.read_physical(0x10040,32).to_vec();
    assert!(f.aggregate_copy(dst,Some(src),&layout).is_err());assert_eq!(f.read_physical(0x10040,32),before);
}
#[test]
fn tc135_partial_overlap_is_refused_before_first_write() {
    let (mut f,c,a,_)=locals();let layout=shape(24,&[(0,24,0)]);
    let src=c.aggregate_region(&f,a,24,false).unwrap();
    let p=f.scoped_pointers.add(a,c.domain.0,8).unwrap();let dst=c.aggregate_region(&f,p,24,true).unwrap();
    f.write_physical(0x10000,&[9;32]);let before=f.read_physical(0x10000,32).to_vec();
    assert!(f.aggregate_copy(dst,Some(src),&layout).is_err());assert_eq!(f.read_physical(0x10000,32),before);
}
#[test]
fn tc135_copy_preserves_a_stale_pointer_without_reviving_it() {
    let (mut f,mut c,a,b)=locals();let layout=shape(32,&[(0,8,0),(16,16,1)]);
    let inner=f.scoped_pointers.enter_scope_for(c.context_id).unwrap();
    c.register_local_pointer(&mut f,inner,R8,0x8080,8,true).unwrap();
    c.pointer_store(&mut f,R8,0x8010).unwrap();f.scoped_pointers.leave_scope(inner).unwrap();
    let src=c.aggregate_region(&f,a,32,false).unwrap();let dst=c.aggregate_region(&f,b,32,true).unwrap();
    f.aggregate_copy(dst,Some(src),&layout).unwrap();
    assert_eq!(f.read_physical(0x10010,16),f.read_physical(0x10050,16));
    assert!(c.pointer_load(&mut f,R4,0x8050).is_err());
}

#[test]
fn tc135_shape_rejects_malformed_partial_and_overlapping_pointer_leaves() {
    for leaves in [vec![(0,8,1)],vec![(8,16,1)],vec![(0,24,0),(16,16,1)],vec![(0,33,0)],vec![(0,0,0)],vec![(0,8,2)]] {
        let mut bytes=vec![];
        for n in [135u64,32,leaves.len() as u64] {bytes.extend(n.to_le_bytes());}
        for (offset,length,kind) in leaves {for n in [offset as u64,length as u64,kind as u64] {bytes.extend(n.to_le_bytes());}}
        bytes.push(0);
        assert!(AggregateShape::decode(&bytes,crate::anka64::structures::StructureLimits::default()).is_err());
    }
}

#[test]
fn tc135_tracking_refusal_preserves_storage_and_retirement_reuses_capacity() {
    let (mut f,_,_,domain,mut c)=setup();
    f.register_agent(c.agent,AgentKind::Cpu(CoreId(0)),domain);
    f.structure_limits.tracked_objects=1;
    for _ in 0..3 {
        let scope=f.scoped_pointers.enter_scope_for(c.context_id).unwrap();
        c.register_local_pointer(&mut f,scope,R4,0x8000,32,true).unwrap();
        c.register_local_pointer(&mut f,scope,R6,0x8040,32,true).unwrap();
        let a=c.captured_pointer(R4).unwrap().unwrap();let b=c.captured_pointer(R6).unwrap().unwrap();
        let src=c.aggregate_region(&f,a,32,true).unwrap();let dst=c.aggregate_region(&f,b,32,true).unwrap();
        f.register_aggregate(a,c.domain,c.context_id,src).unwrap();
        f.write_physical(0x10000,&[0xa5;96]);let before=f.read_physical(0x10000,96).to_vec();
        assert!(f.register_aggregate(b,c.domain,c.context_id,dst).is_err());
        assert_eq!(f.read_physical(0x10000,96),before);
        f.retire_pointer_frame(scope,&[a,b]).unwrap();
    }
}
