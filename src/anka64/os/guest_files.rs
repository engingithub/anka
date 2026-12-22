//! GF130-R1 synchronous protected guest bridge. One explicitly supplied file,
//! one open handle, bounded private staging. No guest pathname or integer handle.
use super::*;
use crate::anka64::authority_persistence::{Error,Verdict,ordinary_file::{READ,WRITE,LOOKUP,CREATE,
    snapshots::{Store,Actor,Handle,Evidence,Scope}}};
use crate::anka64::scoped_pointers::{ScopedPointer,heap::{AllocationOwner,HostStorageReservation,HeapError}};

pub(crate) struct EvidenceBox(pub Box<dyn Evidence>);
impl Evidence for EvidenceBox {fn authorize(&mut self,s:Scope<'_>)->Verdict {self.0.authorize(s)}}
/// Trusted runner input. Neither this type nor an authority Boolean is a guest ABI.
pub(crate) struct Binding {store:Store,name:String,rights:u64,evidence:EvidenceBox}
impl Binding {
    pub(crate) fn new(store:Store,name:&str,rights:u64,evidence:Box<dyn Evidence>)->Result<Self,Error> {
        if !crate::anka64::authority_persistence::ordinary_file::component(name)
            || rights&!(READ|WRITE|LOOKUP|CREATE)!=0 || rights&LOOKUP==0 {return Err(Error::Authority)}
        Ok(Self{store,name:name.to_owned(),rights,evidence:EvidenceBox(evidence)})
    }
}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
struct Reply {status:u64,effect:u64,count:u64,eof:u64,revision:u64,request:u64}
impl Reply {
    fn empty()->Self {Self{status:0,effect:0,count:0,eof:0,revision:0,request:0}}
    fn error(e:Error)->Self {Self{status:match e {Error::Authority=>1,Error::InvalidRequest=>2,
        Error::Conflict|Error::BackendBusy=>4,Error::Capacity|Error::Exhausted=>5,
        Error::CommitUncertain=>7,_=>6},..Self::empty()}}
    fn field(self,n:u64)->Option<u64> {Some(match n {0=>self.status,1=>self.effect,2=>self.count,
        3=>self.eof,4=>self.revision,5=>self.request,_=>return None})}
}
pub(super) struct Service {
    owner:AllocationOwner,actor:Actor,binding:Binding,scope:ScopedPointer,
    handle:Option<(ScopedPointer,Handle)>,buffer:Vec<u8>,storage:HostStorageReservation,
    reply:Reply,unsettled:Option<u64>,
}
impl Kernel {
    pub(crate) fn bind_guest_files(&mut self,key:ProcessKey,binding:Binding)->Result<(),HeapError> {
        if self.guest_files.is_some() || self.guest_directories.is_some() {return Err(HeapError::Busy)}
        let core=&self.processes.get(key.slot).ok_or(HeapError::Owner)?.core;
        let owner=CurrentHeapProcess::from_processes(&self.processes,key).ok_or(HeapError::Owner)?.owner();
        if !core.protected_application() || core.heap_owner()?!=owner {return Err(HeapError::Owner)}
        let account=match self.fabric.scoped_pointers.heap_account(owner) {
            Some(a)=>a,None=>self.compiler_heap_account(key)?,
        };
        let actor=Actor{caller:crate::anka64::authority_persistence::ordinary_file::Caller{
            owner:u64::try_from(key.slot).ok().and_then(|n|n.checked_add(1)).ok_or(HeapError::Owner)?,incarnation:u64::from(key.generation)+1},
            executor:owner.context,execution:u64::from(key.generation)+1};
        let window=binding.store.profile().window;
        // Staging plus the transient nonheap copy, admitted before allocation.
        let charge=(window as u64).checked_mul(2).and_then(|n|n.checked_add(std::mem::size_of::<Service>() as u64))
            .and_then(|n|n.checked_add(binding.name.capacity() as u64+512)).ok_or(HeapError::Size)?;
        let storage=self.fabric.scoped_pointers.reserve_host_storage(account,charge,self.fabric.scoped_pointers.revision())?;
        let mut buffer=Vec::new();
        if buffer.try_reserve_exact(window).is_err() || buffer.capacity()!=window {
            drop(buffer);let _=self.fabric.scoped_pointers.release_host_storage(storage);return Err(HeapError::HostAllocation)
        }
        buffer.resize(window,0);
        let scope=match self.fabric.scoped_pointers.issue_opaque(owner) {
            Ok(p)=>p,Err(e)=>{drop(buffer);let _=self.fabric.scoped_pointers.release_host_storage(storage);return Err(HeapError::Pointer(e))}
        };
        self.guest_files=Some(Service{owner,actor,binding,scope,handle:None,buffer,storage,
            reply:Reply::empty(),unsettled:None});Ok(())
    }
    fn guest_file_current(&self,idx:usize,s:&Service)->bool {
        self.processes.get(idx).is_some_and(|p|p.core.heap_owner()==Ok(s.owner)
            && s.owner.process.slot==idx && p.generation==s.owner.process.generation
            && p.state==ProcessState::Running)
            && self.fabric.scoped_pointers.opaque_owner(s.scope)==Some(s.owner)
            && self.fabric.scoped_pointers.check_host_storage(s.storage,s.owner,
                self.fabric.scoped_pointers.revision()).is_ok()
    }
    /// Admission to file syscall dispatch, not authorization of an operation.
    /// Only the exact live delegate may enter; the handler still validates the
    /// trap, opaque values, buffers, rights and current backend evidence.
    pub(super) fn guest_file_binding_current(&self,idx:usize)->bool {
        self.guest_files.as_ref().is_some_and(|s|self.guest_file_current(idx,s))
    }
    pub(super) fn discard_all_guest_files(&mut self) {
        if let Some(owner)=self.guest_files.as_ref().map(|s|s.owner) {self.discard_guest_files_owned_by(owner);}
    }
    pub(super) fn discard_guest_files_owned_by(&mut self,owner:AllocationOwner) {
        if !self.guest_files.as_ref().is_some_and(|s|s.owner==owner) {return}
        let mut s=self.guest_files.take().unwrap();
        if let Some((p,h))=s.handle.take() {
            let _=s.binding.store.close(&h,s.actor);let _=self.fabric.scoped_pointers.retire_opaque(p,owner);
        }
        let _=self.fabric.scoped_pointers.retire_opaque(s.scope,owner);
        s.buffer.fill(0);drop(std::mem::take(&mut s.buffer));
        // The durable store retains pending/committed mutation records on exit.
        let storage=s.storage;drop(s);
        let _=self.fabric.scoped_pointers.release_host_storage(storage);
    }
    pub(super) fn handle_guest_file(&mut self,idx:usize,words:[u64;16],kinds:[Option<ScopedPointer>;6]) {
        if self.processes[idx].core.protected_syscall_image()!=Some((words,kinds)) {
            self.finish_process(idx,ProcessResult::ProtectionFault);return
        }
        let Some(mut s)=self.guest_files.take() else {
            if words[0]==SYS_FILE_REF {let _=self.processes[idx].core.commit_file_reference(words,kinds,None);}
            else {self.processes[idx].core.write_syscall_result(0,u64::MAX);}
            self.resume_from_trap(idx);return
        };
        if !self.guest_file_current(idx,&s) {
            self.guest_files=Some(s);self.finish_process(idx,ProcessResult::ProtectionFault);return
        }
        if words[0]==SYS_FILE_RESULT {
            let n=if kinds[..2].iter().all(Option::is_none) && words[2]==0 && words[3]==0 {s.reply.field(words[1]).unwrap_or(u64::MAX)} else {u64::MAX};
            self.processes[idx].core.write_syscall_result(0,n);
        } else {
            let pointer=if words[0]==SYS_FILE_REF {self.guest_file_reference(&mut s,words,kinds)}
                else {self.guest_file_io(idx,&mut s,words,kinds);None};
            s.buffer.fill(0);
            if words[0]==SYS_FILE_REF {
                if self.processes[idx].core.commit_file_reference(words,kinds,pointer).is_err() {
                    self.guest_files=Some(s);self.finish_process(idx,ProcessResult::ProtectionFault);return
                }
            } else {
                self.processes[idx].core.write_syscall_result(0,if s.reply.status==0 {s.reply.count}else{u64::MAX});
            }
        }
        self.guest_files=Some(s);self.resume_from_trap(idx);
    }
    fn guest_file_reference(&mut self,s:&mut Service,w:[u64;16],k:[Option<ScopedPointer>;6])->Option<ScopedPointer> {
        s.reply=Reply::empty();
        if k[0].is_some() || k[2].is_some() || w[4]!=0 || w[5]!=0 {s.reply=Reply::error(Error::InvalidRequest);return None}
        if w[1]==0 && k[1].is_none() && w[2..4]==[0,0] {return Some(s.scope)}
        if k[1]!=Some(s.scope) || w[2..4]!=s.scope.words() {s.reply=Reply::error(Error::Authority);return None}
        if !matches!(w[1],1|2) {s.reply=Reply::error(Error::InvalidRequest);return None}
        if s.unsettled.is_some() {s.reply=Reply{status:7,effect:2,request:s.unsettled.unwrap(),..Reply::empty()};return None}
        if s.handle.is_some() {s.reply=Reply{status:3,..Reply::empty()};return None}
        if w[1]==1 && s.binding.rights&CREATE==0 {s.reply=Reply::error(Error::Authority);return None}
        let rights=s.binding.rights&(READ|WRITE);
        if rights==0 {s.reply=Reply::error(Error::Authority);return None}
        let p=match self.fabric.scoped_pointers.issue_opaque(s.owner) {
            Ok(p)=>p,Err(_)=>{s.reply=Reply::error(Error::Capacity);return None}
        };
        if w[1]==1 {
            let request=match s.binding.store.next_request() {Ok(n)=>n,Err(e)=>{
                let _=self.fabric.scoped_pointers.retire_opaque(p,s.owner);s.reply=Reply::error(e);return None}};
            s.unsettled=Some(request);
            match s.binding.store.create_file(&s.binding.name,request,s.actor,&mut s.binding.evidence) {
                Ok(o)=>{s.unsettled=None;s.reply=Reply{effect:1,revision:o.revision,request,..Reply::empty()};}
                Err(e)=>{Self::guest_file_mutation_error(s,request,e);let _=self.fabric.scoped_pointers.retire_opaque(p,s.owner);return None}
            }
        }
        match s.binding.store.open_file(&s.binding.name,rights,s.actor,&mut s.binding.evidence) {
            Ok(h)=>{s.handle=Some((p,h));Some(p)}
            Err(e)=>{let effect=s.reply.effect;let request=s.reply.request;let revision=s.reply.revision;
                s.reply=Reply{effect,request,revision,..Reply::error(e)};let _=self.fabric.scoped_pointers.retire_opaque(p,s.owner);None}
        }
    }
    fn guest_file_mutation_error(s:&mut Service,request:u64,e:Error) {
        if s.binding.store.unsubmitted(request) {s.unsettled=None;s.reply=Reply::error(e);}
        else {s.reply=Reply{status:7,effect:2,request,..Reply::empty()};}
    }
    fn guest_file_io(&mut self,idx:usize,s:&mut Service,w:[u64;16],k:[Option<ScopedPointer>;6]) {
        s.reply=Reply::empty();
        if k[0].is_some() || k[3].is_some() || w[7]!=0 {s.reply=Reply::error(Error::InvalidRequest);return}
        if w[1]==7 { // Read-only exact outcome observation, never a retry.
            if k[1]!=Some(s.scope) || w[2..4]!=s.scope.words() || k[2].is_some() || w[4..8]!=[0;4] {s.reply=Reply::error(Error::Authority);return}
            let Some(request)=s.unsettled else {s.reply=Reply::error(Error::InvalidRequest);return};
            match s.binding.store.outcome(request,s.actor,&mut s.binding.evidence) {
                Ok(o)=>{s.unsettled=None;s.reply=Reply{effect:u64::from(o.committed),count:o.bytes,revision:o.revision,request,..Reply::empty()};}
                Err(_)=>s.reply=Reply{status:7,effect:2,request,..Reply::empty()},
            }return
        }
        let Some((p,h))=s.handle.as_ref() else {s.reply=Reply::error(Error::Authority);return};
        if k[1]!=Some(*p) || w[2..4]!=p.words() || self.fabric.scoped_pointers.opaque_owner(*p)!=Some(s.owner) {s.reply=Reply::error(Error::Authority);return}
        if matches!(w[1],22|23) {
            if k[2].is_some() || w[4..6]!=[0,0]{s.reply=Reply::error(Error::InvalidRequest);return}
            if s.unsettled.is_some(){s.reply=Reply{status:7,effect:2,request:s.unsettled.unwrap(),..Reply::empty()};return}
            let result=if w[1]==22{s.binding.store.stream_info(h,s.actor,w[6],&mut s.binding.evidence)}
                else{s.binding.store.seek(h,s.actor,w[6],&mut s.binding.evidence).map(|_|0)};
            match result{Ok(n)=>s.reply.count=n,Err(e)=>s.reply=Reply::error(e)}return
        }
        if w[1]==3 {
            if k[2].is_some() || w[4..8]!=[0;4] {s.reply=Reply::error(Error::InvalidRequest);return}
            if let Err(e)=s.binding.store.close(h,s.actor) {s.reply=Reply::error(e);return}
            let (p,_)=s.handle.take().unwrap();let _=self.fabric.scoped_pointers.retire_opaque(p,s.owner);return
        }
        if !matches!(w[1],4|5) || w[6]>s.buffer.len() as u64 {s.reply=Reply::error(Error::InvalidRequest);return}
        if s.unsettled.is_some() {s.reply=Reply{status:7,effect:2,request:s.unsettled.unwrap(),..Reply::empty()};return}
        let requested=w[6] as usize;let read=w[1]==4;
        if !read && requested==0 {s.reply=Reply::error(Error::InvalidRequest);return}
        let (count,read_revision)=if read {match s.binding.store.read_view(h,s.actor,requested){Ok(n)=>n,Err(e)=>{s.reply=Reply::error(e);return}}}else{(requested,0)};
        // The exclusive Kernel borrow keeps this exact protected range stable
        // through synchronous backend I/O and final copy. No guest is scheduled.
        let span=if count==0 {None}else{
            let Some(p)=k[2].filter(|p|p.words()==[w[4],w[5]]) else {s.reply=Reply::error(Error::Authority);return};
            let core=&self.processes[idx].core;
            let checked=if read {core.syscall_write_span(&self.fabric,p,count as u64)}else{core.syscall_read_span(&self.fabric,p,count as u64)};
            let (o,offset)=match checked {Ok(span)=>span,Err(_)=>{s.reply=Reply::error(Error::Authority);return}};
            // Bounds/ownership alone do not establish plain-byte storage. Check
            // every overlapping kind cell before backend I/O or staging a copy.
            let plain=if self.fabric.scoped_pointers.is_heap_pointer(p) {
                self.fabric.check_heap_file_buffer(s.owner,core.agent,p,count as u64,read).is_ok()
            }else{self.fabric.file_buffer_has_no_pointer_cells(o,offset,count as u64)};
            if !plain {s.reply=Reply::error(Error::Authority);return}
            Some((p,o,offset))
        };
        if read {
            match s.binding.store.read(h,s.actor,&mut s.buffer,requested,None,&mut s.binding.evidence) {
                Ok(out)=>{
                    if out.bytes as usize!=count {s.reply=Reply::error(Error::CorruptRecord);return}
                    if let Some((p,o,offset))=span {
                        let core=&self.processes[idx].core;
                        let copied=if self.fabric.scoped_pointers.is_heap_pointer(p) {
                            self.fabric.write_heap_bytes(s.owner,core.agent,p,&s.buffer[..count]).is_ok()
                        }else{self.fabric.execute_write(MemoryRequest{context:AccessContext{agent:core.agent,domain:core.domain,privilege:Privilege::Supervisor},
                            object:o,offset,length:count as u64,width:Width::Byte,kind:AccessKind::Write},s.buffer[..count].to_vec()).is_ok()};
                        if !copied {s.reply=Reply::error(Error::Authority);return}
                    }
                    s.reply=Reply{count:out.bytes as u64,eof:u64::from(out.eof),revision:read_revision,..Reply::empty()};
                }
                Err(e)=>s.reply=Reply::error(e),
            }
        }else{
            let (p,o,offset)=span.unwrap();let core=&self.processes[idx].core;
            let copied=if self.fabric.scoped_pointers.is_heap_pointer(p) {
                self.fabric.read_heap_bytes(s.owner,core.agent,p,&mut s.buffer[..count]).is_ok()
            }else{match self.fabric.execute_read(MemoryRequest{context:AccessContext{agent:core.agent,domain:core.domain,privilege:Privilege::Supervisor},
                object:o,offset,length:count as u64,width:Width::Byte,kind:AccessKind::Read}) {Ok(b)=>{s.buffer[..count].copy_from_slice(&b);true},Err(_)=>false}};
            if !copied {s.reply=Reply::error(Error::Authority);return}
            let request=match s.binding.store.next_request(){Ok(n)=>n,Err(e)=>{s.reply=Reply::error(e);return}};
            let expected=match s.binding.store.head_revision(){Ok(n)=>n,Err(e)=>{s.reply=Reply::error(e);return}};
            // Backend checks that this handle still pins the expected head.
            s.unsettled=Some(request);
            match s.binding.store.write(h,s.actor,request,expected,&s.buffer[..count],&mut s.binding.evidence) {
                Ok(out)=>{s.unsettled=None;s.reply=Reply{effect:1,count:out.bytes,revision:out.revision,request,..Reply::empty()};}
                Err(e)=>Self::guest_file_mutation_error(s,request,e),
            }
        }
    }
}
#[cfg(test)] mod tests;
