use super::*;
impl Registry {
    fn ready_transport(&self,s:Id,m:Id,id:Id)->Result<Actor,Error>{
        let e=self.get(id)?;
        match e.item{
            Item::Transport{member,actor,phase:TransportPhase::Ready} if e.session==s&&member==m=>{
                self.participant(s,m,actor)?;Ok(actor)
            },
            _=>Err(Error::Denied),
        }
    }
    fn detach(&mut self,route:Route){
        self.put(route.lane,Item::Lane{route,attached:false});
        self.put(route.transport,Item::Transport{member:route.member,actor:route.actor,phase:TransportPhase::Retired});
    }
    pub(super) fn binding(&self,s:Id,id:Id)->Result<Binding,Error>{
        let e=self.get(id)?;
        match e.item{Item::Binding(b) if e.session==s=>Ok(b),_=>Err(Error::Denied)}
    }
    pub(super) fn binding_live(&self,s:Id,b:Binding)->Result<(),Error>{
        self.active(s,b.source)?;self.participant(s,b.target,b.receiver)
    }
    fn receipt(&self,presented:Receipt)->Result<(ReceiptPhase,u64),Error>{
        match self.item(presented.id)?{
            Item::Receipt{receipt,phase,native} if receipt==presented=>Ok((phase,native)),
            _=>Err(Error::Stale),
        }
    }
    fn queued_head(&self,binding:Id)->Result<Receipt,Error>{
        self.entries.iter().filter_map(|e|match e.item{
            Item::Receipt{receipt,phase:ReceiptPhase::Queued,..} if receipt.binding==binding=>Some(receipt),
            _=>None,
        }).min_by_key(|r|r.sequence).ok_or(Error::Empty)
    }
    fn take_checked(&mut self,n:&mut NativeRegistry,caller:Actor,grant:Id,receipt:Receipt)->Result<Receipt,Error>{
        let s=receipt.origin.session;
        let (phase,native)=self.receipt(receipt)?;
        if phase!=ReceiptPhase::Queued{return Err(Error::Stale);}
        let b=self.binding(s,receipt.binding)?;self.binding_live(s,b)?;
        if b.receiver!=caller||b.source!=receipt.origin.member||self.active(s,b.source)?!=receipt.origin.actor.subject{return Err(Error::Denied);}
        self.auth(caller,grant,Scope::Member(s,b.target),RECEIVE)?;
        if b.policy==Delivery::CurrentOnly{self.live_route(receipt.origin)?;}
        n.sm_event_exact(b,receipt,native,true)?;
        n.remove(native);self.put(receipt.id,Item::Receipt{receipt,phase:ReceiptPhase::Delivered,native});Ok(receipt)
    }
    fn member_has_children(&self,s:Id,m:Id)->bool{
        self.entries.iter().any(|e|e.session==s&&match e.item{
            Item::Transport{member,..}=>member==m,
            Item::Lane{route,..}=>route.member==m,
            Item::Binding(b)=>b.source==m||b.target==m,
            Item::Receipt{receipt,..}=>receipt.origin.member==m,
            Item::Operation(o)=>o.member==m,
            Item::Relay{route,target,..}=>route.member==m||target==m,
            _=>false,
        })
    }
}
impl Kernel {
    /// Independently provision an actual transport incarnation. The trusted
    /// adapter owns the mapping to its transport; no wire/connection ID is
    /// accepted as an authority. Each returned identity is single-use.
    pub fn sm_provision_transport(&mut self,payer:Actor,s:Id,m:Id,actor:Actor)->Result<Id,Error>{
        self.sm_attempt(payer,s,true,None)?;self.sm_live(actor)?;
        let r=self.sm_registry_mut()?;r.participant(s,m,actor)?;
        r.insert(s,payer.subject,Item::Transport{member:m,actor,phase:TransportPhase::Ready})
    }
    pub fn sm_attach(&mut self,caller:Actor,s:Id,m:Id,grant:Id,transport:Id)->Result<Route,Error>{
        self.sm_attempt(caller,s,false,Some(grant))?;
        let actor=self.sm_registry()?.ready_transport(s,m,transport)?;self.sm_live(actor)?;
        let r=self.sm_registry_mut()?;r.auth(caller,grant,Scope::Member(s,m),ATTACH)?;
        let lane=r.id(0)?;
        let route=Route{session:s,member:m,lane,epoch:1,transport,actor};
        r.insert(s,caller.subject,Item::Lane{route,attached:true})?;
        r.put(transport,Item::Transport{member:m,actor,phase:TransportPhase::InUse});
        Ok(route)
    }
    pub fn sm_detach(&mut self,caller:Actor,route:Route,grant:Id)->Result<(),Error>{
        self.sm_live(caller)?;let r=self.sm_registry_mut()?;
        r.live_route(route)?;r.auth(caller,grant,Scope::Route(route),DETACH)?;
        r.detach(route);Ok(())
    }
    /// Only the trusted transport backend can assert a whole-link failure.
    /// Receive EOF by itself has no lifecycle effect.
    pub fn sm_transport_lost(&mut self,route:Route,loss:TransportLoss)->Result<bool,Error>{
        let r=self.sm_registry_mut()?;r.live_route(route)?;
        if loss==TransportLoss::ReceiveEof{return Ok(false);}
        r.detach(route);Ok(true)
    }
    pub fn sm_reattach(&mut self,caller:Actor,previous:Route,grant:Id,new_transport:Id)->Result<Route,Error>{
        let s=previous.session;let m=previous.member;
        self.sm_attempt(caller,s,false,Some(grant))?;
        let actor=self.sm_registry()?.ready_transport(s,m,new_transport)?;self.sm_live(actor)?;
        let r=self.sm_registry_mut()?;
        r.auth(caller,grant,Scope::Member(s,m),ATTACH)?;
        if r.lane(previous.lane)?!=(previous,false)||r.active(s,m)?!=previous.actor.subject||previous.transport==new_transport{return Err(Error::Stale);}
        let epoch=previous.epoch.checked_add(1).ok_or(Error::Exhausted)?;
        // New transport record and its cleanup work were already reserved.
        let route=Route{epoch,transport:new_transport,actor,..previous};
        r.put(previous.lane,Item::Lane{route,attached:true});
        r.put(new_transport,Item::Transport{member:m,actor,phase:TransportPhase::InUse});
        Ok(route)
    }
    /// Explicit consent is an exact independently issued RECEIVE grant held by
    /// the authenticated receiver. A trusted adapter supplies the two callers
    /// at the binding cut. The native endpoint is newly provisioned and sealed,
    /// not a borrowed ordinary guest grant whose consumption could bypass SM.
    pub fn sm_bind(&mut self,caller:Actor,s:Id,source:Id,source_grant:Id,
        target:Id,receiver:Actor,receive_grant:Id,kind:u64,policy:Delivery)->Result<Id,Error>{
        self.sm_attempt(caller,s,false,Some(source_grant))?;self.sm_live(receiver)?;
        self.native_charge(caller.process)?;
        let (r,n)=self.sm_parts()?;
        r.active(s,source)?;r.participant(s,target,receiver)?;
        r.auth(caller,source_grant,Scope::Member(s,source),BIND)?;
        r.auth(receiver,receive_grant,Scope::Member(s,target),RECEIVE)?;
        let id=r.id(0)?;
        n.reserve(receiver.process,1,0)?;
        let endpoint=n.next.ok_or(Error::Exhausted)?;
        let item=Item::Binding(Binding{source,target,receiver,endpoint,kind,policy});
        let w=r.reserve(s,caller.subject,&[item])?;
        let actual=n.insert_reserved(receiver.process,NativeItem::SessionEndpoint{binding:id.0,cursor:0});
        debug_assert_eq!(actual,endpoint);
        r.publish(s,caller.subject,&[item],w);Ok(id)
    }
    pub fn sm_emit(&mut self,caller:Actor,route:Route,grant:Id,binding:Id,payload:u64)->Result<Receipt,Error>{
        self.sm_attempt(caller,route.session,false,Some(grant))?;
        let b=self.sm_registry()?.binding(route.session,binding)?;self.sm_live(b.receiver)?;
        self.native_charge(caller.process)?;
        let (r,n)=self.sm_parts()?;
        r.live_route(route)?;r.binding_live(route.session,b)?;
        if caller!=route.actor||b.source!=route.member{return Err(Error::Denied);}
        r.auth(caller,grant,Scope::Route(route),EMIT)?;
        let o=n.sm_post_ready(b,binding,caller,payload)?;
        let receipt=Receipt{id:r.id(0)?,origin:route,binding,sequence:o.sequence,payload};
        let native=n.next.ok_or(Error::Exhausted)?;
        let item=Item::Receipt{receipt,phase:ReceiptPhase::Queued,native};
        let w=r.reserve(route.session,caller.subject,&[item])?;
        let actual=n.sm_post_reserved(b,binding,o);debug_assert_eq!(actual,native);
        r.publish(route.session,caller.subject,&[item],w);Ok(receipt)
    }
    /// Exact receipt consumption in order. Historical provenance is not
    /// rewritten; the bind-time delivery policy cannot be changed by take.
    pub fn sm_take(&mut self,caller:Actor,grant:Id,receipt:Receipt)->Result<Receipt,Error>{
        let s=receipt.origin.session;
        self.sm_attempt(caller,s,false,Some(grant))?;self.native_charge(caller.process)?;
        let (r,n)=self.sm_parts()?;
        r.take_checked(n,caller,grant,receipt)
    }
    /// Select and consume the protected head without an external receipt
    /// queue. A stale head is not disclosed: explicit retirement must win
    /// before a later occurrence can be consumed.
    pub fn sm_take_next(&mut self,caller:Actor,s:Id,grant:Id,binding:Id)->Result<Receipt,Error>{
        self.sm_attempt(caller,s,false,Some(grant))?;self.native_charge(caller.process)?;
        let (r,n)=self.sm_parts()?;
        let b=r.binding(s,binding)?;r.binding_live(s,b)?;
        if b.receiver!=caller{return Err(Error::Denied);}
        r.auth(caller,grant,Scope::Member(s,b.target),RECEIVE)?;
        let receipt=r.queued_head(binding)?;
        r.take_checked(n,caller,grant,receipt)
    }
    /// Trusted backend retirement of a known exact binding head. No external
    /// history is needed to clean up a closed session or stale attachment.
    pub fn sm_discard_head(&mut self,s:Id,binding:Id)->Result<Receipt,Error>{
        let r=self.sm_registry()?;r.binding(s,binding)?;
        let receipt=r.queued_head(binding)?;
        self.sm_discard_receipt(receipt)?;Ok(receipt)
    }
    /// Trusted retirement of a particular queued occurrence, not delivery.
    pub fn sm_discard_receipt(&mut self,receipt:Receipt)->Result<(),Error>{
        let (r,n)=self.sm_parts()?;
        let (phase,native)=r.receipt(receipt)?;
        if phase!=ReceiptPhase::Queued{return Err(Error::Stale);}
        let b=r.binding(receipt.origin.session,receipt.binding)?;
        n.sm_event_exact(b,receipt,native,false)?;
        n.remove(native);r.put(receipt.id,Item::Receipt{receipt,phase:ReceiptPhase::Discarded,native});Ok(())
    }
    /// Trusted collection after actual consumption/discard. The retained
    /// receipt and its charged backing weight are reclaimed exactly once.
    pub fn sm_reclaim_receipt(&mut self,receipt:Receipt)->Result<(),Error>{
        let (r,n)=self.sm_parts()?;let (phase,native)=r.receipt(receipt)?;
        if phase==ReceiptPhase::Queued||n.get(native).is_ok(){return Err(Error::Busy);}
        r.erase(receipt.id);Ok(())
    }
    pub fn sm_reclaim_binding(&mut self,s:Id,id:Id)->Result<(),Error>{
        let (r,n)=self.sm_parts()?;let b=r.binding(s,id)?;
        if r.entries.iter().any(|e|matches!(e.item,Item::Receipt{receipt,..} if receipt.binding==id)||matches!(e.item,Item::Relay{bindings,..} if bindings.contains(&id))){return Err(Error::Busy);}
        n.sm_close_endpoint(b,id)?;r.erase(id);Ok(())
    }
    /// Trusted backend calls only after real link retirement/quiescence. An
    /// active route cannot be taken away by this collector. Outstanding
    /// route-bound operations retain the original transport until collected.
    pub fn sm_reclaim_transport(&mut self,s:Id,id:Id)->Result<(),Error>{
        let r=self.sm_registry_mut()?;let e=r.get(id)?;
        let Item::Transport{member,actor,phase}=e.item else{return Err(Error::Denied)};
        if e.session!=s{return Err(Error::Denied);}
        if phase==TransportPhase::InUse && r.open(s).is_ok()&&r.member(s,member)?.1{return Err(Error::Busy);}
        if r.entries.iter().any(|e|matches!(e.item,Item::Operation(o) if matches!(o.extent,Extent::Route(route) if route.transport==id))||matches!(e.item,Item::Relay{route,..} if route.transport==id)){return Err(Error::Busy);}
        // For a removed member or a closed session the route is already
        // unusable. Preserve its historical value while retiring its link.
        for entry in &mut r.entries{
            if let Item::Lane{route,attached}=&mut entry.item{
                if route.transport==id&&route.actor==actor{*attached=false;}
            }
        }
        r.erase(id);Ok(())
    }
    pub fn sm_reclaim_lane(&mut self,previous:Route)->Result<(),Error>{
        let r=self.sm_registry_mut()?;let s=previous.session;
        let (route,attached)=r.lane(previous.lane)?;
        if route!=previous{return Err(Error::Stale);}
        if attached||r.get(route.transport).is_ok(){return Err(Error::Busy);}
        if r.entries.iter().any(|e|match e.item{
            Item::Receipt{receipt,..}=>receipt.origin.lane==route.lane,
            Item::Operation(o)=>matches!(o.extent,Extent::Route(x) if x.lane==route.lane),
            Item::Relay{route:r,..}=>r.lane==route.lane,
            _=>false,
        }){return Err(Error::Busy);}
        // Atomic retirement of the exact lane and all its scoped grants;
        // parent lineage never spans another scope.
        r.entries.retain(|e|e.id!=route.lane&&!matches!(e.item,Item::Grant(g) if matches!(g.scope,Scope::Route(x) if x.session==s&&x.lane==route.lane)));
        Ok(())
    }
    pub fn sm_reclaim_member(&mut self,s:Id,m:Id)->Result<(),Error>{
        let r=self.sm_registry_mut()?;
        if r.member(s,m)?.1&&r.open(s).is_ok(){return Err(Error::Busy);}
        if r.member_has_children(s,m){return Err(Error::Busy);}
        r.entries.retain(|e|e.id!=m&&!matches!(e.item,Item::Grant(g) if g.scope==Scope::Member(s,m)));
        Ok(())
    }
}
