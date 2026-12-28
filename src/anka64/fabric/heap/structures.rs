//! TC135 full-span heap admission; the 4096-byte I/O window is not an object limit.
use super::*;
use crate::anka64::fabric::structures::{AggregateRegion, AggregateStorage};
use crate::anka64::state::AgentId;
impl Fabric {
    pub(crate) fn heap_aggregate_region(&self, owner: AllocationOwner, agent: AgentId,
        pointer: ScopedPointer, length:u64, write:bool)->Result<AggregateRegion,()> {
        let live=self.checked_live_heap(owner,agent,pointer).map_err(|_|())?;
        if length==0 || length>self.structure_limits.object_bytes.max(65535) as u64 || length>live.pointer.available()
            || (write && live.row.planned_rights!=Permissions::RW) {return Err(());}
        let base=live.row.extents.physical.base.checked_add(live.pointer.position()).ok_or(())?;
        let end=base.checked_add(length).ok_or(())?;
        if self.atomic_overlap(base,length) || end>self.memory.len() as u64 {return Err(());}
        let heap=self.private_heap.as_ref().ok_or(())?;
        let first=heap.shadow_index(base & !15).ok_or(())?;
        let last=heap.shadow_index((end-1)&!15).ok_or(())?;
        if heap.shadow.get(first..=last).is_none(){return Err(());}
        Ok(AggregateRegion {base:base as usize,length:length as usize,
            storage:AggregateStorage::Heap {first,alignment:base as usize & 15}})
    }
    pub(crate) fn aggregate_heap_tag(&self,index:usize)->Option<ScopedPointer> {
        self.private_heap.as_ref().unwrap().shadow[index]
    }
    pub(crate) fn aggregate_heap_set(&mut self,index:usize,p:Option<ScopedPointer>) {
        self.private_heap.as_mut().unwrap().shadow[index]=p;
    }
}
