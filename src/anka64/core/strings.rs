//! TC134 protected byte services. Algorithms remain in userspace/lib/string.c.
use super::*;
use crate::anka64::scoped_pointers::ScopedPointer;

impl Anka64Core {
    /// Authenticate even an empty span; an empty span needs no byte permission.
    /// Nonempty spans reject any protected cell, including partial/stale tags.
    pub(crate) fn string_span(&self, fabric: &Fabric, p: ScopedPointer,
        length: u64, write: bool) -> Result<(ObjectId,u64),PointerMachineError> {
        fabric.check_union_access(p,length,write,false).map_err(|_|PointerMachineError::MissingKind)?;
        if length > i64::MAX as u64 { return Err(PointerMachineError::MissingKind); }
        if fabric.scoped_pointers.is_heap_pointer(p) {
            return fabric.check_heap_string_span(self.heap_owner().map_err(PointerMachineError::Heap)?,
                self.agent,p,length,write).map_err(PointerMachineError::Heap);
        }
        fabric.scoped_pointers.read_span(p,self.domain.0,self.context_id,0)
            .map_err(PointerMachineError::Pointer)?;
        let backing=fabric.scoped_pointer_backing(p,self.domain)?;
        if length==0 {return Ok(backing);}
        let checked=if write {self.syscall_write_span(fabric,p,length)?}
            else {self.syscall_read_span(fabric,p,length)?};
        if checked!=backing || !fabric.file_buffer_has_no_pointer_cells(backing.0,backing.1,length) {
            return Err(PointerMachineError::MissingKind);
        }
        Ok(backing)
    }

    /// Validation and access share one exclusive Fabric borrow. There is no
    /// window in which a newly tagged byte can be serialized or overwritten.
    pub(crate) fn string_byte(&self, fabric: &mut Fabric, p: ScopedPointer,
        write: Option<u8>) -> Result<u8,PointerMachineError> {
        let (object,offset)=self.string_span(fabric,p,1,write.is_some())?;
        if fabric.scoped_pointers.is_heap_pointer(p) {
            let owner=self.heap_owner().map_err(PointerMachineError::Heap)?;
            if let Some(byte)=write {
                fabric.write_heap_bytes(owner,self.agent,p,&[byte]).map_err(PointerMachineError::Heap)?;
                fabric.commit_union_write(p,1,false);return Ok(0);
            }
            let mut bytes=[0];
            fabric.read_heap_bytes(owner,self.agent,p,&mut bytes).map_err(PointerMachineError::Heap)?;
            return Ok(bytes[0]);
        }
        let kind=if write.is_some(){AccessKind::Write}else{AccessKind::Read};
        let mut req=self.make_request(object,offset,Width::Byte,kind);
        req.context.privilege=Privilege::User;
        if let Some(byte)=write {
            fabric.execute_write(req,vec![byte]).map_err(PointerMachineError::Fabric)?;
            fabric.commit_union_write(p,1,false);Ok(0)
        } else {
            let bytes=fabric.execute_cpu_read(req).map_err(PointerMachineError::Fabric)?;
            Ok(bytes[0])
        }
    }

    /// BA155: an admitted byte site requests the original TC134 checks
    /// inside this instruction; it supplies no pointer authority. The current
    /// authenticated pair, numeric operands, and checked physical byte are
    /// observed under one exclusive Fabric borrow. No check/use gap or cached
    /// claim of plainness, including across preemption, remapping or revocation.
    pub(super) fn checked_byte_instruction(&self, fabric:&mut Fabric, write:bool) -> Result<u8,PointerMachineError> {
        if self.privilege!=Privilege::User || self.pointer_pairs[0].is_some()
            || self.pointer_pairs[2].is_some() || self.r[4]!=(if write {3} else {2}) {
            return Err(PointerMachineError::MissingKind);
        }
        let n=self.r[1];
        if (write && n>255) || (!write && n!=1) {return Err(PointerMachineError::MissingKind);}
        let p=self.authenticated_pointer(fabric,2)?.ok_or(PointerMachineError::MissingKind)?;
        self.string_byte(fabric,p,if write {Some(n as u8)} else {None})
    }

