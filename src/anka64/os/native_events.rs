//! NE147 native application notifications and process-control authority.
//! All mutations are serialized by exclusive Kernel access. Native records
//! are not guest memory, architectural EventCause values, or POSIX signals.
use super::*;
use std::mem::size_of;
mod policy;
pub use policy::Policy;
pub mod session_authority;

pub const POST: u64 = 1;
pub const RECEIVE: u64 = 2;
pub const DELEGATE: u64 = 4;
pub const REQUEST_SHUTDOWN: u64 = 8;
pub const FORCE_END: u64 = 16;
pub const PAUSE: u64 = 32;
pub const RESUME: u64 = 64;
const EVENT_RIGHTS: u64 = POST | RECEIVE | DELEGATE;
const CONTROL_RIGHTS: u64 = DELEGATE | REQUEST_SHUTDOWN | FORCE_END | PAUSE | RESUME;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
#[repr(u64)]
pub enum Error {
    Denied = 1, Capacity = 2, Work = 3, Stale = 4, Empty = 5,
    WouldBlock = 6, Exhausted = 7, Policy = 8, Closed = 9, Busy = 10,
}
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ChannelKind { Ordered, Latest }
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Control { RequestShutdown, ForceEnd, Pause, Resume }
impl Control {
    fn right(self) -> u64 { match self {
        Self::RequestShutdown => REQUEST_SHUTDOWN, Self::ForceEnd => FORCE_END,
        Self::Pause => PAUSE, Self::Resume => RESUME,
    }}
}
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Occurrence {
    pub sequence: u64,
    pub source: ProcessKey,
    pub value: u64,
}
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum OperationPhase { Pending, Committed, Done, Cancelled, Failed }
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct OperationStatus {
    pub phase: OperationPhase,
    pub cancellation_requested: bool,
    pub value: u64,
}
impl OperationStatus {
    fn terminal(self) -> bool { matches!(self.phase, OperationPhase::Done | OperationPhase::Cancelled | OperationPhase::Failed) }
}
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum OperationAction { Commit(u64), Publish, CancelNoEffect, FailNoEffect(u64) }
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SessionPhase { Attached, Detached, Closed }
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum TerminalKind { Geometry, Attention, CloseNotice }

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum Item {
    Endpoint { kind: ChannelKind, cursor: u64, session:Option<u64> },
    EventGrant { endpoint: u64, rights: u64 },
    ControlGrant { target: ProcessKey, rights: u64 },
    Event { endpoint: u64, occurrence: Occurrence },
    Wait { endpoint:u64, grant:u64, observed:u64 },
    Operation { service:ProcessKey, status:OperationStatus },
    CancelGrant { operation:u64 },
    // SM149 sealed records have no ordinary NE147 EventGrant or operation
    // lookup path. Only the trusted session service can consume them.
    SessionEndpoint { binding:u64, cursor:u64 },
    SessionEvent { endpoint:u64, occurrence:Occurrence },
    SessionOperation { service:ProcessKey, status:OperationStatus },
    // Receive-only projection with an exact SM record; never an ordinary POST target.
    ProjectedEndpoint { kind:ChannelKind,cursor:u64,relay:u64 },
    // Trusted service completion credit; invisible to ordinary event/grant lookup.
    RelayReserve { endpoint:u64 },
    Session { controller:ProcessKey, attachment:u64, phase:SessionPhase,
              geometry:u64, attention:u64, close:u64 },
}
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub(super) struct WaitBinding {
    token:u64,
    context:(u64,DomainId,u64),
}
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
struct Entry { id:u64, owner:ProcessKey, item:Item }
impl Entry {
    fn control(self) -> bool { matches!(self.item, Item::ControlGrant{..}) }
}
/// One preallocated arena: fixed-size records, no guest-sized allocation or
/// map-node growth in a native syscall. Charge actual retained capacity once;
/// logical records are charged to exact owner incarnations until removed.
/// IDs never repeat (slot movement does not change an ID).
pub(super) struct Registry {
    policy:Policy,
    entries:Vec<Entry>,
    next:Option<u64>,
    work:u64,
}
impl Registry {
    fn new(policy:Policy) -> Result<Self,Error> {
        policy.validate()?;
        let mut entries=Vec::<Entry>::new();
        entries.try_reserve_exact(policy.reserved_records().ok_or(Error::Policy)?)
            .map_err(|_|Error::Capacity)?;
        if entries.capacity().checked_mul(size_of::<Entry>()).is_none_or(|n|n>policy.global_bytes) {
            return Err(Error::Capacity);
        }
        Ok(Self{policy,entries,next:Some(1),work:0})
    }
    fn get(&self,id:u64)->Result<Entry,Error> {
        self.entries.iter().find(|e|e.id==id).copied().ok_or(Error::Stale)
    }
    fn get_mut(&mut self,id:u64)->Result<&mut Entry,Error> {
        self.entries.iter_mut().find(|e|e.id==id).ok_or(Error::Stale)
    }
    fn remove(&mut self,id:u64) {
        if let Some(i)=self.entries.iter().position(|e|e.id==id) {self.entries.swap_remove(i);}
    }
    fn count(&self,owner:Option<ProcessKey>,control:bool)->usize {
        self.entries.iter().filter(|e|e.control()==control && owner.is_none_or(|o|e.owner==o)).count()
    }
    fn reserve(&self,owner:ProcessKey,ordinary:usize,control:usize)->Result<(),Error> {
        let p=self.policy;
        let o=self.count(Some(owner),false).checked_add(ordinary).ok_or(Error::Capacity)?;
        let c=self.count(Some(owner),true).checked_add(control).ok_or(Error::Capacity)?;
        // The separate control partition is never occupied by data records.
        // Its bytes are reserved by the global arena, not borrowed from
        // the owner's ordinary mailbox allotment.
        if o>p.owner_records || c>p.owner_control_records
            || o.checked_mul(size_of::<Entry>()).is_none_or(|n|n>p.owner_bytes)
            || self.count(None,false).checked_add(ordinary).is_none_or(|n|n>p.records)
            || self.count(None,true).checked_add(control).is_none_or(|n|n>p.control_records) {
            return Err(Error::Capacity);
        }
        let n=ordinary.checked_add(control).ok_or(Error::Capacity)?;
        if self.entries.len().checked_add(n).is_none_or(|n|n>self.entries.capacity()) {return Err(Error::Capacity);}
        if n!=0 && self.next.and_then(|x|x.checked_add(u64::try_from(n-1).ok()?)).is_none() {
            return Err(Error::Exhausted);
        }
        Ok(())
    }
    // Only after reserve(), in the same &mut transaction. No allocation.
    fn insert_reserved(&mut self,owner:ProcessKey,item:Item)->u64 {
        let id=self.next.expect("NE147 identity was preflighted");
        self.next=id.checked_add(1);
        self.entries.push(Entry{id,owner,item});
        id
    }
    fn insert(&mut self,owner:ProcessKey,item:Item)->Result<u64,Error> {
        let control=matches!(item,Item::ControlGrant{..});
        self.reserve(owner,if control{0}else{1},if control{1}else{0})?;
        Ok(self.insert_reserved(owner,item))
    }
    fn event_grant(&self,caller:ProcessKey,grant:u64,need:u64)->Result<(u64,Entry),Error> {
        let g=self.get(grant)?;
        match g.item {
            Item::EventGrant{endpoint,rights} if g.owner==caller && rights&need==need => {
                let e=self.get(endpoint)?;
                if matches!(e.item,Item::Endpoint{..}) || (need==RECEIVE && matches!(e.item,Item::ProjectedEndpoint{..})) {Ok((endpoint,e))}else{Err(Error::Denied)}
            }
            _=>Err(Error::Denied),
        }
    }
    fn head(&self,endpoint:u64)->Option<(u64,Occurrence)> {
        self.entries.iter().filter_map(|e|match e.item {
            Item::Event{endpoint:x,occurrence} if x==endpoint=>Some((e.id,occurrence)),
            _=>None,
        }).min_by_key(|(_,o)|o.sequence)
    }
    fn cursor(&self,endpoint:u64)->Result<u64,Error> {
        match self.get(endpoint)?.item {Item::Endpoint{cursor,..}|Item::ProjectedEndpoint{cursor,..}=>Ok(cursor),_=>Err(Error::Denied)}
    }
    fn post(&mut self,caller:ProcessKey,grant:u64,value:u64,session_cut:Option<u64>)->Result<(ProcessKey,u64,u64),Error> {
        let (endpoint,e)=self.event_grant(caller,grant,POST)?;
        let Item::Endpoint{kind,cursor,session}=e.item else{return Err(Error::Denied)};
        if session!=session_cut{return Err(Error::Denied);}
        let sequence=cursor.checked_add(1).ok_or(Error::Exhausted)?;
        let occurrence=Occurrence{sequence,source:caller,value};
        if kind==ChannelKind::Latest {
            if let Some((id,_))=self.head(endpoint) {
                // Inline fixed-size value; no old payload storage or new
                // allocation is retained. The already reserved cell is
                // replaced only after validating all admission facts.
                self.get_mut(id)?.item=Item::Event{endpoint,occurrence};
                self.get_mut(endpoint)?.item=Item::Endpoint{kind,cursor:sequence,session};
                return Ok((e.owner,endpoint,sequence));
            }
        }
        let count=self.entries.iter().filter(|x|matches!(x.item,Item::Event{endpoint:y,..} if endpoint==y)).count();
        let count=count.checked_add(1).ok_or(Error::Capacity)?;
        if count>self.policy.channel_records
            || count.checked_mul(size_of::<Entry>()).is_none_or(|n|n>self.policy.channel_bytes) {
            return Err(Error::Capacity);
        }
        self.insert(e.owner,Item::Event{endpoint,occurrence})?;
        self.get_mut(endpoint)?.item=Item::Endpoint{kind,cursor:sequence,session};
        Ok((e.owner,endpoint,sequence))
    }
    fn close_endpoint(&mut self,endpoint:u64) {
        self.entries.retain(|e|e.id!=endpoint && !matches!(e.item,
            Item::EventGrant{endpoint:x,..}|Item::Event{endpoint:x,..}|Item::Wait{endpoint:x,..}|Item::RelayReserve{endpoint:x} if x==endpoint));
    }
    fn operation(&self,id:u64)->Result<(ProcessKey,ProcessKey,OperationStatus),Error> {
        let e=self.get(id)?;
        match e.item {Item::Operation{service,status}=>Ok((e.owner,service,status)),_=>Err(Error::Denied)}
    }
    fn remove_operation(&mut self,id:u64) {
        self.entries.retain(|e|e.id!=id && !matches!(e.item,Item::CancelGrant{operation} if operation==id));
    }
    fn reap_ready(&self,key:ProcessKey)->bool {
        !self.entries.iter().any(|e|matches!(e.item,Item::Operation{service,status}|Item::SessionOperation{service,status}
            if (e.owner==key || service==key) && !status.terminal()))
    }
    fn death(&mut self,key:ProcessKey) {
        // Close all owned endpoints first; this also drops other holders'
        // event caps and queued records. No allocation during teardown.
        while let Some(id)=self.entries.iter().find(|e|e.owner==key && matches!(e.item,Item::Endpoint{..}|Item::ProjectedEndpoint{..})).map(|e|e.id) {
            self.close_endpoint(id);
        }
        // Death requests cancellation, but cannot fabricate a no-effect
        // acknowledgement. Keep unsettled operations and exact service
        // identity even if one process is already a zombie.
        for e in &mut self.entries {
            if let Item::Operation{service,status}|Item::SessionOperation{service,status}= &mut e.item {
                if (e.owner==key || *service==key) && status.phase==OperationPhase::Pending {
                    status.cancellation_requested=true;
                }
            }
        }
        while let Some(id)=self.entries.iter().find(|e|e.owner==key && matches!(e.item,Item::Operation{status,..} if status.terminal())).map(|e|e.id) {
            self.remove_operation(id);
        }
        self.entries.retain(|e|match e.item {
            Item::Operation{..}|Item::SessionEndpoint{..}|Item::SessionEvent{..}
                |Item::SessionOperation{..}=>true,
            Item::ControlGrant{target,..}=>e.owner!=key && target!=key,
            Item::Session{controller,..}=>e.owner!=key && controller!=key,
            _=>e.owner!=key,
        });
    }
}

