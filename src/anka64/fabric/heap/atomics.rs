//! AT01.1 private custody. No public mapping, legacy permission or DMA ticket.
use super::*;
use crate::anka64::{atomic::Error, state::AgentId};

impl Fabric {
    pub(in crate::anka64::fabric) fn atomic_heap_site(&self, owner:AllocationOwner,
        agent:AgentId, p:ScopedPointer, n:u64, write:bool, reserve:bool)
        -> Result<(ObjectId,u64,u64),Error> {
        let live=self.checked_live_heap(owner,agent,p).map_err(|_|Error::Authority)?;
        let row=live.row;
        if write && row.planned_rights != Permissions::RW {return Err(Error::Authority);}
        if n > live.pointer.available() {return Err(Error::Bounds);}
        let pos=live.pointer.position();
        let physical=row.extents.physical.base.checked_add(pos).ok_or(Error::Bounds)?;
        let logical=row.extents.virtual_extent.base.checked_add(pos).ok_or(Error::Bounds)?;
        if n!=0 {
            let heap=self.private_heap.as_ref().ok_or(Error::Authority)?;
            let idx=heap.shadow_index(physical & !15).ok_or(Error::Bounds)?;
            if heap.shadow.get(idx)!=Some(&None) {return Err(Error::Kind);}
            if reserve {
                // A previously prepared ordinary write must never overlap a
                // newly reserved cell, even if its completion is pending.
                let counts=self.current_work_census(row.reservation).map_err(|_|Error::Busy)?;
                if counts.cpu!=0 || counts.dma!=0 {return Err(Error::Busy);}
            }
        }
        Ok((row.object,physical,logical))
    }
}
