//! TC138 reuses a frame-owned slot, never a guest-supplied allocation address.
use super::*;
impl ScopedPointers {
    pub(crate) fn prepare_local_lifetime(&self, scope:Scope, pointer:ScopedPointer,
        domain:u64, owner:u64, activate:bool)->Result<ScopedPointer,PointerError> {
        let slot=self.slots.get(pointer.slot).ok_or(PointerError::Stale)?;
        let Record::Local(local)=slot.record else {return Err(PointerError::Stale);};
        if !pointer.is_root_view() || pointer.position!=0 || slot.generation!=pointer.generation
            || !matches!(slot.state,SlotState::Live|SlotState::Reserved)
            || local.scope!=scope || local.domain!=domain
            || !self.scopes.iter().flatten().any(|s|s.scope==scope && s.owner==owner) {
            return Err(PointerError::InvalidScope);
        }
        if self.heap.revision==u64::MAX {return Err(PointerError::Exhausted);}
        let generation=if activate {pointer.generation.checked_add(1).ok_or(PointerError::Exhausted)?}
            else {pointer.generation};
        Ok(ScopedPointer{generation,..pointer})
    }
    /// Called only after serialized Fabric preflight. No slot is freed while its
    /// function remains live, and generation exhaustion never wraps.
    pub(crate) fn commit_local_lifetime(&mut self, old:ScopedPointer,new:ScopedPointer,activate:bool) {
        let slot=&mut self.slots[old.slot];
        assert_eq!(slot.generation,old.generation);
        slot.generation=new.generation;
        slot.state=if activate {SlotState::Live}else{SlotState::Reserved};
        self.heap.advance();
    }
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn tc138_frame_slot_renewal_never_revives_an_escaped_view() {
        let mut registry=ScopedPointers::new(1);
        let scope=registry.enter_scope_for(7).unwrap();
        let original=registry.register(scope,3,4096,16,true).unwrap();
        let member=original.narrow(8,8).unwrap();
        assert!(registry.prepare_local_lifetime(scope,member,3,7,true).is_err());
        assert!(registry.prepare_local_lifetime(scope,original,3,8,true).is_err());
        let mut current=original;
        for _ in 0..100 {
            let next=registry.prepare_local_lifetime(scope,current,3,7,false).unwrap();
            registry.commit_local_lifetime(current,next,false);
            assert!(registry.resolve(current,3,8,false).is_err());
            let next=registry.prepare_local_lifetime(scope,current,3,7,true).unwrap();
            registry.commit_local_lifetime(current,next,true);current=next;
            assert_eq!(registry.resolve(current,3,8,false),Ok(4096));
            assert!(registry.resolve(original,3,8,false).is_err());
            assert!(registry.resolve(member,3,8,false).is_err());
        }
        registry.leave_scope(scope).unwrap();
        assert!(registry.resolve(current,3,8,false).is_err());
    }
    #[test]
    fn tc138_generation_exhaustion_preserves_the_last_identity() {
        let mut registry=ScopedPointers::new(1);
        let scope=registry.enter_scope_for(7).unwrap();
        let p=registry.register(scope,3,4096,8,true).unwrap();
        registry.slots[p.slot].generation=u32::MAX;
        let p=ScopedPointer{generation:u32::MAX,..p};
        assert_eq!(registry.prepare_local_lifetime(scope,p,3,7,true),Err(PointerError::Exhausted));
        assert_eq!(registry.resolve(p,3,8,false),Ok(4096));
    }
}
