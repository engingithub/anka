//! DR132: serialized durable directory trees over independent FS129 objects.
//! Names never become host paths. Live capabilities are not serializable IDs.
use super::{Namespace,Caller,Error,Verdict,snapshots as fs129};
use super::super::file_backend::{checksum,dir_barrier,file_barrier,io_error,lock_file};
use std::{fs::{self,File,OpenOptions,DirBuilder},io::{Read,Write},path::{Path,PathBuf},sync::Arc};
use std::os::unix::fs::{MetadataExt,PermissionsExt,OpenOptionsExt,DirBuilderExt};
pub(crate) use fs129::Actor;
mod codec;
pub(crate) use codec::entry_bytes;
mod backend;
#[cfg(test)] mod tests;
pub(crate) const LOOKUP:u64=1;
pub(crate) const ENUM:u64=2;
pub(crate) const STAT:u64=4;
pub(crate) const CREATE:u64=8;
pub(crate) const REMOVE:u64=16;
pub(crate) const RENAME:u64=32;
pub(crate) const ALL:u64=63;
pub(crate) const NAME_MAX:usize=128;
pub(crate) const ENTRY_BYTES:usize=168;
const HEAD:&str="directories.record";
const TEMP:&str="directories.pending";
const LOCK:&str="directories.lock";
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct Profile {
    pub entries:usize,pub depth:usize,pub capabilities:usize,pub owner_bytes:u64,
    pub total_bytes:u64,pub other_bytes:u64,pub work:u64,pub file:fs129::Profile,
}
impl Profile {
    fn record_bound(self)->Option<usize>{self.entries.checked_mul(ENTRY_BYTES)?.checked_add(2048)}
    pub(crate) fn service_bytes(self)->Option<u64>{
        (self.record_bound()? as u64).checked_mul(6)?.checked_add((self.entries as u64).checked_mul(1024)?)?
            .checked_add((self.capabilities as u64).checked_mul(512)?)?.checked_add(16384)
    }
    fn valid(self)->bool {
        self.entries>0 && self.entries<=65536 && self.depth>0 && self.depth<=self.entries
            && self.capabilities>0 && self.capabilities<=65536 && self.work>0 && self.file.valid()
            && self.file.other_bytes==0 && self.owner_bytes<=self.total_bytes
            && self.service_bytes().is_some_and(|n|n<=self.owner_bytes && self.other_bytes.checked_add(n).is_some_and(|v|v<=self.total_bytes))
    }
    pub(crate) fn parse(text:&str,file:fs129::Profile)->Result<Self,Error>{
        let keys=["entries","depth","capabilities","owner_bytes","total_bytes","other_bytes","work"];
        let mut values=[None;7];let mut schema=false;
        if text.len()>4096{return Err(Error::InvalidRequest)}
        for line in text.lines(){let line=line.split('#').next().unwrap_or("").trim();if line.is_empty(){continue}
            let(k,v)=line.split_once('=').ok_or(Error::InvalidRequest)?;let(k,v)=(k.trim(),v.trim());
            if k=="profile"{if schema || v!="anka-directories-v1"{return Err(Error::InvalidRequest)}schema=true;continue}
            let i=keys.iter().position(|x|*x==k).ok_or(Error::InvalidRequest)?;
            if values[i].is_some() || v.is_empty() || !v.bytes().all(|b|b.is_ascii_digit()){return Err(Error::InvalidRequest)}
            values[i]=Some(v.parse::<u64>().map_err(|_|Error::InvalidRequest)?);
        }
        if !schema || values.iter().any(Option::is_none){return Err(Error::InvalidRequest)}
        let n=|i:usize|values[i].ok_or(Error::InvalidRequest);
        let p=Self{entries:usize::try_from(n(0)?).map_err(|_|Error::Capacity)?,depth:usize::try_from(n(1)?).map_err(|_|Error::Capacity)?,
            capabilities:usize::try_from(n(2)?).map_err(|_|Error::Capacity)?,owner_bytes:n(3)?,total_bytes:n(4)?,other_bytes:n(5)?,work:n(6)?,file};
        if p.valid(){Ok(p)}else{Err(Error::InvalidRequest)}
    }
}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) enum Kind{File,Directory}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct Name{bytes:[u8;NAME_MAX],len:usize}
impl Name{
    pub(crate) fn new(b:&[u8])->Result<Self,Error>{
        if b.is_empty() || b.len()>NAME_MAX || b==b"." || b==b".." || b.iter().any(|b|matches!(*b,0|b'/')){return Err(Error::InvalidRequest)}
        let mut n=Self{bytes:[0;NAME_MAX],len:b.len()};n.bytes[..b.len()].copy_from_slice(b);Ok(n)
    }
    pub(crate) fn bytes(&self)->&[u8]{&self.bytes[..self.len]}
}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct Entry{pub id:u64,pub parent:u64,pub kind:Kind,pub name:Name}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
struct Node{entry:Entry,phase:u64} // 1 linked, 2 unlinked, 3 reserved, 4 deletion intent
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) enum Action{Delegate,Lookup,Enumerate,Stat,Create,Rename,Remove,Outcome}
#[derive(Clone,Copy,Debug)]
pub(crate) struct Scope<'a>{pub namespace:Namespace,pub actor:Actor,pub session:u64,pub revision:u64,
    pub action:Action,pub directory:u64,pub object:u64,pub kind:Kind,pub name:&'a[u8],pub rights:u64,pub request:u64}
