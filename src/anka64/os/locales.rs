//! TC142 per-execution locale state. The guest library performs character and
//! Unicode algorithms; this service owns immutable handles and query lifetimes.
use super::*;
use crate::anka64::scoped_pointers::{ScopedPointer,heap::{AllocationOwner,HeapError,HeapReservation,HostStorageReservation}};
mod policy;
pub(crate) use policy::LocaleLimits;
mod identity;
const CATEGORIES:[&str;6]=["LC_CTYPE","LC_COLLATE","LC_NUMERIC","LC_MONETARY","LC_TIME","LC_MESSAGES"];
const CLASSES:[&str;12]=["alnum","alpha","blank","cntrl","digit","graph","lower","print","punct","space","upper","xdigit"];
#[derive(Clone,Copy,Debug,PartialEq,Eq)]
enum Kind {Global,Locale(u8),Class(u8,bool),Transform(u8,bool)}
#[derive(Clone,Copy,Debug)]
struct Handle {pointer:ScopedPointer,kind:Kind}
#[derive(Clone,Copy,Debug)]
struct Query {reservation:HeapReservation,object:ObjectId,pointer:ScopedPointer}
pub(super) struct Instance {
    pub(super) owner:AllocationOwner,limits:LocaleLimits,storage:HostStorageReservation,
    handles:Vec<Handle>,global:ScopedPointer,selection:u8,bound:Option<ScopedPointer>,query:Option<Query>,error:u64,
}
impl Instance {
    fn handle(&self,p:ScopedPointer)->Result<Kind,u64>{self.handles.iter().find(|h|h.pointer==p).map(|h|h.kind).ok_or(4)}
    fn profile(&self,p:Option<ScopedPointer>)->Result<u8,u64>{
        let p=p.or(self.bound);match p.map(|p|self.handle(p)).transpose()? {None|Some(Kind::Global)=>Ok(self.selection),Some(Kind::Locale(bits))=>Ok(bits),_=>Err(4)}
    }
    fn name(&self,name:&str)->Result<u8,u64>{
        let name=if name.is_empty(){if self.limits.default_utf8{"C.UTF-8"}else{"C"}}else{name};
        let value=match name {"C"|"POSIX"=>0,"C.UTF-8"=>63,_=>{
            let parts=name.split(';').collect::<Vec<_>>();if parts.len()!=6{return Err(4);}
            let mut result=0;for (i,(part,key)) in parts.iter().zip(CATEGORIES).enumerate(){
                let (k,v)=part.split_once('=').ok_or(4u64)?;if k!=key{return Err(4);}
                match v {"C"=>{},"C.UTF-8"=>result|=1<<i,_=>return Err(4)}
            }result
        }};
        if value&1!=0 && self.limits.table_bytes<identity::UNICODE_TABLE_BYTES{return Err(5);}Ok(value)
    }
    fn selection_name(bits:u8,category:usize)->Result<Vec<u8>,u64>{
        if category>6{return Err(4);}let mut value=if category<6 {if bits&(1<<category)==0{"C".into()}else{"C.UTF-8".into()}}
            else if bits==0 {String::from("C")}else if bits==63 {String::from("C.UTF-8")}else{
                CATEGORIES.iter().enumerate().map(|(i,k)|format!("{k}={}",if bits&(1<<i)==0{"C"}else{"C.UTF-8"})).collect::<Vec<_>>().join(";")
            }.into_bytes();value.push(0);Ok(value)
    }
}
fn pointer(w:&[u64;16],k:&[Option<ScopedPointer>;6],reg:usize)->Result<Option<ScopedPointer>,u64>{
    match k[reg/2] {Some(p) if w[reg..reg+2]==p.words()=>Ok(Some(p)),None if w[reg..reg+2]==[0,0]=>Ok(None),_=>Err(4)}
}
impl Kernel {
    fn create_locale_instance(&mut self,idx:usize)->Result<Instance,u64>{
        let limits=self.fabric.locale_limits;
        if self.locale_instances.len()>=limits.instances{return Err(5);}
        self.locale_instances.try_reserve_exact(1).map_err(|_|5u64)?;
        let key=ProcessKey{slot:idx,generation:self.processes[idx].generation};
        let owner=CurrentHeapProcess::from_processes(&self.processes,key).ok_or(4u64)?.owner();
        let account=match self.fabric.scoped_pointers.heap_account(owner){Some(a)=>a,None=>self.compiler_heap_account(key).map_err(|_|5u64)?};
        let charge=limits.handles.checked_mul(std::mem::size_of::<Handle>()).and_then(|n|n.checked_add(std::mem::size_of::<Instance>())).and_then(|n|n.checked_add(limits.name_bytes.checked_mul(2)?)).and_then(|n|n.checked_add(limits.staging_bytes)).ok_or(5u64)?;
        if charge>limits.retained_bytes{return Err(5);}
        let storage=self.fabric.scoped_pointers.reserve_host_storage(account,charge as u64,self.fabric.scoped_pointers.revision()).map_err(|_|5u64)?;
        let mut handles=Vec::new();if handles.try_reserve_exact(limits.handles).is_err() || handles.capacity()!=limits.handles {
            let _=self.fabric.scoped_pointers.release_host_storage(storage);return Err(5);
        }
        let global=match self.fabric.scoped_pointers.issue_opaque(owner){Ok(p)=>p,Err(_)=>{let _=self.fabric.scoped_pointers.release_host_storage(storage);return Err(5);}};
        handles.push(Handle{pointer:global,kind:Kind::Global});
        Ok(Instance{owner,limits,storage,handles,global,selection:0,bound:None,query:None,error:0})
    }
    fn locale_handle(&mut self,s:&mut Instance,kind:Kind,reuse:bool)->Result<ScopedPointer,u64>{
        if reuse {if let Some(h)=s.handles.iter().find(|h|h.kind==kind){return Ok(h.pointer);}}
        if s.handles.len()>=s.limits.handles{return Err(5);}
        let p=self.fabric.scoped_pointers.issue_opaque(s.owner).map_err(|_|5u64)?;
        s.handles.push(Handle{pointer:p,kind});Ok(p)
    }
    fn locale_name(&mut self,idx:usize,s:&Instance,p:Option<ScopedPointer>)->Result<Option<String>,u64>{
        let Some(p)=p else{return Ok(None);};let mut data=Vec::new();data.try_reserve_exact(s.limits.name_bytes).map_err(|_|5u64)?;
        if s.limits.name_bytes as u64>s.limits.work_steps{return Err(5);}
        for i in 0..s.limits.name_bytes {
            let q=self.processes[idx].core.add_application_pointer(&self.fabric,p,i as i64).map_err(|_|4u64)?;
            let byte=self.processes[idx].core.string_byte(&mut self.fabric,q,None).map_err(|_|4u64)?;
            if byte==0{return String::from_utf8(data).map(Some).map_err(|_|4);}
            data.push(byte);
        }Err(4)
    }
    fn locale_snapshot(&mut self,idx:usize,s:&mut Instance,payload:&[u8],cells:&[(u64,u64,u64)])->Result<ScopedPointer,u64>{
        if payload.is_empty() || payload.len()>s.limits.query_bytes || payload.len() as u64>s.limits.work_steps
            || (payload.len() as u64).checked_add(4095).is_none_or(|n|(n&!4095)>s.limits.work_steps)
            || payload.len().checked_add(cells.len()*64).is_none_or(|n|n>s.limits.staging_bytes){return Err(5);}
        let account=self.fabric.scoped_pointers.heap_account(s.owner).ok_or(4u64)?;
        let reservation=self.fabric.scoped_pointers.reserve_heap(account,payload.len() as u64,self.fabric.scoped_pointers.revision()).map_err(|_|5u64)?;
        let object=match self.fabric.attach_private_heap(reservation,s.owner,self.fabric.scoped_pointers.revision()) {Ok(o)=>o,Err(_)=>{let _=self.fabric.scoped_pointers.abort_heap(reservation);return Err(5);}};
        let attempt=(||->Result<ScopedPointer,HeapError>{
            let mut init=self.fabric.private_heap_initialization(reservation,s.owner,object,self.fabric.scoped_pointers.revision())?;
            while !init.is_complete(){let n=(init.rounded_bytes()-init.initialized_bytes()).min(4096);init=self.fabric.initialize_private_heap_chunk(init,s.owner,n,self.fabric.scoped_pointers.revision())?;}
            let current=CurrentHeapProcess::from_processes(&self.processes,s.owner.process).ok_or(HeapError::Owner)?;
            self.fabric.publish_locale_snapshot(&current,init,payload,cells)
        })();
        let p=match attempt{Ok(p)=>p,Err(_)=>{let _=self.fabric.close_attached_heap(reservation,s.owner,object);return Err(5);}};
        if let Some(old)=s.query.take(){
            // Ownership was checked at admission; closure cannot be delegated to the caller.
            if self.fabric.close_attached_heap(old.reservation,s.owner,old.object).is_err(){
                let _=self.fabric.close_attached_heap(reservation,s.owner,object);s.query=Some(old);return Err(5);
            }
        }
        s.query=Some(Query{reservation,object,pointer:p});let _=idx;Ok(p)
    }
    fn locale_reference(&mut self,idx:usize,s:&mut Instance,w:&[u64;16],k:&[Option<ScopedPointer>;6])->Result<Option<ScopedPointer>,u64>{
        if k[0].is_some(){return Err(4);}let handle=pointer(w,k,2)?;let arg=pointer(w,k,4)?;let op=w[1]&255;let option=w[1]>>8;
        if let Some(p)=handle {if self.fabric.scoped_pointers.opaque_owner(p)!=Some(s.owner){return Err(4);}s.handle(p)?;}
        match op {
            0=>{if handle.is_some()||arg.is_some()||option!=0{return Err(4);}Ok(Some(s.global))},
            1=>{
                if option&!63!=0{return Err(4);}let base=match handle {Some(p)=>match s.handle(p)?{Kind::Locale(v) if s.bound!=Some(p)=>v,_=>return Err(4)},None=>0};
                let name=self.locale_name(idx,s,arg)?;let selected=if option==0 {base}else{let name=name.ok_or(4u64)?;let profile=s.name(&name)?;(base&!(option as u8))|(profile&option as u8)};
                let p=self.locale_handle(s,Kind::Locale(selected),false)?;
                if let Some(base)=handle {self.fabric.scoped_pointers.retire_opaque(base,s.owner).map_err(|_|4u64)?;s.handles.retain(|h|h.pointer!=base);}
                Ok(Some(p))
            },
            2=>{if arg.is_some()||option!=0{return Err(4);}let p=handle.ok_or(4u64)?;let bits=s.profile(Some(p))?;self.locale_handle(s,Kind::Locale(bits),false).map(Some)},
            3=>{if arg.is_some()||option!=0{return Err(4);}let old=s.bound.unwrap_or(s.global);if let Some(p)=handle {s.bound=match s.handle(p)?{Kind::Global=>None,Kind::Locale(_)=>Some(p),_=>return Err(4)};}Ok(Some(old))},
            4=>{if arg.is_some()||option!=0{return Err(4);}let p=handle.ok_or(4u64)?;if s.bound==Some(p)||!matches!(s.handle(p)?,Kind::Locale(_)){return Err(4);}
                self.fabric.scoped_pointers.retire_opaque(p,s.owner).map_err(|_|4u64)?;s.handles.retain(|h|h.pointer!=p);Ok(None)},
            5|6=>{
                if option!=0{return Err(4);}if handle==Some(s.global){return Err(4);}let profile=s.profile(handle)?&1!=0;
                let name=self.locale_name(idx,s,arg)?.ok_or(4u64)?;
                let kind=if op==5 {let Some(code)=CLASSES.iter().position(|n|*n==name)else{return Ok(None);};Kind::Class(code as u8+1,profile)}
                    else{match name.as_str(){"tolower"=>Kind::Transform(1,profile),"toupper"=>Kind::Transform(2,profile),_=>return Ok(None)}};
                self.locale_handle(s,kind,true).map(Some)
            },
            7=>{
                if handle.is_some()||option>6{return Err(4);}let name=self.locale_name(idx,s,arg)?;let mut selected=s.selection;
                if let Some(name)=name {let bits=s.name(&name)?;selected=if option==6{bits}else{(selected&!(1<<option))|(bits&(1<<option))};}
                let bytes=Instance::selection_name(selected,option as usize)?;
                let p=self.locale_snapshot(idx,s,&bytes,&[])?;s.selection=selected;Ok(Some(p))
            },
            8=>{
                if handle.is_some()||arg.is_some()||option!=0{return Err(4);}let mut bytes=vec![0;179];bytes[160..174].fill(255);bytes[176..179].copy_from_slice(b".\0\0");
                let cells=(0..10).map(|i|((i*16) as u64,if i==0{176}else{178},if i==0{2}else{1})).collect::<Vec<_>>();
                self.locale_snapshot(idx,s,&bytes,&cells).map(Some)
            },
            9=>{
                if arg.is_some() || handle==Some(s.global){return Err(4);}let bits=s.profile(handle)?;
                let text=match option {0=>if bits&1==0{"ANSI_X3.4-1968"}else{"UTF-8"},1=>".",2=>"",3=>"^[yY]",4=>"^[nN]",5=>"-",6=>"%a %b %e %H:%M:%S %Y",7=>"%m/%d/%y",8=>"%H:%M:%S",9=>"AM",10=>"PM",_=>return Err(4)};
                let mut bytes=text.as_bytes().to_vec();bytes.push(0);self.locale_snapshot(idx,s,&bytes,&[]).map(Some)
            },
            _=>Err(4),
        }
    }
    fn locale_value(&self,s:&Instance,w:&[u64;16],k:&[Option<ScopedPointer>;6])->Result<u64,u64>{
        if k[0].is_some()||k[2].is_some()||w[5]!=0{return Err(4);}let p=pointer(w,k,2)?;
        if let Some(p)=p {if self.fabric.scoped_pointers.opaque_owner(p)!=Some(s.owner){return Err(4);}}
        Ok(match w[1] {
            0|13=>{if w[4]!=0{return Err(4);}if w[1]==13 && !matches!(p.map(|p|s.handle(p)),Some(Ok(Kind::Locale(_)))){return Err(4);}s.profile(p)? as u64},1=>s.error,
            2|3=>{let p=p.ok_or(4u64)?;let profile=w[4]&1!=0;if w[4]>63{return Err(4);}
                match (w[1],s.handle(p)?) {(2,Kind::Class(code,v))|(3,Kind::Transform(code,v)) if profile==v=>code as u64,_=>return Err(4)}},
            4=>s.limits.work_steps,
            8..=11=>{let profile=s.profile(p)?&1!=0;identity::PROFILES[usize::from(profile)][(w[1]-8) as usize]},
            12=>identity::UNICODE_TABLE_BYTES as u64,
            _=>return Err(4),
        })
    }
    pub(super) fn handle_locale(&mut self,idx:usize,w:[u64;16],k:[Option<ScopedPointer>;6]) {
        if self.processes[idx].core.protected_syscall_image()!=Some((w,k)) || !self.processes[idx].core.protected_application(){self.finish_process(idx,ProcessResult::ProtectionFault);return;}
        let owner=match self.processes[idx].core.heap_owner(){Ok(o)=>o,Err(_)=>{self.finish_process(idx,ProcessResult::ProtectionFault);return;}};
        let mut s=if let Some(i)=self.locale_instances.iter().position(|s|s.owner==owner){self.locale_instances.swap_remove(i)}else{
            match self.create_locale_instance(idx){Ok(s)=>s,Err(_)=>{self.finish_process(idx,ProcessResult::ProtectionFault);return;}}
        };
        if self.fabric.scoped_pointers.check_host_storage(s.storage,owner,self.fabric.scoped_pointers.revision()).is_err(){self.locale_instances.push(s);self.finish_process(idx,ProcessResult::ProtectionFault);return;}
        if !(w[0]==35 && w[1]==1){s.error=0;}
        let ok=if w[0]==34 {
            let p=match self.locale_reference(idx,&mut s,&w,&k){Ok(p)=>p,Err(e)=>{s.error=e;None}};
            self.processes[idx].core.commit_locale_reference(w,k,p).is_ok()
        }else{
            let result=match self.locale_value(&s,&w,&k){Ok(v)=>v,Err(e)=>{s.error=e;u64::MAX}};
            self.processes[idx].core.write_syscall_result(0,result);true
        };
        let cleanup=s.limits.cleanup_steps;self.locale_instances.push(s);
        for _ in 0..cleanup {if !self.advance_heap_cleanup(){break;}}
        if ok{self.resume_from_trap(idx);}else{self.finish_process(idx,ProcessResult::ProtectionFault);}
    }
    pub(super) fn discard_locales_owned_by(&mut self,owner:AllocationOwner){
        let Some(i)=self.locale_instances.iter().position(|s|s.owner==owner)else{return;};let mut s=self.locale_instances.swap_remove(i);
        if let Some(q)=s.query.take(){let _=self.fabric.close_attached_heap(q.reservation,owner,q.object);}
        for h in s.handles.drain(..){let _=self.fabric.scoped_pointers.retire_opaque(h.pointer,owner);}
        let storage=s.storage;drop(s);let _=self.fabric.scoped_pointers.release_host_storage(storage);
    }
}

#[cfg(test)] mod tests;
