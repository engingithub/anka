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

#[test]
fn tc156_masked_access_and_copy_preserve_initialization_and_padding() {
    let (mut f,c,a,b)=locals();
    let src=c.aggregate_region(&f,a,32,true).unwrap();
    let dst=c.aggregate_region(&f,b,32,true).unwrap();
    f.write_physical(0x10000,&[0xa5;32]);f.write_physical(0x10040,&[0x5a;32]);
    f.register_aggregate(a,c.domain,c.context_id,src).unwrap();
    let unit=c.aggregate_view(&f,a,0,8).unwrap();
    let first=3|(8<<13);let second=4|(3<<7)|(8<<13)|(1<<17);
    let layout=shape(32,&[(0,8,7|(3<<8)),(0,8,7|(4<<8)|(3<<15))]);
    assert!(c.checked_bit_field(&mut f,unit,first,None,0,0).is_err());
    assert_eq!(c.checked_bit_field(&mut f,unit,first,Some(7),0,0),Ok(7));
    assert!(c.checked_bit_field(&mut f,unit,second,None,0,0).is_err());
    assert!(f.aggregate_copy(dst,Some(src),&layout).is_err());
    assert_eq!(f.read_physical(0x10040,32),[0x5a;32]);
    assert_eq!(c.checked_bit_field(&mut f,unit,second,Some((-2i64) as u64),0,0),Ok((-2i64) as u64));
    assert_eq!(c.checked_bit_field(&mut f,unit,first,Some(1),21,2),Ok(7));
    assert_eq!(c.checked_bit_field(&mut f,unit,first,None,0,0),Ok(0));
    assert_eq!(f.read_physical(0x10000,1),[0xf0]);
    f.aggregate_copy(dst,Some(src),&layout).unwrap();
    assert_eq!(f.read_physical(0x10040,1),[0x70]); // high padding remains destination-owned
    assert_eq!(f.read_physical(0x10041,31),[0x5a;31]);
    assert!(c.checked_bit_field(&mut f,a,first,None,0,0).is_err()); // not narrowed
    assert!(c.checked_bit_field(&mut f,unit,65|(8<<13),Some(1),0,0).is_err());
}

#[test]
fn tc156_denials_preserve_tags_payload_and_checked_arithmetic() {
    let (mut f,mut c,a,b)=locals();
    let unit=c.aggregate_view(&f,a,0,8).unwrap();
    c.install_pointer(R8,Some(b)).unwrap();c.pointer_store(&mut f,R8,0x8000).unwrap();
    let before=f.read_physical(0x10000,16).to_vec();
    let descriptor=3|(8<<13);
    assert!(c.checked_bit_field(&mut f,unit,descriptor,None,0,0).is_err());
    assert!(c.checked_bit_field(&mut f,unit,descriptor,Some(7),0,0).is_err());
    assert_eq!(f.read_physical(0x10000,16),before);
    c.pointer_load(&mut f,R10,0x8000).unwrap();assert_eq!(c.captured_pointer(R10).unwrap(),Some(b));
    let scalar=c.aggregate_view(&f,b,0,8).unwrap();let signed=64|(8<<13)|(1<<17);
    assert_eq!(c.checked_bit_field(&mut f,scalar,signed,Some(i64::MAX as u64),0,0),Ok(i64::MAX as u64));
    for (op,rhs) in [(21,1),(51,0),(31,64)] {
        assert!(c.checked_bit_field(&mut f,scalar,signed,Some(rhs),op,0).is_err());
        assert_eq!(c.checked_bit_field(&mut f,scalar,signed,None,0,0),Ok(i64::MAX as u64));
    }
    let inner=f.scoped_pointers.enter_scope_for(c.context_id).unwrap();
    c.register_local_pointer(&mut f,inner,R8,0x8080,8,true).unwrap();
    let stale=c.aggregate_view(&f,c.captured_pointer(R8).unwrap().unwrap(),0,8).unwrap();
    f.scoped_pointers.leave_scope(inner).unwrap();
    assert!(c.checked_bit_field(&mut f,stale,descriptor,Some(1),0,0).is_err());
}

#[test]
fn tc168_order_exact_views_and_current_context() {
    let (f, mut c, a, b) = locals();
    let end = f.scoped_pointers.add(a, c.domain.0, 32).unwrap();
    let full = a.narrow(0, 32).unwrap();
    let inner = a.narrow(8, 8).unwrap();
    let inner_end = f.scoped_pointers.add(inner, c.domain.0, 8).unwrap();
    let other = a.narrow(16, 8).unwrap();
    let before = f.scoped_pointers.revision();
    for (op, forward, reverse, equal) in [(10,1,0,0), (11,1,0,1), (12,0,1,0), (13,0,1,1)] {
        assert_eq!(c.protected_pointer_order(&f, op, a, end), Ok(forward));
        assert_eq!(c.protected_pointer_order(&f, op, end, a), Ok(reverse));
        assert_eq!(c.protected_pointer_order(&f, op, end, end), Ok(equal));
        assert_eq!(c.protected_pointer_order(&f, op, inner, inner_end), Ok(forward));
        for (x,y) in [(a,b), (a,full), (inner,full), (inner_end,other)] {
            assert!(c.protected_pointer_order(&f, op, x, y).is_err());
            assert!(c.protected_pointer_order(&f, op, y, x).is_err());
        }
    }
    assert_eq!(inner_end.words(), other.words());
    assert!(c.protected_pointer_order(&f, 14, a, a).is_err());
    c.context_id ^= 1;
    assert!(c.protected_pointer_order(&f, 10, a, end).is_err());
    assert_eq!(f.scoped_pointers.revision(), before);
}

#[test]
fn tc169_difference_exact_views_and_current_context() {
    let (f, mut c, a, b) = locals();
    let end = f.scoped_pointers.add(a, c.domain.0, 32).unwrap();
    let full = a.narrow(0, 32).unwrap();
    let inner = a.narrow(8, 8).unwrap();
    let inner_end = f.scoped_pointers.add(inner, c.domain.0, 8).unwrap();
    let other = a.narrow(16, 8).unwrap();
    let before = f.scoped_pointers.revision();
    assert_eq!(c.protected_pointer_difference(&f, end, a, 8), Ok(4));
    assert_eq!(c.protected_pointer_difference(&f, a, end, 8), Ok((-4i64) as u64));
    assert_eq!(c.protected_pointer_difference(&f, end, end, 8), Ok(0));
    assert_eq!(c.protected_pointer_difference(&f, inner_end, inner, 8), Ok(1));
    for (x, y) in [(a, b), (a, full), (inner, full), (inner_end, other)] {
        assert!(c.protected_pointer_difference(&f, x, y, 1).is_err());
        assert!(c.protected_pointer_difference(&f, y, x, 1).is_err());
    }
    assert!(c.protected_pointer_difference(&f, end, a, 3).is_err());
    assert!(c.protected_pointer_difference(&f, a, a, 0).is_err());
    c.context_id ^= 1;
    assert!(c.protected_pointer_difference(&f, a, end, 8).is_err());
    assert_eq!(f.scoped_pointers.revision(), before);
}
