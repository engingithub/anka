//! SA148 trusted terminal service reference adapter. The kernel only knows
//! native scalar endpoints, grants, waits and SM authority. Terminal meanings,
//! read policy and cause tracking live in this opt-in hosting service object.
//! No new syscall, direct guest access to sealed receipts, or handler upcall.
use super::*;
use super::super::{ChannelKind, RECEIVE as NATIVE_RECEIVE, POST as NATIVE_POST};
use super::super::Entry as NativeEntry;

// Bind-time opaque SM kinds chosen by this service (not kernel event numbers).
pub const GEOMETRY:u64=1;
pub const ATTENTION:u64=2;
pub const INPUT_BYTE:u64=3;
// Service result representation: high 32 bits classification, low 32 value.
// One byte read or a service-defined 32-bit failure; no host errno alias.
pub const READ_VALUE:u64=1;
pub const READ_INTERRUPTED:u64=2;
pub const READ_CANCELLED:u64=3;
pub const READ_FAILED:u64=4;
/// An exact interrupt request lost to a commit/failure: preserve ordinary attention.
pub const READ_ATTENTION:u64=1<<31;
pub const LINK_LOST:u32=1;

#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct GuestBinding {
    pub epoch:u64, pub source_slot:u64, pub source_generation:u64,
    pub geometry:u64, pub attention:u64, pub wake:u64, pub request:u64, pub result:u64,
}
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
pub struct ReadTicket { route:Route, operation:Id, request:u64 }
#[derive(Clone,Copy,Debug)]
struct Read {
    ticket:ReadTicket, cancel:Id, result:Id, armed:bool, cause:bool,
    outcome_credit:u64, wake_credit:u64,
}
#[derive(Clone,Copy)]
struct Ports { geometry:u64,attention:u64,wake:u64,request:u64,result:u64,request_receive:u64 }
#[derive(Clone,Copy)]
struct Post { endpoint:u64, owner:ProcessKey, item:NativeItem, occurrence:Occurrence, replace:Option<u64> }
impl Post {
    fn new(n:&NativeRegistry,endpoint:u64,receiver:ProcessKey,source:ProcessKey,value:u64)->Result<Self,Error>{
        let entry=n.get(endpoint)?;
        if entry.owner!=receiver{return Err(Error::Denied);}
        let (kind,cursor)=match entry.item{
            NativeItem::Endpoint{kind,cursor,session:None}|NativeItem::ProjectedEndpoint{kind,cursor,..}=>(kind,cursor),
            _=>return Err(Error::Denied),
        };
        let sequence=cursor.checked_add(1).ok_or(Error::Exhausted)?;
        let occurrence=Occurrence{sequence,source,value};
        let replace=if kind==ChannelKind::Latest{n.head(endpoint).map(|(id,_)|id)}else{None};
        if replace.is_none(){
            let count=n.entries.iter().filter(|e|matches!(e.item,NativeItem::Event{endpoint:x,..} if x==endpoint)).count()
                .checked_add(1).ok_or(Error::Capacity)?;
            if count>n.policy.channel_records||count.checked_mul(size_of::<NativeEntry>()).is_none_or(|x|x>n.policy.channel_bytes){return Err(Error::Capacity);}
        }
        let item=match entry.item {
            NativeItem::ProjectedEndpoint{relay,..}=>NativeItem::ProjectedEndpoint{kind,cursor:sequence,relay},
            _=>NativeItem::Endpoint{kind,cursor:sequence,session:None},
        };
        Ok(Self{endpoint,owner:receiver,item,occurrence,replace})
    }
    fn slots(self)->usize{if self.replace.is_none(){1}else{0}}
    // Caller has preflighted all slots/IDs, or owns the named preallocated
    // completion credit. Publication cannot allocate after an irreversible read.
    fn publish(self,n:&mut NativeRegistry,credit:Option<u64>){
        let event=NativeItem::Event{endpoint:self.endpoint,occurrence:self.occurrence};
        if let Some(id)=self.replace{
            n.get_mut(id).expect("preflighted latest state").item=event;
            if let Some(c)=credit{n.remove(c);}
        }else if let Some(c)=credit{
            n.get_mut(c).expect("prepaid completion credit").item=event;
        }else{n.insert_reserved(self.owner,event);}
        n.get_mut(self.endpoint).expect("preflighted endpoint").item=self.item;
    }
}