    /// Caller-owned strtok_r state is typed storage, not a byte-copy operand.
    pub(crate) fn string_state_slot(&self,fabric:&Fabric,p:ScopedPointer)->Result<(),PointerMachineError> {
        let read=self.syscall_read_span(fabric,p,16)?;
        let write=self.syscall_write_span(fabric,p,16)?;
        if read!=write || read.1%16!=0 {return Err(PointerMachineError::Unaligned);}
        Ok(())
    }

    pub(crate) fn commit_literal_reference(&mut self,fabric:&Fabric,words:[u64;16],
        kinds:[Option<ScopedPointer>;6])->Result<(),()> {
        if words[0]!=29 || kinds[0].is_some() || self.protected_syscall_image()!=Some((words,kinds)) {
            return Err(());
        }
        let saved=self.saved_event_contexts.last().ok_or(())?;
        if saved.result_consumed || saved.scalar_results.iter().any(Option::is_some) {return Err(());}
        let state=saved.image.as_ref().and_then(|i|i.frames.as_ref()).ok_or(())?;
        let pc=saved.header.return_pc.checked_sub(4).ok_or(())?;
        let site=pc.checked_sub(state.code_base).ok_or(())?;
        if state.context!=self.context_id || state.domain!=self.domain
            || fabric.objects.get(&state.code_object).is_none_or(|o|
                o.state!=ObjectState::Sealed || o.generation!=state.code_generation)
            || self.checked_pointer_mapping(pc,4).map_err(|_|())?
                !=(state.code_object,state.code_offset.checked_add(site).ok_or(())?) {return Err(());}
        let p=if let Some(index)=state.program.literals.iter().position(|l|l.site==site) {
            let p=*self.literal_pointers.get(index).ok_or(())?;
            self.string_span(fabric,p,state.program.literals[index].bytes.len() as u64,false).map_err(|_|())?;p
        } else {
            let reference=state.program.statics.sites.iter().find(|s|s.site==site).ok_or(())?;
            let p=*self.static_pointers.get(reference.target as usize).ok_or(())?;
            fabric.scoped_pointers.read_span(p,self.domain.0,self.context_id,0).map_err(|_|())?;
            fabric.scoped_pointer_backing(p,self.domain).map_err(|_|())?;p
        };
        let saved=self.saved_event_contexts.last_mut().ok_or(())?;
        let image=saved.image.as_mut().ok_or(())?;
        let payload=p.words();image.words[0]=payload[0];image.words[1]=payload[1];image.kinds[0]=Some(p);
        saved.result_consumed=true;Ok(())
    }

    pub(crate) fn is_literal_start(&self, pointer: ScopedPointer) -> bool {
        self.literal_pointers.contains(&pointer)
    }

    pub(crate) fn string_cursor(&self)->Option<ScopedPointer> {self.string_cursor}

    pub(crate) fn commit_string_cursor(&mut self,words:[u64;16],kinds:[Option<ScopedPointer>;6],
        pointer:Option<ScopedPointer>)->Result<(),()> {
        if words[0]!=32 || self.protected_syscall_image()!=Some((words,kinds)) {return Err(());}
        let saved=self.saved_event_contexts.last_mut().ok_or(())?;
        if saved.result_consumed || saved.scalar_results.iter().any(Option::is_some) {return Err(());}
        let image=saved.image.as_mut().ok_or(())?;
        let payload=pointer.map(|p|p.words()).unwrap_or([0,0]);
        image.words[0]=payload[0];image.words[1]=payload[1];image.kinds[0]=pointer;
        saved.result_consumed=true;
        if words[1]==1 {self.string_cursor=pointer;}
        Ok(())
    }
}
