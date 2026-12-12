//! TC135 typed aggregate operations. The exclusive Fabric borrow covers
//! authority validation, source snapshot and the complete nonfallible commit.
use super::*;
use crate::anka64::scoped_pointers::ScopedPointer;

#[derive(Clone, Copy, Debug)]
pub(crate) enum AggregateStorage {
    Local {object:ObjectId,generation:Generation,offset:u64},
    Heap {first:usize,alignment:usize},
}
#[derive(Clone, Copy, Debug)]
pub(crate) struct AggregateRegion {
    pub(super) base:usize,
    pub(super) length:usize,
    pub(super) storage:AggregateStorage,
}
#[derive(Debug)]
pub(crate) struct AggregateShape {pub(crate) size:usize, leaves:Vec<(usize,usize,bool)>}
impl AggregateShape {
    pub(crate) fn decode(bytes:&[u8], limits:super::super::structures::StructureLimits)->Result<Self,()> {
        fn word(bytes:&[u8],at:usize)->Result<usize,()> {
            usize::try_from(u64::from_le_bytes(bytes.get(at..at+8).ok_or(())?.try_into().map_err(|_|())?)).map_err(|_|())
        }
        if word(bytes,0)?!=135 || bytes.last()!=Some(&0) {return Err(());}
        let size=word(bytes,8)?;let count=word(bytes,16)?;
        if size==0 || size>limits.object_bytes || count==0 || count>limits.shape_records
            || count.checked_mul(24).and_then(|n|n.checked_add(25))!=Some(bytes.len()) {return Err(());}
        let mut leaves=Vec::new();leaves.try_reserve_exact(count).map_err(|_|())?;
        let mut end=0;
        for i in 0..count {
            let at=24+i*24;let offset=word(bytes,at)?;let length=word(bytes,at+8)?;let kind=word(bytes,at+16)?;
            if length==0 || offset<end || offset>size || length>size-offset || kind>1
                || (kind==1 && (length!=16 || offset%16!=0)) {return Err(());}
            end=offset+length;leaves.push((offset,length,kind==1));
        }
        Ok(Self {size,leaves})
    }
    fn pointer_at(&self,offset:usize)->bool {
        self.leaves.binary_search_by_key(&offset,|l|l.0).ok().is_some_and(|i|self.leaves[i].2)
    }
}
#[derive(Debug)]
pub(super) struct AggregateInitialization {
    pointer:ScopedPointer,domain:DomainId,context:u64,base:usize,initialized:Vec<u8>,
}
impl Fabric {
    pub(crate) fn aggregate_bytes(&self,region:AggregateRegion)->Result<Vec<u8>,()> {
        let mut out=Vec::new();out.try_reserve_exact(region.length).map_err(|_|())?;
        out.extend_from_slice(&self.memory[region.base..region.base+region.length]);Ok(out)
    }

