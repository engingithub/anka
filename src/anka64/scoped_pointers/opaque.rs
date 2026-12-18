//! Service carriers have protected identity and no addressable backing.
use super::*;
impl ScopedPointers {
    pub(crate) fn issue_opaque(&mut self, owner:heap::AllocationOwner)->Result<ScopedPointer,PointerError> {
        if self.heap.revision==u64::MAX {return Err(PointerError::Exhausted)}
        let slot=self.free_slot().ok_or(PointerError::Exhausted)?;
        let generation=self.slots[slot].generation.checked_add(1).ok_or(PointerError::Exhausted)?;
        self.slots[slot]=Slot{generation,state:SlotState::Live,record:Record::Opaque(owner)};
        self.active_slots_end=self.active_slots_end.max(slot+1);self.heap.advance();
        Ok(ScopedPointer{slot,generation,position:0, view_start: 0, view_end: u64::MAX, union_guard: 0})
    }
    pub(crate) fn is_opaque(&self,p:ScopedPointer)->bool {
        self.slots.get(p.slot).is_some_and(|s|matches!(s.record,Record::Opaque(_)))
    }
    pub(crate) fn opaque_owner(&self,p:ScopedPointer)->Option<heap::AllocationOwner> {
        let s=self.slots.get(p.slot)?;
        if s.state!=SlotState::Live || s.generation!=p.generation || p.position!=0 {return None}
        match s.record {Record::Opaque(owner)=>Some(owner),_=>None}
    }
    pub(crate) fn retire_opaque(&mut self,p:ScopedPointer,owner:heap::AllocationOwner)->Result<(),PointerError> {
        if self.opaque_owner(p)!=Some(owner) {return Err(PointerError::Stale)}
        // Retirement is cleanup, including at work/revision exhaustion.
        self.slots[p.slot].release();Ok(())
    }
}

#[cfg(test)] mod tests {
    use super::*;
    use crate::anka64::state::{ProcessKey,DomainId};
    #[test]
    fn gf130_opaque_registry_has_no_memory_authority_and_never_revives_aliases() {
        let owner=heap::AllocationOwner{process:ProcessKey{slot:1,generation:0},context:1,domain:DomainId(2)};
        let mut r=ScopedPointers::new(1);let p=r.issue_opaque(owner).unwrap();
        assert_eq!(r.opaque_owner(p),Some(owner));assert!(r.add(p,2,0).is_err());
        assert!(r.read_span(p,2,1,0).is_err());assert!(r.write_span(p,2,1,1).is_err());
        assert!(r.issue_opaque(owner).is_err());r.retire_opaque(p,owner).unwrap();
        let q=r.issue_opaque(owner).unwrap();assert_ne!(p,q);assert!(r.opaque_owner(p).is_none());
        assert!(r.retire_opaque(p,owner).is_err());assert_eq!(r.opaque_owner(q),Some(owner));
        let wrong=heap::AllocationOwner{context:2,..owner};assert!(r.retire_opaque(q,wrong).is_err());
    }
}
