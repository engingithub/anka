use super::*;
impl Registry {
    fn operation(&self,s:Id,id:Id)->Result<Operation,Error>{
        let e=self.get(id)?;
        match e.item{Item::Operation(o) if e.session==s=>Ok(o),_=>Err(Error::Denied)}
    }
    fn cancel_grant(&self,s:Id,id:Id,operation:Id,caller:Actor)->Result<(),Error>{
        let e=self.get(id)?;
        if e.session==s&&e.item==(Item::Cancel{operation,holder:caller}){Ok(())}else{Err(Error::Denied)}
    }
    fn result_grant(&self,s:Id,id:Id,operation:Id,caller:Actor)->Result<(),Error>{
        let e=self.get(id)?;
        if e.session==s&&e.item==(Item::Result{operation,holder:caller}){Ok(())}else{Err(Error::Denied)}
    }
}
impl Kernel {
    /// Explicit trusted service admission, independent of a session admin or
    /// native process-control grant. Requester and accepting service have
    /// independently authenticated exact actor identities. The selected
    /// extent is immutable. Returns exact operation, cancel and result grants.
    pub fn sm_begin_operation(&mut self,requester:Actor,service:Actor,s:Id,m:Id,extent:Extent)->Result<(Id,Id,Id),Error>{
        self.sm_attempt(requester,s,true,None)?;self.sm_live(service)?;
        self.native_charge(requester.process)?;
        let (r,n)=self.sm_parts()?;
        r.participant(s,m,requester)?;
        if let Extent::Route(route)=extent{
            if route.session!=s||route.member!=m||route.actor!=requester{return Err(Error::Denied);}
            r.live_route(route)?;
        }
        let id=r.id(0)?;let cancel=r.id(1)?;let result=r.id(2)?;
        n.reserve(requester.process,1,0)?;
        let native=n.next.ok_or(Error::Exhausted)?;
        let items=[Item::Operation(Operation{member:m,requester,service,extent,native}),
            Item::Cancel{operation:id,holder:requester},Item::Result{operation:id,holder:requester}];
        let w=r.reserve(s,requester.subject,&items)?;
        let actual=n.insert_reserved(requester.process,NativeItem::SessionOperation{service:service.process,
            status:OperationStatus{phase:OperationPhase::Pending,cancellation_requested:false,value:0}});
        debug_assert_eq!(actual,native);
        r.publish(s,requester.subject,&items,w);Ok((id,cancel,result))
    }
    /// A distinct trusted grant admission, not an inference from membership.
    pub fn sm_grant_cancel(&mut self,payer:Actor,s:Id,operation:Id,holder:Actor)->Result<Id,Error>{
        self.sm_attempt(payer,s,true,None)?;self.sm_live(holder)?;
        let (r,n)=self.sm_parts()?;
        let o=r.operation(s,operation)?;
        if n.sm_operation(o)?.phase!=OperationPhase::Pending{return Err(Error::Busy);}
        r.insert(s,payer.subject,Item::Cancel{operation,holder})
    }
    pub fn sm_cancel_operation(&mut self,caller:Actor,s:Id,operation:Id,grant:Id)->Result<(),Error>{
        self.sm_attempt(caller,s,false,Some(grant))?;
        self.native_charge(caller.process)?;
        let (r,n)=self.sm_parts()?;
        r.cancel_grant(s,grant,operation,caller)?;
        let o=r.operation(s,operation)?;let mut status=n.sm_operation(o)?;
        if status.phase!=OperationPhase::Pending{return Err(Error::Busy);}
        status.cancellation_requested=true;n.sm_write_operation(o,status);Ok(())
    }
    /// Trusted original-service observation, not a guest status oracle. An
    /// exact zombie may be reconciled by its still-owning backend; no change
    /// of service identity or unauthenticated recovery is supported.
    pub fn sm_service_status(&self,service:Actor,s:Id,operation:Id)->Result<OperationStatus,Error>{
        if self.validate_process_key(&service.process).is_none(){return Err(Error::Denied);}
        let r=self.sm_registry()?;let o=r.operation(s,operation)?;
        if o.service!=service{return Err(Error::Denied);}
        self.native_events.as_ref().ok_or(Error::Policy)?.sm_operation(o)
    }
    /// Trusted service evidence: Commit is actual irreversible effect;
    /// Publish is actual completion; CancelNoEffect/FailNoEffect require
    /// quiescence and no effect. The guest cannot construct this admission.
    /// Settlement is prepaid and works after detach/close/data exhaustion.
    pub fn sm_settle_operation(&mut self,service:Actor,s:Id,operation:Id,action:OperationAction)->Result<(),Error>{
        let status=self.sm_service_status(service,s,operation)?;
        let next=super::super::operation::transition(status,action)?;
        let (r,n)=self.sm_parts()?;let o=r.operation(s,operation)?;
        n.sm_write_operation(o,next);
        self.native_reap_orphans();self.wake_waiters();Ok(())
    }
    pub fn sm_operation_result(&mut self,caller:Actor,s:Id,operation:Id,grant:Id)->Result<OperationStatus,Error>{
        self.sm_attempt(caller,s,false,Some(grant))?;
        self.native_charge(caller.process)?;
        let (r,n)=self.sm_parts()?;let o=r.operation(s,operation)?;
        if o.requester!=caller{return Err(Error::Denied);}
        r.result_grant(s,grant,operation,caller)?;
        let status=n.sm_operation(o)?;
        if !status.terminal(){return Err(Error::Busy);}
        Ok(status)
    }
    /// Private trusted retirement of terminal native custody. A service can
    /// reconcile an absent requester; a live requester must present its own
    /// exact result grant to collect. Native terminal state is the evidence,
    /// not caller-asserted cancellation or a guessed operation identity.
    pub fn sm_collect_operation(&mut self,caller:Actor,s:Id,operation:Id,result:Id)->Result<OperationStatus,Error>{
        self.sm_live(caller)?;
        let (r,n)=self.sm_parts()?;let o=r.operation(s,operation)?;
        if o.requester!=caller{return Err(Error::Denied);}
        r.result_grant(s,result,operation,caller)?;
        Self::sm_retire_operation(r,n,s,operation,o)
    }
    pub fn sm_reclaim_operation(&mut self,service:Actor,s:Id,operation:Id)->Result<OperationStatus,Error>{
        // Trusted backend only. The service may have been reaped after
        // settlement; exact immutable owner (not any replacement actor) and
        // native terminal status are still required. Never discards a live
        // requester's result through this orphan cleanup path.
        let o=self.sm_registry()?.operation(s,operation)?;
        if o.service!=service||self.validate_message_destination(&o.requester.process).is_some(){return Err(Error::Denied);}
        let (r,n)=self.sm_parts()?;
        Self::sm_retire_operation(r,n,s,operation,o)
    }
    fn sm_retire_operation(r:&mut Registry,n:&mut NativeRegistry,s:Id,id:Id,o:Operation)->Result<OperationStatus,Error>{
        let status=n.sm_operation(o)?;
        if !status.terminal(){return Err(Error::Busy);}
        n.remove(o.native);
        r.entries.retain(|e|e.id!=id&&!(e.session==s&&matches!(e.item,Item::Cancel{operation,..}|Item::Result{operation,..} if operation==id)));
        Ok(status)
    }
}