/// Adapter supplies current scoped authority, never a guest Boolean. File grants
/// are independently checked against stable object identity by the FS129 adapter.
pub(crate) trait Evidence{
    fn authorize(&mut self,_scope:Scope<'_>)->Verdict{Verdict::Unknown}
    fn file(&mut self,_scope:fs129::Scope<'_>)->Verdict{Verdict::Unknown}
    /// Stable globally unique realm assigned by trusted provisioning to this
    /// namespace; never a host device or a guest supplied value. Default off.
    fn metadata_realm(&mut self,_namespace:Namespace)->Option<u64>{None}
    fn metadata_authorize(&mut self,_request:super::metadata::Request)->Verdict{Verdict::Unknown}
    fn metadata_time(&mut self,_request:super::metadata::Request,_field:super::metadata::Field)->Option<super::metadata::TimeEvidence>{None}
}
struct FileEvidence<'a,E:Evidence>(&'a mut E);
impl<E:Evidence> fs129::Evidence for FileEvidence<'_,E>{fn authorize(&mut self,s:fs129::Scope<'_>)->Verdict{self.0.file(s)}}
#[derive(Debug)]
pub(crate) struct Capability{binding:Arc<()>,session:u64,id:u64,rights:u64,actor:Actor,pin:Arc<()>,budget:Arc<()>}
impl Capability{pub(crate) fn id(&self)->u64{self.id}}
#[derive(Debug)]
pub(crate) struct FileHandle{id:u64,inner:fs129::Handle}
impl FileHandle{pub(crate) fn id(&self)->u64{self.id}}
#[derive(Debug)]
pub(crate) struct Cursor{binding:Arc<()>,session:u64,revision:u64,id:u64,rights:u64,actor:Actor,next:usize,pin:Arc<()>,budget:Arc<()>}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) enum Mutation{Create(Kind),Rename,Unlink,Rmdir}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
struct Proposal{op:Mutation,node:Entry,source:u64,actor:Actor,request:u64,expected:u64,committed:bool}
#[derive(Clone,Debug,PartialEq,Eq)]
struct State{namespace:Namespace,profile:Profile,sequence:u64,session:u64,revision:u64,serial:u64,high:u64,work:u64,
    nodes:Vec<Node>,pending:Option<Proposal>,last:Option<Proposal>}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct Outcome{pub request:u64,pub revision:u64,pub object:u64,pub committed:bool}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub(crate) struct Usage{pub reserved_bytes:u64,pub remaining_work:u64,pub nodes:usize,pub revision:u64}