/// One synchronous read lane per explicitly provisioned terminal attachment.
/// This is protocol shape, not a global concurrency quota. Additional lanes
/// require additional exact SM/native reservations. Not Clone or Copy; the
/// hosting service owns this record until explicit retirement.
pub struct TerminalAdapter {
    route:Route, source_grant:Id, receiver:Actor, target:Id, receive_grant:Id,
    bindings:[Id;3], relays:[Id;2], ports:Ports, guest:GuestBinding,
    read:Option<Read>, invalidated:bool, shutdown_seen:bool,
}
impl TerminalAdapter {
    pub fn admit(k:&mut Kernel,route:Route,source_grant:Id,receiver:Actor,target:Id,
                 receive_grant:Id,bindings:[Id;3])->Result<Self,Error>{
        let source=route.actor;
        if source.process==receiver.process{return Err(Error::Denied);}
        k.sm_attempt(source,route.session,false,Some(source_grant))?;
        k.sm_attempt(receiver,route.session,false,Some(receive_grant))?;
        k.native_charge(source.process)?;k.native_charge(receiver.process)?;
        let (r,n)=k.sm_parts()?;
        r.live_route(route)?;r.auth(source,source_grant,Scope::Route(route),EMIT)?;
        r.participant(route.session,target,receiver)?;
        r.auth(receiver,receive_grant,Scope::Member(route.session,target),RECEIVE)?;
        for (binding,kind) in bindings.into_iter().zip([GEOMETRY,ATTENTION,INPUT_BYTE]){
            let b=r.binding(route.session,binding)?;
            r.binding_live(route.session,b)?;
            if b.source!=route.member||b.target!=target||b.receiver!=receiver||b.kind!=kind||b.policy!=Delivery::CurrentOnly{return Err(Error::Denied);}
        }
        // Exactly one live projection of this receiver/route. New attachment
        // is explicitly provisioned, never inherits old receive credentials.
        if r.entries.iter().any(|e|matches!(e.item,Item::Relay{route:x,receiver:a,..} if x==route&&a==receiver)){return Err(Error::Busy);}
        // Four app endpoints with receive-only grants, plus one app POST;
        // one service request endpoint with receive-only grant. Preflight both
        // owners and their combined global/identity usage before publication.
        n.reserve(receiver.process,9,0)?;n.reserve(source.process,2,0)?;
        if n.count(None,false).checked_add(11).is_none_or(|x|x>n.policy.records)
            || n.entries.len().checked_add(11).is_none_or(|x|x>n.entries.capacity()){return Err(Error::Capacity);}
        let base=n.next.ok_or(Error::Exhausted)?;
        base.checked_add(10).ok_or(Error::Exhausted)?;
        let g=r.id(0)?;let a=r.id(1)?;
        let mk=|endpoint,extra_bytes|Item::Relay{endpoint,route,target,receiver,grant:receive_grant,bindings,extra_bytes};
        let items=[mk(base,size_of::<Self>()),mk(base+2,0)];
        let work=r.reserve(route.session,receiver.subject,&items)?;
        let mut receive=|kind,projection:Option<Id>|{
            let item=match projection{Some(id)=>NativeItem::ProjectedEndpoint{kind,cursor:0,relay:id.0},None=>NativeItem::Endpoint{kind,cursor:0,session:None}};
            let e=n.insert_reserved(receiver.process,item);
            let grant=n.insert_reserved(receiver.process,NativeItem::EventGrant{endpoint:e,rights:NATIVE_RECEIVE});
            (e,grant)
        };
        let (geometry,gg)=receive(ChannelKind::Latest,Some(g));
        let (attention,ag)=receive(ChannelKind::Ordered,Some(a));
        let (wake,wg)=receive(ChannelKind::Latest,None);
        let (result,rg)=receive(ChannelKind::Ordered,None);
        let request=n.insert_reserved(source.process,NativeItem::Endpoint{kind:ChannelKind::Ordered,cursor:0,session:None});
        let request_receive=n.insert_reserved(source.process,NativeItem::EventGrant{endpoint:request,rights:NATIVE_RECEIVE});
        let request_post=n.insert_reserved(receiver.process,NativeItem::EventGrant{endpoint:request,rights:NATIVE_POST});
        r.publish(route.session,receiver.subject,&items,work);
        let guest=GuestBinding{epoch:route.epoch,source_slot:source.process.slot as u64,source_generation:source.process.generation as u64,
            geometry:gg,attention:ag,wake:wg,request:request_post,result:rg};
        Ok(Self{route,source_grant,receiver,target,receive_grant,bindings,relays:[g,a],
            ports:Ports{geometry,attention,wake,request,result,request_receive},guest,read:None,invalidated:false,shutdown_seen:false})
    }