impl Kernel {
    /// Trusted operator entry; never a guest change of policy.
    pub fn configure_native_events(&mut self,policy:Policy)->Result<(),Error> {
        if self.native_events.is_some() || self.application_run.is_some() {return Err(Error::Busy);}
        self.native_events=Some(Registry::new(policy)?);
        self.native_events_failed=false;
        Ok(())
    }
    fn native_ensure(&mut self)->Result<(),Error> {
        if self.native_events.is_some(){return Ok(());}
        if self.native_events_failed{return Err(Error::Policy);}
        // Attempt selected configuration once. Restricted realms never reach
        // this route. Failure is explicit, not silent fallback or enlargement.
        let result=Policy::selected().map_err(|reason|{eprintln!("{reason}");Error::Policy})
            .and_then(|p|self.configure_native_events(p));
        if let Err(e)=result {
            eprintln!("NE147 reservation refused: {e:?}; policy=ANKA_NATIVE_EVENTS_CONFIG");
            self.native_events_failed=true;
        }
        result
    }
    fn native_live(&self,key:ProcessKey)->bool {
        self.application_run.is_none() && self.validate_message_destination(&key).is_some()
            && !self.is_heap_service_process(key.slot)
            && !self.compiler_admission_contains(key)
    }
    fn native_charge(&mut self,caller:ProcessKey)->Result<(),Error> {
        if !self.native_live(caller){return Err(Error::Denied);}
        self.native_ensure()?;
        let r=self.native_events.as_mut().ok_or(Error::Policy)?;
        let cost=r.policy.attempt_work().ok_or(Error::Policy)?;
        let p=&mut self.processes[caller.slot];
        let owner=p.native_work.checked_add(cost).filter(|x|*x<=r.policy.owner_work).ok_or(Error::Work)?;
        let global=r.work.checked_add(cost).filter(|x|*x<=r.policy.global_work).ok_or(Error::Work)?;
        p.native_work=owner;r.work=global;
        Ok(())
    }
    pub fn native_create(&mut self,owner:ProcessKey,kind:ChannelKind)->Result<u64,Error> {
        self.native_charge(owner)?;
        let r=self.native_events.as_mut().unwrap();
        r.reserve(owner,2,0)?;
        let endpoint=r.insert_reserved(owner,Item::Endpoint{kind,cursor:0,session:None});
        Ok(r.insert_reserved(owner,Item::EventGrant{endpoint,rights:EVENT_RIGHTS}))
    }
    /// Separate trusted admission; knowing a ProcessKey or a lifecycle handle
    /// is not authority to create a process-control capability.
    pub fn native_grant_control(&mut self,holder:ProcessKey,target:ProcessKey,rights:u64)->Result<u64,Error> {
        if !self.native_live(holder)||!self.native_live(target)||rights==0||rights&!CONTROL_RIGHTS!=0{return Err(Error::Denied);}
        self.native_ensure()?;
        self.native_events.as_mut().unwrap().insert(holder,Item::ControlGrant{target,rights})
    }
    pub fn native_delegate(&mut self,caller:ProcessKey,grant:u64,recipient:ProcessKey,rights:u64)->Result<u64,Error> {
        self.native_charge(caller)?;
        if !self.native_live(recipient)||rights==0{return Err(Error::Denied);}
        let r=self.native_events.as_mut().unwrap();
        let e=r.get(grant)?;
        if e.owner!=caller{return Err(Error::Denied);}
        let item=match e.item {
            Item::EventGrant{endpoint,rights:old} if old&DELEGATE!=0 && rights&!old==0 => {
                if !matches!(r.get(endpoint)?.item,Item::Endpoint{..}){return Err(Error::Stale);}
                Item::EventGrant{endpoint,rights}
            }
            Item::ControlGrant{target,rights:old} if old&DELEGATE!=0 && rights&!old==0 =>
                Item::ControlGrant{target,rights},
            _=>return Err(Error::Denied),
        };
        let target=match item {
            Item::ControlGrant{target,..}=>target,
            Item::EventGrant{endpoint,..}=>r.get(endpoint)?.owner,
            _=>return Err(Error::Denied),
        };
        if !self.native_live(target){return Err(Error::Stale);}
        self.native_events.as_mut().unwrap().insert(recipient,item)
    }
    pub fn native_drop_grant(&mut self,caller:ProcessKey,grant:u64)->Result<(),Error> {
        if !self.native_live(caller){return Err(Error::Denied);}
        let r=self.native_events.as_mut().ok_or(Error::Denied)?;
        let e=r.get(grant)?;
        if e.owner!=caller || !matches!(e.item,Item::EventGrant{..}|Item::ControlGrant{..}|Item::CancelGrant{..}) {
            return Err(Error::Denied);
        }
        r.remove(grant);
        self.native_resolve_wait(caller);
        Ok(())
    }
    pub fn native_revoke_grant(&mut self,grant:u64)->Result<(),Error> {
        let r=self.native_events.as_mut().ok_or(Error::Denied)?;
        let e=r.get(grant)?;
        if !matches!(e.item,Item::EventGrant{..}|Item::ControlGrant{..}|Item::CancelGrant{..}){return Err(Error::Denied);}
        r.remove(grant);
        self.native_resolve_wait(e.owner);
        Ok(())
    }
    pub fn native_close(&mut self,caller:ProcessKey,grant:u64)->Result<(),Error> {
        if !self.native_live(caller){return Err(Error::Denied);}
        let r=self.native_events.as_mut().ok_or(Error::Denied)?;
        let (endpoint,e)=r.event_grant(caller,grant,RECEIVE)?;
        if e.owner!=caller{return Err(Error::Denied);}
        r.close_endpoint(endpoint);
        self.native_resolve_wait(caller);
        Ok(())
    }
    pub fn native_post(&mut self,caller:ProcessKey,grant:u64,value:u64)->Result<u64,Error> {
        self.native_charge(caller)?;
        self.native_post_charged(caller,grant,value)
    }
    fn native_post_charged(&mut self,caller:ProcessKey,grant:u64,value:u64)->Result<u64,Error> {
        self.native_post_bound(caller,grant,value,None)
    }
    fn native_post_bound(&mut self,caller:ProcessKey,grant:u64,value:u64,session_cut:Option<u64>)->Result<u64,Error> {
        let (_,e)=self.native_events.as_ref().ok_or(Error::Policy)?.event_grant(caller,grant,POST)?;
        if !self.native_live(e.owner){return Err(Error::Stale);}
        let (owner,_,seq)=self.native_events.as_mut().ok_or(Error::Policy)?.post(caller,grant,value,session_cut)?;
        self.native_resolve_wait(owner);
        Ok(seq)
    }
    pub fn native_peek(&mut self,caller:ProcessKey,grant:u64)->Result<(u64,Option<Occurrence>),Error> {
        self.native_charge(caller)?;
        let r=self.native_events.as_ref().unwrap();
        let (endpoint,e)=r.event_grant(caller,grant,RECEIVE)?;
        if !self.native_live(e.owner){return Err(Error::Stale);}
        self.sm_relay_charge(caller,endpoint)?;
        let r=self.native_events.as_ref().unwrap();
        Ok((r.cursor(endpoint)?,r.head(endpoint).map(|(_,o)|o)))
    }
    pub fn native_take(&mut self,caller:ProcessKey,grant:u64,sequence:u64)->Result<Occurrence,Error> {
        self.native_charge(caller)?;
        let (endpoint,e)=self.native_events.as_ref().unwrap().event_grant(caller,grant,RECEIVE)?;
        if !self.native_live(e.owner){return Err(Error::Stale);}
        self.sm_relay_charge(caller,endpoint)?;
        let r=self.native_events.as_mut().unwrap();
        let (id,o)=r.head(endpoint).ok_or(Error::Empty)?;
        if o.sequence!=sequence{return Err(Error::Stale);}
        r.remove(id);Ok(o)
    }
    pub fn native_control(&mut self,caller:ProcessKey,grant:u64,op:Control)->Result<(),Error> {
        // Reserved control admission: no new allocation and independent of
        // data work/record exhaustion. Force uses existing lifecycle cleanup.
        // Caller still needs a live exact grant.
        if !self.native_live(caller){return Err(Error::Denied);}
        let e=self.native_events.as_ref().ok_or(Error::Denied)?.get(grant)?;
        let Item::ControlGrant{target,rights}=e.item else{return Err(Error::Denied)};
        if e.owner!=caller||rights&op.right()==0||!self.native_live(target){return Err(Error::Denied);}
        match op {
            Control::RequestShutdown=>self.processes[target.slot].native_shutdown=true,
            Control::Pause=>self.processes[target.slot].native_paused=true,
            Control::Resume=>self.processes[target.slot].native_paused=false,
            Control::ForceEnd=>self.finish_process(target.slot,ProcessResult::Forced),
        }
        Ok(())
    }
    pub fn native_shutdown_requested(&self,key:ProcessKey)->Result<bool,Error> {
        if !self.native_live(key){return Err(Error::Denied);}
        Ok(self.processes[key.slot].native_shutdown)
    }
    pub(super) fn native_on_death(&mut self,key:ProcessKey) {
        if let Some(r)=self.session_authority.as_mut(){r.actor_death(key);}
        if let Some(r)=self.native_events.as_mut(){r.death(key);}
        let p=&mut self.processes[key.slot];
        p.native_wait=None;p.native_paused=false;p.native_shutdown=false;
    }
    pub(super) fn native_reap_ready(&self,key:ProcessKey)->bool {
        let Some(r)=self.native_events.as_ref() else{return true};
        // Preserve depth-first orphan reclamation, including descendants
        // whose native service operations still retain custody.
        r.reap_ready(key) && !self.processes.iter().any(|p|p.parent==Some(key)
            && !matches!(p.state,ProcessState::Free|ProcessState::Retired))
    }
    // Only run for NE147-enabled kernels. Orphan descendants with an unsettled
    // native operation remain zombies until authenticated settlement.
    pub(super) fn native_reap_orphans(&mut self) {
        if self.native_events.is_none(){return;}
        loop {
            let mut changed=false;
            for i in 0..self.processes.len() {
                let p=&self.processes[i];
                if p.state==ProcessState::Zombie && p.parent.is_some_and(|k|self.validate_message_destination(&k).is_none())
                    && self.native_reap_ready(ProcessKey{slot:i,generation:p.generation}) {
                    self.reclaim_process(i);
                    changed=true;
                }
            }
            if !changed{break;}
        }
    }
    fn native_wait_install(&mut self,caller:ProcessKey,grant:u64,observed:u64,block:bool)->Result<Option<u64>,Error> {
        self.native_charge(caller)?;
        let context=self.processes[caller.slot].core.native_syscall_identity().ok_or(Error::Denied)?;
        let (endpoint,e)=self.native_events.as_ref().unwrap().event_grant(caller,grant,RECEIVE)?;
        if e.owner!=caller{return Err(Error::Denied);}
        self.sm_relay_charge(caller,endpoint)?;
        let r=self.native_events.as_mut().unwrap();
        let cursor=r.cursor(endpoint)?;
        if observed>cursor{return Err(Error::Stale);}
        if r.head(endpoint).is_some(){return Ok(Some(cursor));}
        if observed!=cursor{return Err(Error::Stale);}
        if !block{return Err(Error::WouldBlock);}
        if !self.processes[caller.slot].is_schedulable(){return Err(Error::Busy);}
        let token=r.insert(caller,Item::Wait{endpoint,grant,observed})?;
        self.processes[caller.slot].native_wait=Some(WaitBinding{token,context});
        Ok(None)
    }
    fn native_resolve_wait(&mut self,key:ProcessKey) {
        if !self.native_live(key){return;}
        let Some(binding)=self.processes[key.slot].native_wait else{return};
        let token=binding.token;
        if self.processes[key.slot].core.native_syscall_identity()!=Some(binding.context) {
            if let Some(r)=self.native_events.as_mut(){r.remove(token);}
            self.processes[key.slot].native_wait=None;
            self.finish_process(key.slot,ProcessResult::ProtectionFault);
            return;
        }
        let result=(||{
            let r=self.native_events.as_ref().ok_or(Error::Closed)?;
            let w=r.get(token).map_err(|_|Error::Closed)?;
            let Item::Wait{endpoint,grant,observed}=w.item else{return Err(Error::Denied)};
            if w.owner!=key{return Err(Error::Denied);}
            let (e,_)=r.event_grant(key,grant,RECEIVE)?;
            if e!=endpoint{return Err(Error::Denied);}
            self.sm_relay_access(key,endpoint)?;
            let cursor=r.cursor(endpoint)?;
            if cursor>observed && r.head(endpoint).is_some(){Ok(Some(cursor))}else{Ok(None)}
        })();
        if matches!(result,Ok(None)){return;}
        if let Some(r)=self.native_events.as_mut(){r.remove(token);}
        self.processes[key.slot].native_wait=None;
        let reply=match result {Ok(Some(seq))=>Reply::ok(seq),Err(e)=>Reply::error(e),Ok(None)=>unreachable!()};
        self.native_reply(key.slot,reply);
    }
}

mod operation;
mod session;
mod syscall;
use syscall::Reply;
#[cfg(test)]
mod tests;