    pub(crate) fn local_aggregate_region(&self,object:ObjectId,offset:u64,length:u64)->Result<AggregateRegion,()> {
        if length==0 || length>self.structure_limits.object_bytes.max(65535) as u64 {return Err(());}
        let generation=self.objects.get(&object).ok_or(())?.generation;
        let base=self.translate(object,offset).ok_or(())?;
        let end=base.checked_add(length).ok_or(())?;
        if end>self.memory.len() as u64 || self.heap_pool_overlaps(base,length) {return Err(());}
        Ok(AggregateRegion {base:base as usize,length:length as usize,storage:AggregateStorage::Local{object,generation,offset}})
    }
    pub(crate) fn register_aggregate(&mut self,pointer:ScopedPointer,domain:DomainId,context:u64,region:AggregateRegion)->Result<(),()> {
        if region.length>self.structure_limits.object_bytes || !pointer.is_root_view() || pointer.words()[1]!=0 || !matches!(region.storage,AggregateStorage::Local{..})
            || self.scoped_pointers.storage_span(pointer).is_none_or(|(_,n)|n!=region.length as u64) {return Err(());}
        self.prune_aggregate_initialization();
        if let Some(old)=self.aggregate_init.iter_mut().find(|r|r.pointer==pointer) {
            if old.base!=region.base || old.initialized.len()!=region.length {return Err(());}
            old.initialized.fill(0);return Ok(());
        }
        let used=self.aggregate_init.iter().try_fold(0usize,|n,r|n.checked_add(r.initialized.capacity())).ok_or(())?;
        if self.aggregate_init.len()>=self.structure_limits.tracked_objects
            || used.checked_add(region.length).is_none_or(|n|n>self.structure_limits.tracked_bytes) {
            eprintln!("TC135 aggregate tracking denied: objects={}/{} bytes={} requested={} limit={}",self.aggregate_init.len(),self.structure_limits.tracked_objects,used,region.length,self.structure_limits.tracked_bytes);
            return Err(());
        }
        let mut initialized=Vec::new();initialized.try_reserve_exact(region.length).map_err(|_|())?;
        if initialized.capacity()>self.structure_limits.tracked_bytes-used {return Err(());}
        initialized.resize(region.length,0);
        self.aggregate_init.try_reserve_exact(1).map_err(|_|())?;
        self.aggregate_init.push(AggregateInitialization {pointer,domain,context,base:region.base,initialized});Ok(())
    }
    pub(super) fn prune_aggregate_initialization(&mut self) {
        let registry=&self.scoped_pointers;
        self.aggregate_init.retain(|r|registry.read_span(r.pointer,r.domain.0,r.context,0).is_ok());
    }
    pub(super) fn mark_aggregate_initialized(&mut self,base:u64,length:u64) {
        let end=base+length;
        for r in &mut self.aggregate_init {
            let lo=base.max(r.base as u64);let hi=end.min(r.base as u64+r.initialized.len() as u64);
            if lo<hi {r.initialized[(lo-r.base as u64) as usize..(hi-r.base as u64) as usize].fill(1);}
        }
    }
    fn aggregate_initialized(&self,base:usize,length:usize)->bool {
        self.aggregate_init.iter().all(|r| {
            let lo=base.max(r.base);let hi=(base+length).min(r.base+r.initialized.len());
            lo>=hi || r.initialized[lo-r.base..hi-r.base].iter().all(|b|*b==1)
        })
    }
    fn aggregate_tag(&self,region:AggregateRegion,offset:usize)->Option<ScopedPointer> {
        match region.storage {
            AggregateStorage::Local{object,generation,offset:at}=>self.pointer_cells.get(&(object,generation,at+offset as u64)).copied(),
            AggregateStorage::Heap{first,alignment}=>self.aggregate_heap_tag(first+(alignment+offset)/16),
        }
    }
    /// Check every tag, including aliases and tags in would-be padding. An
    /// untrusted shape cannot launder a tagged cell into scalar bytes.
    fn aggregate_tags_fit(&self,region:AggregateRegion,shape:&AggregateShape)->bool {
        match region.storage {
            AggregateStorage::Local{..}=>self.pointer_cells.keys().all(|(object,_,offset)| {
                let Some(at)=self.translate(*object,*offset) else {return false;};
                let at=at as usize;
                at+16<=region.base || region.base+region.length<=at
                    || (at>=region.base && at+16<=region.base+region.length && shape.pointer_at(at-region.base))
            }),
            AggregateStorage::Heap{first,alignment}=>{
                let n=(alignment+region.length+15)/16;
                (0..n).all(|i|self.aggregate_heap_tag(first+i).is_none()
                    || (i*16>=alignment && shape.pointer_at(i*16-alignment)))
            }
        }
    }
    pub(crate) fn aggregate_copy(&mut self,dst:AggregateRegion,src:Option<AggregateRegion>,shape:&AggregateShape)->Result<(),()> {
        if dst.length!=shape.size || src.is_some_and(|r|r.length!=shape.size)
            || !self.aggregate_tags_fit(dst,shape) {return Err(());}
        if let Some(src)=src {
            if (dst.base!=src.base && dst.base<src.base+src.length && src.base<dst.base+dst.length)
                || !self.aggregate_tags_fit(src,shape) {return Err(());}
            for &(offset,length,_) in &shape.leaves {
                if !self.aggregate_initialized(src.base+offset,length) {return Err(());}
            }
        }
        // Include the replacement sparse tag map and all staging allocations.
        // The map is built before mutation; dense heap tags already have storage.
        let scratch=shape.size.checked_add(shape.leaves.len().checked_mul(std::mem::size_of::<Option<ScopedPointer>>()).ok_or(())?)
            .and_then(|n|self.pointer_cells.len().checked_add(shape.leaves.len()).and_then(|c|c.checked_mul(128)).and_then(|c|n.checked_add(c))).ok_or(())?;
        if scratch>self.structure_limits.scratch_bytes {
            eprintln!("TC135 aggregate copy denied: scratch requested={} limit={}",scratch,self.structure_limits.scratch_bytes);return Err(());
        }
        let mut bytes=Vec::new();bytes.try_reserve_exact(shape.size).map_err(|_|())?;bytes.resize(shape.size,0);
        let mut tags=Vec::new();tags.try_reserve_exact(shape.leaves.len()).map_err(|_|())?;
        for &(offset,length,pointer) in &shape.leaves {
            let mut tag=None;
            if let Some(src)=src {
                bytes[offset..offset+length].copy_from_slice(&self.memory[src.base+offset..src.base+offset+length]);
                if pointer {
                    if (src.base+offset)%16!=0 {return Err(());}
                    tag=self.aggregate_tag(src,offset);
                    let words=tag.map(|p|p.words()).unwrap_or([0,0]);
                    if bytes[offset..offset+8]!=words[0].to_le_bytes() || bytes[offset+8..offset+16]!=words[1].to_le_bytes() {return Err(());}
                }
            }
            if pointer && (dst.base+offset)%16!=0 {return Err(());}
            tags.push(tag);
        }
        let mut replacement=self.pointer_cells.clone();
        // Ordinary writes invalidate every physical alias, even if payload
        // words happen to match. Rebuild only the destination's typed cells.
        replacement.retain(|(object,_,offset),_| {
            self.translate(*object,*offset).is_some_and(|at| {
                at+16<=dst.base as u64 || (dst.base+dst.length) as u64<=at
            })
        });
        if let AggregateStorage::Local{object,generation,offset:at}=dst.storage {
            for (&(offset,_,pointer),tag) in shape.leaves.iter().zip(&tags) {
                if pointer {
                    let key=(object,generation,at+offset as u64);
                    replacement.remove(&key);
                    if let Some(p)=tag {replacement.insert(key,*p);}
                }
            }
        }
        // Every denial and every allocation is above. Padding is untouched.
        self.pointer_cells=replacement;
        for (&(offset,length,pointer),tag) in shape.leaves.iter().zip(tags) {
            self.memory[dst.base+offset..dst.base+offset+length].copy_from_slice(&bytes[offset..offset+length]);
            if pointer {
                if let AggregateStorage::Heap{first,alignment}=dst.storage {self.aggregate_heap_set(first+(alignment+offset)/16,tag);}
            }
            self.mark_aggregate_initialized((dst.base+offset) as u64,length as u64);
        }
        Ok(())
    }
}
