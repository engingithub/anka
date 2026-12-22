//! TC145 typed inspection of an existing TC144 cursor. Ordinary va_arg stays exact.
use super::*;
use crate::anka64::{calls::Value,scoped_pointers::ScopedPointer};
impl Anka64Core {
    pub(crate) fn stdio_argument(&self,fabric:&Fabric,p:ScopedPointer,index:u64)->Result<(u64,Value),()> {
        if fabric.scoped_pointers.opaque_owner(p)!=Some(self.heap_owner().map_err(|_|())?){return Err(());}
        let saved=self.saved_event_contexts.last().ok_or(())?;
        let state=saved.image.as_ref().and_then(|i|i.frames.as_ref()).ok_or(())?;
        if state.context!=self.context_id || state.domain!=self.domain
            || fabric.objects.get(&state.code_object).is_none_or(|o|
                o.state!=ObjectState::Sealed || o.generation!=state.code_generation){return Err(());}
        let cursor=state.calls.cursors.iter().find(|c|c.token==p).ok_or(())?;
        let call=state.calls.invocations.iter().find(|c|c.lease==cursor.lease).ok_or(())?;
        if !call.variadic || cursor.index<call.fixed{return Err(());}
        let index=cursor.index.checked_add(usize::try_from(index).map_err(|_|())?).ok_or(())?;
        let (_,site)=state.program.calls.site(call.site.ok_or(())?).ok_or(())?;
        let ty=site.arguments.get(index).ok_or(())?;
        let word=|at|u64::from_le_bytes(ty[at..at+8].try_into().unwrap());
        let (tag,depth,qual)=(word(0),word(8),word(80));
        // Descriptor/function/aggregate pointers are never serialized as %p.
        if tag==4 || depth>1 || word(88)!=0{return Err(());}
        let kind=if depth==0 {if !matches!(tag,1|10..=14){return Err(());}tag}
            else {if !matches!(tag,1..=3|5..=14){return Err(());}256+tag+((qual&12)<<8)};
        let value=*call.values.get(index).ok_or(())?;
        if let Value::Pointer(Some(p))=value {self.check_application_pointer(fabric,p).map_err(|_|())?;}
        if (depth==0)!=matches!(value,Value::Scalar(_)){return Err(());}
        Ok((kind,value))
    }
    pub(crate) fn commit_stdio_reference(&mut self,w:[u64;16],k:[Option<ScopedPointer>;6],p:Option<ScopedPointer>)->Result<(),()> {
        if w[0]!=36 || self.protected_syscall_image()!=Some((w,k)){return Err(());}
        let saved=self.saved_event_contexts.last_mut().ok_or(())?;
        if saved.result_consumed || saved.scalar_results.iter().any(Option::is_some){return Err(());}
        let image=saved.image.as_mut().ok_or(())?;let words=p.map(|p|p.words()).unwrap_or([0,0]);
        image.words[0]=words[0];image.words[1]=words[1];image.kinds[0]=p;saved.result_consumed=true;Ok(())
    }
}
