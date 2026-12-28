//! PAT1 arbitration. All preflight, observation and publication occur under
//! one exclusive borrow. No queued operation, callback or post-write failure.
use super::*;
use crate::anka64::{
    atomic::{self, Error, Event, Instruction, Limits, Op, Progress},
    core::AddressMap, scoped_pointers::{ScopedPointer as Ptr, heap::AllocationOwner},
};

#[derive(Clone, Copy)]
pub(crate) struct AtomicContext<'a> {
    pub agent:AgentId,
    pub domain:DomainId,
    pub context:u64,
    pub owner:Option<AllocationOwner>,
    pub map:&'a AddressMap,
}

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(crate) enum AtomicData { None, Word(u64), Pointer(Option<Ptr>) }

#[derive(Clone, Copy)]
pub(crate) struct AtomicOperands {
    pub address:Ptr,
    pub input:AtomicData,
    pub extra:AtomicData,
}

#[derive(Clone, Copy, Eq, PartialEq)]
struct Key {
    object:ObjectId,
    generation:Generation,
    offset:u64,
    physical:u64,
    bytes:u8,
    private:Option<AllocationOwner>,
}

#[derive(Clone, Copy)]
struct Cell {
    key:Key,
    authority:Ptr,
    domain:DomainId,
    permissions:u8,
    initialized:bool,
    tag:Option<Ptr>,
    writer:u64,
    epoch:u64,
}

pub(super) struct Directory {
    limits:Limits,
    cells:Vec<Cell>,
    progress:Progress,
    epoch:u64,
    last:Option<Event>,
}

fn payload(p:Option<Ptr>) -> [u8;16] {
    let [a,b]=p.map_or([0;2],Ptr::words);
    let mut out=[0;16];
    out[..8].copy_from_slice(&a.to_le_bytes());
    out[8..].copy_from_slice(&b.to_le_bytes());
    out
}

fn charge(n:usize) -> Option<usize> {
    // Fixed logical scratch for a bound request, resolved site, shadow
    // snapshot, reply and two payloads. No operand-sized allocation.
    let scratch=std::mem::size_of::<(AtomicContext<'static>,Instruction,AtomicOperands,
        Key,Cell,AtomicData,Event,[u8;32])>();
    n.checked_mul(std::mem::size_of::<Cell>())?
        .checked_add(std::mem::size_of::<Directory>())?.checked_add(scratch)
}

impl Fabric {
    pub fn protected_atomic_bytes(cells:usize) -> Option<usize> {charge(cells)}

    pub fn configure_protected_atomics(&mut self, limits:Limits) -> Result<(),Error> {
        if self.atomics.is_some() {return Err(Error::Busy);}
        if limits.cells==0 || limits.ranks==0 ||
            charge(limits.cells).is_none_or(|n|n>limits.storage_bytes) {return Err(Error::Capacity);}
        let mut cells=Vec::new();
        cells.try_reserve_exact(limits.cells).map_err(|_|Error::Capacity)?;
        let charged_bytes=charge(cells.capacity()).ok_or(Error::Capacity)?;
        if charged_bytes>limits.storage_bytes {return Err(Error::Capacity);}
        let progress=Progress{rank:0,writes:0,cells:0,charged_bytes};
        self.atomics=Some(Directory{limits,cells,progress,epoch:0,last:None});
        Ok(())
    }

    pub fn protected_atomics_enabled(&self) -> bool {self.atomics.is_some()}
    pub fn atomic_progress(&self) -> Option<Progress> {self.atomics.as_ref().map(|d|d.progress)}
    /// A write produces one new notification, including same-value writes.
    /// Consumers distinguish a previous event from a fault by rank.
    pub fn last_atomic_event(&self) -> Option<Event> {self.atomics.as_ref()?.last}

    #[inline]
    pub(super) fn atomic_overlap(&self,base:u64,len:u64) -> bool {
        if len==0 {return false;}
        self.atomics.as_ref().is_some_and(|d|base.checked_add(len).is_none_or(|end|
            d.cells.iter().any(|c| c.key.physical<end && base<c.key.physical+c.key.bytes as u64)))
    }
    pub(super) fn atomic_object_busy(&self,id:ObjectId) -> bool {
        self.atomics.as_ref().is_some_and(|d|d.cells.iter().any(|c|c.key.object==id))
    }

