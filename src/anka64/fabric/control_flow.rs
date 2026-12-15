//! TC138 local lifetime transition under one exclusive Fabric borrow.
use super::*;
use crate::anka64::scoped_pointers::{Scope,ScopedPointer};
impl Fabric {
    pub(crate) fn change_local_lifetime(&mut self,scope:Scope,pointer:ScopedPointer,
        owner:u64,agent:AgentId,domain:DomainId,activate:bool)->Result<ScopedPointer,()> {
        let next=self.scoped_pointers.prepare_local_lifetime(scope,pointer,domain.0,owner,activate).map_err(|_|())?;
        let backing=self.scoped_pointers.backing(pointer).ok_or(())?;
        let (_,length)=self.scoped_pointers.storage_span(pointer).ok_or(())?;
        if self.pointer_stack_objects.get(&backing.object)!=Some(&(owner,domain))
            || self.objects.get(&backing.object).is_none_or(|o|o.generation!=backing.generation)
            || !self.authorize_pointer_input(agent,domain,backing.object,backing.offset,length)
            || !self.authorize_pointer_output(agent,domain,backing.object,backing.offset,length) {return Err(());}
        let region=self.local_aggregate_region(backing.object,backing.offset,length)?;
        // An accepted older memory operation must not commit into a new local
        // lifetime. Pending ranges are denied before any scrub or revocation.
        let overlaps=|at:u64,n:u64| at.checked_add(n).is_none_or(|end|
            at<(region.base+region.length) as u64 && (region.base as u64)<end);
        if self.transactions.iter().filter(|tx|!tx.state.is_terminal()).any(|tx|
            tx.physical_address.is_some_and(|at|overlaps(at,tx.request.length))
            || self.translate(tx.request.object,tx.request.offset).is_some_and(|at|overlaps(at,tx.request.length))) {return Err(());}
        // Reserve initialization tracking before changing the generation, bytes
        // or typed cells. This uses the existing selected structure budgets.
        if activate {self.register_aggregate(pointer,domain,owner,region)?;}
        self.scoped_pointers.commit_local_lifetime(pointer,next,activate);
        self.rebind_aggregate_lifetime(pointer,next);
        let placement=&self.placement;
        self.pointer_cells.retain(|(object,_,offset),_| {
            placement.get(object).and_then(|p|p.checked_add(*offset)).is_none_or(|p|
                p+16<=region.base as u64 || (region.base+region.length) as u64<=p)
        });
        if activate {self.memory[region.base..region.base+region.length].fill(0);}
        else {self.prune_aggregate_initialization();}
        Ok(next)
    }
}
