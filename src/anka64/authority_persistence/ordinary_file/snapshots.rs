//! FS129-R1: bounded local snapshot service. One backend owner serializes
//! admission/publication; clients have independent handles and immutable versions.
//! Host Rust borrows enforce buffer custody. This is not a guest/Fabric binding.
use super::{component, rounded, Caller, Namespace, FileIdentity, ReadOutcome, Outcome,
    Error, Verdict, READ, WRITE, LOOKUP, CREATE, PAGE, VERSION_METADATA};
use super::super::file_backend::{checksum, checksum_extend, dir_barrier, file_barrier, io_error, lock_file};
use std::{fs::{self, File, OpenOptions, DirBuilder}, io::{Read, Write, Seek, SeekFrom}, path::{Path, PathBuf}, sync::Arc};
use std::os::unix::fs::{MetadataExt, OpenOptionsExt, DirBuilderExt, PermissionsExt};
mod codec;
mod config;
mod backend;
#[cfg(test)] mod tests;
use codec::{State, Version, Mutation};
const HEAD:&str="snapshots.record";
const TEMP:&str="snapshots.pending";
const LOCK:&str="ordinary.lock";

#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct Profile {
    pub handles:usize, pub operations:usize, pub versions:usize,
    pub max_payload:u64, pub window:usize, pub owner_bytes:u64,
    pub total_bytes:u64, pub other_bytes:u64, pub work:u64,
}
impl Profile {
    fn record_bytes(self)->Option<usize> {512usize.checked_add(self.versions.checked_mul(48)?)?.checked_add(8)}
    fn service(self)->Option<u64> {
        let records=rounded(u64::try_from(self.record_bytes()?).ok()?)?.checked_mul(6)?;
        let handles=u64::try_from(self.handles).ok()?.checked_mul(256)?;
        let operations=u64::try_from(self.operations).ok()?.checked_mul((self.window as u64).checked_add(512)?)?;
        rounded(records.checked_add(handles)?.checked_add(operations)?.checked_add((self.window as u64).checked_mul(2)?)?.checked_add(8192)?)
    }
    fn charge(self,n:u64)->Option<u64> {if n>self.max_payload {None} else {rounded(n.checked_add(VERSION_METADATA)?)}}
    pub(super) fn valid(self)->bool {
        self.handles>0 && self.operations>0 && self.operations<=self.handles && self.versions>0
            && self.window>0 && self.window as u64<=self.max_payload && self.work>0
            && self.owner_bytes%PAGE==0 && self.total_bytes%PAGE==0 && self.owner_bytes<=self.total_bytes
            && self.charge(self.max_payload).is_some()
            && self.service().and_then(|n|n.checked_add(self.charge(0)?)).is_some_and(|n|
                n<=self.owner_bytes && self.other_bytes.checked_add(n).is_some_and(|v|v<=self.total_bytes))
    }
}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct Actor {pub caller:Caller,pub executor:u64,pub execution:u64}
impl Actor {fn valid(self)->bool {self.caller.valid() && self.executor!=0 && self.execution!=0}}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) enum Action {Create,Open,Read,Write,Seek,Outcome,Truncate}
#[derive(Clone,Copy,Debug)]
pub(crate) struct Scope<'a> {
    pub namespace:Namespace,pub actor:Actor,pub session:u64,pub action:Action,pub name:&'a str,
    pub generation:u64,pub revision:u64,pub version:u64,pub rights:u64,
    pub request:u64,pub offset:u64,pub count:u64,
}
/// Trusted current-authority adapter: includes delegated executor, exact version,
/// namespace/policy and disclosure/commit ordering. Unknown always denies.
pub(crate) trait Evidence {fn authorize(&mut self,_scope:Scope<'_>)->Verdict {Verdict::Unknown}}
#[derive(Debug)]
pub(crate) struct Handle {binding:Arc<()>,session:u64,slot:usize,epoch:u64}
#[derive(Clone,Copy,Debug)]
struct Open {actor:Actor,epoch:u64,rights:u64,version:u64,position:u64,live:bool}
#[derive(Clone,Copy,Debug)]
struct Flight {serial:u64,slot:usize,handle:Open,offset:u64,count:usize,requested:usize,positioned:bool}
/// Keeps the exact destination exclusively borrowed until completion/cancellation.
/// Dropping a ticket does NOT remove its service pin; restart can fence abandoned
/// tickets. There is no worker touching memory after these synchronous methods.
#[derive(Debug)]
pub(crate) struct ReadTicket<'a> {binding:Arc<()>,session:u64,serial:u64,out:&'a mut [u8]}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct Usage {pub owner:u64,pub global:u64,pub service:u64,pub remaining_work:u64,pub versions:usize,pub handles:usize,pub operations:usize}
#[cfg(test)]
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
enum Cut {Reserved,PartialPayload,PayloadSynced,PublishRenamed,PublishDurable,DeleteAdmitted,Deleted,RefundRenamed,RefundDurable}
#[derive(Clone,Copy,PartialEq,Eq)]
enum Commit {Ordinary,Publish,Refund}
pub(crate) struct Store {
    dir:PathBuf,_lock:File,binding:Arc<()>,state:State,handles:Vec<Option<Open>>,
    flights:Vec<Option<Flight>>,handle_high:u64,poisoned:bool,
    #[cfg(test)] cut:Option<Cut>,
}
impl Store {
    fn live(&self)->Result<(),Error> {if self.poisoned || self.state.pending.is_some() {Err(Error::CommitUncertain)} else {Ok(())}}
    fn version(&self,id:u64)->Result<Version,Error> {self.state.versions.iter().find(|v|v.id==id).copied().ok_or(Error::CorruptRecord)}
    fn authorize(&self,a:Actor,action:Action,rights:u64,v:Option<Version>,request:u64,offset:u64,count:u64,e:&mut impl Evidence)->Result<(),Error> {
        if !a.valid() {return Err(Error::Authority)}
        let s=Scope{namespace:self.state.namespace,actor:a,session:self.state.session,action,name:&self.state.name,
            generation:if self.state.head==0 {0} else {1},revision:v.map_or(0,|v|v.revision),version:v.map_or(0,|v|v.id),rights,request,offset,count};
        if e.authorize(s)==Verdict::Valid {Ok(())} else {Err(Error::Authority)}
    }
    fn owned(&self,h:&Handle,a:Actor)->Result<Open,Error> {
        if !Arc::ptr_eq(&h.binding,&self.binding) || h.session!=self.state.session {return Err(Error::Authority)}
        let o=self.handles.get(h.slot).and_then(|v|*v).ok_or(Error::Authority)?;
        if !o.live || o.epoch!=h.epoch || o.actor!=a {return Err(Error::Authority)}Ok(o)
    }
    fn access(&self,h:&Handle,a:Actor,rights:u64)->Result<Open,Error> {
        self.live()?;let o=self.owned(h,a)?;
        if o.rights&rights!=rights {return Err(Error::Authority)}
        if self.version(o.version)?.phase!=1 {return Err(Error::CorruptRecord)}Ok(o)
    }
    fn busy(&self,slot:usize)->bool {self.flights.iter().flatten().any(|f|f.slot==slot)}
    fn pins(&self,id:u64)->usize {
        self.handles.iter().flatten().filter(|h|h.live && h.version==id).count()
            +self.flights.iter().flatten().filter(|f|f.handle.version==id).count()
            +usize::from(self.state.pending.as_ref().is_some_and(|p|p.expected!=0 && self.state.head==id))
    }
    fn spend(&mut self)->Result<(),Error> {let mut n=self.state.clone();n.remaining=n.remaining.checked_sub(1).ok_or(Error::Capacity)?;self.commit(n,Commit::Ordinary)}
    pub(crate) fn usage(&self)->Result<Usage,Error> {
        self.live()?;Ok(Usage{owner:self.state.used,global:self.state.profile.other_bytes+self.state.used,
            service:self.state.profile.service().ok_or(Error::CorruptRecord)?,remaining_work:self.state.remaining,
            versions:self.state.versions.len(),handles:self.handles.iter().flatten().filter(|h|h.live).count(),operations:self.flights.iter().flatten().count()})
    }
    pub(crate) fn unsubmitted(&self,request:u64)->bool {self.live().is_ok() && request>self.state.high}
    pub(crate) fn profile(&self)->Profile {self.state.profile}
    pub(crate) fn next_request(&self)->Result<u64,Error> {self.live()?;self.state.high.checked_add(1).ok_or(Error::Exhausted)}
    pub(crate) fn head_revision(&self)->Result<u64,Error> {self.live()?;Ok(self.version(self.state.head)?.revision)}
    /// FM150: immutable committed head or exact readable pinned version.
    /// No implicit read/open/seek grant, cursor movement or version refresh.
    pub(crate) fn metadata_head(&self)->Result<(u64,u64,u64),Error>{
        self.live()?;let v=self.version(self.state.head)?;
        if v.phase!=1{return Err(Error::CorruptRecord)}
        Ok((v.revision,v.id,v.length))
    }
    pub(crate) fn metadata_handle(&self,h:&Handle,a:Actor)->Result<((u64,u64,u64),super::metadata::HandleToken),Error>{
        let o=self.access(h,a,READ)?;let v=self.version(o.version)?;
        Ok(((v.revision,v.id,v.length),super::metadata::HandleToken{session:h.session,slot:h.slot,epoch:h.epoch}))
    }
    /// TC145 queries the authenticated pinned handle, never an ambient descriptor.
    pub(crate) fn stream_info(&self,h:&Handle,a:Actor,field:u64,e:&mut impl Evidence)->Result<u64,Error> {
        let o=self.access(h,a,0)?;let v=self.version(o.version)?;
        self.authorize(a,Action::Seek,o.rights,Some(v),0,o.position,0,e)?;
        match field {0=>Ok(o.rights),1=>Ok(o.position),2=>Ok(v.length),3=>Ok(v.revision),4=>Ok(self.state.profile.window as u64),_=>Err(Error::InvalidRequest)}
    }
    pub(crate) fn read_view(&self,h:&Handle,a:Actor,requested:usize)->Result<(usize,u64),Error> {
        let o=self.access(h,a,READ)?;let v=self.version(o.version)?;
        if requested>self.state.profile.window || o.position>v.length {return Err(Error::Capacity)}
        Ok(((requested as u64).min(v.length-o.position) as usize,v.revision))
    }
    pub(crate) fn identity(&self)->FileIdentity {let n=self.state.namespace;FileIdentity{anchor:n.anchor,installation:n.installation,object:n.object,generation:if self.state.head==0 {0} else {1}}}
    // TC203. Query the current snapshot without allocating a handle, pinning
    // a version or reserving a write. Real operations still authorize afresh.
    pub(crate) fn check_access(&mut self, rights:u64, a:Actor, e:&mut impl Evidence)->Result<(),Error> {
        self.live()?;
        if self.state.name!="data" || rights==0 || rights & !(READ|WRITE)!=0 {
            return Err(Error::Authority)
        }
        let v=self.version(self.state.head)?;
        self.spend()?;
        self.authorize(a,Action::Open,LOOKUP|rights,Some(v),0,0,0,e)?;
        if rights & READ!=0 { self.authorize(a,Action::Read,READ,Some(v),0,0,0,e)?; }
        if rights & WRITE!=0 { self.authorize(a,Action::Write,WRITE,Some(v),0,0,0,e)?; }
        Ok(())
    }
    pub(crate) fn open_file(&mut self,name:&str,rights:u64,a:Actor,e:&mut impl Evidence)->Result<Handle,Error> {
        self.live()?;
        if !component(name) || rights==0 || rights&!(READ|WRITE)!=0 {return Err(Error::InvalidRequest)}
        // Never authorize one name and disclose another.
        if name!=self.state.name {return Err(Error::Authority)}
        let v=if self.state.head==0 {None} else {Some(self.version(self.state.head)?)};
        self.authorize(a,Action::Open,LOOKUP|rights,v,0,0,0,e)?;let v=v.ok_or(Error::Conflict)?;
        let slot=(0..self.handles.len()).find(|i|self.handles[*i].is_none_or(|h|!h.live) && !self.busy(*i)).ok_or(Error::Capacity)?;
        let epoch=self.handle_high.checked_add(1).ok_or(Error::Exhausted)?;
        self.verify(v)?;self.spend()?;self.authorize(a,Action::Open,LOOKUP|rights,Some(v),0,0,0,e)?;
        self.handle_high=epoch;self.handles[slot]=Some(Open{actor:a,epoch,rights,version:v.id,position:0,live:true});
        Ok(Handle{binding:self.binding.clone(),session:self.state.session,slot,epoch})
    }
    pub(crate) fn close(&mut self,h:&Handle,a:Actor)->Result<(),Error> {
        let mut o=self.owned(h,a)?;o.live=false;self.handles[h.slot]=Some(o);Ok(())
    }
    /// `offset=None` means sequential; Some(offset) leaves the handle cursor alone.
    pub(crate) fn begin_read<'a>(&mut self,h:&Handle,a:Actor,out:&'a mut[u8],requested:usize,offset:Option<u64>,e:&mut impl Evidence)->Result<ReadTicket<'a>,Error> {
        let o=self.access(h,a,READ)?;let v=self.version(o.version)?;let start=offset.unwrap_or(o.position);
        if requested>self.state.profile.window || start>v.length {return Err(Error::Capacity)}
        let count=(requested as u64).min(v.length-start) as usize;
        if out.len()<count {return Err(Error::Capacity)}
        if self.busy(h.slot) {return Err(Error::Conflict)}
        let index=self.flights.iter().position(Option::is_none).ok_or(Error::Capacity)?;
        let serial=self.state.read_high.checked_add(1).ok_or(Error::Exhausted)?;
        self.authorize(a,Action::Read,READ,Some(v),serial,start,requested as u64,e)?;
        let mut n=self.state.clone();n.read_high=serial;n.remaining=n.remaining.checked_sub(1).ok_or(Error::Capacity)?;
        self.commit(n,Commit::Ordinary)?;
        self.flights[index]=Some(Flight{serial,slot:h.slot,handle:o,offset:start,count,requested,positioned:offset.is_some()});
        Ok(ReadTicket{binding:self.binding.clone(),session:self.state.session,serial,out})
    }
    fn flight(&self,t:&ReadTicket<'_>,a:Actor)->Result<(usize,Flight),Error> {
        if !Arc::ptr_eq(&t.binding,&self.binding) || t.session!=self.state.session || t.serial==0 {return Err(Error::Authority)}
        self.flights.iter().enumerate().find_map(|(i,f)|f.filter(|f|f.serial==t.serial && f.handle.actor==a).map(|f|(i,f))).ok_or(Error::Authority)
    }
    pub(crate) fn finish_read(&mut self,t:&mut ReadTicket<'_>,a:Actor,e:&mut impl Evidence)->Result<ReadOutcome,Error> {
        self.live()?;let (i,f)=self.flight(t,a)?;let v=self.version(f.handle.version)?;
        self.authorize(a,Action::Read,READ,Some(v),f.serial,f.offset,f.requested as u64,e)?;
        self.verify(v)?;let mut private=self.buffer(f.count)?;
        if f.count!=0 {let mut source=self.payload(v.id)?;source.seek(SeekFrom::Start(f.offset)).map_err(io_error)?;source.read_exact(&mut private).map_err(io_error)?;}
        self.authorize(a,Action::Read,READ,Some(v),f.serial,f.offset,f.requested as u64,e)?;
        t.out[..f.count].copy_from_slice(&private);t.serial=0;self.flights[i]=None;
        if let Some(h)=self.handles[f.slot].as_mut() {if h.live && h.epoch==f.handle.epoch && !f.positioned {h.position=f.offset+f.count as u64;}}
        Ok(ReadOutcome{bytes:f.count,eof:f.requested!=0 && f.count==0})
    }
    /// Synchronous service has no background reader: ticket custody proves quiescence.
    pub(crate) fn cancel_read(&mut self,t:&mut ReadTicket<'_>,a:Actor)->Result<(),Error> {
        let (i,_)=self.flight(t,a)?;self.flights[i]=None;t.serial=0;Ok(())
    }
    pub(crate) fn read(&mut self,h:&Handle,a:Actor,out:&mut[u8],requested:usize,offset:Option<u64>,e:&mut impl Evidence)->Result<ReadOutcome,Error> {
        let mut ticket=self.begin_read(h,a,out,requested,offset,e)?;
        let result=self.finish_read(&mut ticket,a,e);
        if result.is_err() {self.cancel_read(&mut ticket,a)?;}result
    }
    pub(crate) fn seek(&mut self,h:&Handle,a:Actor,position:u64,e:&mut impl Evidence)->Result<(),Error> {
        let o=self.access(h,a,0)?;let v=self.version(o.version)?;
        if self.busy(h.slot) {return Err(Error::Conflict)}
        if position>v.length {return Err(Error::InvalidRequest)}
        self.authorize(a,Action::Seek,o.rights,Some(v),0,position,0,e)?;self.spend()?;
        self.authorize(a,Action::Seek,o.rights,Some(v),0,position,0,e)?;
        self.handles[h.slot].as_mut().ok_or(Error::Authority)?.position=position;Ok(())
    }
    fn reserve(&mut self,m:Mutation,v:Version,name:Option<&str>)->Result<(),Error> {
        if m.request!=self.state.high.checked_add(1).ok_or(Error::Exhausted)? {return Err(Error::Conflict)}
        if self.state.versions.len()>=self.state.profile.versions || self.flights.iter().flatten().count()>=self.state.profile.operations {return Err(Error::Capacity)}
        let mut n=self.state.clone();if let Some(name)=name {n.name=name.to_owned();}n.used=n.used.checked_add(n.profile.charge(v.length).ok_or(Error::Capacity)?).ok_or(Error::Capacity)?;
        if n.used>n.profile.owner_bytes || n.profile.other_bytes.checked_add(n.used).is_none_or(|v|v>n.profile.total_bytes) {return Err(Error::Capacity)}
        n.remaining=n.remaining.checked_sub(1).ok_or(Error::Capacity)?;n.high=m.request;n.pending=Some(m);
        n.versions.try_reserve(1).map_err(|_|Error::Capacity)?;n.versions.push(v);self.commit(n,Commit::Ordinary)?;self.poisoned=true;
        #[cfg(test)] self.checkpoint(Cut::Reserved)?;
        Ok(())
    }
    pub(crate) fn create_file(&mut self,name:&str,request:u64,a:Actor,e:&mut impl Evidence)->Result<Outcome,Error> {
        self.live()?;if !component(name) {return Err(Error::InvalidRequest)}
        if self.state.head!=0 || (!self.state.name.is_empty() && name!=self.state.name) {return Err(Error::Conflict)}
        // Name is bound before the first durable reservation; denial restores it.
        let previous=self.state.name.clone();self.state.name=name.to_owned();
        let auth=self.authorize(a,Action::Create,CREATE,None,request,0,0,e);self.state.name=previous;
        auth?;
        let m=Mutation{request,actor:a,expected:0,offset:0,count:0,committed:false};
        self.reserve(m,Version{id:request,revision:1,length:0,crc:0,phase:2},Some(name))?;
        let f=self.new_payload(request)?;file_barrier(&f)?;dir_barrier(&self.dir)?;
        #[cfg(test)] self.checkpoint(Cut::PayloadSynced)?;
        self.publish(0,None,e)
    }
    pub(crate) fn write(&mut self,h:&Handle,a:Actor,request:u64,expected:u64,bytes:&[u8],e:&mut impl Evidence)->Result<Outcome,Error> {
        let o=self.access(h,a,WRITE)?;let old=self.version(o.version)?;
        if self.busy(h.slot) {return Err(Error::Conflict)}
        if old.id!=self.state.head || old.revision!=expected {return Err(Error::Conflict)}
        let revision=expected.checked_add(1).ok_or(Error::Exhausted)?;
        if bytes.is_empty() || bytes.len()>self.state.profile.window {return Err(Error::Capacity)}
        let end=o.position.checked_add(bytes.len() as u64).ok_or(Error::Capacity)?;let length=old.length.max(end);
        if length>self.state.profile.max_payload {return Err(Error::Capacity)}
        self.authorize(a,Action::Write,WRITE,Some(old),request,o.position,bytes.len() as u64,e)?;
        self.verify(old)?;let mut buffer=self.buffer(self.state.profile.window)?;let mut source=self.payload(old.id)?;
        self.reserve(Mutation{request,actor:a,expected,offset:o.position,count:bytes.len() as u64,committed:false},Version{id:request,revision,length,crc:0,phase:2},None)?;
        let mut target=self.new_payload(request)?;let mut left=old.length;
        while left>0 {let n=left.min(buffer.len() as u64) as usize;source.read_exact(&mut buffer[..n]).map_err(io_error)?;target.write_all(&buffer[..n]).map_err(io_error)?;left-=n as u64;}
        target.seek(SeekFrom::Start(o.position)).map_err(io_error)?;
        let split=bytes.len()/2+bytes.len()%2;target.write_all(&bytes[..split]).map_err(io_error)?;
        #[cfg(test)] self.checkpoint(Cut::PartialPayload)?;
        target.write_all(&bytes[split..]).map_err(io_error)?;file_barrier(&target)?;dir_barrier(&self.dir)?;
        #[cfg(test)] self.checkpoint(Cut::PayloadSynced)?;
        drop(target);let crc=self.payload_checksum(request,length)?;self.publish(crc,Some(h.slot),e)
    }
    /// Publish an empty successor. Old pins and their payloads survive.
    /// Zero-byte writes remain invalid. Truncation has distinct evidence.
    pub(crate) fn truncate(&mut self,h:&Handle,a:Actor,request:u64,e:&mut impl Evidence)->Result<Outcome,Error> {
        let o=self.access(h,a,WRITE)?;
        let old=self.version(o.version)?;
        if self.busy(h.slot) || old.id!=self.state.head {return Err(Error::Conflict)}
        let revision=old.revision.checked_add(1).ok_or(Error::Exhausted)?;
        self.authorize(a,Action::Truncate,WRITE,Some(old),request,0,0,e)?;
        self.verify(old)?;
        self.reserve(Mutation{request,actor:a,expected:old.revision,offset:0,count:0,committed:false},
            Version{id:request,revision,length:0,crc:0,phase:2},None)?;
        let f=self.new_payload(request)?;
        file_barrier(&f)?;
        dir_barrier(&self.dir)?;
        #[cfg(test)] self.checkpoint(Cut::PayloadSynced)?;
        self.publish(0,Some(h.slot),e)
    }
    fn publish(&mut self,crc:u64,slot:Option<usize>,e:&mut impl Evidence)->Result<Outcome,Error> {
        let mut m=self.state.pending.ok_or(Error::CorruptRecord)?;
        let old=if m.expected==0 {None} else {Some(self.version(self.state.head)?)};
        let (action,rights)=if m.expected==0 {(Action::Create,CREATE)}
            else if m.count==0 {(Action::Truncate,WRITE)} else {(Action::Write,WRITE)};
        self.authorize(m.actor,action,rights,old,m.request,m.offset,m.count,e)?;
        let mut n=self.state.clone();let v=n.versions.iter_mut().find(|v|v.id==m.request).ok_or(Error::CorruptRecord)?;
        v.crc=crc;v.phase=1;n.head=m.request;m.committed=true;n.last=Some(m);n.pending=None;
        self.commit(n,Commit::Publish)?;
        if let Some(slot)=slot {let h=self.handles[slot].as_mut().ok_or(Error::CorruptRecord)?;h.version=m.request;h.position=m.offset+m.count;}
        self.authorize(m.actor,action,rights,old,m.request,m.offset,m.count,e)?;
        self.result(m)
    }
    fn result(&self,m:Mutation)->Result<Outcome,Error> {
        let v=if self.state.head==0 {None} else {Some(self.version(self.state.head)?)};
        Ok(Outcome{identity:self.identity(),request:m.request,revision:v.map_or(0,|v|v.revision),length:v.map_or(0,|v|v.length),bytes:if m.committed {m.count} else {0},committed:m.committed})
    }
    pub(crate) fn outcome(&mut self,request:u64,a:Actor,e:&mut impl Evidence)->Result<Outcome,Error> {
        self.live()?;let m=self.state.last.ok_or(Error::ExpiredRequest)?;
        if m.request!=request || m.actor!=a {return Err(Error::Authority)}
        let v=if self.state.head==0 {None} else {Some(self.version(self.state.head)?)};
        let rights=if m.expected==0 {CREATE} else {WRITE};
        self.authorize(a,Action::Outcome,rights,v,request,m.offset,m.count,e)?;self.spend()?;
        if m.committed {self.verify(v.ok_or(Error::CorruptRecord)?)?;}
        self.authorize(a,Action::Outcome,rights,v,request,m.offset,m.count,e)?;self.result(m)
    }
    /// Trusted custodian cleanup, not a guest deletion/permission API. Derives pins.
    pub(crate) fn reclaim(&mut self,id:u64)->Result<(),Error> {
        self.live()?;let v=self.version(id)?;
        if id==self.state.head || self.pins(id)!=0 || v.phase!=1 {return Err(Error::Conflict)}
        let mut n=self.state.clone();n.remaining=n.remaining.checked_sub(1).ok_or(Error::Capacity)?;
        n.versions.iter_mut().find(|v|v.id==id).ok_or(Error::CorruptRecord)?.phase=3;
        self.commit(n,Commit::Ordinary)?;self.poisoned=true;
        #[cfg(test)] self.checkpoint(Cut::DeleteAdmitted)?;
        self.finish_delete(id)
    }
    #[cfg(test)] fn checkpoint(&mut self,c:Cut)->Result<(),Error> {if self.cut==Some(c) {self.poisoned=true;Err(Error::CommitUncertain)} else {Ok(())}}
}