    pub fn guest_binding(&self)->GuestBinding{self.guest}
    pub fn read_ticket(&self)->Option<ReadTicket>{self.read.map(|r|r.ticket)}
    fn live(&self,k:&Kernel,route:Route)->Result<(),Error>{
        if self.invalidated||route!=self.route{return Err(Error::Stale);}
        k.sm_live(route.actor)?;k.sm_live(self.receiver)?;
        let r=k.sm_registry()?;r.live_route(route)?;
        r.auth(route.actor,self.source_grant,Scope::Route(route),EMIT)?;
        r.participant(route.session,self.target,self.receiver)?;
        r.auth(self.receiver,self.receive_grant,Scope::Member(route.session,self.target),RECEIVE)?;
        for binding in self.bindings{r.binding_live(route.session,r.binding(route.session,binding)?)?;}
        Ok(())
    }
    fn source(&self)->ProcessKey{self.route.actor.process}
    fn owner(&self)->ProcessKey{self.receiver.process}
    fn close_port(&self,k:&mut Kernel,port:u64){
        if let Some(n)=k.native_events.as_mut(){n.close_endpoint(port);}
        k.native_resolve_wait(self.owner());
        k.native_resolve_wait(self.source());
    }
    // Trusted input cut: no queued old event can be relabeled for a later
    // attachment or operation. The accepted SM receipt is consumed before
    // ordinary publication, with all projected mailbox slots preflighted.
    fn observation(&mut self,k:&mut Kernel,route:Route,index:usize,value:u64,ticket:Option<ReadTicket>)->Result<bool,Error>{
        self.live(k,route)?;k.native_charge(self.source())?;
        let endpoint=if index==0{self.ports.geometry}else{self.ports.attention};
        let n=k.native_events.as_ref().ok_or(Error::Policy)?;
        let post=Post::new(n,endpoint,self.owner(),self.source(),value)?;
        let wake=Post::new(n,self.ports.wake,self.owner(),self.source(),0)?;
        // One temporary SM backing event plus both eventual ordinary records.
        n.reserve(self.owner(),1+post.slots()+wake.slots(),0)?;
        let receipt=k.sm_emit(route.actor,route,self.source_grant,self.bindings[index],value)?;
        if let Err(e)=k.sm_take(self.receiver,self.receive_grant,receipt){
            // This service owns the rejected ingress; exact discard, not delivery.
            k.sm_discard_receipt(receipt)?;k.sm_reclaim_receipt(receipt)?;return Err(e);
        }
        k.sm_reclaim_receipt(receipt)?;
        if index==1 {
            if let Some(read)=self.read.as_mut(){
                if ticket==Some(read.ticket)&&read.armed&&!read.cause{
                    let status=k.sm_service_status(route.actor,route.session,read.ticket.operation)?;
                    if status.phase==OperationPhase::Pending&&!status.cancellation_requested
                        && k.sm_cancel_operation(route.actor,route.session,read.ticket.operation,read.cancel).is_ok(){
                        // Exact cancellation cause, not a normal attention copy.
                        // The blocked reader is woken only by actual settlement.
                        read.cause=true;return Ok(true);
                    }
                }
            }
        }
        let n=k.native_events.as_mut().unwrap();
        post.publish(n,None);wake.publish(n,None);
        k.native_resolve_wait(self.owner());
        Ok(false)
    }
    pub fn geometry(&mut self,k:&mut Kernel,route:Route,value:u64)->Result<(),Error>{
        self.observation(k,route,0,value,None).map(|_|())
    }
    /// Attention carries the immutable read ticket captured at ingress (or
    /// None for ordinary attention). It is never rebound to the current read.
    pub fn attention(&mut self,k:&mut Kernel,route:Route,ticket:Option<ReadTicket>)->Result<bool,Error>{
        self.observation(k,route,1,0,ticket)
    }

