//! TC135 reuses the saved syscall image and existing Fabric authorization.
use super::*;
use crate::anka64::{fabric::AggregateRegion,scoped_pointers::ScopedPointer};
impl Anka64Core {
    pub(crate) fn aggregate_region(&self,fabric:&Fabric,p:ScopedPointer,length:u64,write:bool)->Result<AggregateRegion,()> {
        let p=p.with_union_guard(0); // Range derivation is not a value read.
        if fabric.scoped_pointers.is_heap_pointer(p) {
            return fabric.heap_aggregate_region(self.heap_owner().map_err(|_|())?,self.agent,p,length,write);
        }
        let (object,offset)=if write {self.syscall_write_span(fabric,p,length)}else{self.syscall_read_span(fabric,p,length)}.map_err(|_|())?;
        fabric.local_aggregate_region(object,offset,length)
    }
    /// TC156: no independent field pointer or capability is minted. The
    /// compiler supplies a complete, narrowed unit and scalar descriptor.
    /// Authority, current union selection and every overlapping tag are
    /// rechecked under the exclusive Fabric borrow before accessing payload.
    pub(crate) fn checked_bit_field(&self,fabric:&mut Fabric,p:ScopedPointer,descriptor:u64,
        value:Option<u64>,operation:u64,flags:u64)->Result<u64,()> {
        let size=(descriptor>>13)&15;
        if !matches!(size,1|2|8) || p.narrow(0,size).map_err(|_|())?!=p
            || p.words()[1]%size!=0{return Err(());}
        fabric.check_bit_field_union(p,size,value.is_some())?;
        self.string_span(fabric,p,size,false).map_err(|_|())?;
        let region=self.aggregate_region(fabric,p,size,false)?;
        if value.is_some() {
            self.string_span(fabric,p,size,true).map_err(|_|())?;
            self.aggregate_region(fabric,p,size,true)?;
        }
        fabric.bit_field_access(region,descriptor,value,operation,flags)
    }
    pub(crate) fn aggregate_view(&self,fabric:&Fabric,p:ScopedPointer,offset:u64,length:u64)->Result<ScopedPointer,()> {
        // Authenticate the complete parent prefix before deriving narrower kind.
        self.aggregate_region(fabric,p,offset.checked_add(length).ok_or(())?,false)?;
        p.narrow(offset,length).map_err(|_|())
    }
    pub(crate) fn commit_aggregate_view(&mut self,w:[u64;16],k:[Option<ScopedPointer>;6],p:ScopedPointer)->Result<(),()> {
        if w[0]!=33 || self.protected_syscall_image()!=Some((w,k)) {return Err(());}
        let saved=self.saved_event_contexts.last_mut().ok_or(())?;
        if saved.result_consumed || saved.scalar_results.iter().any(Option::is_some) {return Err(());}
        let image=saved.image.as_mut().ok_or(())?;
        let payload=p.words();image.words[0]=payload[0];image.words[1]=payload[1];image.kinds[0]=Some(p);
        saved.result_consumed=true;Ok(())
    }
}

impl Anka64Core {
    pub(crate) fn commit_locale_reference(&mut self,w:[u64;16],k:[Option<ScopedPointer>;6],p:Option<ScopedPointer>)->Result<(),()> {
        if w[0]!=34 || self.protected_syscall_image()!=Some((w,k)){return Err(());}
        let saved=self.saved_event_contexts.last_mut().ok_or(())?;
        if saved.result_consumed || saved.scalar_results.iter().any(Option::is_some){return Err(());}
        let image=saved.image.as_mut().ok_or(())?;let words=p.map(|p|p.words()).unwrap_or([0,0]);
        image.words[0]=words[0];image.words[1]=words[1];image.kinds[0]=p;saved.result_consumed=true;Ok(())
    }
}

// TC168. The syscall handler authenticates the saved pairs before entry.
// One immutable Fabric snapshot, no payload reads and no guest-visible address.
impl Anka64Core {
    pub(crate) fn protected_pointer_order(
        &self, fabric: &Fabric, op: u64, left: ScopedPointer, right: ScopedPointer,
    ) -> Result<u64, ()> {
        let view = |p: ScopedPointer| -> Result<_, ()> {
            let table = &fabric.scoped_pointers;
            if table.is_opaque(p) { return Err(()); }
            self.check_application_pointer(fabric, p).map_err(|_| ())?;
            if !table.is_heap_pointer(p) {
                // Check local scope ownership even at the one-past position.
                table.read_span(p, self.domain.0, self.context_id, 0).map_err(|_| ())?;
            }
            fabric.check_union_active(p)?;
            let [identity, pos] = p.words();
            // Recover the stored endpoints, not bounds clipped to the allocation.
            // A root sentinel must remain distinct from a full-length child view.
            let lo = pos.checked_sub(p.atomic_room(u64::MAX, false).ok_or(())?).ok_or(())?;
            let hi = pos.checked_add(p.atomic_room(u64::MAX, true).ok_or(())?).ok_or(())?;
            Ok((identity, lo, hi, p.union_guard()))
        };
        if view(left)? != view(right)? { return Err(()); }
        let a = left.words()[1];
        let b = right.words()[1];
        Ok(match op {
            10 => a < b,
            11 => a <= b,
            12 => a > b,
            13 => a >= b,
            _ => return Err(()),
        } as u64)
    }
}
