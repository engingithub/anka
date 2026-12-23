//! OF128-R1: one ordinary byte file in a private, host-local namespace.
//! Reuses D110 barriers/CRC/locking. This is trusted host integration, NOT a
//! guest ABI, credential verifier, filesystem root or executable publication.
//! Every public data operation obtains current scoped evidence. Numeric IDs
//! select objects; only an opaque live Handle identifies a locally issued open.
use super::{Error, Verdict};
use super::file_backend::{checksum, checksum_extend, dir_barrier, file_barrier, io_error, lock_file};
use std::{fs::{self, DirBuilder, File, OpenOptions}, io::{Read, Seek, SeekFrom, Write}, path::{Path, PathBuf}};
use std::os::unix::fs::{DirBuilderExt, MetadataExt, OpenOptionsExt, PermissionsExt};
pub(crate) mod snapshots;
pub(crate) mod directories;
pub(crate) mod metadata;
mod codec;
mod backend;
#[cfg(test)] mod tests;
use codec::{Snapshot, Pending, Last, Metadata, RECORD_BYTES, NAME_MAX};

pub(crate) const READ:u64=1;
pub(crate) const WRITE:u64=2;
pub(crate) const LOOKUP:u64=8;
pub(crate) const CREATE:u64=16;
const HEAD:&str="ordinary.record";
const TEMP:&str="ordinary.pending";
const LOCK:&str="ordinary.lock";
const PAGE:u64=4096;
const VERSION_METADATA:u64=256;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct Namespace {
    pub anchor:u64, pub installation:u64, pub directory:u64, pub policy:u64, pub object:u64,
}
impl Namespace { fn valid(self)->bool {
    [self.anchor,self.installation,self.directory,self.policy,self.object].iter().all(|n|*n!=0)
}}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct Caller {pub owner:u64,pub incarnation:u64}
impl Caller {fn valid(self)->bool {self.owner!=0 && self.incarnation!=0}}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct FileIdentity {pub anchor:u64,pub installation:u64,pub object:u64,pub generation:u64}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct Limits {
    pub max_payload:u64,pub window:u64,pub owner_bytes:u64,pub total_bytes:u64,
    pub other_bytes:u64,pub max_versions:u64,pub work:u64,
}
fn rounded(n:u64)->Option<u64> {n.checked_add(PAGE-1).map(|v|v&!(PAGE-1))}
impl Limits {
    fn service(self)->Option<u64> {
        let records=rounded(RECORD_BYTES as u64)?.checked_mul(6)?;
        rounded(records.checked_add((3*NAME_MAX+8192) as u64)?.checked_add(self.window.checked_mul(2)?)?)
    }
    fn charge(self,length:u64)->Option<u64> {
        if length>self.max_payload {return None}
        rounded(length.checked_add(VERSION_METADATA)?)
    }
    fn valid(self)->bool {
        self.max_payload!=0 && self.window!=0 && self.window<=self.max_payload
            && usize::try_from(self.window).is_ok() && self.charge(self.max_payload).is_some()
            && self.max_versions!=0 && self.max_versions<=self.owner_bytes/PAGE && self.work!=0
            && self.owner_bytes%PAGE==0 && self.total_bytes%PAGE==0 && self.owner_bytes<=self.total_bytes
            && self.service().and_then(|n|n.checked_add(self.charge(0)?))
                .is_some_and(|n|n<=self.owner_bytes && self.other_bytes.checked_add(n).is_some_and(|v|v<=self.total_bytes))
    }
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) enum Action {Create,Open,Read,Write,Seek,Sync,Outcome}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct Scope<'a> {
    pub namespace:Namespace,pub caller:Caller,pub session:u64,pub action:Action,
    pub name:&'a str,pub generation:u64,pub revision:u64,pub required_rights:u64,
    pub request:u64,pub offset:u64,pub count:u64,
}
/// Trusted adapter must validate current anchor-derived authority, holder,
/// namespace/policy, operation and deadline over this exact scope. Unknown denies.
/// Keep the authority/effect/disclosure lane serialized. Never accept a guest
/// boolean or metadata CRC as authority. Production adapter is a later slice.
pub(crate) trait Evidence {fn authorize(&mut self,_scope:Scope<'_>)->Verdict {Verdict::Unknown}}

/// No Clone/Copy, public constructor, serializer or numeric conversion.
/// Live instance binding and the persisted session prevent reuse across reopen.
#[derive(Debug)]
pub(crate) struct Handle {binding:std::sync::Arc<()>,namespace:Namespace,session:u64,epoch:u64}
#[derive(Clone, Copy, Debug)]
struct OpenHandle {epoch:u64,caller:Caller,rights:u64,position:u64,seen:u64}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct ReadOutcome {pub bytes:usize,pub eof:bool}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct Outcome {pub identity:FileIdentity,pub request:u64,pub revision:u64,pub length:u64,pub bytes:u64,pub committed:bool}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub(crate) struct Usage {pub owner:u64,pub global:u64,pub service:u64,pub remaining_work:u64,pub pending:bool}
#[cfg(test)]
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Cut {AfterReserve,PartialPayload,PayloadSynced,PublishRenamed,PublishDurable,RecoveryDeleted}

pub(crate) struct OrdinaryFileStore {
    dir:PathBuf,_lock:File,binding:std::sync::Arc<()>,state:Snapshot,opened:Option<OpenHandle>,handle_high:u64,poisoned:bool,
    #[cfg(test)] cut:Option<Cut>,
}
// Shared syntax check for the trusted guest binder and durable file services.
// This validates one component only; it does not authorize a file operation.
pub(crate) fn component(name:&str)->bool {
    !name.is_empty() && name.len()<=NAME_MAX && name!="." && name!=".."
        && name.bytes().all(|c|c.is_ascii_alphanumeric() || matches!(c,b'.'|b'_'|b'-'))
}
impl OrdinaryFileStore {
    fn live(&self)->Result<(),Error> {if self.poisoned {Err(Error::CommitUncertain)} else if self.state.pending.is_some() {Err(Error::Conflict)} else {Ok(())}}
    fn authorize(&self,caller:Caller,action:Action,name:&str,rights:u64,request:u64,offset:u64,count:u64,e:&mut impl Evidence)->Result<(),Error> {
        if !caller.valid() {return Err(Error::Authority)}
        let (generation,revision)=self.state.file.as_ref().map_or((0,0),|m|(m.generation,m.revision));
        if e.authorize(Scope{namespace:self.state.namespace,caller,session:self.state.session,action,name,
            generation,revision,required_rights:rights,request,offset,count})!=Verdict::Valid {return Err(Error::Authority)}
        Ok(())
    }
    fn identity(&self)->FileIdentity {
        FileIdentity{anchor:self.state.namespace.anchor,installation:self.state.namespace.installation,
            object:self.state.namespace.object,generation:self.state.file.as_ref().map_or(0,|m|m.generation)}
    }
    pub(crate) fn usage(&self)->Result<Usage,Error> {
        self.live()?;Ok(Usage{owner:self.state.used,global:self.state.limits.other_bytes+self.state.used,
            service:self.state.limits.service().ok_or(Error::CorruptRecord)?,remaining_work:self.state.remaining,pending:self.state.pending.is_some()})
    }
    fn opened(&self,h:&Handle,caller:Caller)->Result<OpenHandle,Error> {
        let o=self.opened.ok_or(Error::Authority)?;
        if !std::sync::Arc::ptr_eq(&h.binding,&self.binding) || h.namespace!=self.state.namespace || h.session!=self.state.session || h.epoch!=o.epoch || o.caller!=caller {return Err(Error::Authority)}
        Ok(o)
    }
    fn data_handle(&self,h:&Handle,caller:Caller,right:u64)->Result<OpenHandle,Error> {
        self.live()?;let o=self.opened(h,caller)?;let m=self.state.file.as_ref().ok_or(Error::Authority)?;
        if o.rights&right!=right || o.seen!=m.revision || o.position>m.length {return Err(Error::Authority)}
        Ok(o)
    }
    fn spend(&mut self)->Result<(),Error> {
        let mut next=self.state.clone();next.remaining=next.remaining.checked_sub(1).ok_or(Error::Capacity)?;
        self.commit(next,false)
    }
    fn reserve(&mut self,p:Pending)->Result<(),Error> {
        if self.state.pending.is_some() || p.request!=self.state.high.checked_add(1).ok_or(Error::Exhausted)? {return Err(Error::Conflict)}
        if p.request>self.state.limits.max_versions {return Err(Error::Capacity)}
        let charge=self.state.limits.charge(p.length).ok_or(Error::Capacity)?;
        let used=self.state.used.checked_add(charge).ok_or(Error::Capacity)?;
        if used>self.state.limits.owner_bytes || self.state.limits.other_bytes.checked_add(used).is_none_or(|v|v>self.state.limits.total_bytes) {return Err(Error::Capacity)}
        let mut next=self.state.clone();next.high=p.request;next.used=used;
        next.remaining=next.remaining.checked_sub(1).ok_or(Error::Capacity)?;next.pending=Some(p);
        self.commit(next,false)?;
        self.poisoned=true;
        #[cfg(test)] self.checkpoint(Cut::AfterReserve)?;
        Ok(())
    }
    /// Exclusive create. A namespace already containing a file is never reset.
    pub(crate) fn create_file(&mut self,name:&str,request:u64,caller:Caller,e:&mut impl Evidence)->Result<Outcome,Error> {
        self.live()?;
        if !component(name) {return Err(Error::InvalidRequest)}
        self.authorize(caller,Action::Create,name,CREATE,request,0,0,e)?;
        if self.state.file.is_some() || self.opened.is_some() {return Err(Error::Conflict)}
        let p=Pending{kind:1,request,caller,expected:0,offset:0,count:0,length:0,name:name.to_owned()};
        self.reserve(p)?;
        let f=self.new_payload(request)?;file_barrier(&f)?;dir_barrier(&self.dir)?;
        #[cfg(test)] self.checkpoint(Cut::PayloadSynced)?;
        self.finish_mutation(0,e)
    }
    pub(crate) fn open_file(&mut self,name:&str,rights:u64,caller:Caller,e:&mut impl Evidence)->Result<Handle,Error> {
        self.live()?;
        if !component(name) || rights==0 || rights&!(READ|WRITE)!=0 {return Err(Error::InvalidRequest)}
        // Authorize before revealing whether a name exists.
        self.authorize(caller,Action::Open,name,LOOKUP|rights,0,0,0,e)?;
        let m=self.state.file.as_ref().ok_or(Error::Conflict)?;
        if m.name!=name || self.opened.is_some() {return Err(Error::Conflict)}
        let revision=m.revision;let epoch=self.handle_high.checked_add(1).ok_or(Error::Exhausted)?;
        self.verify_selected()?;self.spend()?;
        self.authorize(caller,Action::Open,name,LOOKUP|rights,0,0,0,e)?;
        self.handle_high=epoch;self.opened=Some(OpenHandle{epoch,caller,rights,position:0,seen:revision});
        Ok(Handle{binding:self.binding.clone(),namespace:self.state.namespace,session:self.state.session,epoch})
    }
    pub(crate) fn close(&mut self,h:&Handle,caller:Caller)->Result<(),Error> {
        self.opened(h,caller)?;self.opened=None;Ok(())
    }
    /// Host byte slices only. Future guest binding must first enforce CF119
    /// bounds/lifetime/plain-byte-cell checks; no Fabric pointer ABI is claimed.
    pub(crate) fn read(&mut self,h:&Handle,caller:Caller,out:&mut[u8],requested:usize,e:&mut impl Evidence)->Result<ReadOutcome,Error> {
        let o=self.data_handle(h,caller,READ)?;let m=self.state.file.as_ref().ok_or(Error::Authority)?.clone();
        let want=u64::try_from(requested).map_err(|_|Error::Capacity)?;
        if want>self.state.limits.window {return Err(Error::Capacity)}
        self.authorize(caller,Action::Read,&m.name,READ,0,o.position,want,e)?;
        let n=want.min(m.length-o.position) as usize;
        if out.len()<n {return Err(Error::Capacity)}
        self.verify_selected()?;let mut private=self.buffer(n)?;self.spend()?;
        if n!=0 {
            let mut f=self.payload(m.serial)?;f.seek(SeekFrom::Start(o.position)).map_err(io_error)?;
            f.read_exact(&mut private).map_err(io_error)?;
        }
        self.authorize(caller,Action::Read,&m.name,READ,0,o.position,want,e)?;
        // Caller buffer and position change only after current disclosure check.
        out[..n].copy_from_slice(&private);
        if let Some(open)=self.opened.as_mut() {open.position=o.position+n as u64;}
        Ok(ReadOutcome{bytes:n,eof:want!=0 && n==0})
    }
    pub(crate) fn seek(&mut self,h:&Handle,caller:Caller,position:u64,e:&mut impl Evidence)->Result<(),Error> {
        let o=self.data_handle(h,caller,0)?;let m=self.state.file.as_ref().ok_or(Error::Authority)?.clone();
        self.authorize(caller,Action::Seek,&m.name,o.rights,0,position,0,e)?;
        if position>m.length {return Err(Error::InvalidRequest)}
        self.spend()?;self.authorize(caller,Action::Seek,&m.name,o.rights,0,position,0,e)?;
        if let Some(open)=self.opened.as_mut() {open.position=position;}
        Ok(())
    }
    pub(crate) fn sync(&mut self,h:&Handle,caller:Caller,e:&mut impl Evidence)->Result<(),Error> {
        let o=self.data_handle(h,caller,0)?;let name=self.state.file.as_ref().ok_or(Error::Authority)?.name.clone();
        self.authorize(caller,Action::Sync,&name,o.rights,0,o.position,0,e)?;
        self.verify_selected()?;self.spend()?;dir_barrier(&self.dir)?;
        self.authorize(caller,Action::Sync,&name,o.rights,0,o.position,0,e)
    }
    pub(crate) fn write(&mut self,h:&Handle,caller:Caller,request:u64,expected_revision:u64,bytes:&[u8],e:&mut impl Evidence)->Result<Outcome,Error> {
        let o=self.data_handle(h,caller,WRITE)?;let old=self.state.file.as_ref().ok_or(Error::Authority)?.clone();
        let count=u64::try_from(bytes.len()).map_err(|_|Error::Capacity)?;
        if count==0 || count>self.state.limits.window {return Err(Error::Capacity)}
        self.authorize(caller,Action::Write,&old.name,WRITE,request,o.position,count,e)?;
        if expected_revision!=old.revision {return Err(Error::Conflict)}
        old.revision.checked_add(1).ok_or(Error::Exhausted)?;
        let end=o.position.checked_add(count).ok_or(Error::Capacity)?;
        let length=old.length.max(end);
        if length>self.state.limits.max_payload {return Err(Error::Capacity)}
        self.verify_selected()?;let mut buffer=self.buffer(self.state.limits.window as usize)?;
        let mut source=self.payload(old.serial)?;
        let p=Pending{kind:2,request,caller,expected:old.revision,offset:o.position,count,length,name:old.name.clone()};
        self.reserve(p)?;
        let mut target=self.new_payload(request)?;
        let mut left=old.length;
        while left!=0 {
            let n=left.min(buffer.len() as u64) as usize;
            source.read_exact(&mut buffer[..n]).map_err(io_error)?;
            target.write_all(&buffer[..n]).map_err(io_error)?;left-=n as u64;
        }
        target.seek(SeekFrom::Start(o.position)).map_err(io_error)?;
        let split=bytes.len()/2+bytes.len()%2;target.write_all(&bytes[..split]).map_err(io_error)?;
        #[cfg(test)] self.checkpoint(Cut::PartialPayload)?;
        target.write_all(&bytes[split..]).map_err(io_error)?;
        file_barrier(&target)?;dir_barrier(&self.dir)?;
        #[cfg(test)] self.checkpoint(Cut::PayloadSynced)?;
        drop(target);
        let crc=self.payload_checksum(request,length)?;
        self.finish_mutation(crc,e)
    }
    fn finish_mutation(&mut self,crc:u64,e:&mut impl Evidence)->Result<Outcome,Error> {
        let p=self.state.pending.clone().ok_or(Error::CorruptRecord)?;
        let action=if p.kind==1 {Action::Create} else {Action::Write};
        let rights=if p.kind==1 {CREATE} else {WRITE};
        self.authorize(p.caller,action,&p.name,rights,p.request,p.offset,p.count,e)?;
        let revision=p.expected.checked_add(1).ok_or(Error::Exhausted)?;
        let generation=self.state.file.as_ref().map_or(1,|m|m.generation);
        let mut next=self.state.clone();
        next.file=Some(Metadata{name:p.name.clone(),generation,revision,serial:p.request,length:p.length,crc});
        next.last=Some(Last{kind:p.kind,committed:true,request:p.request,caller:p.caller,
            expected:p.expected,offset:p.offset,count:p.count,revision,name:p.name.clone()});next.pending=None;
        self.commit(next,true)?;
        if let Some(o)=self.opened.as_mut() {o.seen=revision;o.position=p.offset+p.count;}
        // Revocation here denies the reply, not the already committed effect.
        self.authorize(p.caller,action,&p.name,rights,p.request,p.offset,p.count,e)?;
        Ok(Outcome{identity:self.identity(),request:p.request,revision,length:p.length,bytes:p.count,committed:true})
    }
    /// Observe the latest exact caller-bound outcome; never resubmit a write.
    /// Older request numbers expire. Recovered uncommitted requests say aborted.
    pub(crate) fn outcome(&mut self,request:u64,caller:Caller,e:&mut impl Evidence)->Result<Outcome,Error> {
        self.live()?;let last=self.state.last.clone().ok_or(Error::ExpiredRequest)?;
        if request==0 || request!=last.request || caller!=last.caller {return Err(Error::Authority)}
        let name=last.name.as_str();
        self.authorize(caller,Action::Outcome,name,if last.kind==1 {CREATE} else {WRITE},request,last.offset,last.count,e)?;
        self.spend()?;
        if last.committed {self.verify_selected()?;}
        self.authorize(caller,Action::Outcome,name,if last.kind==1 {CREATE} else {WRITE},request,last.offset,last.count,e)?;
        Ok(Outcome{identity:self.identity(),request,revision:last.revision,
            length:self.state.file.as_ref().map_or(0,|m|m.length),bytes:if last.committed {last.count} else {0},committed:last.committed})
    }
    #[cfg(test)] fn checkpoint(&mut self,cut:Cut)->Result<(),Error> {
        if self.cut==Some(cut) {self.poisoned=true;Err(Error::CommitUncertain)} else {Ok(())}
    }
}