    /// Called by the owning terminal driver, after the actual ordinary POST
    /// from the original requester. Value 0=ordinary read, 1=explicit armed
    /// plan selected by the C adapter. Only one synchronous request accepted;
    /// the exact native request sequence becomes the non-repeating window.
    pub fn accept_request(&mut self,k:&mut Kernel)->Result<Option<ReadTicket>,Error>{
        self.live(k,self.route)?;k.native_charge(self.source())?;
        if self.read.is_some(){return Ok(None);}
        let n=k.native_events.as_ref().ok_or(Error::Policy)?;
        let (e,entry)=n.event_grant(self.source(),self.ports.request_receive,NATIVE_RECEIVE)?;
        if e!=self.ports.request||entry.owner!=self.source(){return Err(Error::Denied);}
        let Some((request_id,request))=n.head(e) else{return Ok(None)};
        if request.source!=self.owner()||request.value>1{return Err(Error::Denied);}
        if n.head(self.ports.result).is_some()||n.cursor(self.ports.result)?.checked_add(1)!=Some(request.sequence){return Err(Error::Busy);}
        let _=Post::new(n,self.ports.result,self.owner(),self.source(),0)?;
        let _=Post::new(n,self.ports.wake,self.owner(),self.source(),0)?;
        // A sealed operation and two prepaid terminal-completion records.
        // No result allocation is required after commit/cancel/failure.
        n.reserve(self.owner(),3,0)?;
        let armed=request.value==1&&n.head(self.ports.attention).is_none();
        let (operation,_,result)=k.sm_begin_operation(self.receiver,self.route.actor,self.route.session,self.target,Extent::Session)?;
        let cancel=match k.sm_grant_cancel(self.route.actor,self.route.session,operation,self.route.actor){
            Ok(cancel)=>cancel,
            Err(e)=>{
                k.sm_settle_operation(self.route.actor,self.route.session,operation,OperationAction::FailNoEffect(LINK_LOST as u64))?;
                k.sm_collect_operation(self.receiver,self.route.session,operation,result)?;
                return Err(e);
            }
        };
        let n=k.native_events.as_mut().unwrap();
        let outcome_credit=n.insert_reserved(self.owner(),NativeItem::RelayReserve{endpoint:self.ports.result});
        let wake_credit=n.insert_reserved(self.owner(),NativeItem::RelayReserve{endpoint:self.ports.wake});
        n.remove(request_id);
        let ticket=ReadTicket{route:self.route,operation,request:request.sequence};
        self.read=Some(Read{ticket,cancel,result,armed,cause:false,outcome_credit,wake_credit});
        Ok(Some(ticket))
    }
    fn exact_read(&self,ticket:ReadTicket)->Result<Read,Error>{
        self.read.filter(|r|r.ticket==ticket).ok_or(Error::Stale)
    }
    fn status(&self,k:&Kernel,ticket:ReadTicket)->Result<OperationStatus,Error>{
        self.exact_read(ticket)?;
        let entry=k.sm_registry()?.get(ticket.operation)?;
        let Item::Operation(op)=entry.item else{return Err(Error::Denied)};
        if entry.session!=self.route.session||op.service!=self.route.actor||op.requester!=self.receiver{return Err(Error::Denied);}
        k.native_events.as_ref().ok_or(Error::Policy)?.sm_operation(op)
    }

