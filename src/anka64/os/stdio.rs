//! TC145 custody, policy and typed-inspection bridge. Formatting and streams run
//! in AnkaCC-built C; this module never interprets a format or invents file rights.
use super::*;
use crate::anka64::{calls::Value,scoped_pointers::{ScopedPointer,heap::{AllocationOwner,HostStorageReservation}}};
mod policy;
pub(crate) use policy::StdioLimits;
struct Entry {token:Option<ScopedPointer>,state:Option<ScopedPointer>,charge:u64,stream:bool}
pub(super) struct Instance {pub(super) owner:AllocationOwner,limits:StdioLimits,storage:HostStorageReservation,entries:Vec<Entry>,used:u64,peak:u64}
fn pointer(w:&[u64;16],k:&[Option<ScopedPointer>;6],r:usize)->Result<Option<ScopedPointer>,()> {
    match k[r/2]{Some(p) if w[r..r+2]==p.words()=>Ok(Some(p)),None if w[r..r+2]==[0,0]=>Ok(None),_=>Err(())}
}
impl Kernel {
    fn stdio_instance(&mut self,idx:usize)->Result<Instance,()> {
        let owner=self.processes[idx].core.heap_owner().map_err(|_|())?;
        if let Some(i)=self.stdio_instances.iter().position(|s|s.owner==owner){return Ok(self.stdio_instances.swap_remove(i));}
        let limits=self.fabric.stdio_limits;
        if self.stdio_instances.len()>=limits.values[12] as usize{return Err(());}
        self.stdio_instances.try_reserve_exact(1).map_err(|_|())?;
        let account=match self.fabric.scoped_pointers.heap_account(owner){Some(a)=>a,None=>self.compiler_heap_account(owner.process).map_err(|_|())?};
        let bytes=limits.registry_bytes().ok_or(())?;
        let storage=self.fabric.scoped_pointers.reserve_host_storage(account,bytes,self.fabric.scoped_pointers.revision()).map_err(|_|())?;
        let mut entries=Vec::new();
        if entries.try_reserve_exact((limits.values[0]+limits.values[10]) as usize).is_err() || entries.capacity()!=(limits.values[0]+limits.values[10]) as usize{let _=self.fabric.scoped_pointers.release_host_storage(storage);return Err(());}
        Ok(Instance{owner,limits,storage,entries,used:bytes,peak:bytes})
    }
    fn stdio_ref(&mut self,idx:usize,s:&mut Instance,p:Option<ScopedPointer>,q:Option<ScopedPointer>,op:u64,n:u64)->Result<Option<ScopedPointer>,()> {
        if q.is_some(){return Err(());}
        match op {
            1|6=>{
                let stream=op==1;
                if stream {let p=p.ok_or(())?;self.processes[idx].core.syscall_write_span(&self.fabric,p,n).map_err(|_|())?;}
                else if p.is_some(){return Err(());}
                let limit=s.limits.values[if stream{0}else{10}];
                if s.entries.iter().filter(|e|e.stream==stream).count() as u64>=limit || n>s.limits.values[7]-s.used{return Err(());}
                let token=self.fabric.scoped_pointers.issue_opaque(s.owner).map_err(|_|())?;
                s.entries.push(Entry{token:Some(token),state:p,charge:n,stream});s.used+=n;s.peak=s.peak.max(s.used);Ok(Some(token))
            },
            2=>{
                if n!=0{return Err(());}let p=p.ok_or(())?;
                if self.fabric.scoped_pointers.opaque_owner(p)!=Some(s.owner){return Err(());}
                let e=s.entries.iter().find(|e|e.stream&&e.token==Some(p)).ok_or(())?;
                let state=e.state.ok_or(())?;self.processes[idx].core.syscall_write_span(&self.fabric,state,e.charge).map_err(|_|())?;Ok(Some(state))
            },
            11=>{let (_,v)=self.processes[idx].core.stdio_argument(&self.fabric,p.ok_or(())?,n)?;
                match v {Value::Pointer(p)=>Ok(p),_=>Err(())}},
            _=>Err(()),
        }
    }
    fn stdio_value(&mut self,idx:usize,s:&mut Instance,p:Option<ScopedPointer>,q:Option<ScopedPointer>,op:u64,n:u64)->Result<u64,()> {
        if q.is_some(){return Err(());}
        match op {
            0=>{if p.is_some(){return Err(());}s.limits.values.get(n as usize).copied().ok_or(())},
            3=>{if n!=0{return Err(());}let p=p.ok_or(())?;
                let e=s.entries.iter_mut().find(|e|e.stream&&e.token==Some(p)).ok_or(())?;
                self.fabric.scoped_pointers.retire_opaque(p,s.owner).map_err(|_|())?;e.token=None;Ok(0)},
            4|6=>{if n!=0{return Err(());}let p=p.ok_or(())?;
                let i=s.entries.iter().position(|e|if op==4{e.stream&&e.token.is_none()&&e.state==Some(p)}else{!e.stream&&e.token==Some(p)}).ok_or(())?;
                if let Some(t)=s.entries[i].token{self.fabric.scoped_pointers.retire_opaque(t,s.owner).map_err(|_|())?;}
                let e=s.entries.swap_remove(i);s.used-=e.charge;Ok(0)},
            7=>{if p.is_some(){return Err(());}match n{0=>Ok(s.used),1=>Ok(s.peak),_=>Err(())}},
            9|12=>{if n==0&&p.is_none(){return Ok(0);}self.processes[idx].core.string_span(&self.fabric,p.ok_or(())?,n,op==12).map_err(|_|())?;Ok(0)},
            10|11=>{let (kind,value)=self.processes[idx].core.stdio_argument(&self.fabric,p.ok_or(())?,n)?;
                if op==10{return Ok(kind);}match value{Value::Scalar(v)=>Ok(v),_=>Err(())}},
            _=>Err(()),
        }
    }
    pub(super) fn handle_stdio(&mut self,idx:usize,w:[u64;16],k:[Option<ScopedPointer>;6]) {
        if self.processes[idx].core.protected_syscall_image()!=Some((w,k)) || k[0].is_some() || k[3].is_some(){self.finish_process(idx,ProcessResult::ProtectionFault);return;}
        let mut s=match self.stdio_instance(idx){Ok(s)=>s,Err(_)=>{
            if w[0]==36{let _=self.processes[idx].core.commit_stdio_reference(w,k,None);}else{self.processes[idx].core.write_syscall_result(0,u64::MAX);}
            self.resume_from_trap(idx);return;
        }};
        if self.fabric.scoped_pointers.check_host_storage(s.storage,s.owner,self.fabric.scoped_pointers.revision()).is_err(){self.stdio_instances.push(s);self.finish_process(idx,ProcessResult::ProtectionFault);return;}
        let args=pointer(&w,&k,2).and_then(|p|pointer(&w,&k,4).map(|q|(p,q)));
        let ok=if w[0]==36{
            let result=args.and_then(|(p,q)|self.stdio_ref(idx,&mut s,p,q,w[1],w[6])).unwrap_or(None);
            self.processes[idx].core.commit_stdio_reference(w,k,result).is_ok()
        }else{
            let value=args.and_then(|(p,q)|self.stdio_value(idx,&mut s,p,q,w[1],w[6])).unwrap_or(u64::MAX);
            self.processes[idx].core.write_syscall_result(0,value);true
        };
        self.stdio_instances.push(s);
        if ok{self.resume_from_trap(idx);}else{self.finish_process(idx,ProcessResult::ProtectionFault);}
    }
    pub(super) fn discard_stdio_owned_by(&mut self,owner:AllocationOwner){
        let Some(i)=self.stdio_instances.iter().position(|s|s.owner==owner)else{return;};
        let mut s=self.stdio_instances.swap_remove(i);
        for e in s.entries.drain(..){if let Some(p)=e.token{let _=self.fabric.scoped_pointers.retire_opaque(p,owner);}}
        let storage=s.storage;drop(s);let _=self.fabric.scoped_pointers.release_host_storage(storage);
    }
}

#[cfg(test)] mod tests;
