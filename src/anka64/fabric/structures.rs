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
pub(crate) struct AggregateShape {pub(crate) size:usize, leaves:Vec<(usize,usize,bool)>,union_selection:bool}
impl AggregateShape {
    pub(super) fn union_selection(size:usize,leaves:Vec<(usize,usize,bool)>)->Self {Self{size,leaves,union_selection:true}}
    pub(crate) fn leaves(&self)->&[(usize,usize,bool)] {&self.leaves}
    fn header(bytes:&[u8], limits:super::super::structures::StructureLimits)->Result<(usize,usize),()> {
        fn word(bytes:&[u8],at:usize)->Result<usize,()> {
            usize::try_from(u64::from_le_bytes(bytes.get(at..at+8).ok_or(())?.try_into().map_err(|_|())?)).map_err(|_|())
        }
        if word(bytes,0)?!=135 || bytes.last()!=Some(&0) {return Err(());}
        let size=word(bytes,8)?;let count=word(bytes,16)?;
        if size==0 || size>limits.object_bytes || count==0 || count>limits.shape_records
            || count.checked_mul(24).and_then(|n|n.checked_add(25))!=Some(bytes.len()) {return Err(());}
        Ok((size,count))
    }
    pub(crate) fn decode(bytes:&[u8], limits:super::super::structures::StructureLimits)->Result<Self,()> {
        let (size,count)=Self::header(bytes,limits)?;
        let leaf_bytes=count.checked_mul(std::mem::size_of::<(usize,usize,bool)>()).ok_or(())?;
        if leaf_bytes>limits.scratch_bytes {return Err(());}
        let word=|at:usize|->Result<usize,()> {
            usize::try_from(u64::from_le_bytes(bytes.get(at..at+8).ok_or(())?.try_into().map_err(|_|())?)).map_err(|_|())
        };
        let mut leaves=Vec::new();leaves.try_reserve_exact(count).map_err(|_|())?;
        if leaves.capacity()!=count {return Err(());}
        let mut end=0;
        for i in 0..count {
            let at=24+i*24;let offset=word(at)?;let length=word(at+8)?;let kind=word(at+16)?;
            if length==0 || offset<end || offset>size || length>size-offset || kind>1
                || (kind==1 && (length!=16 || offset%16!=0)) {return Err(());}
            end=offset+length;leaves.push((offset,length,kind==1));
        }
        Ok(Self {size,leaves,union_selection:false})
    }
    fn pointer_at(&self,offset:usize)->bool {
        self.leaves.binary_search_by_key(&offset,|l|l.0).ok().is_some_and(|i|self.leaves[i].2)
    }
}
#[derive(Debug)]
pub(super) struct AggregateInitialization {
    pointer:ScopedPointer,domain:DomainId,context:u64,base:usize,initialized:Vec<u8>,
}
// One exclusive operation per Fabric, across every guest process. The guard
// owns the reservation: neither a guest integer nor another context can refund
// it. Stack unwinding and every early return release it after temporary drops.
struct AggregateOperation<'a> {fabric:&'a mut Fabric,owner:u64,charge:usize}
impl Drop for AggregateOperation<'_> {
    fn drop(&mut self) {
        assert_eq!(self.fabric.aggregate_scratch,Some((self.owner,self.charge)));
        self.fabric.aggregate_scratch=None;
    }
}
impl Fabric {
    pub(crate) fn aggregate_bytes(&self,region:AggregateRegion)->Result<&[u8],()> {
        self.memory.get(region.base..region.base.checked_add(region.length).ok_or(())?).ok_or(())
    }
    pub(super) fn aggregate_retained_bytes(&self)->Result<usize,()> {
        let records=self.aggregate_init.capacity().checked_mul(std::mem::size_of::<AggregateInitialization>()).ok_or(())?;
        let records=records.checked_add(self.union_accounted_bytes()).ok_or(())?;
        self.aggregate_init.iter().try_fold(records,|n,r|n.checked_add(r.initialized.capacity())).ok_or(())
    }
    /// Descriptor bytes are borrowed, not copied. Leaves, payload, tags and the
    /// replacement sparse map coexist until the atomic commit.
    pub(super) fn aggregate_scratch_bytes(&self,size:usize,count:usize)->Result<usize,()> {
        let leaves=count.checked_mul(std::mem::size_of::<(usize,usize,bool)>()).ok_or(())?;
        let tags=count.checked_mul(std::mem::size_of::<Option<ScopedPointer>>()).ok_or(())?;
        // Conservative sparse-tree node reservation per potential entry. The
        // std B-tree has <=11 entries and <=12 edges per node; allow 16 and 32
        // respectively, plus its header. This includes a sparsely filled root
        // and a transient split node, rather than assuming 128 bytes per entry.
        let node=std::mem::size_of::<((ObjectId,Generation,u64),ScopedPointer)>()
            .checked_mul(16).and_then(|n|n.checked_add(32*std::mem::size_of::<usize>()+64)).ok_or(())?;
        let map=self.pointer_cells.len().checked_add(count).and_then(|n|n.checked_add(1))
            .and_then(|n|n.checked_mul(node)).ok_or(())?;
        leaves.checked_add(size).and_then(|n|n.checked_add(tags)).and_then(|n|n.checked_add(map)).ok_or(())
    }
    pub(super) fn check_aggregate_scratch(&self,scratch:usize)->Result<(),()> {
        let retained=self.aggregate_retained_bytes()?;
        let ceiling=self.structure_limits.tracked_bytes.checked_add(self.structure_limits.scratch_bytes).ok_or(())?;
        if retained>self.structure_limits.tracked_bytes || scratch>self.structure_limits.scratch_bytes
            || retained.checked_add(scratch).is_none_or(|n|n>ceiling) {
            eprintln!("TC135 aggregate budget denied: retained={}/{} scratch={}/{}",retained,
                self.structure_limits.tracked_bytes,scratch,self.structure_limits.scratch_bytes);
            return Err(());
        }
        Ok(())
    }
    pub(crate) fn with_aggregate_shape<T>(&mut self,owner:u64,region:AggregateRegion,
        operation:impl FnOnce(&mut Fabric,&AggregateShape)->Result<T,()>)->Result<T,()> {
        if owner==0 || self.aggregate_scratch.is_some(){return Err(());}
        let (size,count)=AggregateShape::header(self.aggregate_bytes(region)?,self.structure_limits)?;
        let charge=self.aggregate_scratch_bytes(size,count)?;
        self.with_aggregate_reservation(owner,charge,|fabric| {
            let shape=AggregateShape::decode(fabric.aggregate_bytes(region)?,fabric.structure_limits)?;
            operation(fabric,&shape)
        })
    }
    fn with_aggregate_reservation<T>(&mut self,owner:u64,charge:usize,
        operation:impl FnOnce(&mut Fabric)->Result<T,()>)->Result<T,()> {
        if owner==0 || self.aggregate_scratch.is_some(){return Err(());}
        self.check_aggregate_scratch(charge)?;
        self.aggregate_scratch=Some((owner,charge));
        let guard=AggregateOperation{fabric:self,owner,charge};
        operation(&mut *guard.fabric)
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
        let used=self.aggregate_retained_bytes()?;
        let record_bytes=std::mem::size_of::<AggregateInitialization>();
        let extra_record=if self.aggregate_init.len()==self.aggregate_init.capacity(){record_bytes}else{0};
        let requested=region.length.checked_add(extra_record).ok_or(())?;
        let objects=self.aggregate_init.len().checked_add(self.union_states.len()).and_then(|n|n.checked_add(self.union_views.len())).ok_or(())?;
        if objects>=self.structure_limits.tracked_objects
            || used.checked_add(requested).is_none_or(|n|n>self.structure_limits.tracked_bytes) {
            eprintln!("TC135 aggregate tracking denied: objects={}/{} bytes={} requested={} limit={}",objects,self.structure_limits.tracked_objects,used,region.length,self.structure_limits.tracked_bytes);
            return Err(());
        }
        let new_capacity=self.aggregate_init.len().checked_add(1).ok_or(())?;
        let staged_records=if extra_record!=0 {new_capacity.checked_mul(record_bytes).ok_or(())?}else{0};
        let charge=region.length.checked_add(staged_records).ok_or(())?;
        self.with_aggregate_reservation(context,charge,|fabric| {
            let mut initialized=Vec::new();initialized.try_reserve_exact(region.length).map_err(|_|())?;
            if initialized.capacity()!=region.length {return Err(());}
            initialized.resize(region.length,0);
            // Stage a growing record vector instead of reallocating the live
            // vector before we know its actual capacity. Denial preserves it.
            let mut replacement=Vec::new();
            if extra_record!=0 {
                replacement.try_reserve_exact(new_capacity).map_err(|_|())?;
                if replacement.capacity()!=new_capacity{return Err(());}
                replacement.append(&mut fabric.aggregate_init);
                std::mem::swap(&mut replacement,&mut fabric.aggregate_init);
            }
            fabric.aggregate_init.push(AggregateInitialization {pointer,domain,context,base:region.base,initialized});
            Ok(())
        })
    }
    pub(super) fn rebind_aggregate_lifetime(&mut self,old:ScopedPointer,new:ScopedPointer) {
        for r in &mut self.aggregate_init {if r.pointer==old {r.pointer=new;}}
    }
    pub(super) fn prune_aggregate_initialization(&mut self) {
        self.prune_unions();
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
    pub(super) fn aggregate_initialized(&self,base:usize,length:usize)->bool {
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
        self.aggregate_copy_mode(dst,src,shape,shape.union_selection)
    }
    pub(crate) fn aggregate_copy_selected(&mut self,dst:AggregateRegion,src:Option<AggregateRegion>,shape:&AggregateShape)->Result<(),()> {
        self.aggregate_copy_mode(dst,src,shape,true)
    }
    fn aggregate_copy_mode(&mut self,dst:AggregateRegion,src:Option<AggregateRegion>,shape:&AggregateShape,union_selection:bool)->Result<(),()> {
        if dst.length!=shape.size || src.is_some_and(|r|r.length!=shape.size)
            || (!union_selection && !self.aggregate_tags_fit(dst,shape)) {return Err(());}
        if let Some(src)=src {
            if (dst.base!=src.base && dst.base<src.base+src.length && src.base<dst.base+dst.length)
                || !self.aggregate_tags_fit(src,shape) {return Err(());}
            for &(offset,length,_) in &shape.leaves {
                if !self.aggregate_initialized(src.base+offset,length) {return Err(());}
            }
        }
        let scratch=self.aggregate_scratch_bytes(shape.size,shape.leaves.capacity())?;
        self.check_aggregate_scratch(scratch)?;
        if self.aggregate_scratch.is_some_and(|(_,reserved)|scratch>reserved){return Err(());}
        let mut bytes=Vec::new();bytes.try_reserve_exact(shape.size).map_err(|_|())?;
        if bytes.capacity()!=shape.size{return Err(());}bytes.resize(shape.size,0);
        let mut tags=Vec::new();tags.try_reserve_exact(shape.leaves.len()).map_err(|_|())?;
        if tags.capacity()!=shape.leaves.len(){return Err(());}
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
        self.invalidate_union_pointer_cells(dst.base,dst.length);
        if union_selection {if let AggregateStorage::Heap{first,alignment}=dst.storage {
            for i in 0..(alignment+dst.length+15)/16 {self.aggregate_heap_set(first+i,None);}
        }}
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

#[cfg(test)]
mod accounting_tests {
    use super::*;
    fn descriptor(f:&mut Fabric)->AggregateRegion {
        let mut bytes=Vec::new();
        for n in [135u64,32,2,0,8,0,16,16,1] {bytes.extend(n.to_le_bytes());}
        bytes.push(0);f.write_physical(0,&bytes);
        AggregateRegion{base:0,length:bytes.len(),storage:AggregateStorage::Local{
            object:ObjectId(1),generation:Generation(1),offset:0}}
    }
    #[test]
    fn tc135_scratch_is_reserved_before_decode_and_released_on_each_failure() {
        let mut f=Fabric::new(4096);let region=descriptor(&mut f);
        let charge=f.aggregate_scratch_bytes(32,2).unwrap();
        // Borrowed descriptor adds no second allocation to the peak.
        assert_eq!(f.aggregate_bytes(region).unwrap().as_ptr(),f.memory.as_ptr());
        let before=f.read_physical(0,region.length as u64).to_vec();
        f.structure_limits.scratch_bytes=charge-1;
        assert!(f.with_aggregate_shape::<()>(7,region,|_,_|panic!("must refuse before callback")).is_err());
        assert!(f.aggregate_scratch.is_none());
        f.structure_limits.scratch_bytes=charge;
        for _ in 0..3 {
            assert!(f.with_aggregate_shape(7,region,|f,shape| {
                assert_eq!(f.aggregate_scratch,Some((7,charge)));
                assert_eq!(shape.leaves.len(),2);
                assert!(f.with_aggregate_shape(8,region,|_,_|Ok(())).is_err());
                Err::<(),()>(())
            }).is_err());
            assert!(f.aggregate_scratch.is_none());
        }
        // A malformed late leaf fails after reservation and still refunds it.
        f.write_physical(64,&2u64.to_le_bytes());
        assert!(f.with_aggregate_shape(7,region,|_,_|Ok(())).is_err());
        assert!(f.aggregate_scratch.is_none());
        f.write_physical(0,&before);
        f.with_aggregate_shape(7,region,|_,_|Ok(())).unwrap();
        assert!(f.aggregate_scratch.is_none());
        assert_eq!(f.read_physical(0,region.length as u64),before);
        assert!(f.with_aggregate_shape(0,region,|_,_|Ok(())).is_err());
    }
    #[test]
    fn tc135_scratch_addition_overflow_fails_before_reservation() {
        let f=Fabric::new(4096);
        assert!(f.aggregate_scratch_bytes(usize::MAX,2).is_err());
        assert!(f.aggregate_scratch_bytes(32,usize::MAX).is_err());
    }
}
