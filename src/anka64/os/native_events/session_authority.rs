//! SM149 trusted service registry. No protocol, guest syscall or process-control
//! right is defined here. Exact identities are issued by the protected table;
//! all state cuts are serialized by exclusive Kernel access.
use super::{Kernel, ProcessKey, OperationAction, OperationPhase, OperationStatus};
pub use super::Error;
use super::{Item as NativeItem, Registry as NativeRegistry, Occurrence};
use std::mem::size_of;
mod policy;
pub use policy::{Budget, Policy};
mod routing;
mod operations;
mod bridge;
pub mod terminal;

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Id(u64);
#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash)]
pub struct Subject(Id);
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Actor { subject:Subject, process:ProcessKey }
impl Actor {
    pub fn subject(self)->Subject{self.subject}
    pub fn process(self)->ProcessKey{self.process}
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Route { pub session:Id,pub member:Id,pub lane:Id,pub epoch:u64,pub transport:Id,pub actor:Actor }
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Scope { Whole(Id), Member(Id,Id), Route(Route) }
impl Scope {
    fn session(self)->Id {match self{Self::Whole(s)|Self::Member(s,_)=>s,Self::Route(r)=>r.session}}
    fn allowed(self)->u64 {
        let common=DELEGATE|REVOKE|COLLECT;
        common|match self{Self::Whole(_)=>ADMIT|REMOVE|CLOSE,Self::Member(..)=>ATTACH|BIND|RECEIVE,Self::Route(_)=>DETACH|EMIT}
    }
}
pub const ADMIT:u64=1;
pub const REMOVE:u64=2;
pub const ATTACH:u64=4;
pub const DETACH:u64=8;
pub const CLOSE:u64=16;
pub const BIND:u64=32;
pub const EMIT:u64=64;
pub const RECEIVE:u64=128;
pub const DELEGATE:u64=256;
pub const REVOKE:u64=512;
pub const COLLECT:u64=1024;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Delivery { CurrentOnly, RetainOriginal }
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ReceiptPhase { Queued, Delivered, Discarded }
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum TransportLoss { ReceiveEof, WholeLink }
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum TransportPhase { Ready, InUse, Retired }
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Extent { Session, Route(Route) }
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Receipt {
    pub id:Id, pub origin:Route, pub binding:Id, pub sequence:u64, pub payload:u64,
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
struct Binding {
    source:Id,target:Id,receiver:Actor,endpoint:u64,kind:u64,policy:Delivery,
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
struct Grant { holder:Actor,scope:Scope,rights:u64,parent:Option<Id>,depth:usize,revoked:bool }
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
struct Operation { member:Id,requester:Actor,service:Actor,extent:Extent,native:u64 }
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum Item {
    Session { closed:bool,control:Id,work:u64,control_work:u64 },
    CloseReserve { used:bool },
    Member { subject:Subject,active:bool },
    Grant(Grant),
    Transport { member:Id,actor:Actor,phase:TransportPhase },
    Lane { route:Route,attached:bool },
    Binding(Binding),
    Receipt { receipt:Receipt,phase:ReceiptPhase,native:u64 },
    Operation(Operation),
    Cancel { operation:Id,holder:Actor },
    Result { operation:Id,holder:Actor },
    // Guard a trusted projection into an ordinary receive-only native endpoint.
    // A scalar native grant cannot bypass the exact current SM receive cut.
    Relay { endpoint:u64,route:Route,target:Id,receiver:Actor,grant:Id,bindings:[Id;3],extra_bytes:usize },
}
impl Item {
    fn control(self)->bool{matches!(self,Self::CloseReserve{..})}
    fn native_charge(self)->bool{matches!(self,Self::Binding(_)|Self::Receipt{..}|Self::Operation(_))}
    fn weight(self)->Result<(usize,usize),Error>{
        let extra=if self.native_charge(){size_of::<super::Entry>()}else{0};
        let extra=extra.checked_add(match self{Self::Relay{extra_bytes,..}=>extra_bytes,_=>0}).ok_or(Error::Capacity)?;
        Ok((if self.native_charge(){2}else{1},size_of::<Entry>().checked_add(extra).ok_or(Error::Capacity)?))
    }
    // Successful future cleanup cuts are prepaid at allocation. A sealed
    // operation can commit, publish and collect; a route can detach and retire.
    fn cleanup_cuts(self)->u64 {match self {
        Self::Operation(_)=>3,
        Self::Session{..}|Self::Grant(_)|Self::Transport{..}|Self::Lane{..}|Self::Receipt{..}|Self::Relay{..}=>2,
        _=>1,
    }}
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
struct Entry { id:Id, session:Id, owner:Subject, item:Item }
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
struct Account { subject:Subject,work:u64,control_work:u64 }
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub struct Usage {pub records:usize,pub bytes:usize,pub work:u64}
impl Usage {
    fn add(&mut self,r:usize,b:usize)->Result<(),Error>{
        self.records=self.records.checked_add(r).ok_or(Error::Capacity)?;
        self.bytes=self.bytes.checked_add(b).ok_or(Error::Capacity)?;Ok(())
    }
    fn fits(self,r:usize,b:usize,cap:Budget)->bool{
        self.records.checked_add(r).is_some_and(|x|x<=cap.records)
            &&self.bytes.checked_add(b).is_some_and(|x|x<=cap.bytes)
    }
}
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct UsagePair {pub data:Usage,pub control:Usage}
/// One fixed, fallibly preallocated arena; monotone IDs never recycle, even
/// when a physical slot is reclaimed. Subject accounts are retained for the
/// life of this registry (otherwise reconnect could reset cumulative work).
pub(in crate::anka64::os) struct Registry {
    policy:Policy, entries:Vec<Entry>, accounts:Vec<Account>, actors:Vec<Actor>,
    next:Option<u64>, work:u64, control_work:u64, cost:u64,
}
impl Registry {
    fn new(policy:Policy,native_records:usize)->Result<Self,Error>{
        policy.validate()?;
        let cost=policy.attempt_work(native_records).ok_or(Error::Policy)?;
        if cost>policy.owner.work||cost>policy.session.work
            // Creation precharges session (2), root grant (2) and close token (1).
            ||cost.checked_mul(5).is_none_or(|n|n>policy.global_control.work||n>policy.owner_control.work||n>policy.session_control.work) {
            return Err(Error::Policy);
        }
        let mut entries=Vec::new();let mut accounts=Vec::new();let mut actors=Vec::new();
        entries.try_reserve_exact(policy.slots().ok_or(Error::Policy)?).map_err(|_|Error::Capacity)?;
        accounts.try_reserve_exact(policy.subjects).map_err(|_|Error::Capacity)?;
        actors.try_reserve_exact(policy.actors).map_err(|_|Error::Capacity)?;
        if policy.arena_size(entries.capacity(),accounts.capacity(),actors.capacity()).is_none_or(|n|n>policy.arena_bytes){return Err(Error::Capacity);}
        Ok(Self{policy,entries,accounts,actors,next:Some(1),work:0,control_work:0,cost})
    }
    fn id(&self,offset:usize)->Result<Id,Error>{
        Ok(Id(self.next.and_then(|n|n.checked_add(u64::try_from(offset).ok()?)).ok_or(Error::Exhausted)?))
    }
    fn consume_id(&mut self)->Id{
        let id=self.next.expect("SM149 identity preflight");self.next=id.checked_add(1);Id(id)
    }
    fn get(&self,id:Id)->Result<Entry,Error>{self.entries.iter().find(|e|e.id==id).copied().ok_or(Error::Stale)}
    fn item(&self,id:Id)->Result<Item,Error>{Ok(self.get(id)?.item)}
    fn put(&mut self,id:Id,item:Item){self.entries.iter_mut().find(|e|e.id==id).expect("validated SM149 record").item=item;}
    fn erase(&mut self,id:Id){let i=self.entries.iter().position(|e|e.id==id).expect("validated exact SM149 retirement");self.entries.swap_remove(i);}
    fn account(&self,subject:Subject)->Result<&Account,Error>{self.accounts.iter().find(|a|a.subject==subject).ok_or(Error::Denied)}
    fn account_mut(&mut self,subject:Subject)->&mut Account{self.accounts.iter_mut().find(|a|a.subject==subject).expect("authenticated SM149 subject")}
    fn actor(&self,actor:Actor)->Result<(),Error>{if self.actors.contains(&actor){Ok(())}else{Err(Error::Denied)}}
    fn session(&self,id:Id)->Result<(bool,Id,u64,u64),Error>{
        match self.item(id)?{Item::Session{closed,control,work,control_work}=>Ok((closed,control,work,control_work)),_=>Err(Error::Denied)}
    }
    fn open(&self,id:Id)->Result<(),Error>{if self.session(id)?.0{Err(Error::Closed)}else{Ok(())}}
    fn member(&self,s:Id,m:Id)->Result<(Subject,bool),Error>{
        let e=self.get(m)?;
        match e.item{Item::Member{subject,active} if e.session==s=>Ok((subject,active)),_=>Err(Error::Denied)}
    }
    fn active(&self,s:Id,m:Id)->Result<Subject,Error>{
        self.open(s)?;let (subject,active)=self.member(s,m)?;
        if active{Ok(subject)}else{Err(Error::Closed)}
    }
    fn participant(&self,s:Id,m:Id,a:Actor)->Result<(),Error>{
        self.actor(a)?;
        if self.active(s,m)?!=a.subject{return Err(Error::Denied);}Ok(())
    }
    fn lane(&self,id:Id)->Result<(Route,bool),Error>{
        match self.item(id)?{Item::Lane{route,attached}=>Ok((route,attached)),_=>Err(Error::Denied)}
    }
    fn live_route(&self,route:Route)->Result<(),Error>{
        self.participant(route.session,route.member,route.actor)?;
        if self.lane(route.lane)?!=(route,true){return Err(Error::Stale);}
        let e=self.get(route.transport)?;
        if e.session!=route.session||e.item!=(Item::Transport{member:route.member,actor:route.actor,phase:TransportPhase::InUse}){return Err(Error::Stale);}Ok(())
    }
    fn scope_current(&self,scope:Scope)->Result<(),Error>{
        self.session(scope.session())?;
        match scope{
            Scope::Whole(_)=>Ok(()),
            Scope::Member(s,m)=>{self.member(s,m)?;Ok(())},
            Scope::Route(r)=>if self.lane(r.lane)?.0==r{Ok(())}else{Err(Error::Stale)},
        }
    }
    fn grant(&self,id:Id)->Result<Grant,Error>{
        match self.item(id)?{Item::Grant(g)=>Ok(g),_=>Err(Error::Denied)}
    }
    fn auth(&self,actor:Actor,id:Id,scope:Scope,right:u64)->Result<Grant,Error>{
        self.actor(actor)?;self.scope_current(scope)?;
        let g=self.grant(id)?;
        if g.holder!=actor||g.scope!=scope||g.revoked||right==0||g.rights&right!=right||g.rights&!scope.allowed()!=0{return Err(Error::Denied);}
        let mut current=g;let mut identity=id;
        for _ in 0..=self.policy.max_lineage {
            if current.revoked||current.scope!=scope{return Err(Error::Denied);}
            match current.parent{
                None if current.depth==0=>return Ok(g),
                Some(parent) if parent.0<identity.0=>{
                    let ancestor=self.grant(parent)?;
                    if current.rights&!ancestor.rights!=0||ancestor.depth.checked_add(1)!=Some(current.depth){return Err(Error::Denied);}
                    current=ancestor;identity=parent;
                },
                _=>return Err(Error::Denied),
            }
        }
        Err(Error::Denied)
    }
    fn associated(&self,actor:Actor,session:Id,proof:Option<Id>)->bool{
        if self.entries.iter().any(|e|e.session==session&&matches!(e.item,Item::Member{subject,active:true} if subject==actor.subject)){return true;}
        let Some(id)=proof else{return false};
        let Ok(e)=self.get(id) else{return false};
        if e.session!=session{return false;}
        match e.item{
            Item::Grant(g)=>self.auth(actor,id,g.scope,g.rights).is_ok(),
            Item::Cancel{holder,..}|Item::Result{holder,..}=>holder==actor,
            _=>false,
        }
    }
    fn charge_global(&mut self)->Result<(),Error>{
        self.work=self.work.checked_add(self.cost).filter(|x|*x<=self.policy.global.work).ok_or(Error::Work)?;Ok(())
    }
    fn charge(&mut self,owner:Subject,session:Option<Id>)->Result<(),Error>{
        let cost=self.cost;
        let ow=self.account(owner)?.work.checked_add(cost).filter(|x|*x<=self.policy.owner.work).ok_or(Error::Work)?;
        let gw=self.work.checked_add(cost).filter(|x|*x<=self.policy.global.work).ok_or(Error::Work)?;
        let session_cut=if let Some(s)=session{
            let (closed,control,work,control_work)=self.session(s)?;
            let work=work.checked_add(cost).filter(|x|*x<=self.policy.session.work).ok_or(Error::Work)?;
            Some((s,Item::Session{closed,control,work,control_work}))
        }else{None};
        self.work=gw;self.account_mut(owner).work=ow;
        if let Some((s,item))=session_cut{self.put(s,item);}
        Ok(())
    }
    fn attempt(&mut self,actor:Actor,session:Id,trusted:bool,proof:Option<Id>)->Result<(),Error>{
        self.actor(actor)?;
        if self.session(session).is_err()||(!trusted&&!self.associated(actor,session,proof)){
            // Unknown scope or unrelated caller cannot exhaust someone else's
            // session account. Charge authenticated caller/global only.
            self.charge(actor.subject,None)?;return Err(Error::Denied);
        }
        self.charge(actor.subject,Some(session))
    }
    fn usage(&self,owner:Option<Subject>,session:Option<Id>)->Result<UsagePair,Error>{
        let mut data=Usage::default();let mut control=Usage::default();
        for e in &self.entries{
            if owner.is_some_and(|o|o!=e.owner)||session.is_some_and(|s|s!=e.session){continue;}
            let (r,b)=e.item.weight()?;
            if e.item.control(){control.add(r,b)?;}else{data.add(r,b)?;}
        }
        if session.is_none(){
            let accounts=self.accounts.iter().filter(|a|owner.is_none_or(|o|a.subject==o)).count();
            let actors=self.actors.iter().filter(|a|owner.is_none_or(|o|a.subject==o)).count();
            // Account/actor metadata has independent record ceilings, but is
            // included in the ordinary byte budget as well as physical arena.
            data.add(0,accounts.checked_mul(size_of::<Account>()).and_then(|n|n.checked_add(actors.checked_mul(size_of::<Actor>())?)).ok_or(Error::Capacity)?)?;
            if let Some(o)=owner{let a=self.account(o)?;data.work=a.work;control.work=a.control_work;}
            else{data.work=self.work;control.work=self.control_work;}
        }else if let Some(s)=session{
            if let Ok((_,_,w,c))=self.session(s){data.work=w;control.work=c;}
        }
        Ok(UsagePair{data,control})
    }
    /// Check all three resource scopes before any native or SM publication.
    /// Returned prepaid control work is committed only after all reservations.
    fn reserve(&self,session:Id,owner:Subject,items:&[Item])->Result<u64,Error>{
        let mut data=Usage::default();let mut control=Usage::default();let mut cuts=0u64;
        for item in items{
            let (r,b)=item.weight()?;
            if item.control(){control.add(r,b)?;}else{data.add(r,b)?;}
            cuts=cuts.checked_add(item.cleanup_cuts()).ok_or(Error::Work)?;
        }
        let work=self.cost.checked_mul(cuts).ok_or(Error::Work)?;
        for (u,d,c) in [
            (self.usage(None,None)?,self.policy.global,self.policy.global_control),
            (self.usage(Some(owner),None)?,self.policy.owner,self.policy.owner_control),
            (self.usage(None,Some(session))?,self.policy.session,self.policy.session_control),
        ]{
            if !u.data.fits(data.records,data.bytes,d)||!u.control.fits(control.records,control.bytes,c){return Err(Error::Capacity);}
            if u.control.work.checked_add(work).is_none_or(|n|n>c.work){return Err(Error::Work);}
        }
        if self.entries.len().checked_add(items.len()).is_none_or(|n|n>self.entries.capacity()){return Err(Error::Capacity);}
        if !items.is_empty(){self.id(items.len()-1)?;}
        Ok(work)
    }
    fn publish(&mut self,session:Id,owner:Subject,items:&[Item],control_work:u64){
        for item in items{
            let id=self.consume_id();self.entries.push(Entry{id,session,owner,item:*item});
        }
        self.control_work=self.control_work.checked_add(control_work).expect("SM149 control reserve");
        let a=self.account_mut(owner);a.control_work=a.control_work.checked_add(control_work).expect("SM149 owner control reserve");
        let (closed,control,work,old)=self.session(session).expect("SM149 session reserve");
        self.put(session,Item::Session{closed,control,work,control_work:old.checked_add(control_work).expect("SM149 session control reserve")});
    }
    fn insert(&mut self,s:Id,owner:Subject,item:Item)->Result<Id,Error>{
        let id=self.id(0)?;let w=self.reserve(s,owner,&[item])?;self.publish(s,owner,&[item],w);Ok(id)
    }
    fn new_subject(&mut self)->Result<Subject,Error>{
        self.charge_global()?;
        if self.accounts.len()>=self.policy.subjects||!self.usage(None,None)?.data.fits(0,size_of::<Account>(),self.policy.global){return Err(Error::Capacity);}
        self.id(0)?;let subject=Subject(self.consume_id());
        self.accounts.push(Account{subject,work:0,control_work:0});Ok(subject)
    }
    fn register_actor(&mut self,subject:Subject,process:ProcessKey)->Result<Actor,Error>{
        self.charge(subject,None)?;
        if self.actors.iter().any(|a|a.process==process){return Err(Error::Busy);}
        if self.actors.len()>=self.policy.actors||self.actors.iter().filter(|a|a.subject==subject).count()>=self.policy.actors_per_subject
            ||!self.usage(None,None)?.data.fits(0,size_of::<Actor>(),self.policy.global)
            ||!self.usage(Some(subject),None)?.data.fits(0,size_of::<Actor>(),self.policy.owner){return Err(Error::Capacity);}
        let gw=self.control_work.checked_add(self.cost).filter(|n|*n<=self.policy.global_control.work).ok_or(Error::Work)?;
        let ow=self.account(subject)?.control_work.checked_add(self.cost).filter(|n|*n<=self.policy.owner_control.work).ok_or(Error::Work)?;
        self.control_work=gw;self.account_mut(subject).control_work=ow;
        let actor=Actor{subject,process};self.actors.push(actor);Ok(actor)
    }
    /// Death invalidates actual actor identity and grants; a pending operation
    /// remains in native custody, and an accepted historical receipt retains
    /// its origin. No session or stable membership is implicitly closed.
    pub(super) fn actor_death(&mut self,key:ProcessKey){
        if !self.actors.iter().any(|a|a.process==key){return;}
        self.actors.retain(|a|a.process!=key);
        for e in &mut self.entries{
            match &mut e.item{
                Item::Grant(g) if g.holder.process==key=>g.revoked=true,
                Item::Lane{route,attached} if route.actor.process==key=>*attached=false,
                Item::Transport{actor,phase,..} if actor.process==key=>*phase=TransportPhase::Retired,
                _=>{},
            }
        }
    }
}
impl Kernel {
    /// Opt-in trusted configuration, not a guest admission. Existing compiler
    /// and NE147-only executions never allocate this arena.
    pub fn configure_session_authority(&mut self,policy:Policy)->Result<(),Error>{
        if self.session_authority.is_some()||self.application_run.is_some(){return Err(Error::Busy);}
        // Construct both arenas off to the side if NE147 has not been enabled.
        // Failure does not install a partial SM configuration.
        if let Some(native)=self.native_events.as_ref(){
            let r=Registry::new(policy,native.policy.reserved_records().ok_or(Error::Policy)?)?;
            self.session_authority=Some(r);
        }else{
            if self.native_events_failed{return Err(Error::Policy);}
            let p=super::Policy::selected().map_err(|_|Error::Policy)?;
            let r=Registry::new(policy,p.reserved_records().ok_or(Error::Policy)?)?;
            let native=NativeRegistry::new(p)?;
            self.native_events=Some(native);self.session_authority=Some(r);
        }
        Ok(())
    }
    pub fn enable_session_authority(&mut self)->Result<(),Error>{
        let p=Policy::selected().map_err(|reason|{eprintln!("{reason}");Error::Policy})?;
        self.configure_session_authority(p)
    }
    fn sm_registry(&self)->Result<&Registry,Error>{self.session_authority.as_ref().ok_or(Error::Policy)}
    fn sm_registry_mut(&mut self)->Result<&mut Registry,Error>{self.session_authority.as_mut().ok_or(Error::Policy)}
    fn sm_parts(&mut self)->Result<(&mut Registry,&mut NativeRegistry),Error>{
        Ok((self.session_authority.as_mut().ok_or(Error::Policy)?,self.native_events.as_mut().ok_or(Error::Policy)?))
    }
    fn sm_live(&self,actor:Actor)->Result<(),Error>{
        if !self.native_live(actor.process){return Err(Error::Denied);}
        self.sm_registry()?.actor(actor)
    }
    fn sm_attempt(&mut self,actor:Actor,s:Id,trusted:bool,proof:Option<Id>)->Result<(),Error>{
        self.sm_live(actor)?;self.sm_registry_mut()?.attempt(actor,s,trusted,proof)
    }
    // Provisioning calls are trusted-host only. Actor is minted after exact
    // process validation and authenticated subject selection by the adapter.
    pub fn sm_new_subject(&mut self)->Result<Subject,Error>{
        if self.application_run.is_some(){return Err(Error::Denied);}
        self.sm_registry_mut()?.new_subject()
    }
    pub fn sm_register_actor(&mut self,subject:Subject,process:ProcessKey)->Result<Actor,Error>{
        if !self.native_live(process){return Err(Error::Denied);}
        self.sm_registry_mut()?.register_actor(subject,process)
    }
    pub fn sm_global_usage(&self)->Result<UsagePair,Error>{self.sm_registry()?.usage(None,None)}
    pub fn sm_owner_usage(&self,owner:Subject)->Result<UsagePair,Error>{self.sm_registry()?.usage(Some(owner),None)}
    pub fn sm_session_usage(&self,s:Id)->Result<UsagePair,Error>{
        self.sm_registry()?.session(s)?;self.sm_registry()?.usage(None,Some(s))
    }
    pub fn sm_create_session(&mut self,admin:Actor,rights:u64)->Result<(Id,Id),Error>{
        self.sm_live(admin)?;let r=self.sm_registry_mut()?;
        r.charge(admin.subject,None)?;
        let s=r.id(0)?;let root=r.id(1)?;let control=r.id(2)?;let scope=Scope::Whole(s);
        if rights==0||rights&!scope.allowed()!=0{return Err(Error::Denied);}
        let items=[Item::Session{closed:false,control,work:r.cost,control_work:0},
            Item::Grant(Grant{holder:admin,scope,rights,parent:None,depth:0,revoked:false}),
            Item::CloseReserve{used:false}];
        let w=r.reserve(s,admin.subject,&items)?;r.publish(s,admin.subject,&items,w);Ok((s,root))
    }
    /// Independent trusted provisioning of an exact recipient/scope/right set;
    /// membership and a session grant cannot issue a root in a different scope.
    pub fn sm_issue_root(&mut self,payer:Actor,holder:Actor,scope:Scope,rights:u64)->Result<Id,Error>{
        self.sm_attempt(payer,scope.session(),true,None)?;self.sm_live(holder)?;
        let r=self.sm_registry_mut()?;r.scope_current(scope)?;
        if rights==0||rights&!scope.allowed()!=0{return Err(Error::Denied);}
        r.insert(scope.session(),payer.subject,Item::Grant(Grant{holder,scope,rights,parent:None,depth:0,revoked:false}))
    }
    pub fn sm_delegate(&mut self,caller:Actor,s:Id,parent:Id,holder:Actor,rights:u64)->Result<Id,Error>{
        self.sm_attempt(caller,s,false,Some(parent))?;self.sm_live(holder)?;
        let r=self.sm_registry_mut()?;let g=r.grant(parent)?;
        if g.scope.session()!=s{return Err(Error::Denied);}
        r.auth(caller,parent,g.scope,DELEGATE)?;
        let depth=g.depth.checked_add(1).ok_or(Error::Exhausted)?;
        if depth>r.policy.max_lineage{return Err(Error::Capacity);}
        if rights==0||rights&!g.rights!=0{return Err(Error::Denied);}
        r.insert(s,caller.subject,Item::Grant(Grant{holder,scope:g.scope,rights,parent:Some(parent),depth,revoked:false}))
    }
    pub fn sm_revoke(&mut self,caller:Actor,s:Id,admin:Id,target:Id)->Result<(),Error>{
        self.sm_live(caller)?;let r=self.sm_registry_mut()?;
        let mut g=r.grant(target)?;
        if g.scope.session()!=s{return Err(Error::Denied);}
        r.auth(caller,admin,g.scope,REVOKE)?;
        if g.revoked{return Err(Error::Stale);}
        // Revocation uses prepaid retirement capacity; it cannot restore a
        // descendant, and does not change NE147 grants.
        g.revoked=true;r.put(target,Item::Grant(g));Ok(())
    }
    pub fn sm_admit_member(&mut self,caller:Actor,s:Id,admin:Id,subject:Subject)->Result<Id,Error>{
        self.sm_attempt(caller,s,false,Some(admin))?;let r=self.sm_registry_mut()?;
        r.open(s)?;r.auth(caller,admin,Scope::Whole(s),ADMIT)?;r.account(subject)?;
        r.insert(s,caller.subject,Item::Member{subject,active:true})
    }
    pub fn sm_remove_member(&mut self,caller:Actor,s:Id,admin:Id,m:Id)->Result<(),Error>{
        self.sm_live(caller)?;let r=self.sm_registry_mut()?;
        r.auth(caller,admin,Scope::Whole(s),REMOVE)?;let subject=r.active(s,m)?;
        r.put(m,Item::Member{subject,active:false});Ok(())
    }
    pub fn sm_close_session(&mut self,caller:Actor,s:Id,admin:Id)->Result<(),Error>{
        self.sm_live(caller)?;let r=self.sm_registry_mut()?;
        r.auth(caller,admin,Scope::Whole(s),CLOSE)?;
        let (closed,control,work,control_work)=r.session(s)?;
        if closed||r.get(control)?.session!=s||r.item(control)?!=(Item::CloseReserve{used:false}){return Err(Error::Stale);}
        r.put(control,Item::CloseReserve{used:true});
        r.put(s,Item::Session{closed:true,control,work,control_work});
        // No process control, native close or cancellation implied here.
        Ok(())
    }
    pub fn sm_session_closed(&self,caller:Actor,s:Id,grant:Id)->Result<bool,Error>{
        self.sm_live(caller)?;let r=self.sm_registry()?;
        r.auth(caller,grant,Scope::Whole(s),COLLECT)?;Ok(r.session(s)?.0)
    }
    /// Trusted retirement cut for an inactive grant with no descendant record.
    /// Stale scopes can be reaped without resurrecting an old collector grant.
    pub fn sm_reclaim_grant(&mut self,target:Id)->Result<(),Error>{
        let r=self.sm_registry_mut()?;let g=r.grant(target)?;
        if !g.revoked&&r.scope_current(g.scope).is_ok()&&!r.session(g.scope.session())?.0{return Err(Error::Busy);}
        if r.entries.iter().any(|e|matches!(e.item,Item::Grant(x) if x.parent==Some(target))){return Err(Error::Busy);}
        r.erase(target);Ok(())
    }
    /// Actual service quiescence is the trusted caller's responsibility. The
    /// checked registry forbids retained children; no anonymous storage refund.
    pub fn sm_collect_session(&mut self,caller:Actor,s:Id,grant:Id)->Result<(),Error>{
        self.sm_live(caller)?;let r=self.sm_registry_mut()?;
        r.auth(caller,grant,Scope::Whole(s),COLLECT)?;
        let (closed,control,_,_)=r.session(s)?;
        if !closed||r.item(control)?!=(Item::CloseReserve{used:true}){return Err(Error::Busy);}
        if r.entries.iter().any(|e|e.session==s&&e.id!=s&&e.id!=control&&!matches!(e.item,Item::Grant(g) if g.scope==Scope::Whole(s))){return Err(Error::Busy);}
        // Whole-scope grants and the consumed reserve die with this exact
        // session. Physical arena capacity remains reserved; logical charge
        // is reclaimed once, cumulative owner/global work is never refunded.
        r.entries.retain(|e|e.session!=s);Ok(())
    }
}
#[cfg(test)]
mod tests;


impl Kernel {
    // Generic exact-authority guard for a receive-only projection, not a
    // terminal or signal decision. Ordinary endpoints do not inspect SM.
    fn sm_relay_identity(&self,endpoint:u64)->Result<Option<(Id,Route,Id,Actor,Id)>,Error>{
        let e=self.native_events.as_ref().ok_or(Error::Policy)?.get(endpoint)?;
        let NativeItem::ProjectedEndpoint{relay,..}=e.item else{return Ok(None)};
        let id=Id(relay);
        match self.sm_registry()?.item(id)?{
            Item::Relay{endpoint:x,route,target,receiver,grant,..} if x==endpoint=>Ok(Some((id,route,target,receiver,grant))),
            _=>Err(Error::Denied),
        }
    }
    pub(in crate::anka64::os::native_events) fn sm_relay_access(&self,caller:ProcessKey,endpoint:u64)->Result<(),Error>{
        let Some((_,route,target,receiver,grant))=self.sm_relay_identity(endpoint)? else{return Ok(())};
        if receiver.process!=caller || !self.native_live(route.actor.process){return Err(Error::Denied);}
        let r=self.sm_registry()?;
        r.live_route(route)?;
        r.participant(route.session,target,receiver)?;
        r.auth(receiver,grant,Scope::Member(route.session,target),RECEIVE)?;
        Ok(())
    }
    pub(in crate::anka64::os::native_events) fn sm_relay_charge(&mut self,caller:ProcessKey,endpoint:u64)->Result<(),Error>{
        if let Some((_,route,_,receiver,grant))=self.sm_relay_identity(endpoint)?{
            if receiver.process!=caller{return Err(Error::Denied);}
            self.sm_attempt(receiver,route.session,false,Some(grant))?;
            self.sm_relay_access(caller,endpoint)?;
        }
        Ok(())
    }
}
