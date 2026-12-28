//! TC162 R2.1. Direct private staging uses no size-dependent host buffer.
//! Reject before attaching. After the first write the transaction is infallible.
use super::*;
use crate::anka64::core::{Anka64Core, HeapEventPermit};
use crate::anka64::state::{AgentId, AgentKind};

impl Fabric {
    pub(crate) fn replacement_object(&self) -> Result<ObjectId, HeapError> {
        self.next_fresh_object_id().ok_or(HeapError::Capacity(Resource::Identity))
    }

    pub(crate) fn replacement_source(
        &self, owner: AllocationOwner, agent: AgentId, p: ScopedPointer,
    ) -> Result<(ObjectId,u64,u64), HeapError> {
        self.scoped_pointers.heap_free_reservation(p, owner)?;
        let row = self.checked_live_heap(owner, agent, p)?.row;
        if p.union_guard()!=0 || row.planned_rights!=Permissions::RW {
            return Err(HeapError::InvalidFree);
        }
        let align = u64::from(row.layout_align);
        if !align.is_power_of_two() || align > 4096 || row.logical == 0 ||
            row.logical.checked_add(align-1).is_none_or(|end| (end & !(align-1)) > i64::MAX as u64) {
            return Err(HeapError::Size);
        }
        let registry = &self.scoped_pointers;
        let usage = registry.storage_usage(registry.heap_account(owner).ok_or(HeapError::Owner)?)?;
        if usage.retained_used < row.extents.physical.size ||
            usage.owner_used > usage.global_used || usage.transient_used > usage.transient_limit {
            return Err(HeapError::Configuration);
        }
        Ok((row.object,row.logical,align))
    }

    // Both ranges are private page-aligned extents, validated separately
    // against the registry and placement managers before indexing them.
    fn replacement_range(&self, p: PhysicalExtent) -> Result<(usize,usize,usize),HeapError> {
        let heap = self.private_heap.as_ref().ok_or(HeapError::Configuration)?;
        let start = usize::try_from(p.base).map_err(|_|HeapError::Size)?;
        let len = usize::try_from(p.size).map_err(|_|HeapError::Size)?;
        let tag = heap.shadow_index(p.base).ok_or(HeapError::Configuration)?;
        if len==0 || len%4096!=0 || start%4096!=0
            || start.checked_add(len).is_none_or(|end| end>self.memory.len())
            || tag.checked_add(len/16).is_none_or(|end| end>heap.shadow.len()) {
            return Err(HeapError::Configuration);
        }
        Ok((start,tag,len))
    }

    pub(crate) fn publish_replacement(
        &mut self, core: &mut Anka64Core, owner: AllocationOwner, event: HeapEventPermit,
        reservation: HeapReservation, object: ObjectId, align: u64,
        old: Option<ScopedPointer>,
    ) -> Result<(),HeapError> {
        let rev = self.scoped_pointers.revision();
        let fresh = self.scoped_pointers.prepare_heap_attachment(reservation,owner,rev)?;
        let (words,kinds) = core.protected_syscall_image().ok_or(HeapError::Owner)?;
        if words[1] != fresh.logical() || kinds[1] != old ||
            old.map(|p|p.words()).unwrap_or([0,0]) != [words[2],words[3]] ||
            kinds[0].is_some() || kinds[2].is_some() ||
            (words[5]!=0 && words[5]!=align) ||
            (words[5]==0 && (align<16 || (old.is_none() && align!=16))) ||
            !core.valid_replacement_event(event,owner) || !self.domains.contains_key(&owner.domain)
            || !self.agents.get(&core.agent).is_some_and(|a| a.domain==owner.domain &&
                matches!(a.kind,AgentKind::Cpu(_)))
            || object!=self.replacement_object()? || core.address_map.references_object(object)
            || !align.is_power_of_two() || align>4096 {
            return Err(HeapError::Owner);
        }
        self.private_heap.as_ref().ok_or(HeapError::Configuration)?.check_plan(&fresh)?;
        self.check_heap_object_exclusion(object)?;
        let counts = self.current_work_census(reservation)?;
        if counts.cpu!=0 || counts.dma!=0 {return Err(HeapError::Busy);}
        let (dst,dt,rounded) = self.replacement_range(fresh.extents().physical)?;
        let mut src = 0usize;
        let mut st = 0usize;
        let mut keep = 0usize;
        let previous = if let Some(p) = old {
            let (old_object,logical,original_align) = self.replacement_source(owner,core.agent,p)?;
            if words[5]==0 && words[4]!=0 || words[5]!=0 && words[4]!=logical {
                return Err(HeapError::Size);
            }
            if self.atomic_object_busy(old_object) || align!=original_align || self.heap_has_union_history(p) {return Err(HeapError::Busy);}
            let token = self.scoped_pointers.heap_free_reservation(p,owner)?;
            let plan = self.scoped_pointers.prepare_attached_heap_closure(token,owner)?;
            self.check_heap_cleanup_drain(&plan,old_object)?;
            let (base,tag,size) = self.replacement_range(plan.extents().physical)?;
            src=base;
            st=tag;
            keep=usize::try_from(logical.min(fresh.logical())).map_err(|_|HeapError::Size)?;
            if keep>size || keep>rounded || (src<dst+rounded && dst<src+size) {
                return Err(HeapError::Configuration);
            }
            // Authentication covers only full cells in the retained prefix.
            // Self-references still name the old identity when it closes.
            let heap=self.private_heap.as_ref().unwrap();
            for (i,cell) in heap.shadow[st..st+keep/16].iter().enumerate() {
                if let Some(pointer)=*cell {
                    let at=src+i*16;
                    if self.memory[at..at+16]!=cells::pointer_bytes(Some(pointer)) {
                        return Err(HeapError::MissingKind);
                    }
                    self.authenticate_heap_cell_source(owner,core.agent,pointer)
                        .map_err(|_|HeapError::MissingKind)?;
                    self.check_union_active(pointer).map_err(|_|HeapError::MissingKind)?;
                }
            }
            Some(plan)
        } else {None};
        let next=object.0.checked_add(1).ok_or(HeapError::Capacity(Resource::Identity))?;
        let row=PrivateHeapRow {
            reservation,owner,object,object_generation:Generation(0),logical:fresh.logical(),
            extents:fresh.extents(),planned_rights:Permissions::RW,layout_align:align as u16,
            initialized_bytes:fresh.extents().physical.size,initialization_version:1,
        };
        if self.scoped_pointers.revision()!=rev || !core.valid_replacement_event(event,owner) {
            return Err(HeapError::StaleRevision);
        }
        // Exclusive &mut Fabric + &mut core, no dispatch, allocation or
        // fallible operation through publication. Never decode bytes as tags.
        self.memory.copy_within(src..src+keep,dst);
        self.memory[dst+keep..dst+rounded].fill(0);
        let heap=self.private_heap.as_mut().unwrap();
        heap.shadow.copy_within(st..st+keep/16,dt);
        heap.shadow[dt+keep/16..dt+rounded/16].fill(None);
        heap.set_row(fresh.slot(),row);
        heap.object_id_floor=next;
        self.next_object_id=next;
        let result=self.scoped_pointers.commit_heap_replacement(fresh,previous);
        core.commit_replacement_event(event,Some(result),0);
        Ok(())
    }
}
