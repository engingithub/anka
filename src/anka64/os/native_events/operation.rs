//! Trusted service operation ledger. No guest can assert no-effect,
//! quiescence, or commit merely by presenting a numeric job identity.
use super::*;

// Shared pure transition; sealed SM149 custody uses exactly the same outcomes.
pub(super) fn transition(status:OperationStatus,action:OperationAction)->Result<OperationStatus,Error>{
    Ok(match (status.phase,action) {
            (OperationPhase::Pending,OperationAction::Commit(value))=>
                OperationStatus{phase:OperationPhase::Committed,value,..status},
            (OperationPhase::Committed,OperationAction::Publish)=>
                OperationStatus{phase:OperationPhase::Done,..status},
            (OperationPhase::Pending,OperationAction::CancelNoEffect) if status.cancellation_requested=>
                OperationStatus{phase:OperationPhase::Cancelled,value:0,..status},
            (OperationPhase::Pending,OperationAction::FailNoEffect(value))=>
                OperationStatus{phase:OperationPhase::Failed,value,..status},
            _=>return Err(Error::Busy),
    })
}

impl Kernel {
    /// Service acceptance at a trusted, serialized cut. The caller is the
    /// hosting kernel service adapter, not a guest-supplied service identity.
    /// Return (service operation identity, requester cancellation grant).
    pub fn native_accept_operation(&mut self,requester:ProcessKey,service:ProcessKey)->Result<(u64,u64),Error> {
        if !self.native_live(requester)||!self.native_live(service){return Err(Error::Denied);}
        self.native_charge(requester)?;
        let r=self.native_events.as_mut().unwrap();
        r.reserve(requester,2,0)?;
        let id=r.insert_reserved(requester,Item::Operation{service,status:OperationStatus{
            phase:OperationPhase::Pending,cancellation_requested:false,value:0}});
        let grant=r.insert_reserved(requester,Item::CancelGrant{operation:id});
        Ok((id,grant))
    }
    /// Independently scoped cancel grant, created only at trusted admission.
    pub fn native_grant_cancel(&mut self,operation:u64,holder:ProcessKey)->Result<u64,Error> {
        self.native_charge(holder)?;
        let r=self.native_events.as_mut().unwrap();
        let (_,_,status)=r.operation(operation)?;
        if status.phase!=OperationPhase::Pending{return Err(Error::Stale);}
        r.insert(holder,Item::CancelGrant{operation})
    }
    pub fn native_cancel_operation(&mut self,caller:ProcessKey,grant:u64)->Result<(),Error> {
        self.native_charge(caller)?;
        let r=self.native_events.as_mut().unwrap();
        let e=r.get(grant)?;
        let Item::CancelGrant{operation}=e.item else{return Err(Error::Denied)};
        if e.owner!=caller{return Err(Error::Denied);}
        let entry=r.get_mut(operation)?;
        match &mut entry.item {
            Item::Operation{status,..} if status.phase==OperationPhase::Pending=>{
                status.cancellation_requested=true;Ok(())
            }
            Item::Operation{..}=>Err(Error::Busy),
            _=>Err(Error::Denied),
        }
    }
    /// Exact owning service status for a trusted adapter, even if requester
    /// has died. A Zombie service may be reconciled only through trusted host
    /// admission; the protected table is not recycled while unsettled.
    pub fn native_service_status(&self,service:ProcessKey,operation:u64)->Result<OperationStatus,Error> {
        let (_,s,status)=self.native_events.as_ref().ok_or(Error::Denied)?.operation(operation)?;
        if s!=service || self.validate_process_key(&service).is_none(){return Err(Error::Denied);}
        Ok(status)
    }
    pub fn native_operation_result(&mut self,caller:ProcessKey,operation:u64)->Result<OperationStatus,Error> {
        self.native_charge(caller)?;
        let (owner,_,mut status)=self.native_events.as_ref().unwrap().operation(operation)?;
        if owner!=caller{return Err(Error::Denied);}
        // Committed but unpublished is still in flight to the requester.
        if status.phase==OperationPhase::Committed {status.phase=OperationPhase::Pending;status.value=0;}
        Ok(status)
    }
    /// Trusted service boundary: Commit records the actual irreversible
    /// outcome. Publish requires actual completion/quiescence. CancelNoEffect
    /// and FailNoEffect require actual quiescence and absence of any effect.
    /// These variants are *not* reachable from the guest syscall decoder.
    /// No additional storage or ordinary work reservation is needed to settle
    /// a previously accepted record. Never rewrite an already committed result.
    pub fn native_settle_operation(&mut self,service:ProcessKey,operation:u64,action:OperationAction)
        ->Result<(),Error> {
        let status=self.native_service_status(service,operation)?;
        let (owner,_,_)=self.native_events.as_ref().unwrap().operation(operation)?;
        let next=transition(status,action)?;
        let dead=self.validate_message_destination(&owner).is_none();
        let r=self.native_events.as_mut().unwrap();
        r.get_mut(operation)?.item=Item::Operation{service,status:next};
        // Once the actual operation is quiescent, absent requester cannot
        // collect; retire the record and all cancellation grants here.
        if dead && next.terminal(){r.remove_operation(operation);}
        self.native_reap_orphans();
        self.wake_waiters();
        Ok(())
    }
    pub fn native_collect_operation(&mut self,caller:ProcessKey,operation:u64)->Result<OperationStatus,Error> {
        // Exact authenticated terminal collection is cleanup, not a new attempt.
        if !self.native_live(caller){return Err(Error::Denied);}
        let r=self.native_events.as_mut().ok_or(Error::Denied)?;
        let (owner,_,status)=r.operation(operation)?;
        if owner!=caller{return Err(Error::Denied);}
        if !status.terminal(){return Err(Error::Busy);}
        r.remove_operation(operation);Ok(status)
    }
}