    /// Commit only a real scalar byte delivered by the current transport.
    /// A commit may win a previously requested cancellation. Publish is a
    /// separate cut. No guest supplies operation ownership or a completion.
    pub fn commit_byte(&mut self,k:&mut Kernel,route:Route,ticket:ReadTicket,byte:u8)->Result<(),Error>{
        self.live(k,route)?;self.exact_read(ticket)?;
        let op=k.sm_service_status(route.actor,route.session,ticket.operation)?;
        if op.phase!=OperationPhase::Pending{return Err(Error::Busy);}
        let receipt=k.sm_emit(route.actor,route,self.source_grant,self.bindings[2],u64::from(byte))?;
        if let Err(e)=k.sm_take(self.receiver,self.receive_grant,receipt){
            k.sm_discard_receipt(receipt)?;k.sm_reclaim_receipt(receipt)?;return Err(e);
        }
        k.sm_reclaim_receipt(receipt)?;
        k.sm_settle_operation(route.actor,route.session,ticket.operation,OperationAction::Commit(u64::from(byte)))
    }
    /// Scalar terminal service owns no DMA or partial external buffer. At
    /// this exact cut an uncommitted read can be settled with no byte effect.
    /// Commit wins permanently; cancellation request alone is not completion.
    pub fn settle_cancel(&mut self,k:&mut Kernel,ticket:ReadTicket)->Result<(),Error>{
        self.exact_read(ticket)?;
        k.sm_settle_operation(self.route.actor,self.route.session,ticket.operation,OperationAction::CancelNoEffect)?;
        self.publish_result(k,ticket)
    }
    pub fn settle_failure(&mut self,k:&mut Kernel,ticket:ReadTicket,code:u32)->Result<(),Error>{
        self.exact_read(ticket)?;
        k.sm_settle_operation(self.route.actor,self.route.session,ticket.operation,OperationAction::FailNoEffect(u64::from(code)))?;
        self.publish_result(k,ticket)
    }
    pub fn publish_byte(&mut self,k:&mut Kernel,ticket:ReadTicket)->Result<(),Error>{
        self.exact_read(ticket)?;
        k.sm_settle_operation(self.route.actor,self.route.session,ticket.operation,OperationAction::Publish)?;
        self.publish_result(k,ticket)
    }
    /// Retry publication of an already terminal exact operation, never
    /// repeat the physical byte effect or rewrite the cancellation cause.
    pub fn publish_result(&mut self,k:&mut Kernel,ticket:ReadTicket)->Result<(),Error>{
        let read=self.exact_read(ticket)?;
        let status=self.status(k,ticket)?;
        let (mut tag,value)=match status.phase{
            OperationPhase::Done if status.value<=255=>(READ_VALUE,status.value),
            OperationPhase::Cancelled=>(if read.cause&&status.cancellation_requested{READ_INTERRUPTED}else{READ_CANCELLED},0),
            OperationPhase::Failed if status.value<=u32::MAX as u64=>(READ_FAILED,status.value),
            _=>return Err(Error::Busy),
        };
        if read.cause && tag!=READ_INTERRUPTED{tag|=READ_ATTENTION;}
        if !k.native_live(self.owner()){
            k.sm_reclaim_operation(self.route.actor,self.route.session,ticket.operation)?;
            if let Some(n)=k.native_events.as_mut(){n.remove(read.outcome_credit);n.remove(read.wake_credit);}
            self.read=None;return Ok(());
        }
        let n=k.native_events.as_ref().ok_or(Error::Policy)?;
        // A disappeared exact result grant is explicit abandonment, not a
        // license to discard an accessible live outcome.
        if n.event_grant(self.owner(),self.guest.result,NATIVE_RECEIVE).is_err(){
            k.sm_collect_operation(self.receiver,self.route.session,ticket.operation,read.result)?;
            let n=k.native_events.as_mut().unwrap();
            n.remove(read.outcome_credit);n.remove(read.wake_credit);
            self.read=None;self.close_port(k,self.ports.result);self.close_port(k,self.ports.wake);
            return Ok(());
        }
        let credit=n.get(read.outcome_credit)?;
        if credit.owner!=self.owner()||credit.item!=(NativeItem::RelayReserve{endpoint:self.ports.result}){return Err(Error::Closed);}
        let post=Post::new(n,self.ports.result,self.owner(),self.source(),(tag<<32)|value)?;
        if post.occurrence.sequence!=ticket.request{return Err(Error::Stale);}
        let wake=Post::new(n,self.ports.wake,self.owner(),self.source(),0).ok().filter(|_|
            n.get(read.wake_credit).is_ok_and(|c|c.owner==self.owner()&&c.item==(NativeItem::RelayReserve{endpoint:self.ports.wake})));
        // Exact settled custody transfers to the prepaid original receiver
        // outcome record. No later native resource admission can lose it.
        k.sm_collect_operation(self.receiver,self.route.session,ticket.operation,read.result)?;
        let n=k.native_events.as_mut().unwrap();
        post.publish(n,Some(read.outcome_credit));
        if let Some(w)=wake{w.publish(n,Some(read.wake_credit));}
        else{n.remove(read.wake_credit);n.close_endpoint(self.ports.wake);}
        self.read=None;
        k.native_resolve_wait(self.owner());
        Ok(())
    }

