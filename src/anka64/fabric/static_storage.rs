//! Private construction of one process's static objects using the scoped registry.
use super::*;
use crate::anka64::core::PointerMachineError as E;
use crate::anka64::scoped_pointers::{Scope,ScopedPointer,PointerError};
use crate::anka64::static_storage::StaticManifest;

impl Fabric {
    pub(crate) fn issue_static_storage(&mut self,owner:u64,frame:MemoryRequest,address:u64,
        plan:&StaticManifest,callables:&[(u64,ScopedPointer)])->Result<(Scope,Vec<ScopedPointer>),E> {
        let bad=||E::Pointer(PointerError::InvalidRange);
        plan.validate_closed().map_err(|_|bad())?;
        let extent=plan.backing_bytes().map_err(|_|bad())?;
        let limits=self.structure_limits;
        if extent!=frame.length || plan.objects.len()>limits.shape_records
            || plan.objects.len()>limits.tracked_objects || extent>limits.tracked_bytes as u64
            || plan.objects.iter().any(|o|o.bytes.len()>limits.object_bytes) {return Err(bad());}
        let temporary=plan.objects.len().checked_mul(std::mem::size_of::<(MemoryRequest,u64,bool)>())
            .and_then(|n|plan.objects.len().checked_mul(std::mem::size_of::<ScopedPointer>()).and_then(|p|n.checked_add(p))).ok_or_else(bad)?;
        let relocation_count=plan.objects.iter().try_fold(0usize,|n,o|n.checked_add(o.relocations.len())).ok_or_else(bad)?;
        let temporary=relocation_count.checked_mul(std::mem::size_of::<(u64,ScopedPointer)>())
            .and_then(|n|n.checked_add(temporary)).ok_or_else(bad)?;
        let map_charge=self.aggregate_scratch_bytes(0,relocation_count).map_err(|_|bad())?;
        self.check_aggregate_scratch(temporary.checked_add(map_charge).ok_or_else(bad)?).map_err(|_|bad())?;
        let mut registrations=Vec::new();registrations.try_reserve_exact(plan.objects.len()).map_err(|_|bad())?;
        let mut relative=0;
        for o in &plan.objects {
            let mut request=frame.clone();request.offset=frame.offset.checked_add(relative).ok_or_else(bad)?;
            request.length=o.bytes.len() as u64;
            registrations.push((request,address.checked_add(relative).ok_or_else(bad)?,o.writable));
            relative+=(o.bytes.len() as u64+15)&!15;
        }
        let (scope,pointers)=self.issue_pointer_frame(owner,frame.clone(),address,registrations)?;
        let result=(|| {
            // Identities exist first, privately. No guest can observe a pending cell.
            let mut relative=0;
            for (o,&p) in plan.objects.iter().zip(&pointers) {
                let offset=frame.offset+relative;
                let region=self.local_aggregate_region(frame.object,offset,o.bytes.len() as u64).map_err(|_|bad())?;
                self.register_aggregate(p,frame.context.domain,owner,region).map_err(|_|bad())?;
                self.install_union_recipe(p,frame.context.domain,owner,region,&o.union_recipe).map_err(|_|bad())?;
                relative+=(o.bytes.len() as u64+15)&!15;
            }
            // Resolve every authenticated view before installing template bytes.
            let mut cells=Vec::new();cells.try_reserve_exact(relocation_count).map_err(|_|bad())?;
            relative=0;
            for o in &plan.objects {
                for r in &o.relocations {
                    if r.length==0{
                        let p=callables.iter().find(|(entry,_)|*entry==r.target).ok_or_else(bad)?.1;
                        if !self.scoped_pointers.opaque_owner(p).is_some_and(|o|o.context==owner&&o.domain==frame.context.domain){return Err(bad());}
                        cells.push((frame.offset+relative+r.cell,p));continue;
                    }
                    let target=pointers[r.target as usize];
                    self.scoped_pointers.read_span(target,frame.context.domain.0,owner,r.base+r.length).map_err(E::Pointer)?;
                    let mut view=target;let mut previous=0;
                    for step in &r.guards {
                        let schema=super::UnionSchema::decode(&step.descriptor,self.structure_limits).map_err(|_|bad())?;
                        let offset=step.offset.checked_sub(previous).ok_or_else(bad)?;
                        view=view.narrow(offset,schema.size as u64).map_err(E::Pointer)?;
                        let target_offset=plan.objects[..r.target as usize].iter().map(|o|(o.bytes.len() as u64+15)&!15).sum::<u64>();
                        let region=self.local_aggregate_region(frame.object,frame.offset+target_offset+step.offset,schema.size as u64).map_err(|_|bad())?;
                        view=self.union_view(view,frame.context.domain,owner,region,&step.descriptor,step.member).map_err(|_|bad())?;
                        previous=step.offset;
                    }
                    let view=view.narrow(r.base.checked_sub(previous).ok_or_else(bad)?,r.length).map_err(E::Pointer)?;
                    let p=self.scoped_pointers.add(view,frame.context.domain.0,(r.position-r.base) as i64).map_err(E::Pointer)?;
                    cells.push((frame.offset+relative+r.cell,p));
                }
                relative+=(o.bytes.len() as u64+15)&!15;
            }
            let generation=self.objects.get(&frame.object).ok_or_else(bad)?.generation;
            relative=0;
            for o in &plan.objects {
                let physical=self.translate(frame.object,frame.offset+relative).ok_or_else(bad)?;
                self.memory[physical as usize..physical as usize+o.bytes.len()].copy_from_slice(&o.bytes);
                relative+=(o.bytes.len() as u64+15)&!15;
            }
            for (offset,p) in cells {
                let physical=self.translate(frame.object,offset).ok_or_else(bad)? as usize;
                let words=p.words();self.memory[physical..physical+8].copy_from_slice(&words[0].to_le_bytes());
                self.memory[physical+8..physical+16].copy_from_slice(&words[1].to_le_bytes());
                self.pointer_cells.insert((frame.object,generation,offset),p);
            }
            relative=0;
            for o in &plan.objects {
                let physical=self.translate(frame.object,frame.offset+relative).ok_or_else(bad)?;
                self.mark_aggregate_initialized(physical,o.bytes.len() as u64);
                relative+=(o.bytes.len() as u64+15)&!15;
            }
            Ok(())
        })();
        if let Err(e)=result {
            let _=self.retire_pointer_frame(scope,&pointers);
            self.prune_aggregate_initialization();return Err(e);
        }
        Ok((scope,pointers))
    }
    pub(crate) fn abandon_static_stack_claim(&mut self,object:ObjectId,owner:u64,domain:DomainId) {
        if self.pointer_stack_objects.get(&object)==Some(&(owner,domain)) {
            self.pointer_stack_objects.remove(&object);
        }
    }
}