    fn retire_atomic_if(&mut self, remove:impl Fn(&Cell)->bool) {
        if let Some(d)=&mut self.atomics {
            let memory=&mut self.memory;
            d.cells.retain(|c|{
                if !remove(c) {return true;}
                // Public tags never turn into raw readable handles. Private
                // payloads are still inaccessible and follow A2.3 scrub.
                if c.key.private.is_none() {
                    let at=c.key.physical as usize;
                    memory[at..at+c.key.bytes as usize].fill(0);
                }
                false
            });
            d.progress.cells=d.cells.len();
        }
    }
    pub(super) fn retire_atomic_object(&mut self,id:ObjectId) {
        self.retire_atomic_if(|c|c.key.object==id);
    }
    pub(super) fn retire_atomic_local(&mut self,p:Ptr) {
        self.retire_atomic_if(|c|c.key.private.is_none() && c.authority.words()[0]==p.words()[0]);
    }

    /// Trusted policy revocation. Keep the reservation, tag and payload
    /// protected until lifetime teardown. Never reuse a grant epoch.
    pub fn revoke_atomic_grant(&mut self,epoch:u64) -> Result<(),Error> {
        let d=self.atomics.as_mut().ok_or(Error::Disabled)?;
        let c=d.cells.iter_mut().find(|c|c.epoch==epoch && c.permissions!=0).ok_or(Error::Authority)?;
        c.permissions=0;
        Ok(())
    }

    fn atomic_context_valid(&self,c:AtomicContext<'_>) -> bool {
        c.context!=0 && self.domains.get(&c.domain).is_some_and(|d|d.id==c.domain)
            && self.agents.get(&c.agent).is_some_and(|a|a.id==c.agent &&
                a.domain==c.domain && matches!(a.kind,AgentKind::Cpu(_)))
            && c.owner.is_none_or(|o|o.domain==c.domain && o.context==c.context)
    }

