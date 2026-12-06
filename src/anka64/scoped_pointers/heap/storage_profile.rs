//! Immutable owner ceilings on the existing ledger, not a second reservation system.
use super::*;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub(crate) enum StorageClass { Retained, Transient }

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub(crate) struct StorageAllowance { total: u64, retained: u64, transient: u64 }
impl StorageAllowance {
    pub(crate) fn new(total:u64, retained:u64, transient:u64)->Result<Self,HeapError> {
        if [total,retained,transient].iter().any(|n|*n==0 || *n%4096!=0 || *n>i64::MAX as u64)
            || retained>total || transient>total {return Err(HeapError::Configuration);}
        Ok(Self{total,retained,transient})
    }
    pub(crate) fn total(self)->u64 {self.total}
    pub(crate) fn retained(self)->u64 {self.retained}
    pub(crate) fn transient(self)->u64 {self.transient}
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub(crate) struct StorageUsage {
    pub owner_limit:u64, pub owner_used:u64,
    pub retained_limit:u64, pub retained_used:u64,
    pub transient_limit:u64, pub transient_used:u64,
    pub global_limit:u64, pub global_used:u64,
}
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub(crate) struct StorageDenial {
    pub resource:Resource, pub class:StorageClass,
    pub requested_bytes:u64, pub rounded_bytes:u64,
    pub owner_remaining:u64, pub class_remaining:u64, pub global_remaining:u64,
    pub usage:StorageUsage,
}
impl ScopedPointers {
    pub(crate) fn global_storage_limit(&self)->u64 {self.heap.limit}
    pub(crate) fn storage_usage(&self, token:OwnerAccount)->Result<StorageUsage,HeapError> {
        let a=self.account(token)?;
        let retained_used=a.reserved.checked_sub(a.transient_reserved).ok_or(HeapError::Configuration)?;
        Ok(StorageUsage{owner_limit:a.limit,owner_used:a.reserved,
            retained_limit:a.storage.map_or(a.limit,StorageAllowance::retained),retained_used,
            transient_limit:a.storage.map_or(a.limit,StorageAllowance::transient),transient_used:a.transient_reserved,
            global_limit:self.heap.limit,global_used:self.total_reserved_bytes()})
    }
    pub(crate) fn admit_owner_with_storage(&mut self,owner:AllocationOwner,storage:StorageAllowance)
        ->Result<OwnerAccount,HeapError> {
        if storage.total()>self.heap.limit {return Err(HeapError::Configuration);}
        self.admit_owner_storage(owner,storage.total(),Some(storage))
    }
    // Shared with the parent heap implementation and its host_storage child.
    pub(super) fn check_storage_growth(&self,token:OwnerAccount,logical:u64,rounded:u64,class:StorageClass)
        ->Result<(),HeapError> {
        let a=self.account(token)?;
        let u=self.storage_usage(token)?;
        let (used,limit)=match class {StorageClass::Retained=>(u.retained_used,u.retained_limit),
            StorageClass::Transient=>(u.transient_used,u.transient_limit)};
        let owner_remaining=u.owner_limit.checked_sub(u.owner_used).ok_or(HeapError::Configuration)?;
        let global_remaining=u.global_limit.checked_sub(u.global_used).ok_or(HeapError::Configuration)?;
        let class_remaining=limit.checked_sub(used).ok_or(HeapError::Configuration)?;
        let resource=if rounded>owner_remaining {Some(Resource::OwnerBytes)}
            else if rounded>global_remaining {Some(Resource::GlobalBytes)}
            else if rounded>class_remaining {Some(match class {StorageClass::Retained=>Resource::RetainedBytes,
                StorageClass::Transient=>Resource::TransientBytes})} else {None};
        if let Some(resource)=resource {
            if a.storage.is_some() {
                return Err(HeapError::StorageDenied(StorageDenial{resource,class,requested_bytes:logical,
                    rounded_bytes:rounded,owner_remaining,class_remaining,global_remaining,usage:u}));
            }
            return Err(HeapError::Capacity(resource));
        }
        Ok(())
    }
}

#[cfg(test)]
mod tests;
