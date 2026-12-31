//! DR132 protected guest bindings. Uses the existing typed file traps, never a
//! numeric descriptor, host pathname, unbounded queue, or serialized pointer.
use super::*;
use std::sync::Arc;
mod adapters;
use adapters::{AdapterProfile,ResolvedPath};
use crate::anka64::authority_persistence::{Error,Verdict,ordinary_file::{self,directories as dr,metadata as fm}};
use crate::anka64::scoped_pointers::{ScopedPointer,heap::{AllocationOwner,HostStorageReservation,HeapError}};
struct EvidenceBox(Box<dyn dr::Evidence>);
impl dr::Evidence for EvidenceBox{
    fn authorize(&mut self,s:dr::Scope<'_>)->Verdict{self.0.authorize(s)}
    fn file(&mut self,s:ordinary_file::snapshots::Scope<'_>)->Verdict{self.0.file(s)}
    fn metadata_realm(&mut self,n:ordinary_file::Namespace)->Option<u64>{self.0.metadata_realm(n)}
    fn metadata_authorize(&mut self,r:fm::Request)->Verdict{self.0.metadata_authorize(r)}
    fn metadata_time(&mut self,r:fm::Request,f:fm::Field)->Option<fm::TimeEvidence>{self.0.metadata_time(r,f)}
}
pub(crate) struct Binding{store:dr::Store,rights:u64,file_rights:u64,evidence:EvidenceBox,supplied:Vec<dr::Name>,adapters:AdapterProfile}
impl Binding{
    pub(crate) fn new(store:dr::Store,rights:u64,file_rights:u64,evidence:Box<dyn dr::Evidence>,supplied:Vec<dr::Name>)->Result<Self,Error>{
        if rights==0 || rights&!dr::ALL!=0 || file_rights&!(ordinary_file::READ|ordinary_file::WRITE)!=0 || supplied.len()>store.profile().depth{return Err(Error::Authority)}
        Ok(Self{store,rights,file_rights,evidence:EvidenceBox(evidence),supplied,adapters:AdapterProfile::selected()?})
    }
}
#[derive(Clone,Copy,Debug)]
struct Reply{status:u64,effect:u64,count:u64,eof:u64,revision:u64,request:u64}
impl Reply{
    fn empty()->Self{Self{status:0,effect:0,count:0,eof:0,revision:0,request:0}}
    fn error(e:Error)->Self{Self{status:match e{Error::Authority=>1,Error::InvalidRequest=>2,Error::Conflict|Error::BackendBusy=>4,Error::Capacity|Error::Exhausted=>5,Error::CommitUncertain=>7,_=>6},..Self::empty()}}
    fn field(self,n:u64)->Option<u64>{Some(match n{0=>self.status,1=>self.effect,2=>self.count,3=>self.eof,4=>self.revision,5=>self.request,_=>return None})}
}
enum Resource{Scope(Arc<dr::Capability>),File(dr::FileHandle)}
struct Slot{pointer:ScopedPointer,resource:Resource,cursor:Option<dr::Cursor>,path:Option<ResolvedPath>,stream:bool,save:Option<fm::View>}
impl Slot{fn new(pointer:ScopedPointer,resource:Resource)->Self{Self{pointer,resource,cursor:None,path:None,stream:false,save:None}}}
pub(super) struct Service{
    owner:AllocationOwner,actor:dr::Actor,binding:Binding,slots:Vec<Slot>,root:ScopedPointer,cwd:ScopedPointer,
    buffer:Vec<u8>,storage:HostStorageReservation,reply:Reply,
    staged:Option<(ScopedPointer,dr::Name,u64)>,target:Option<ScopedPointer>,expected:Option<u64>,
    staged_path:Option<(ScopedPointer,ResolvedPath)>,adapter_work:u64,uncertain:Option<u64>,file_uncertain:Option<(u64,u64)>,
}
impl Service{
    fn slot(&self,p:ScopedPointer)->Result<usize,Error>{self.slots.iter().position(|s|s.pointer==p).ok_or(Error::Authority)}
    fn cap(&self,i:usize)->Result<&dr::Capability,Error>{match &self.slots[i].resource{Resource::Scope(c)=>Ok(c),_=>Err(Error::Authority)}}
}
mod cwd;
impl Kernel{
    pub(crate) fn bind_guest_directories(&mut self,key:ProcessKey,mut binding:Binding)->Result<(),HeapError>{
        if self.guest_files.is_some() || self.guest_directories.is_some(){return Err(HeapError::Busy)}
        let core=&self.processes.get(key.slot).ok_or(HeapError::Owner)?.core;
        let owner=CurrentHeapProcess::from_processes(&self.processes,key).ok_or(HeapError::Owner)?.owner();
        if !core.protected_application() || core.heap_owner()?!=owner{return Err(HeapError::Owner)}
        let actor=dr::Actor{caller:ordinary_file::Caller{owner:key.slot as u64+1,incarnation:key.generation as u64+1},executor:owner.context,execution:key.generation as u64+1};
        let mut root=binding.store.root(binding.rights,actor,&mut binding.evidence).map_err(|_|HeapError::Owner)?;
        for name in &binding.supplied{root=binding.store.descend(&root,name.bytes(),binding.rights,actor,&mut binding.evidence).map_err(|_|HeapError::Owner)?;}
        let profile=binding.store.profile();let window=profile.file.window.max(dr::ENTRY_BYTES).max(dr::NAME_MAX*2+1).max(binding.adapters.path_bytes);
        // Retained exact-save expectations are charged before slot admission;
        // the selected DR capability and existing owner/global ceilings apply.
        let slot_bytes=512u64.checked_add(std::mem::size_of::<Option<fm::View>>() as u64).ok_or(HeapError::Size)?;
        let charge=(window as u64).checked_mul(2).and_then(|n|n.checked_add((profile.capabilities as u64).checked_mul(slot_bytes)?))
            .and_then(|n|n.checked_add(std::mem::size_of::<Service>() as u64+8192))
            .and_then(|n|n.checked_add(binding.adapters.storage_bytes().ok()?)).ok_or(HeapError::Size)?;
        let account=match self.fabric.scoped_pointers.heap_account(owner){Some(a)=>a,None=>self.compiler_heap_account(key)?};
        let storage=self.fabric.scoped_pointers.reserve_host_storage(account,charge,self.fabric.scoped_pointers.revision())?;
        let mut buffer=Vec::new();let mut slots=Vec::new();
        if buffer.try_reserve_exact(window).is_err() || slots.try_reserve_exact(profile.capabilities).is_err(){let _=self.fabric.scoped_pointers.release_host_storage(storage);return Err(HeapError::HostAllocation)}
        buffer.resize(window,0);
        let pointer=match self.fabric.scoped_pointers.issue_opaque(owner){Ok(p)=>p,Err(e)=>{drop(buffer);drop(slots);let _=self.fabric.scoped_pointers.release_host_storage(storage);return Err(HeapError::Pointer(e))}};
        slots.push(Slot::new(pointer,Resource::Scope(Arc::new(root))));
        let adapter_work=binding.adapters.work;
        self.guest_directories=Some(Service{owner,actor,binding,slots,root:pointer,cwd:pointer,buffer,storage,reply:Reply::empty(),staged:None,target:None,expected:None,staged_path:None,adapter_work,uncertain:None,file_uncertain:None});Ok(())
    }
    fn directory_current(&self,idx:usize,s:&Service)->bool{
        self.processes.get(idx).is_some_and(|p|p.core.heap_owner()==Ok(s.owner) && p.generation==s.owner.process.generation && idx==s.owner.process.slot && p.state==ProcessState::Running)
            && self.fabric.scoped_pointers.check_host_storage(s.storage,s.owner,self.fabric.scoped_pointers.revision()).is_ok()
    }
    pub(super) fn guest_directory_binding_current(&self,idx:usize)->bool{self.guest_directories.as_ref().is_some_and(|s|self.directory_current(idx,s))}
    pub(super) fn discard_guest_directories_owned_by(&mut self,owner:AllocationOwner){
        if !self.guest_directories.as_ref().is_some_and(|s|s.owner==owner){return}
        let mut s=self.guest_directories.take().unwrap();s.staged_path=None;s.staged=None;
        for slot in s.slots.drain(..){if let Resource::File(h)=slot.resource{let _=s.binding.store.close_file(&h,s.actor);}let _=self.fabric.scoped_pointers.retire_opaque(slot.pointer,owner);}
        s.buffer.fill(0);let storage=s.storage;drop(s);let _=self.fabric.scoped_pointers.release_host_storage(storage);
    }
    pub(super) fn discard_all_guest_directories(&mut self){if let Some(owner)=self.guest_directories.as_ref().map(|s|s.owner){self.discard_guest_directories_owned_by(owner)}}
    pub(super) fn handle_guest_directory(&mut self,idx:usize,w:[u64;16],k:[Option<ScopedPointer>;6]){
        if self.processes[idx].core.protected_syscall_image()!=Some((w,k)){self.finish_process(idx,ProcessResult::ProtectionFault);return}
        let Some(mut s)=self.guest_directories.take()else{self.finish_process(idx,ProcessResult::ProtectionFault);return};
        if !self.directory_current(idx,&s){self.guest_directories=Some(s);self.finish_process(idx,ProcessResult::ProtectionFault);return}
        if w[0]==SYS_FILE_RESULT{
            let result=if k[..2].iter().all(Option::is_none) && w[2..4]==[0;2]{s.reply.field(w[1]).unwrap_or(u64::MAX)}else{u64::MAX};
            self.processes[idx].core.write_syscall_result(0,result);
        }else{
            s.reply=Reply::empty();
            let result=if w[0]==SYS_FILE_REF{self.directory_reference(&mut s,w,k)}else{self.directory_io(idx,&mut s,w,k).map(|_|None)};
            let pointer=match result{Ok(p)=>p,Err(e)=>{if s.reply.effect!=2{s.reply=Reply::error(e)}None}};
            s.buffer.fill(0);
            if w[0]==SYS_FILE_REF{
                if self.processes[idx].core.commit_file_reference(w,k,pointer).is_err(){self.guest_directories=Some(s);self.finish_process(idx,ProcessResult::ProtectionFault);return}
            }else{self.processes[idx].core.write_syscall_result(0,if s.reply.status==0{s.reply.count}else{u64::MAX});}
        }
        self.guest_directories=Some(s);self.resume_from_trap(idx);
    }
    fn directory_reference(&mut self,s:&mut Service,w:[u64;16],k:[Option<ScopedPointer>;6])->Result<Option<ScopedPointer>,Error>{
        if k[0].is_some() || k[2].is_some() || w[4..6]!=[0;2]{return Err(Error::InvalidRequest)}
        // TC208. Borrowed until the next successful chdir. REF 0 always
        // designates the original delegation, including during recovery.
        if w[1]==40 && k[1].is_none() && w[2..4]==[0,0] {
            let i=s.slot(s.cwd)?;
            if self.fabric.scoped_pointers.opaque_owner(s.cwd)!=Some(s.owner){return Err(Error::Authority)}
            if s.cwd!=s.root {s.refresh_cwd(i)?;}
            return Ok(Some(s.cwd))
        }
        if w[1]==0 && k[1].is_none() && w[2..4]==[0;2]{s.slot(s.root)?;if self.fabric.scoped_pointers.opaque_owner(s.root)!=Some(s.owner){return Err(Error::Authority)}return Ok(Some(s.root))}
        let p=k[1].filter(|p|p.words()==[w[2],w[3]] && self.fabric.scoped_pointers.opaque_owner(*p)==Some(s.owner)).ok_or(Error::Authority)?;
        let i=s.slot(p)?;
        if p==s.cwd && p!=s.root {s.refresh_cwd(i)?;}
        if matches!(w[1],2|12) && s.slots[i].path.as_ref().is_some_and(|p|Some(p.revision)!=s.binding.store.revision().ok()){return Err(Error::Conflict)}
        if w[1]==11{s.cap(i)?;s.target=Some(p);return Ok(Some(p))}
        if !matches!(w[1],2|10|12|20){return Err(Error::InvalidRequest)}
        if s.slots.len()>=s.binding.store.profile().capabilities{return Err(Error::Capacity)}
        if w[1]==12 || w[1]==20 {
            s.adapter_spend()?;
            let mut cursor=None;let mut path=None;
            let cap=if w[1]==20 {
                if s.slots.iter().filter(|s|s.path.is_some()).count()>=s.binding.adapters.paths{return Err(Error::Capacity)}
                let(source,resolved)=s.staged_path.take().ok_or(Error::InvalidRequest)?;
                if source!=p || resolved.revision!=s.binding.store.revision()?{return Err(Error::Conflict)}
                for c in &resolved.chain {s.adapter_spend()?;s.binding.store.check_scope(c,s.actor,&mut s.binding.evidence)?;}
                let c=resolved.chain.last().ok_or(Error::Authority)?.clone();path=Some(resolved);c
            }else{
                if s.slots.iter().filter(|s|s.stream).count()>=s.binding.adapters.directory_streams{return Err(Error::Capacity)}
                if s.slots[i].path.as_ref().is_some_and(|p|Some(p.revision)!=s.binding.store.revision().ok()){return Err(Error::Conflict)}
                let c=s.binding.store.attenuate(s.cap(i)?,s.binding.rights,s.actor)?;
                cursor=Some(s.binding.store.scan(&c,s.actor,&mut s.binding.evidence)?);Arc::new(c)
            };
            let pointer=self.fabric.scoped_pointers.issue_opaque(s.owner).map_err(|_|Error::Capacity)?;
            s.slots.push(Slot{pointer,resource:Resource::Scope(cap),cursor,path,stream:w[1]==12,save:None});return Ok(Some(pointer))
        }
        let pointer=self.fabric.scoped_pointers.issue_opaque(s.owner).map_err(|_|Error::Capacity)?;
        let resource=(||->Result<Resource,Error>{
            let Resource::Scope(c)=&s.slots[i].resource else{return Err(Error::Authority)};
            if w[1]==2{return Ok(Resource::File(s.binding.store.open_file(c,s.binding.file_rights,s.actor,&mut s.binding.evidence)?))}
            let(parent,name,revision)=s.staged.take().ok_or(Error::InvalidRequest)?;
            if parent!=p || s.binding.store.revision()?!=revision{return Err(Error::Conflict)}
            Ok(Resource::Scope(Arc::new(s.binding.store.descend(c,name.bytes(),s.binding.rights,s.actor,&mut s.binding.evidence)?)))
        })();
        match resource{Ok(resource)=>{s.slots.push(Slot::new(pointer,resource));Ok(Some(pointer))},Err(e)=>{let _=self.fabric.scoped_pointers.retire_opaque(pointer,s.owner);Err(e)}}
    }
    // Reuse GF130's plain-byte preflight. Check all overlapping kind cells BEFORE
    // any read, namespace mutation, cursor advance, or write to guest memory.
    fn directory_buffer(&mut self,idx:usize,s:&mut Service,w:[u64;16],k:[Option<ScopedPointer>;6],count:usize,write:bool,copy:bool)->Result<(),Error>{
        if count==0{return Ok(())}if count>s.buffer.len(){return Err(Error::Capacity)}
        let p=k[2].filter(|p|p.words()==[w[4],w[5]]).ok_or(Error::Authority)?;let core=&self.processes[idx].core;
        // TC207/208. For long path transfers, check
        // the whole logical range (including shadow) before staging any
        // bytes. Keep the same borrow and one resolver call across windows.
        if copy && ((!write && matches!(w[1],20|24|32..=40)) || (write && w[1]==41))
            && count>Fabric::HEAP_APPLICATION_WINDOW && self.fabric.scoped_pointers.is_heap_pointer(p) {
            core.string_span(&self.fabric,p,count as u64,write).map_err(|_|Error::Authority)?;
            let mut offset=0;
            for part in s.buffer[..count].chunks_mut(Fabric::HEAP_APPLICATION_WINDOW) {
                let at=self.fabric.scoped_pointers.add_heap_pointer(p,s.owner,offset)
                    .map_err(|_|Error::Authority)?;
                self.fabric.check_heap_file_buffer(s.owner,core.agent,at,part.len() as u64,write)
                    .map_err(|_|Error::Authority)?;
                if write {
                    self.fabric.write_heap_bytes(s.owner,core.agent,at,part).map_err(|_|Error::Authority)?;
                } else {
                    self.fabric.read_heap_bytes(s.owner,core.agent,at,part).map_err(|_|Error::Authority)?;
                }
                offset+=part.len() as i64;
            }
            return Ok(())
        }
        let(o,offset)=if write{core.syscall_write_span(&self.fabric,p,count as u64)}else{core.syscall_read_span(&self.fabric,p,count as u64)}.map_err(|_|Error::Authority)?;
        let heap=self.fabric.scoped_pointers.is_heap_pointer(p);
        if if heap{self.fabric.check_heap_file_buffer(s.owner,core.agent,p,count as u64,write).is_err()}else{!self.fabric.file_buffer_has_no_pointer_cells(o,offset,count as u64)}{return Err(Error::Authority)}
        if !copy{return Ok(())}
        if heap{
            if write{self.fabric.write_heap_bytes(s.owner,core.agent,p,&s.buffer[..count]).map_err(|_|Error::Authority)?;}
            else{self.fabric.read_heap_bytes(s.owner,core.agent,p,&mut s.buffer[..count]).map_err(|_|Error::Authority)?;}
        }else{
            let request=MemoryRequest{context:AccessContext{agent:core.agent,domain:core.domain,privilege:Privilege::Supervisor},object:o,offset,length:count as u64,width:Width::Byte,kind:if write{AccessKind::Write}else{AccessKind::Read}};
            if write{self.fabric.execute_write(request,s.buffer[..count].to_vec()).map_err(|_|Error::Authority)?;}
            else{let b=self.fabric.execute_read(request).map_err(|_|Error::Authority)?;s.buffer[..count].copy_from_slice(&b);}
        }Ok(())
    }
    fn directory_io(&mut self,idx:usize,s:&mut Service,w:[u64;16],k:[Option<ScopedPointer>;6])->Result<(),Error>{
        if k[0].is_some() || k[3].is_some() || w[7]!=0{return Err(Error::InvalidRequest)}
        let p=k[1].filter(|p|p.words()==[w[2],w[3]] && self.fabric.scoped_pointers.opaque_owner(*p)==Some(s.owner)).ok_or(Error::Authority)?;
        let i=s.slot(p)?;let count=usize::try_from(w[6]).map_err(|_|Error::Capacity)?;
        if w[1]==3 && (p==s.root || p==s.cwd) {return Err(Error::Authority)}
        let cwd_bytes=if p==s.cwd && p!=s.root {s.refresh_cwd(i)?}else{0};
        if w[1]==41 {
            if cwd_bytes==0 {return Err(Error::Authority)}
            if count==0 {
                if k[2].is_some() || w[4..6]!=[0,0] {return Err(Error::InvalidRequest)}
            } else {
                if count!=cwd_bytes {return Err(Error::Conflict)}
                self.directory_buffer(idx,s,w,k,count,true,true)?;
            }
            s.reply.count=cwd_bytes as u64;
            return Ok(())
        }
        if matches!(w[1],22|23){
            if k[2].is_some() || w[4..6]!=[0,0]{return Err(Error::InvalidRequest)}
            let Resource::File(h)=&s.slots[i].resource else{return Err(Error::Authority)};
            if s.file_uncertain.is_some(){return Err(Error::CommitUncertain)}
            if w[1]==22{s.reply.count=s.binding.store.stream_info(h,s.actor,w[6],&mut s.binding.evidence)?;}
            else{s.binding.store.seek_file(h,s.actor,w[6],&mut s.binding.evidence)?;}
            return Ok(())
        }
        if count>s.buffer.len(){return Err(Error::Capacity)}
        if matches!(w[1],3|7|17|19|21) && (k[2].is_some() || w[4..7]!=[0;3]){return Err(Error::InvalidRequest)}
        if w[1]==3{
            if let Resource::File(h)=&s.slots[i].resource{s.binding.store.close_file(h,s.actor)?;}
            s.slots.remove(i);if s.target==Some(p){s.target=None}if s.staged_path.as_ref().is_some_and(|x|x.0==p){s.staged_path=None}
            if s.staged.as_ref().is_some_and(|c|c.0==p){s.staged=None}
            self.fabric.scoped_pointers.retire_opaque(p,s.owner).map_err(|_|Error::Authority)?;return Ok(())
        }
        if w[1]==21 {s.adapter_spend()?;s.cap(i)?;s.reply.count=s.binding.adapters.path_bytes as u64;return Ok(())}
        if w[1]==20 {
            s.staged_path=None;
            if count>s.binding.adapters.path_bytes{return Err(Error::Capacity)}
            self.directory_buffer(idx,s,w,k,count,false,true)?;
            let buffer=std::mem::take(&mut s.buffer);
            let result=s.resolve_path(i,&buffer[..count]);s.buffer=buffer;
            let resolved=result?;s.reply.revision=resolved.revision;s.staged_path=Some((p,resolved));return Ok(())
        }
        // TC203/208. Both operations validate the original complete path.
        if (32..=40).contains(&w[1]) {
            if p!=s.root && p!=s.cwd { return Err(Error::Authority) }
            if s.uncertain.is_some() || s.file_uncertain.is_some() { return Err(Error::CommitUncertain) }
            if count<2 || count>s.binding.adapters.path_bytes { return Err(Error::InvalidRequest) }
            self.directory_buffer(idx,s,w,k,count,false,true)?;
            let buffer=std::mem::take(&mut s.buffer);
            let resolved=s.resolve_metadata_path(i,&buffer[..count]);
            s.buffer=buffer;
            let Some(path)=resolved? else { s.reply.eof=1; return Ok(()) };
            if w[1]==40 {
                return self.install_cwd(s,path)
            }
            let leaf=path.chain.last().ok_or(Error::Authority)?;
            s.adapter_spend()?;
            s.binding.store.check_access(leaf,w[1]-32,s.binding.file_rights,s.actor,&mut s.binding.evidence)?;
            for c in &path.chain {
                s.adapter_spend()?;
                s.binding.store.check_scope(c,s.actor,&mut s.binding.evidence)?;
            }
            if s.binding.store.revision()?!=path.revision { return Err(Error::Conflict) }
            s.reply.revision=path.revision;
            return Ok(())
        }
        // FM150 native observation, not a POSIX stat syscall. For a path,
        // the same plain-byte buffer carries NUL-terminated input and exact
        // output. Preflight both spans before traversal or disclosure.
        if matches!(w[1],24|25){
            if s.uncertain.is_some() || s.file_uncertain.is_some(){return Err(Error::CommitUncertain)}
            if w[1]==24 {s.cap(i)?;if count<2 || count>s.binding.adapters.path_bytes{return Err(Error::InvalidRequest)}}
            if w[1]==25 && count!=fm::BYTES{return Err(Error::InvalidRequest)}
            self.directory_buffer(idx,s,w,k,fm::BYTES,true,false)?;
            s.adapter_spend()?;
            let out=if w[1]==24{
                self.directory_buffer(idx,s,w,k,count,false,true)?;
                let buffer=std::mem::take(&mut s.buffer);
                let resolved=s.resolve_metadata_path(i,&buffer[..count]);s.buffer=buffer;
                let Some(resolved)=resolved? else{s.reply.eof=1;return Ok(())};
                for c in &resolved.chain{s.adapter_spend()?;s.binding.store.check_scope(c,s.actor,&mut s.binding.evidence)?;}
                let c=resolved.chain.last().ok_or(Error::Authority)?;
                let out=s.binding.store.metadata_scope(c,s.actor,&mut s.binding.evidence)?;
                if s.binding.store.revision()?!=resolved.revision || out.view.cut!=resolved.revision{return Err(Error::Conflict)}
                // Current traversal authority remains a disclosure precondition.
                for c in &resolved.chain{s.adapter_spend()?;s.binding.store.check_scope(c,s.actor,&mut s.binding.evidence)?;}
                out
            }else{
                let Resource::File(h)=&s.slots[i].resource else{return Err(Error::Authority)};
                s.binding.store.metadata_handle(h,s.actor,&mut s.binding.evidence)?
            };
            fm::recheck(&mut s.binding.evidence,out.request)?;
            s.buffer[..fm::BYTES].copy_from_slice(&out.encode());
            self.directory_buffer(idx,s,w,k,fm::BYTES,true,true)?;
            s.reply=Reply{count:fm::BYTES as u64,revision:out.view.revision,..Reply::empty()};
            return Ok(())
        }
        if w[1]==26 {
            // Arm a single guarded write on this authenticated handle. A
            // previous expectation is retained if replacement is refused.
            if !matches!(&s.slots[i].resource,Resource::File(_)){return Err(Error::Authority)}
            if s.uncertain.is_some() || s.file_uncertain.is_some(){return Err(Error::CommitUncertain)}
            if count!=fm::BYTES{return Err(Error::InvalidRequest)}
            s.adapter_spend()?;
            self.directory_buffer(idx,s,w,k,count,false,true)?;
            s.slots[i].save=Some(fm::View::expected(&s.buffer[..count])?);
            return Ok(())
        }
        // TC187. Truncate requires a live writable file, no byte lane
        // and no armed checked-save or outstanding uncertain mutation.
        if matches!(w[1],4|5|27){
            let truncate=w[1]==27;
            if truncate {
                if k[2].is_some() || w[4..7]!=[0;3] {return Err(Error::InvalidRequest)}
                if s.slots[i].save.is_some() || s.uncertain.is_some(){return Err(Error::Conflict)}
            }
            let Resource::File(h)=&s.slots[i].resource else{return Err(Error::Authority)};
            let read=w[1]==4;
            if !read{if let Some((_,request))=s.file_uncertain{s.reply=Reply{status:7,effect:2,request,..Reply::empty()};return Err(Error::CommitUncertain)}}
            let(n,revision)=if truncate{(0,0)}else if read{s.binding.store.read_view(h,s.actor,count)?}else{if count==0{return Err(Error::InvalidRequest)}(count,0)};
            self.directory_buffer(idx,s,w,k,n,read,!read)?;
            let Resource::File(h)=&s.slots[i].resource else{return Err(Error::Authority)};
            if read{
                let out=s.binding.store.read_file(h,s.actor,&mut s.buffer,count,&mut s.binding.evidence)?;
                if out.bytes!=n{return Err(Error::CorruptRecord)}
                self.directory_buffer(idx,s,w,k,n,true,true)?;s.reply=Reply{count:n as u64,eof:u64::from(out.eof),revision,..Reply::empty()};
            }else{
                let request=s.binding.store.file_next_request(h)?;
                // Keep an armed expectation on refusal; a subsequent write
                // cannot silently degrade to an unchecked write. Success
                // consumes it; a fresh expectation is required for a new save.
                let save=s.slots[i].save;
                let result=if truncate{
                    s.binding.store.truncate_file(h,s.actor,request,&mut s.binding.evidence)
                }else if let Some(expected)=save{
                    s.binding.store.write_file_expected(h,s.actor,expected,&s.buffer[..n],&mut s.binding.evidence)
                }else{s.binding.store.write_file(h,s.actor,&s.buffer[..n],&mut s.binding.evidence)};
                match result{
                    Ok(out)=>{s.slots[i].save=None;s.reply=Reply{effect:1,count:out.bytes,revision:out.revision,request,..Reply::empty()};},
                    Err(e)=>{if !s.binding.store.file_unsubmitted(h,request){s.file_uncertain=Some((h.id(),request));s.reply=Reply{status:7,effect:2,request,..Reply::empty()};}return Err(e)}
                }
            }return Ok(())
        }
        // Clear an unclaimed lookup on every other namespace operation.
        s.staged=None;
        if w[1]==7{
            if let Some((id,request))=s.file_uncertain{
                match s.binding.store.file_outcome(id,request,s.actor,&mut s.binding.evidence){
                    Ok(out)=>{s.file_uncertain=None;s.reply=Reply{effect:u64::from(out.committed),count:out.bytes,revision:out.revision,request,..Reply::empty()};return Ok(())},
                    Err(_)=>{s.reply=Reply{status:7,effect:2,request,..Reply::empty()};return Err(Error::CommitUncertain)}
                }
            }
            let request=s.uncertain.ok_or(Error::InvalidRequest)?;s.cap(i)?;
            let out=s.binding.store.outcome(request,s.actor,&mut s.binding.evidence)?;s.uncertain=None;
            s.reply=Reply{effect:u64::from(out.committed),revision:out.revision,request,..Reply::empty()};return Ok(())}
        if w[1]==19{
            let Resource::Scope(c)=&s.slots[i].resource else{return Err(Error::Authority)};
            s.binding.store.check_directory(c,s.actor,dr::LOOKUP,&mut s.binding.evidence)?;
            let revision=s.binding.store.revision()?;s.expected=Some(revision);s.reply.revision=revision;return Ok(())
        }
        if w[1]==17{
            s.adapter_spend()?;
            let Resource::Scope(c)=&s.slots[i].resource else{return Err(Error::Authority)};
            let fresh=s.binding.store.scan(c,s.actor,&mut s.binding.evidence)?;
            s.slots[i].cursor=Some(fresh);s.reply.revision=s.binding.store.revision()?;return Ok(())
        }
        if w[1]==18{
            s.adapter_spend()?;
            if count<dr::ENTRY_BYTES{return Err(Error::Capacity)}self.directory_buffer(idx,s,w,k,dr::ENTRY_BYTES,true,false)?;
            let slot=&mut s.slots[i];
            let Resource::Scope(c)=&slot.resource else{return Err(Error::Authority)};
            let cursor=slot.cursor.as_mut().ok_or(Error::InvalidRequest)?;
            let entry=s.binding.store.page(c,cursor,s.actor,&mut s.binding.evidence)?;
            s.reply.revision=s.binding.store.revision()?;
            if let Some(entry)=entry{s.buffer[..dr::ENTRY_BYTES].copy_from_slice(&dr::entry_bytes(entry));self.directory_buffer(idx,s,w,k,dr::ENTRY_BYTES,true,true)?;s.reply.count=dr::ENTRY_BYTES as u64;}else{s.reply.eof=1}return Ok(())
        }
        if !matches!(w[1],10..=16){return Err(Error::InvalidRequest)}
        self.directory_buffer(idx,s,w,k,count,false,true)?;
        if w[1]==16{self.directory_buffer(idx,s,w,k,dr::ENTRY_BYTES,true,false)?;}
        let Resource::Scope(c)=&s.slots[i].resource else{return Err(Error::Authority)};
        if w[1]==10 || w[1]==16{
            let name=dr::Name::new(&s.buffer[..count])?;
            let entry=if w[1]==16{s.binding.store.stat(c,name.bytes(),s.actor,&mut s.binding.evidence)?}else{s.binding.store.lookup(c,name.bytes(),s.actor,&mut s.binding.evidence)?};
            s.reply.revision=s.binding.store.revision()?;
            if let Some(entry)=entry{if w[1]==10{s.staged=Some((p,name,s.reply.revision));}else{s.buffer[..dr::ENTRY_BYTES].copy_from_slice(&dr::entry_bytes(entry));self.directory_buffer(idx,s,w,k,dr::ENTRY_BYTES,true,true)?;s.reply.count=dr::ENTRY_BYTES as u64;}}
            else{s.reply.eof=1}return Ok(())
        }
        if let Some(request)=s.uncertain{s.reply=Reply{status:7,effect:2,request,..Reply::empty()};return Err(Error::CommitUncertain)}
        let expected=s.expected.take().ok_or(Error::InvalidRequest)?;
        let target=if w[1]==15{let target=s.target.take().ok_or(Error::InvalidRequest)?;s.slot(target)?}else{i};
        let Resource::Scope(t)=&s.slots[target].resource else{return Err(Error::Authority)};
        let(op,name,new_name)=match w[1]{
            11=>(dr::Mutation::Create(dr::Kind::Directory),&s.buffer[..count],&[][..]),
            12=>(dr::Mutation::Create(dr::Kind::File),&s.buffer[..count],&[][..]),
            13=>(dr::Mutation::Unlink,&s.buffer[..count],&[][..]),14=>(dr::Mutation::Rmdir,&s.buffer[..count],&[][..]),
            15=>{let split=s.buffer[..count].iter().position(|b|*b==0).ok_or(Error::InvalidRequest)?;(dr::Mutation::Rename,&s.buffer[..split],&s.buffer[split+1..count])},
            _=>return Err(Error::InvalidRequest),
        };
        let request=s.binding.store.next_request()?;
        match s.binding.store.mutate(c,t,op,name,new_name,expected,s.actor,&mut s.binding.evidence){
            Ok(out)=>s.reply=Reply{effect:1,revision:out.revision,request,..Reply::empty()},
            Err(e)=>{if !s.binding.store.unsubmitted(request){s.uncertain=Some(request);s.reply=Reply{status:7,effect:2,request,..Reply::empty()};}return Err(e)}
        }Ok(())
    }
}
#[cfg(test)] mod tests;
