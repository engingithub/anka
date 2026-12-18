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
