//! Register automatic aggregate initialization, derive members and commit typed
//! copies. Descriptor bytes describe layout; they never grant pointer authority.
use super::*;
use crate::anka64::scoped_pointers::ScopedPointer;
fn pointer(w:&[u64;16],k:&[Option<ScopedPointer>;6],reg:usize)->Result<ScopedPointer,()> {
    let p=k[reg/2].ok_or(())?;
    if w[reg..reg+2]!=p.words(){return Err(());}
    Ok(p)
}
impl Kernel {
    pub(super) fn handle_guest_aggregate(&mut self,idx:usize,w:[u64;16],k:[Option<ScopedPointer>;6]) {
        let result=(||->Result<(),()> {
            let core=&mut self.processes[idx].core;
            if core.protected_syscall_image()!=Some((w,k)) || k[0].is_some(){return Err(());}
            if matches!(w[1],4|5) {return core.change_local_lifetime(&mut self.fabric,w,k);}
            let dst=pointer(&w,&k,2)?;
            match w[1] {
                0=>{
                    if k[2].is_some() || k[3].is_some(){return Err(());}
                    let region=core.aggregate_region(&self.fabric,dst,w[4],true)?;
                    self.fabric.register_aggregate(dst,core.domain,core.context_identity(),region)?;
                },
                1=>{
                    if k[2].is_some() || k[3].is_some(){return Err(());}
                    let p=core.aggregate_view(&self.fabric,dst,w[4],w[6])?;
                    return core.commit_aggregate_view(w,k,p);
                },
                2|3=>{
                    let descriptor=pointer(&w,&k,6)?;
                    core.string_span(&self.fabric,descriptor,24,false).map_err(|_|())?;
                    let header=core.aggregate_region(&self.fabric,descriptor,24,false)?;
                    let bytes=self.fabric.aggregate_bytes(header)?;
                    let count=u64::from_le_bytes(bytes[16..24].try_into().map_err(|_|())?);
                    if count==0 || count>self.fabric.structure_limits.shape_records as u64 {return Err(());}
                    let length=count.checked_mul(24).and_then(|n|n.checked_add(25)).ok_or(())?;
                    core.string_span(&self.fabric,descriptor,length,false).map_err(|_|())?;
                    let region=core.aggregate_region(&self.fabric,descriptor,length,false)?;
                    self.fabric.with_aggregate_shape(core.context_identity(),region,|fabric,shape| {
                        let dst=core.aggregate_region(fabric,dst,shape.size as u64,true)?;
                        let src=if w[1]==3 {Some(core.aggregate_region(fabric,pointer(&w,&k,4)?,shape.size as u64,false)?)}
                            else {if k[2].is_some(){return Err(());}None};
                        fabric.aggregate_copy(dst,src,shape)
                    })?;
                },
                _=>return Err(()),
            }
            core.write_syscall_result(0,0);Ok(())
        })();
        if result.is_err(){self.finish_process(idx,ProcessResult::ProtectionFault);}
        else {self.resume_from_trap(idx);}
    }
}
