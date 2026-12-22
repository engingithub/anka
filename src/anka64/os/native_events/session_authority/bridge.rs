//! Sealed NE147 backing records. Reuse its exact owner/identity, arena,
//! channel quota, occurrence and operation status. Ordinary NE147 grant and
//! operation lookup cannot reach these variants. No native syscall added.
use super::*;
impl NativeRegistry {
    pub(super) fn sm_endpoint(&self,id:u64,binding:Id,receiver:Actor)->Result<u64,Error>{
        let e=self.get(id)?;
        match e.item{
            NativeItem::SessionEndpoint{binding:b,cursor} if b==binding.0&&e.owner==receiver.process=>Ok(cursor),
            _=>Err(Error::Denied),
        }
    }
    pub(super) fn sm_post_ready(&self,b:Binding,binding:Id,sender:Actor,value:u64)->Result<Occurrence,Error>{
        let cursor=self.sm_endpoint(b.endpoint,binding,b.receiver)?;
        let sequence=cursor.checked_add(1).ok_or(Error::Exhausted)?;
        let count=self.entries.iter().filter(|e|matches!(e.item,NativeItem::SessionEvent{endpoint,..} if endpoint==b.endpoint)).count();
        let count=count.checked_add(1).ok_or(Error::Capacity)?;
        if count>self.policy.channel_records||count.checked_mul(size_of::<super::super::Entry>()).is_none_or(|n|n>self.policy.channel_bytes){return Err(Error::Capacity);}
        self.reserve(b.receiver.process,1,0)?;
        Ok(Occurrence{sequence,source:sender.process,value})
    }
    pub(super) fn sm_post_reserved(&mut self,b:Binding,binding:Id,o:Occurrence)->u64{
        let id=self.insert_reserved(b.receiver.process,NativeItem::SessionEvent{endpoint:b.endpoint,occurrence:o});
        self.get_mut(b.endpoint).expect("validated sealed endpoint").item=NativeItem::SessionEndpoint{binding:binding.0,cursor:o.sequence};
        id
    }
    pub(super) fn sm_event_exact(&self,b:Binding,receipt:Receipt,native:u64,head:bool)->Result<(),Error>{
        self.sm_endpoint(b.endpoint,receipt.binding,b.receiver)?;
        let expected=Occurrence{sequence:receipt.sequence,source:receipt.origin.actor.process,value:receipt.payload};
        let e=self.get(native)?;
        if e.owner!=b.receiver.process||e.item!=(NativeItem::SessionEvent{endpoint:b.endpoint,occurrence:expected}){return Err(Error::Stale);}
        if head{
            let first=self.entries.iter().filter_map(|e|match e.item{
                NativeItem::SessionEvent{endpoint,occurrence} if endpoint==b.endpoint=>Some(occurrence.sequence),
                _=>None,
            }).min();
            if first!=Some(receipt.sequence){return Err(Error::Stale);}
        }
        Ok(())
    }
    pub(super) fn sm_close_endpoint(&mut self,b:Binding,id:Id)->Result<(),Error>{
        self.sm_endpoint(b.endpoint,id,b.receiver)?;
        if self.entries.iter().any(|e|matches!(e.item,NativeItem::SessionEvent{endpoint,..} if endpoint==b.endpoint)){return Err(Error::Busy);}
        self.remove(b.endpoint);Ok(())
    }
    pub(super) fn sm_operation(&self,o:Operation)->Result<OperationStatus,Error>{
        let e=self.get(o.native)?;
        match e.item{
            NativeItem::SessionOperation{service,status} if e.owner==o.requester.process&&service==o.service.process=>Ok(status),
            _=>Err(Error::Denied),
        }
    }
    pub(super) fn sm_write_operation(&mut self,o:Operation,status:OperationStatus){
        self.get_mut(o.native).expect("checked sealed operation").item=NativeItem::SessionOperation{service:o.service.process,status};
    }
}
