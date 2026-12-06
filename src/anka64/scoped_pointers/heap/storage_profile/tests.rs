use super::*;
fn owner(slot:usize)->AllocationOwner {
    AllocationOwner{process:ProcessKey{slot,generation:0},context:100+slot as u64,domain:DomainId(1)}
}
fn table()->ScopedPointers {
    ScopedPointers::with_limits(RegistryLimits{slots:32,scopes:32,owners:4,cleanup:16,global_bytes:1<<20}).unwrap()
}
fn account(r:&mut ScopedPointers,total:u64,retained:u64,transient:u64)->OwnerAccount {
    r.admit_owner_with_storage(owner(1),StorageAllowance::new(total,retained,transient).unwrap()).unwrap()
}
fn denied(r:&mut ScopedPointers,a:OwnerAccount,n:u64,class:StorageClass,want:Resource) {
    let before=format!("{r:?}");
    let result=match class {
        StorageClass::Retained=>r.reserve_host_storage(a,n,r.revision()),
        StorageClass::Transient=>r.reserve_transient_host_storage(a,n,r.revision()),
    };
    let Err(HeapError::StorageDenied(d))=result else {panic!("missing storage diagnostic: {result:?}")};
    assert_eq!(d.resource,want);assert_eq!(d.class,class);assert_eq!(d.requested_bytes,n);
    assert_eq!(d.rounded_bytes,page_ceil(n).unwrap());
    assert_eq!(d.usage,r.storage_usage(a).unwrap());
    assert_eq!(d.owner_remaining,d.usage.owner_limit-d.usage.owner_used);
    assert_eq!(d.global_remaining,d.usage.global_limit-d.usage.global_used);
    assert_eq!(d.class_remaining,match class {
        StorageClass::Retained=>d.usage.retained_limit-d.usage.retained_used,
        StorageClass::Transient=>d.usage.transient_limit-d.usage.transient_used,
    });
    assert_eq!(format!("{r:?}"),before,"denial cannot change counters, identity or tables");
}
#[test]
fn tc126_storage_classes_share_total_and_round_before_admission() {
    let mut r=table();let a=account(&mut r,12288,8192,8192);let fixed=r.total_reserved_bytes();
    let retained=r.reserve_host_storage(a,4097,r.revision()).unwrap();
    let transient=r.reserve_transient_host_storage(a,1,r.revision()).unwrap();
    let u=r.storage_usage(a).unwrap();assert_eq!((u.owner_used,u.retained_used,u.transient_used),(12288,8192,4096));
    assert_eq!(r.total_reserved_bytes(),fixed+12288);
    denied(&mut r,a,1,StorageClass::Transient,Resource::OwnerBytes);
    r.release_host_storage(transient).unwrap();
    assert_eq!(r.storage_usage(a).unwrap().retained_used,8192);
    denied(&mut r,a,1,StorageClass::Retained,Resource::RetainedBytes);
    r.release_host_storage(retained).unwrap();assert_eq!(r.total_reserved_bytes(),fixed);
}
#[test]
fn tc126_storage_transient_cap_cannot_be_paid_from_retained_capacity() {
    let mut r=table();let a=account(&mut r,16384,12288,4096);
    let t=r.reserve_transient_host_storage(a,1,r.revision()).unwrap();
    denied(&mut r,a,1,StorageClass::Transient,Resource::TransientBytes);
    let p=r.reserve_host_storage(a,8192,r.revision()).unwrap();
    r.release_host_storage(t).unwrap();r.release_host_storage(p).unwrap();
    let u=r.storage_usage(a).unwrap();assert_eq!((u.owner_used,u.transient_used),(0,0));
}
#[test]
fn tc126_storage_global_ceiling_accounts_for_peer_and_metadata() {
    let mut r=table();let a=account(&mut r,16384,16384,16384);
    let b=r.admit_owner(owner(2),16384).unwrap();
    let p=r.reserve_host_storage(b,4096,r.revision()).unwrap();
    r.heap.limit=r.total_reserved_bytes();
    denied(&mut r,a,1,StorageClass::Transient,Resource::GlobalBytes);
    r.release_host_storage(p).unwrap();
    assert!(r.reserve_transient_host_storage(a,1,r.revision()).is_ok());
}
#[test]
fn tc126_storage_heap_is_retained_and_cannot_bypass_class_ceiling() {
    let mut r=table();let a=account(&mut r,16384,4096,12288);
    let h=r.reserve_heap(a,1,r.revision()).unwrap();let before=format!("{r:?}");
    assert!(matches!(r.reserve_heap(a,1,r.revision()),Err(HeapError::StorageDenied(StorageDenial{resource:Resource::RetainedBytes,..}))));
    assert_eq!(format!("{r:?}"),before);
    let t=r.reserve_transient_host_storage(a,8192,r.revision()).unwrap();
    r.abort_heap(h).unwrap();assert_eq!(r.storage_usage(a).unwrap().retained_used,0);
    assert_eq!(r.storage_usage(a).unwrap().transient_used,8192);r.release_host_storage(t).unwrap();
}
#[test]
fn tc126_storage_stale_revision_and_duplicate_refund_are_atomic() {
    let mut r=table();let a=account(&mut r,16384,16384,16384);let rev=r.revision();
    let t=r.reserve_transient_host_storage(a,1,rev).unwrap();let before=format!("{r:?}");
    assert_eq!(r.reserve_transient_host_storage(a,1,rev),Err(HeapError::StaleRevision));
    assert_eq!(format!("{r:?}"),before);
    r.release_host_storage(t).unwrap();
    let other=r.reserve_transient_host_storage(a,4097,r.revision()).unwrap();let before=format!("{r:?}");
    assert_eq!(r.release_host_storage(t),Err(HeapError::StaleReservation));assert_eq!(format!("{r:?}"),before);
    r.release_host_storage(other).unwrap();assert!(r.release_host_storage(other).is_err());
}
#[test]
fn tc126_storage_owner_death_does_not_refund_retained_or_transient_payload() {
    let mut r=table();let a=account(&mut r,16384,16384,16384);
    let p=r.reserve_host_storage(a,1,r.revision()).unwrap();
    let t=r.reserve_transient_host_storage(a,4097,r.revision()).unwrap();
    r.close_owner(a).unwrap();assert_eq!(r.storage_usage(a).unwrap().owner_used,12288);
    assert_eq!(r.reserve_transient_host_storage(a,1,r.revision()),Err(HeapError::Closed));
    r.release_host_storage(t).unwrap();assert_eq!(r.storage_usage(a).unwrap().owner_used,4096);
    r.release_host_storage(p).unwrap();assert_eq!(r.storage_usage(a).unwrap().owner_used,0);
}
#[test]
fn tc126_storage_larger_profile_accepts_same_paid_workload() {
    for (limit,accept) in [(4096,false),(8192,true)] {
        let mut r=table();let a=account(&mut r,16384,limit,limit);
        let before=r.total_reserved_bytes();let result=r.reserve_host_storage(a,4097,r.revision());
        assert_eq!(result.is_ok(),accept);
        if let Ok(t)=result {assert_eq!(r.total_reserved_bytes(),before+8192);r.release_host_storage(t).unwrap();}
        assert_eq!(r.total_reserved_bytes(),before);
    }
}
#[test]
fn tc126_storage_admission_cannot_reconfigure_live_owner() {
    let mut r=table();let _=account(&mut r,8192,4096,4096);let before=format!("{r:?}");
    assert!(r.admit_owner_with_storage(owner(1),StorageAllowance::new(16384,8192,8192).unwrap()).is_err());
    assert_eq!(format!("{r:?}"),before);
    for (o,p,t) in [(0,4096,4096),(4097,4096,4096),(4096,8192,4096),(4096,4096,0)] {
        assert!(StorageAllowance::new(o,p,t).is_err());
    }
}

#[test]
fn tc126_storage_profile_reserve_and_refund_allocate_no_metadata() {
    let mut r=table();let a=account(&mut r,8192,4096,4096);
    let t=super::super::no_alloc(||r.reserve_transient_host_storage(a,1,r.revision())).unwrap();
    let refused=super::super::no_alloc(||r.reserve_transient_host_storage(a,1,r.revision()));
    assert!(matches!(refused,Err(HeapError::StorageDenied(StorageDenial{resource:Resource::TransientBytes,..}))));
    super::super::no_alloc(||r.release_host_storage(t)).unwrap();
    assert_eq!(r.storage_usage(a).unwrap().owner_used,0);
}