    /// Complete wake route: exact receipt ingress and result publication wake
    /// above. Independently authorized shutdown is observed here, before and
    /// after each configured scheduler quantum. No guest spin or upcall.
    pub fn service_cut(&mut self,k:&mut Kernel)->Result<(),Error>{
        if self.live(k,self.route).is_err(){
            if !self.invalidated{
                self.invalidated=true;
                self.close_port(k,self.ports.geometry);
                self.close_port(k,self.ports.attention);
                self.close_port(k,self.ports.request);
            }
            // Preserve result and its prepaid wake until settlement.
            if let Some(read)=self.read{
                    match self.status(k,read.ticket)?.phase{
                        OperationPhase::Pending=>{
                            let st=self.status(k,read.ticket)?;
                            if st.cancellation_requested{self.settle_cancel(k,read.ticket)?;}
                            else{self.settle_failure(k,read.ticket,LINK_LOST)?;}
                        }
                        OperationPhase::Committed=>self.publish_byte(k,read.ticket)?,
                        _=>self.publish_result(k,read.ticket)?,
                    }
            }
            self.close_port(k,self.ports.wake);
            return Ok(());
        }
        if k.native_shutdown_requested(self.owner())?&&!self.shutdown_seen{
            let notified=(||{
                k.native_charge(self.source())?;
                let n=k.native_events.as_mut().ok_or(Error::Policy)?;
                let p=Post::new(n,self.ports.wake,self.owner(),self.source(),0)?;
                n.reserve(self.owner(),p.slots(),0)?;
                p.publish(n,None);Ok::<(),Error>(())
            })();
            if notified.is_err(){self.close_port(k,self.ports.wake);}
            self.shutdown_seen=true;k.native_resolve_wait(self.owner());
        }
        if let Err(e)=self.accept_request(k){self.close_port(k,self.ports.wake);return Err(e);}
        Ok(())
    }
    /// The trusted host uses this actual scheduler cut (positive selected
    /// quantum, not a wall-clock guarantee). It must not run the guest through
    /// an unrelated unserviced indefinite scheduler loop.
    pub fn drive_round(&mut self,k:&mut Kernel,quantum:usize)->Result<(),Error>{
        if quantum==0{return Err(Error::Policy);}
        self.service_cut(k)?;k.run(quantum,1);self.service_cut(k)
    }

    /// Exact backend retirement: after actual read reconciliation, no live
    /// result may be silently discarded. Release native slots and SM relay
    /// reservations; bindings/transports remain under normal SM collectors.
    pub fn retire(self,k:&mut Kernel)->Result<(),(Self,Error)>{
        if self.read.is_some(){return Err((self,Error::Busy));}
        if k.native_live(self.owner())&&k.native_events.as_ref().is_some_and(|n|n.head(self.ports.result).is_some()){
            return Err((self,Error::Busy));
        }
        for p in [self.ports.geometry,self.ports.attention,self.ports.wake,self.ports.request,self.ports.result]{self.close_port(k,p);}
        if let Some(r)=k.session_authority.as_mut(){
            for id in self.relays{if r.get(id).is_ok(){r.erase(id);}}
        }
        Ok(())
    }
}

#[cfg(test)]
mod tests;