    fn atomic_key(&self,c:AtomicContext<'_>,p:Ptr,bytes:u8,need:u8,reserve:bool)
        -> Result<Key,Error> {
        if self.atomics.is_none() {return Err(Error::Disabled);}
        if !self.atomic_context_valid(c) {return Err(Error::Authority);}
        if !matches!(bytes,1|2|4|8|16) || !matches!(need,9..=11) {return Err(Error::Invalid);}
        if p.union_guard()!=0 || self.scoped_pointers.is_opaque(p) {return Err(Error::Kind);}
        let n=u64::from(bytes);
        let write=need&2!=0;
        let (key,logical)=if self.scoped_pointers.is_heap_pointer(p) {
            let owner=c.owner.ok_or(Error::Authority)?;
            let (object,physical,logical)=self.atomic_heap_site(owner,c.agent,p,n,write,reserve)?;
            (Key{object,generation:Generation(0),offset:p.words()[1],physical,bytes,private:Some(owner)},logical)
        } else {
            let logical=(if write {self.scoped_pointers.write_span(p,c.domain.0,c.context,n)}
                else {self.scoped_pointers.read_span(p,c.domain.0,c.context,n)})
                .map_err(|_|Error::Authority)?;
            let (object,offset)=self.scoped_pointer_backing(p,c.domain).map_err(|_|Error::Authority)?;
            if c.map.resolve_range_single_entry(logical,n)!=Some((object,offset)) ||
                self.pointer_stack_objects.get(&object).is_some_and(|&pair|pair!=(c.context,c.domain)) {
                return Err(Error::Authority);
            }
            let obj=self.objects.get(&object).ok_or(Error::Authority)?;
            let base=self.physical_base(object).ok_or(Error::Authority)?;
            if obj.id!=object || obj.state!=ObjectState::Active || obj.kind!=ObjectKind::Memory
                || base.checked_add(obj.size).is_none_or(|end|end>self.memory.len() as u64)
                || self.heap_pool_overlaps(base,obj.size)
                || !self.domains[&c.domain].capabilities.iter().any(|e|{
                    let cap=&e.cap;
                    u64::from(cap.permissions().0)<=Permissions::ALL_BITS && self.validate(cap)
                        && cap.covers(object,offset,n,Permissions(need))
                }) {return Err(Error::Authority);}
            let physical=base.checked_add(offset).ok_or(Error::Bounds)?;
            if self.pointer_cells.keys().any(|&(o,g,at)|o==object && g==obj.generation
                && at<offset+n && offset<at.saturating_add(16)) {return Err(Error::Kind);}
            (Key{object,generation:obj.generation,offset,physical,bytes,private:None},logical)
        };
        if key.offset%n!=0 || key.physical%n!=0 || logical%n!=0 {return Err(Error::Alignment);}
        if key.physical.checked_add(n).is_none_or(|end|end>self.memory.len() as u64) {
            return Err(Error::Bounds);
        }
        Ok(key)
    }

    pub(crate) fn reserve_pat(&mut self,c:AtomicContext<'_>,p:Ptr,bytes:u8,
        grant:u8,initialized:bool) -> Result<u64,Error> {
        let key=self.atomic_key(c,p,bytes,grant,true)?;
        if self.atomic_overlap(key.physical,u64::from(bytes)) {return Err(Error::Busy);}
        let at=key.physical as usize;
        if initialized && !self.aggregate_initialized(at,bytes as usize) {return Err(Error::Uninitialized);}
        // No promotion of ordinary payload bits to typed authority.
        if bytes==16 && self.memory[at..at+16]!=[0;16] {return Err(Error::Kind);}
        let d=self.atomics.as_mut().ok_or(Error::Disabled)?;
        if d.cells.len()>=d.limits.cells {return Err(Error::Capacity);}
        let epoch=d.epoch.checked_add(1).ok_or(Error::Capacity)?;
        d.cells.push(Cell{key,authority:p,domain:c.domain,permissions:grant,
            initialized,tag:None,writer:0,epoch});
        d.epoch=epoch;
        d.progress.cells=d.cells.len();
        Ok(epoch)
    }

    fn atomic_referent(&self,c:AtomicContext<'_>,p:Ptr) -> Result<u64,Error> {
        if self.scoped_pointers.is_opaque(p) {return Err(Error::Kind);}
        self.check_union_active(p).map_err(|_|Error::Kind)?;
        if self.scoped_pointers.is_heap_pointer(p) {
            let owner=c.owner.ok_or(Error::Authority)?;
            return self.atomic_heap_site(owner,c.agent,p,0,false,false).map(|x|x.2);
        }
        let logical=self.scoped_pointers.read_span(p,c.domain.0,c.context,0).map_err(|_|Error::Authority)?;
        let (o,off)=self.scoped_pointer_backing(p,c.domain).map_err(|_|Error::Authority)?;
        if !self.authorize_pointer_output(c.agent,c.domain,o,off,0) {return Err(Error::Authority);}
        Ok(logical)
    }

    fn shift_atomic(&self,c:AtomicContext<'_>,p:Ptr,op:Op,arg:u64,scale:u64) -> Result<Ptr,Error> {
        let addr=self.atomic_referent(c,p)?;
        let next=match op {
            Op::Forward|Op::Backward => {
                if scale==0 {return Err(Error::Bounds);}
                let length=if self.scoped_pointers.is_heap_pointer(p) {
                    self.scoped_pointers.prepare_heap_pointer(p,c.owner.ok_or(Error::Authority)?)
                        .map_err(|_|Error::Authority)?.logical()
                } else {
                    self.scoped_pointers.storage_span(p).ok_or(Error::Authority)?.1
                };
                let room=p.atomic_room(length,op==Op::Forward).ok_or(Error::Bounds)?;
                if arg>room/scale {return Err(Error::Bounds);}
                (if op==Op::Forward {addr.checked_add(arg*scale)} else {addr.checked_sub(arg*scale)})
                    .ok_or(Error::Bounds)?
            }
            Op::AddressAnd => addr&arg,
            Op::AddressOr => addr|arg,
            Op::AddressXor => addr^arg,
            _ => return Err(Error::Invalid),
        };
        let delta=i64::try_from(i128::from(next)-i128::from(addr)).map_err(|_|Error::Bounds)?;
        let q=if self.scoped_pointers.is_heap_pointer(p) {
            self.scoped_pointers.add_heap_pointer(p,c.owner.ok_or(Error::Authority)?,delta)
                .map_err(|_|Error::Bounds)?
        } else { self.scoped_pointers.add(p,c.domain.0,delta).map_err(|_|Error::Bounds)? };
        if self.atomic_referent(c,q)?!=next {return Err(Error::Bounds);}
        Ok(q)
    }

    fn pointer_effect(&self,c:AtomicContext<'_>,op:Op,a:AtomicOperands,cell:Cell,at:usize)
        -> Result<(AtomicData,Option<Option<Ptr>>),Error> {
        use AtomicData::{Pointer,Word};
        if self.memory[at..at+16]!=payload(cell.tag) {return Err(Error::Kind);}
        if op!=Op::Store {
            if let Some(p)=cell.tag {self.atomic_referent(c,p)?;}
        }
        let old=if op==Op::Store {AtomicData::None} else {Pointer(cell.tag)};
        let next=match (op,a.input,a.extra) {
            (Op::Load,AtomicData::None,AtomicData::None) => None,
            (Op::Exchange|Op::Store,Pointer(y),AtomicData::None) => {
                if let Some(p)=y {self.atomic_referent(c,p)?;}
                Some(y)
            }
            (Op::Cas|Op::WeakCas,Pointer(y),Pointer(x)) => {
                if let Some(p)=x {self.atomic_referent(c,p)?;}
                if let Some(p)=y {self.atomic_referent(c,p)?;}
                // TC107 handle binds registry slot and generation. Views are
                // carried in the token and deliberately excluded from equality.
                (cell.tag.map(Ptr::words)==x.map(Ptr::words)).then_some(y)
            }
            (k,Word(arg),extra) if k.address() => {
                let scale=match extra {
                    Word(n) if k.scaled()=>n, AtomicData::None if !k.scaled()=>1,
                    _=>return Err(Error::Kind),
                };
                Some(Some(self.shift_atomic(c,cell.tag.ok_or(Error::Kind)?,k,arg,scale)?))
            }
            _=>return Err(Error::Kind),
        };
        Ok((old,next))
    }

    pub(crate) fn execute_atomic(&mut self,c:AtomicContext<'_>,ins:Instruction,a:AtomicOperands)
        -> Result<(AtomicData,bool),Error> {
        if ins.encode().is_none() {return Err(Error::Invalid);}
        let op=ins.op;
        let need=op.permissions();
        let key=self.atomic_key(c,a.address,ins.bytes,need,false)?;
        let d=self.atomics.as_ref().ok_or(Error::Disabled)?;
        let idx=d.cells.iter().position(|cell|cell.key==key).ok_or(Error::Kind)?;
        let cell=d.cells[idx];
        // Shared scalar memory permits different domains with their own
        // single complete grants. Private and typed cells bind the issuer.
        if ((key.private.is_some() || key.bytes==16) && cell.domain!=c.domain)
            || cell.permissions&need!=need
            || !self.scoped_pointers.identity_is_live(cell.authority)
            || (key.private.is_some() && cell.authority.words()!=a.address.words())
            {return Err(Error::Authority);}
        if op.cas() && ins.extra==ins.input && a.input!=a.extra {return Err(Error::Invalid);}
        let at=key.physical as usize;
        let n=ins.bytes as usize;
        if op!=Op::Store && (!cell.initialized || !self.aggregate_initialized(at,n)) {
            return Err(Error::Uninitialized);
        }
        if d.progress.rank>=d.limits.ranks {return Err(Error::Rank);}
        let rank=d.progress.rank+1;
        let mut staged=[0u8;16];
        let (old,tag,write)=if n==16 {
            let (old,next)=self.pointer_effect(c,op,a,cell,at)?;
            if let Some(p)=next {staged=payload(p);}
            (old,next.unwrap_or(cell.tag),next.is_some())
        } else {
            let word=|r:Option<u8>,v:AtomicData|match (r,v) {
                (Some(_),AtomicData::Word(x))=>Ok(x),
                (None,AtomicData::None)=>Ok(0),
                _=>Err(Error::Kind),
            };
            let input=word(ins.input,a.input)?;
            let extra=word(ins.extra,a.extra)?;
            let mut lanes=[0;8];
            if op!=Op::Store {lanes[..n].copy_from_slice(&self.memory[at..at+n]);}
            let val=u64::from_le_bytes(lanes);
            let next=atomic::scalar(op,ins.bytes,val,input,extra)?;
            if let Some(v)=next {staged[..n].copy_from_slice(&v.to_le_bytes()[..n]);}
            (if op==Op::Store {AtomicData::None} else {AtomicData::Word(val)},None,next.is_some())
        };
        // Linearization. All potentially failing work has completed.
        if write {
            self.memory[at..at+n].copy_from_slice(&staged[..n]);
            self.mark_aggregate_initialized(key.physical,n as u64);
        }
        let d=self.atomics.as_mut().unwrap();
        let row=&mut d.cells[idx];
        if write {
            row.initialized=true;
            row.tag=tag;
            row.writer=rank;
            d.progress.writes+=1;
        }
        d.progress.rank=rank;
        d.last=Some(Event{rank,writer:row.writer,write,epoch:row.epoch,op,bytes:ins.bytes});
        Ok((old,write))
    }
}

#[cfg(test)]
impl Fabric {
    pub(crate) fn pat_test_cell(&self,epoch:u64) -> (u64,u64,Option<Ptr>) {
        let row=self.atomics.as_ref().unwrap().cells.iter().find(|c|c.epoch==epoch).unwrap();
        let start=row.key.physical as usize;
        let mut raw=[0;16];
        raw[..row.key.bytes as usize].copy_from_slice(&self.memory[start..start+row.key.bytes as usize]);
        (u64::from_le_bytes(raw[..8].try_into().unwrap()),
            u64::from_le_bytes(raw[8..].try_into().unwrap()),row.tag)
    }
}
