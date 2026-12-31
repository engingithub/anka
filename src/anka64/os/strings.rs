//! TC134: byte admission/access and a context-owned tokenizer cursor.
use super::*;
use crate::anka64::scoped_pointers::ScopedPointer;

fn pointer(w:&[u64;16],k:&[Option<ScopedPointer>;6],reg:usize)->Result<ScopedPointer,()> {
    let p=k[reg/2].ok_or(())?;
    if w[reg..reg+2]!=p.words() {return Err(());}
    Ok(p)
}

impl Kernel {
    pub(super) fn handle_guest_string(&mut self,idx:usize,w:[u64;16],k:[Option<ScopedPointer>;6]) {
        let result=(||->Result<(),()> {
            let core=&mut self.processes[idx].core;
            if core.protected_syscall_image()!=Some((w,k)) || k[0].is_some() {return Err(());}
            if w[0]==SYS_STRING_STATE {
                if w[1]>2 {return Err(());}
                let p=if w[1]!=1 {
                    if k[1].is_some() || w[2..4]!=[0,0] {return Err(());}
                    if w[1]==0 { core.string_cursor() } else {
                        // No supplied index or selector can address a peer.
                        self.environment.and_then(|(owner,p)| {
                            (owner.process.slot==idx && core.heap_owner().ok()==Some(owner)).then_some(p)
                        })
                    }
                } else if k[1].is_none() && w[2..4]==[0,0] {None}
                    else {Some(pointer(&w,&k,2)?)};
                if let Some(p)=p {core.string_span(&self.fabric,p,0,false).map_err(|_|())?;}
                return core.commit_string_cursor(w,k,p);
            }
            let p=pointer(&w,&k,2)?;
            let value=if w[0]==SYS_BYTE_CHECK {
                if k[2].is_some() {return Err(());}
                match w[4] {
                    0|1=>{core.string_span(&self.fabric,p,w[1],w[4]==1).map_err(|_|())?;0},
                    2 if w[1]==1=>u64::from(core.string_byte(&mut self.fabric,p,None).map_err(|_|())?),
                    3 if w[1]<=255=>{core.string_byte(&mut self.fabric,p,Some(w[1] as u8)).map_err(|_|())?;0},
                    4 if w[1]==16=>{core.string_state_slot(&self.fabric,p).map_err(|_|())?;0},
                    // TC206. Classify a single readable, writable slot for
                    // dispatch only. No payload or token crosses this call.
                    // All subsequent typed and byte accesses reauthenticate.
                    6 if w[1]==16=>{
                        let src=core.syscall_read_span(&self.fabric,p,16).map_err(|_|())?;
                        let dst=core.syscall_write_span(&self.fabric,p,16).map_err(|_|())?;
                        if src!=dst {return Err(());}
                        if core.string_span(&self.fabric,p,16,false).is_ok() {0}
                        else {
                            core.string_state_slot(&self.fabric,p).map_err(|_|())?;
                            1
                        }
                    },
                    5 if w[1]==0=>{
                        core.string_span(&self.fabric,p,0,false).map_err(|_|())?;
                        u64::from(core.is_literal_start(p))
                    },
                    _=>return Err(()),
                }
            } else if w[0]==SYS_BYTE_PAIR {
                if k[3].is_some() {return Err(());}
                let source=pointer(&w,&k,4)?;
                let dst=core.string_span(&self.fabric,p,w[1],true).map_err(|_|())?;
                let src=core.string_span(&self.fabric,source,w[6],false).map_err(|_|())?;
                // Both incarnations are authenticated in this same borrow.
                let dend=dst.1.checked_add(w[1]).ok_or(())?;
                let send=src.1.checked_add(w[6]).ok_or(())?;
                if w[1]==0 || w[6]==0 || dst.0!=src.0 || dend<=src.1 || send<=dst.1 {0}
                else if dst.1<=src.1 {1} else {2}
            } else {return Err(());};
            core.write_syscall_result(0,value);Ok(())
        })();
        if result.is_err(){self.finish_process(idx,ProcessResult::ProtectionFault);}
        else{self.resume_from_trap(idx);}
    }
}