#[cfg(test)] #[derive(Clone,Copy,Debug,PartialEq,Eq)] enum Cut{Reserved,ObjectReady,PublishRenamed,PublishDurable,DeleteIntent,Deleted,RefundRenamed}
pub(crate) struct Store{dir:PathBuf,_lock:File,state:State,binding:Arc<()>,budget:Arc<()>,root_pin:Arc<()>,
    pins:Vec<(u64,Arc<()>)>,files:Vec<(u64,fs129::Store)>,poisoned:bool,#[cfg(test)]cut:Option<Cut>}
impl State{
    fn node(&self,id:u64)->Result<&Node,Error>{self.nodes.iter().find(|n|n.entry.id==id).ok_or(Error::Authority)}
    fn directory(&self,id:u64)->bool{id==1 || self.node(id).is_ok_and(|n|n.phase==1 && n.entry.kind==Kind::Directory)}
    fn charge(&self)->Option<u64>{self.nodes.iter().try_fold(self.profile.service_bytes()?,|n,x|n.checked_add(512)?.checked_add(if x.entry.kind==Kind::File{self.profile.file.owner_bytes}else{0}))}
    // Complete bounded walk; exhaustion is refusal, never evidence of no cycle.
    fn ancestry(&self,id:u64,parent:u64)->bool{
        let mut p=parent;
        for _ in 0..self.profile.depth{if p==id{return false}if p==1{return true}
            let Ok(n)=self.node(p)else{return false};if n.phase!=1 || n.entry.kind!=Kind::Directory{return false}p=n.entry.parent;
        }false
    }
    fn valid(&self)->bool{
        let s=self;
        if !s.namespace.valid() || !s.profile.valid() || s.namespace.directory!=1 || s.namespace.object!=1 || s.sequence==0 || s.session==0 || s.revision==0 || s.high<1 || s.work>s.profile.work
            || s.nodes.len()>s.profile.entries || s.charge().is_none_or(|n|n>s.profile.owner_bytes || s.profile.other_bytes.checked_add(n).is_none_or(|n|n>s.profile.total_bytes)){return false}
        for(i,n)in s.nodes.iter().enumerate(){let e=n.entry;
            if e.id<=1 || e.id>s.high || Name::new(e.name.bytes()).ok()!=Some(e.name) || !matches!(n.phase,1..=4)
                || s.nodes[..i].iter().any(|x|x.entry.id==e.id || (x.phase==1 && n.phase==1 && x.entry.parent==e.parent && x.entry.name==e.name))
                || (n.phase==1 && (!s.directory(e.parent) || !s.ancestry(e.id,e.parent))){return false}
        }
        if s.nodes.iter().any(|n|n.phase==3 && s.pending.is_none_or(|p|!matches!(p.op,Mutation::Create(_)) || p.node.id!=n.entry.id)){return false}
        for p in [s.pending,s.last].into_iter().flatten(){
            if p.request==0 || p.request>s.serial || p.expected==0 || p.expected>=s.revision.saturating_add(1) || !actor_valid(p.actor) || Name::new(p.node.name.bytes()).ok()!=Some(p.node.name){return false}
        }
        if let Some(p)=s.pending{
            if p.committed || p.request!=s.serial || p.expected!=s.revision || !s.directory(p.source)
                || s.last.is_some_and(|last|last.request>=p.request){return false}
            let Ok(n)=s.node(p.node.id)else{return false};
            match p.op{
                Mutation::Create(kind)=>{if n.phase!=3 || n.entry!=p.node || p.node.kind!=kind || p.node.id!=s.high || p.node.parent!=p.source || !s.ancestry(p.node.id,p.node.parent){return false}},
                Mutation::Rename=>{if n.phase!=1 || n.entry.parent!=p.source || n.entry.kind!=p.node.kind || !s.directory(p.node.parent) || !s.ancestry(p.node.id,p.node.parent){return false}},
                Mutation::Unlink|Mutation::Rmdir=>{if n.phase!=1 || n.entry!=p.node || p.node.parent!=p.source
                    || (p.op==Mutation::Unlink && p.node.kind!=Kind::File) || (p.op==Mutation::Rmdir && (p.node.kind!=Kind::Directory || s.nodes.iter().any(|n|n.phase==1 && n.entry.parent==p.node.id))){return false}},
            }
            if matches!(p.op,Mutation::Create(_)|Mutation::Rename) && s.nodes.iter().any(|n|n.phase==1 && n.entry.parent==p.node.parent && n.entry.name==p.node.name){return false}
        }
        if s.last.is_some_and(|p|p.expected>=s.revision || p.request>s.serial){return false}
        true
    }
}
fn actor_valid(a:Actor)->bool{a.caller.owner!=0 && a.caller.incarnation!=0 && a.executor!=0 && a.execution!=0}
impl Store{
    fn live(&self)->Result<(),Error>{if self.poisoned || self.state.pending.is_some(){Err(Error::CommitUncertain)}else{Ok(())}}
    pub(crate) fn profile(&self)->Profile{self.state.profile}
    pub(crate) fn revision(&self)->Result<u64,Error>{self.live()?;Ok(self.state.revision)}
    pub(crate) fn usage(&self)->Result<Usage,Error>{self.live()?;Ok(Usage{reserved_bytes:self.state.charge().ok_or(Error::CorruptRecord)?,remaining_work:self.state.work,nodes:self.state.nodes.len(),revision:self.state.revision})}
    fn auth(&self,a:Actor,action:Action,dir:u64,node:Option<Entry>,rights:u64,request:u64,e:&mut impl Evidence)->Result<(),Error>{
        if !actor_valid(a){return Err(Error::Authority)}
        let scope=Scope{namespace:self.state.namespace,actor:a,session:self.state.session,revision:self.state.revision,action,directory:dir,
            object:node.map_or(dir,|n|n.id),kind:node.map_or(Kind::Directory,|n|n.kind),name:node.as_ref().map_or(&[][..],|n|n.name.bytes()),rights,request};
        if e.authorize(scope)==Verdict::Valid{Ok(())}else{Err(Error::Authority)}
    }
    fn owned(&self,c:&Capability,a:Actor)->Result<(),Error>{
        if !Arc::ptr_eq(&c.binding,&self.binding) || c.session!=self.state.session || c.actor!=a || !actor_valid(a){return Err(Error::Authority)}Ok(())
    }
    fn access(&self,c:&Capability,a:Actor,rights:u64,action:Action,e:&mut impl Evidence)->Result<(),Error>{
        self.live()?;self.owned(c,a)?;
        if c.rights&rights!=rights || !self.state.directory(c.id){return Err(Error::Authority)}
        self.auth(a,action,c.id,None,rights,0,e)
    }
    fn issue(&self,id:u64,rights:u64,a:Actor)->Result<Capability,Error>{
        if Arc::strong_count(&self.budget)>self.state.profile.capabilities{return Err(Error::Capacity)}
        let pin=if id==1{&self.root_pin}else{&self.pins.iter().find(|x|x.0==id).ok_or(Error::CorruptRecord)?.1};
        Ok(Capability{binding:self.binding.clone(),session:self.state.session,id,rights,actor:a,pin:pin.clone(),budget:self.budget.clone()})
    }
    pub(crate) fn root(&mut self,rights:u64,a:Actor,e:&mut impl Evidence)->Result<Capability,Error>{
        self.live()?;if rights==0 || rights&!ALL!=0{return Err(Error::Authority)}
        self.auth(a,Action::Delegate,1,None,rights,0,e)?;self.issue(1,rights,a)
    }
    pub(crate) fn descend(&mut self,c:&Capability,name:&[u8],rights:u64,a:Actor,e:&mut impl Evidence)->Result<Capability,Error>{
        if rights==0 || rights&!c.rights!=0{return Err(Error::Authority)}
        let n=self.lookup(c,name,a,e)?.ok_or(Error::Conflict)?;
        self.auth(a,Action::Delegate,n.id,Some(n),rights,0,e)?;self.issue(n.id,rights,a)
    }
    pub(crate) fn attenuate(&self,c:&Capability,rights:u64,a:Actor)->Result<Capability,Error>{
        self.live()?;self.owned(c,a)?;if rights==0 || rights&!c.rights!=0{return Err(Error::Authority)}self.issue(c.id,rights,a)
    }
    fn spend(&mut self)->Result<(),Error>{let mut s=self.state.clone();s.work=s.work.checked_sub(1).ok_or(Error::Capacity)?;self.commit(s,0)}
    fn query(&mut self,c:&Capability,name:&[u8],a:Actor,rights:u64,action:Action,e:&mut impl Evidence)->Result<Option<Entry>,Error>{
        self.live()?;self.spend()?;self.access(c,a,rights,action,e)?;let name=Name::new(name)?;
        let entry=self.state.nodes.iter().find(|n|n.phase==1 && n.entry.parent==c.id && n.entry.name==name).map(|n|n.entry);
        self.access(c,a,rights,action,e)?;Ok(entry)
    }
    pub(crate) fn lookup(&mut self,c:&Capability,name:&[u8],a:Actor,e:&mut impl Evidence)->Result<Option<Entry>,Error>{self.query(c,name,a,LOOKUP,Action::Lookup,e)}
    pub(crate) fn stat(&mut self,c:&Capability,name:&[u8],a:Actor,e:&mut impl Evidence)->Result<Option<Entry>,Error>{self.query(c,name,a,LOOKUP|STAT,Action::Stat,e)}
    pub(crate) fn scan(&self,c:&Capability,a:Actor,e:&mut impl Evidence)->Result<Cursor,Error>{
        self.access(c,a,ENUM,Action::Enumerate,e)?;
        if Arc::strong_count(&self.budget)>self.state.profile.capabilities{return Err(Error::Capacity)}
        Ok(Cursor{binding:self.binding.clone(),session:self.state.session,revision:self.state.revision,id:c.id,rights:c.rights,actor:a,next:0,pin:c.pin.clone(),budget:self.budget.clone()})
    }
    pub(crate) fn page(&mut self,c:&Capability,cur:&mut Cursor,a:Actor,e:&mut impl Evidence)->Result<Option<Entry>,Error>{
        self.live()?;self.spend()?;self.access(c,a,ENUM,Action::Enumerate,e)?;
        if !Arc::ptr_eq(&cur.binding,&self.binding) || cur.session!=self.state.session || cur.revision!=self.state.revision || cur.id!=c.id || cur.actor!=a || cur.rights!=c.rights{return Err(Error::Conflict)}
        self.access(c,a,ENUM,Action::Enumerate,e)?;
        for i in cur.next..self.state.nodes.len(){let n=self.state.nodes[i];if n.phase==1 && n.entry.parent==c.id{cur.next=i+1;return Ok(Some(n.entry))}}
        cur.next=self.state.nodes.len();Ok(None)
    }
    pub(crate) fn mutate(&mut self,source:&Capability,target:&Capability,op:Mutation,name:&[u8],new_name:&[u8],expected:u64,a:Actor,e:&mut impl Evidence)->Result<Outcome,Error>{
        self.live()?;
        if expected!=self.state.revision{return Err(Error::Conflict)}
        let name=Name::new(name)?;
        let request=self.state.serial.checked_add(1).ok_or(Error::Exhausted)?;
        self.state.revision.checked_add(1).ok_or(Error::Exhausted)?;
        let (node,right)=match op{
            Mutation::Create(kind)=>{
                self.access(source,a,CREATE,Action::Create,e)?;
                if self.state.nodes.len()>=self.state.profile.entries{return Err(Error::Capacity)}
                (Entry{id:self.state.high.checked_add(1).ok_or(Error::Exhausted)?,parent:source.id,kind,name},CREATE)
            },
            _=>{
                let right=if op==Mutation::Rename{RENAME}else{REMOVE};
                self.access(source,a,right,if op==Mutation::Rename{Action::Rename}else{Action::Remove},e)?;
                let mut node=self.state.nodes.iter().find(|n|n.phase==1 && n.entry.parent==source.id && n.entry.name==name).ok_or(Error::Conflict)?.entry;
                if op==Mutation::Rename{
                    self.access(target,a,CREATE,Action::Rename,e)?;node.parent=target.id;node.name=Name::new(new_name)?;
                }else{
                    if (op==Mutation::Unlink && node.kind!=Kind::File) || (op==Mutation::Rmdir && node.kind!=Kind::Directory){return Err(Error::InvalidRequest)}
                    if op==Mutation::Rmdir && self.state.nodes.iter().any(|n|n.phase==1 && n.entry.parent==node.id){return Err(Error::Conflict)}
                }(node,right)
            }
        };
        if matches!(op,Mutation::Create(_)|Mutation::Rename) && self.state.nodes.iter().any(|n|n.phase==1 && n.entry.parent==node.parent && n.entry.name==node.name){return Err(Error::Conflict)}
        if !self.state.ancestry(node.id,node.parent){return Err(Error::Conflict)}
        let action=if matches!(op,Mutation::Create(_)){Action::Create}else if op==Mutation::Rename{Action::Rename}else{Action::Remove};
        let source_entry=if matches!(op,Mutation::Create(_)){node}else{self.state.node(node.id)?.entry};
        self.auth(a,action,source.id,Some(source_entry),right,request,e)?;
        if op==Mutation::Rename{self.auth(a,action,target.id,Some(node),CREATE,request,e)?;}
        let p=Proposal{op,node,source:source.id,actor:a,request,expected,committed:false};
        let mut next=self.state.clone();next.work=next.work.checked_sub(1).ok_or(Error::Capacity)?;next.serial=request;next.pending=Some(p);
        if matches!(op,Mutation::Create(_)){next.high=node.id;next.nodes.push(Node{entry:node,phase:3});}
        if !next.valid(){return Err(Error::Capacity)}
        // Validate the entire proposed tree before reserving (including maximum
        // descendant depth after a subtree move, not just destination ancestry).
        let mut candidate=next.clone();Self::apply(&mut candidate,p)?;if !candidate.valid(){return Err(Error::Conflict)}
        self.commit(next,0)?;
        #[cfg(test)] self.checkpoint(Cut::Reserved)?;
        if matches!(op,Mutation::Create(Kind::File)){
            let ns=self.file_namespace(node.id);let mut file=fs129::Store::provision(&self.object_path(node.id),ns,self.state.profile.file)?;
            file.create_file("data",1,a,&mut FileEvidence(e))?;self.files.push((node.id,file));
        }
        #[cfg(test)] self.checkpoint(Cut::ObjectReady)?;
        self.auth(a,if matches!(op,Mutation::Create(_)){Action::Create}else if op==Mutation::Rename{Action::Rename}else{Action::Remove},source.id,Some(source_entry),right,request,e)?;
        if op==Mutation::Rename{self.auth(a,Action::Rename,target.id,Some(node),CREATE,request,e)?;}
        // Publish one whole catalog. No guest can observe a half cross-parent move.
        self.commit(candidate,1)?;
        if matches!(op,Mutation::Create(_)){self.pins.push((node.id,Arc::new(())));}
        self.auth(a,action,source.id,Some(source_entry),right,request,e)?;
        if op==Mutation::Rename{self.auth(a,action,target.id,Some(node),CREATE,request,e)?;}
        Ok(Outcome{request,revision:self.state.revision,object:node.id,committed:true})
    }
    fn apply(s:&mut State,mut p:Proposal)->Result<(),Error>{
        let n=s.nodes.iter_mut().find(|n|n.entry.id==p.node.id).ok_or(Error::CorruptRecord)?;
        n.entry=p.node;n.phase=if matches!(p.op,Mutation::Unlink|Mutation::Rmdir){2}else{1};
        s.revision=s.revision.checked_add(1).ok_or(Error::Exhausted)?;p.committed=true;s.pending=None;s.last=Some(p);Ok(())
    }
    pub(crate) fn outcome(&mut self,request:u64,a:Actor,e:&mut impl Evidence)->Result<Outcome,Error>{
        self.live()?;let p=self.state.last.ok_or(Error::ExpiredRequest)?;
        if p.request!=request || p.actor!=a{return Err(Error::Authority)}
        self.auth(a,Action::Outcome,p.source,Some(p.node),match p.op{Mutation::Create(_)=>CREATE,Mutation::Rename=>RENAME,_=>REMOVE},request,e)?;
        if p.op==Mutation::Rename{self.auth(a,Action::Outcome,p.node.parent,Some(p.node),CREATE,request,e)?;}
        Ok(Outcome{request,revision:self.state.revision,object:p.node.id,committed:p.committed})
    }
    pub(crate) fn unsubmitted(&self,request:u64)->bool{self.live().is_ok() && request>self.state.serial}
    pub(crate) fn next_request(&self)->Result<u64,Error>{self.live()?;self.state.serial.checked_add(1).ok_or(Error::Exhausted)}
    fn file_namespace(&self,id:u64)->Namespace{Namespace{object:id,..self.state.namespace}}
    fn file_index(&self,id:u64)->Result<usize,Error>{self.files.iter().position(|x|x.0==id).ok_or(Error::Authority)}
    // TC203. X is directory search only. Directory W asks whether the
    // caller can create a child, not whether it can remove arbitrary names.
    pub(crate) fn check_access(&mut self, c:&Capability, mode:u64, file_rights:u64,
                               a:Actor, e:&mut impl Evidence)->Result<(),Error> {
        const X:u64=1;
        const W:u64=2;
        const R:u64=4;
        if mode & !(R|W|X)!=0 { return Err(Error::InvalidRequest) }
        self.check_scope(c,a,e)?;
        if self.state.directory(c.id) {
            self.access(c,a,LOOKUP,Action::Lookup,e)?;
            if mode & R!=0 { self.access(c,a,ENUM,Action::Enumerate,e)?; }
            if mode & W!=0 { self.access(c,a,CREATE,Action::Create,e)?; }
            return Ok(())
        }
        if mode & X!=0 { return Err(Error::Authority) }
        if mode==0 { return Ok(()) }
        let mut rights=0;
        if mode & R!=0 { rights|=super::READ; }
        if mode & W!=0 { rights|=super::WRITE; }
        if rights & !file_rights!=0 { return Err(Error::Authority) }
        let i=self.file_index(c.id)?;
        self.files[i].1.check_access(rights,a,&mut FileEvidence(e))
    }
    pub(crate) fn open_file(&mut self,c:&Capability,rights:u64,a:Actor,e:&mut impl Evidence)->Result<FileHandle,Error>{
        self.live()?;self.owned(c,a)?;if c.rights&LOOKUP==0{return Err(Error::Authority)}
        let n=self.state.node(c.id)?;if n.phase!=1 || n.entry.kind!=Kind::File{return Err(Error::Authority)}
        let i=self.file_index(c.id)?;let inner=self.files[i].1.open_file("data",rights,a,&mut FileEvidence(e))?;Ok(FileHandle{id:c.id,inner})
    }
    pub(crate) fn read_file(&mut self,h:&FileHandle,a:Actor,out:&mut[u8],requested:usize,e:&mut impl Evidence)->Result<super::ReadOutcome,Error>{
        let i=self.file_index(h.id)?;self.files[i].1.read(&h.inner,a,out,requested,None,&mut FileEvidence(e))
    }
    /// TC208. Recover one authorized edge by identity, never by a cached
    /// pathname. An in-parent rename keeps identity. A move across parents
    /// invalidates the saved ancestry, even if its old spelling now exists.
    pub(crate) fn cwd_edge(&self,parent:&Capability,child:&Capability,a:Actor,
                           e:&mut impl Evidence)->Result<Name,Error>{
        self.check_directory(parent,a,LOOKUP,e)?;
        self.check_scope(child,a,e)?;
        self.check_directory(child,a,LOOKUP,e)?;
        let node=self.state.node(child.id)?;
        if node.phase!=1 || node.entry.parent!=parent.id {return Err(Error::Conflict)}
        Ok(node.entry.name)
    }
    pub(crate) fn check_directory(&self,c:&Capability,a:Actor,rights:u64,e:&mut impl Evidence)->Result<(),Error>{self.access(c,a,rights,Action::Lookup,e)}
    /// Revalidate an already delegated scope without minting authority. Files
    /// still require independent FS129 authorization when opened/read/written.
    pub(crate) fn check_scope(&self,c:&Capability,a:Actor,e:&mut impl Evidence)->Result<(),Error>{
        self.live()?;self.owned(c,a)?;
        if c.rights&LOOKUP==0{return Err(Error::Authority)}
        if c.id==1{return self.auth(a,Action::Delegate,1,None,c.rights,0,e)}
        let n=self.state.node(c.id)?;if n.phase!=1{return Err(Error::Authority)}
        self.auth(a,Action::Delegate,c.id,Some(n.entry),c.rights,0,e)
    }
    fn metadata_identity(&self,id:u64,identity:super::FileIdentity)->Result<(),Error>{
        let n=self.state.namespace;
        if identity.anchor!=n.anchor || identity.installation!=n.installation || identity.object!=id || identity.generation!=1{return Err(Error::CorruptRecord)}
        Ok(())
    }
    /// Native FM150 observation at one serialized, settled DR/FS cut.
    pub(crate) fn metadata_scope(&mut self,c:&Capability,a:Actor,e:&mut impl Evidence)->Result<super::metadata::Observation,Error>{
        use super::metadata as fm;
        self.live()?;self.owned(c,a)?;
        if c.rights&(LOOKUP|STAT)!=(LOOKUP|STAT){return Err(Error::Authority)}
        self.spend()?;
        let cut=self.state.revision;
        let node=if c.id==1{None}else{
            let n=self.state.node(c.id)?;
            if n.phase!=1{return Err(Error::Authority)}Some(n.entry)
        };
        let kind=node.map_or(Kind::Directory,|n|n.kind);
        // Directory self (including a delegated root/cwd or final dot)
        // uses that directory carrier, not an invented parent lookup.
        let (parent,selected)=if kind==Kind::Directory{(c.id,None)}else{(node.map_or(c.id,|n|n.parent),node)};
        self.auth(a,Action::Stat,parent,selected,LOOKUP|STAT,0,e)?;
        let (revision,version,extent)=match kind{
            Kind::Directory=>(cut,cut,None),
            Kind::File=>{
                let f=&self.files[self.file_index(c.id)?].1;
                self.metadata_identity(c.id,f.identity())?;
                let (r,v,n)=f.metadata_head()?;(r,v,Some(n))
            }
        };
        let realm=e.metadata_realm(self.state.namespace).filter(|r|*r!=0).ok_or(Error::Authority)?;
        let key=fm::Key{kind:if kind==Kind::File{fm::Kind::File}else{fm::Kind::Directory},
            anchor:self.state.namespace.anchor,installation:self.state.namespace.installation,realm,object:c.id,generation:1};
        let view=fm::View{key,revision,version,extent,cut};
        let out=fm::observe(e,fm::Request{namespace:self.state.namespace,actor:a,session:self.state.session,view,handle:None})?;
        self.auth(a,Action::Stat,parent,selected,LOOKUP|STAT,0,e)?;
        if self.revision()?!=cut{return Err(Error::Conflict)}
        fm::recheck(e,out.request)?;
        Ok(out)
    }
    pub(crate) fn metadata_handle(&mut self,h:&FileHandle,a:Actor,e:&mut impl Evidence)->Result<super::metadata::Observation,Error>{
        use super::metadata as fm;
        self.live()?;self.spend()?;
        let cut=self.state.revision;
        let f=&self.files[self.file_index(h.id)?].1;
        self.metadata_identity(h.id,f.identity())?;
        let ((revision,version,length),token)=f.metadata_handle(&h.inner,a)?;
        let realm=e.metadata_realm(self.state.namespace).filter(|r|*r!=0).ok_or(Error::Authority)?;
        let key=fm::Key{kind:fm::Kind::File,anchor:self.state.namespace.anchor,installation:self.state.namespace.installation,
            realm,object:h.id,generation:1};
        let view=fm::View{key,revision,version,extent:Some(length),cut};
        fm::observe(e,fm::Request{namespace:self.state.namespace,actor:a,session:self.state.session,view,handle:Some(token)})
    }
    pub(crate) fn file_outcome(&mut self,id:u64,request:u64,a:Actor,e:&mut impl Evidence)->Result<super::Outcome,Error>{let i=self.file_index(id)?;self.files[i].1.outcome(request,a,&mut FileEvidence(e))}
    pub(crate) fn file_next_request(&self,h:&FileHandle)->Result<u64,Error>{self.files[self.file_index(h.id)?].1.next_request()}
    pub(crate) fn file_unsubmitted(&self,h:&FileHandle,request:u64)->bool{self.file_index(h.id).is_ok_and(|i|self.files[i].1.unsubmitted(request))}
    pub(crate) fn read_view(&self,h:&FileHandle,a:Actor,n:usize)->Result<(usize,u64),Error>{self.files[self.file_index(h.id)?].1.read_view(&h.inner,a,n)}
    pub(crate) fn truncate_file(&mut self,h:&FileHandle,a:Actor,request:u64,e:&mut impl Evidence)->Result<super::Outcome,Error>{
        let i=self.file_index(h.id)?;
        self.files[i].1.truncate(&h.inner,a,request,&mut FileEvidence(e))
    }
    pub(crate) fn write_file(&mut self,h:&FileHandle,a:Actor,bytes:&[u8],e:&mut impl Evidence)->Result<super::Outcome,Error>{
        let i=self.file_index(h.id)?;let f=&mut self.files[i].1;let request=f.next_request()?;let expected=f.head_revision()?;
        f.write(&h.inner,a,request,expected,bytes,&mut FileEvidence(e))
    }
    /// Checked-save refinement: expected view must match the exact pinned
    /// version; FS129 then checks that version against the current head and
    /// authorizes the write in the same serialized transaction.
    pub(crate) fn write_file_expected(&mut self,h:&FileHandle,a:Actor,expected:super::metadata::View,bytes:&[u8],e:&mut impl Evidence)->Result<super::Outcome,Error>{
        let current=self.metadata_handle(h,a,e)?.view;
        if !expected.same_version(current){return Err(Error::Conflict)}
        self.write_file(h,a,bytes,e)
    }
    pub(crate) fn stream_info(&self,h:&FileHandle,a:Actor,field:u64,e:&mut impl Evidence)->Result<u64,Error>{
        self.files[self.file_index(h.id)?].1.stream_info(&h.inner,a,field,&mut FileEvidence(e))
    }
    pub(crate) fn seek_file(&mut self,h:&FileHandle,a:Actor,position:u64,e:&mut impl Evidence)->Result<(),Error>{
        let i=self.file_index(h.id)?;self.files[i].1.seek(&h.inner,a,position,&mut FileEvidence(e))
    }
    pub(crate) fn close_file(&mut self,h:&FileHandle,a:Actor)->Result<(),Error>{let i=self.file_index(h.id)?;self.files[i].1.close(&h.inner,a)}
    /// Trusted reclamation derives all pins. Namespace deletion intent is durable
    /// before destroying the private object; only verified deletion refunds quota.
    pub(crate) fn reclaim(&mut self,id:u64)->Result<(),Error>{
        self.live()?;let n=*self.state.node(id)?;if n.phase!=2{return Err(Error::Conflict)}
        if self.pins.iter().find(|x|x.0==id).is_none_or(|x|Arc::strong_count(&x.1)!=1){return Err(Error::Conflict)}
        if self.state.nodes.iter().any(|n|n.phase==1 && n.entry.parent==id){return Err(Error::Conflict)}
        if n.entry.kind==Kind::File{let u=self.files[self.file_index(id)?].1.usage()?;if u.handles!=0 || u.operations!=0{return Err(Error::Conflict)}}
        let mut s=self.state.clone();s.work=s.work.checked_sub(1).ok_or(Error::Capacity)?;s.nodes.iter_mut().find(|x|x.entry.id==id).unwrap().phase=4;
        self.commit(s,0)?;
        #[cfg(test)] self.checkpoint(Cut::DeleteIntent)?;
        self.finish_delete(id)
    }
    #[cfg(test)] fn checkpoint(&mut self,c:Cut)->Result<(),Error>{if self.cut==Some(c){self.poisoned=true;Err(Error::CommitUncertain)}else{Ok(())}}
}
