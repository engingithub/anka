//! Read-only locale query publication. Self-relocations are recipes, not tags
//! supplied in payload bytes; publication never exposes a writable interval.
use super::*;
use crate::anka64::os::CurrentHeapProcess;
impl Fabric {
    pub(crate) fn publish_locale_snapshot(&mut self,current:&CurrentHeapProcess<'_>,snapshot:HeapInitialization,
        payload:&[u8],cells:&[(u64,u64,u64)])->Result<ScopedPointer,HeapError> {
        let owner=current.owner();
        let mut plan=self.check_initialization_snapshot(snapshot,owner,self.scoped_pointers.revision())?;
        if !snapshot.is_complete() || snapshot.version()==0 || payload.is_empty() || payload.len() as u64!=plan.row.logical
            || !self.agents.get(&current.agent()).is_some_and(|a|a.domain==owner.domain && matches!(a.kind,crate::anka64::state::AgentKind::Cpu(_))){return Err(HeapError::Configuration);}
        let closure=self.scoped_pointers.prepare_attached_heap_closure(plan.row.reservation,owner)?;
        self.check_heap_cleanup_drain(&closure,plan.row.object)?;
        let root=plan.registry.pointer();let mut tags=Vec::new();tags.try_reserve_exact(cells.len()).map_err(|_|HeapError::HostAllocation)?;
        for &(offset,target,length) in cells {
            if length==0 || target.checked_add(length).is_none_or(|n|n>plan.row.logical)
                || offset%16!=0 || offset.checked_add(16).is_none_or(|n|n>plan.row.logical)
                || cells.iter().filter(|c|c.0==offset).count()!=1
                || payload[offset as usize..offset as usize+16].iter().any(|b|*b!=0){return Err(HeapError::Size);}
            let span=self.checked_heap_backing_span(plan.row.logical,plan.row.extents,offset,16,true)?;
            let p=root.narrow(target,length).map_err(HeapError::Pointer)?;
            tags.push((offset,span.shadow.start,p));
        }
        plan.row.initialization_version=plan.row.initialization_version.checked_add(1).ok_or(HeapError::Capacity(Resource::Identity))?;
        plan.row.planned_rights=Permissions::READ;
        let slot=plan.registry.slot();let start=plan.row.extents.physical.base as usize;
        self.memory[start..start+payload.len()].copy_from_slice(payload);
        for &(offset,index,p) in &tags {
            let at=start+offset as usize;let words=p.words();self.memory[at..at+8].copy_from_slice(&words[0].to_le_bytes());self.memory[at+8..at+16].copy_from_slice(&words[1].to_le_bytes());
            self.private_heap.as_mut().unwrap().shadow[index]=Some(p);
        }
        self.private_heap.as_mut().unwrap().set_row(slot,plan.row);
        Ok(self.scoped_pointers.commit_heap_image_publication(plan.registry,false))
    }
}
