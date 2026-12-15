//! TC138 syscall 33 modes 4/5 operate only on the suspended caller's manifest.
use super::*;
impl Anka64Core {
    pub(crate) fn change_local_lifetime(&mut self,fabric:&mut Fabric,
        words:[u64;16],kinds:[Option<super::super::scoped_pointers::ScopedPointer>;6])->Result<(),()> {
        if self.protected_syscall_image()!=Some((words,kinds)) || words[0]!=33
            || !matches!(words[1],4|5) || kinds[0].is_some() || kinds[1].is_some() || words[3]!=0 {return Err(());}
        let saved=self.saved_event_contexts.last().ok_or(())?;
        if saved.result_consumed || saved.scalar_results.iter().any(Option::is_some) {return Err(());}
        let image=saved.image.as_ref().ok_or(())?;
        let state=image.frames.as_ref().ok_or(())?;
        if state.context!=self.context_id || state.domain!=self.domain {return Err(());}
        let frame=state.active.last().ok_or(())?;
        if frame.call_depth!=image.return_stack.len() {return Err(());}
        let index=usize::try_from(words[2]).map_err(|_|())?;
        let pointer=*frame.locals.get(index).ok_or(())?;
        let next=fabric.change_local_lifetime(frame.scope,pointer,self.context_id,self.agent,self.domain,words[1]==4)?;
        let saved=self.saved_event_contexts.last_mut().unwrap();
        saved.image.as_mut().unwrap().frames.as_mut().unwrap().active.last_mut().unwrap().locals[index]=next;
        self.write_syscall_result(0,0);Ok(())
    }
}
