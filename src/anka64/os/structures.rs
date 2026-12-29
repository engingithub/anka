//! Register automatic aggregate initialization, derive members and commit typed
//! copies. Descriptor bytes describe layout; they never grant pointer authority.
use super::*;
use crate::anka64::scoped_pointers::ScopedPointer;
fn pointer(w:&[u64;16],k:&[Option<ScopedPointer>;6],reg:usize)->Result<ScopedPointer,()> {
    let p=k[reg/2].ok_or(())?;
    if w[reg..reg+2]!=p.words(){return Err(());}
    Ok(p)
}
fn difference_stride(w: &[u64;16], k: &[Option<ScopedPointer>;6]) -> Result<u64, ()> {
    if k[2].is_some() || w[5] != 0 || w[4] == 0 { return Err(()); }
    Ok(w[4])
}
impl Kernel {
    pub(super) fn handle_guest_aggregate(&mut self,idx:usize,w:[u64;16],k:[Option<ScopedPointer>;6]) {
        #[cfg(test)]
        let snapshot = crate::anka64::userspace_rebuild::structures_tests::partial_store::before(
            &self.processes[idx].core, &self.fabric, &w, &k,
        );
        let result=(||->Result<(),()> {
            let core=&mut self.processes[idx].core;
            if core.protected_syscall_image()!=Some((w,k)) || k[0].is_some(){return Err(());}
            if matches!(w[1],4|5) {return core.change_local_lifetime(&mut self.fabric,w,k);}
            let dst=pointer(&w,&k,2)?;
            match w[1] {
                14 => {
                    // TC169. Saved pairs R2 and R6, scalar stride R4, reserved R5.
                    let stride = difference_stride(&w, &k)?;
                    let right = pointer(&w, &k, 6)?;
                    let result = core.protected_pointer_difference(&self.fabric, dst, right, stride)?;
                    core.write_syscall_result(0, result);
                    return Ok(());
                },
                10..=13 => {
                    let right = pointer(&w, &k, 4)?;
                    let result = core.protected_pointer_order(&self.fabric, w[1], dst, right)?;
                    core.write_syscall_result(0, result);
                    return Ok(());
                }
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
                7|8|9=>{
                    if k[2].is_some() || k[3].is_some() || (w[1]!=9 && (w[5]!=0 || w[7]!=0))
                        || (w[1]==9 && w[5]==0)
                        || (w[1]==7 && w[6]!=0){return Err(());}
                    let result=core.checked_bit_field(&mut self.fabric,dst,w[4],(w[1]!=7).then_some(w[6]),w[5],w[7])?;
                    core.write_syscall_result(0,result);return Ok(());
                },
                6=>{
                    if k[2].is_some(){return Err(());}
                    let descriptor=pointer(&w,&k,6)?;
                    let header=core.aggregate_region(&self.fabric,descriptor,24,false)?;
                    let bytes=self.fabric.aggregate_bytes(header)?;
                    let size=u64::from_le_bytes(bytes[8..16].try_into().map_err(|_|())?);
                    let count=u64::from_le_bytes(bytes[16..24].try_into().map_err(|_|())?);
                    if count==0 || count>self.fabric.structure_limits.shape_records as u64 {return Err(());}
                    let length=count.checked_mul(24).and_then(|n|n.checked_add(25)).ok_or(())?;
                    core.string_span(&self.fabric,descriptor,length,false).map_err(|_|())?;
                    let desc=core.aggregate_region(&self.fabric,descriptor,length,false)?;
                    if length>self.fabric.structure_limits.scratch_bytes as u64{return Err(());}
                    let bytes=self.fabric.aggregate_bytes(desc)?.to_vec();
                    let region=core.aggregate_region(&self.fabric,dst,size,false)?;
                    let view=self.fabric.union_view(dst,core.domain,core.context_identity(),region,&bytes,w[4] as usize)?;
                    return core.commit_aggregate_view(w,k,view);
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
                    let magic=u64::from_le_bytes(self.fabric.aggregate_bytes(region)?[0..8].try_into().map_err(|_|())?);
                    if magic==142 {
                        let raw=self.fabric.aggregate_bytes(region)?;
                        let size=u64::from_le_bytes(raw[8..16].try_into().map_err(|_|())?);
                        if length>self.fabric.structure_limits.scratch_bytes as u64{return Err(());}
                        let bytes=raw.to_vec();
                        let target=core.aggregate_region(&self.fabric,dst,size,true)?;
                        let src=if w[1]==3 {let p=pointer(&w,&k,4)?;self.fabric.check_union_active(p)?;Some(core.aggregate_region(&self.fabric,p,size,false)?)}else{if k[2].is_some(){return Err(());}None};
                        self.fabric.union_aggregate_copy(dst,core.domain,core.context_identity(),target,src,&bytes)?;
                    } else {
                    self.fabric.with_aggregate_shape(core.context_identity(),region,|fabric,shape| {
                        let target=core.aggregate_region(fabric,dst,shape.size as u64,true)?;
                        if w[1]==3 {fabric.check_union_active(pointer(&w,&k,4)?)?;}
                        let src=if w[1]==3 {Some(core.aggregate_region(fabric,pointer(&w,&k,4)?,shape.size as u64,false)?)}
                            else {if k[2].is_some(){return Err(());}None};
                        if dst.union_guard()!=0 {
                            fabric.aggregate_copy_selected(target,src,shape)?;
                            fabric.commit_union_copy(dst,shape.size,shape.leaves());Ok(())
                        }else{fabric.aggregate_copy(target,src,shape)}
                    })?;
                    }
                },
                _=>return Err(()),
            }
            core.write_syscall_result(0,0);Ok(())
        })();
        #[cfg(test)]
        if let Some(snapshot) = snapshot {
            snapshot.finish(&self.fabric, result.is_ok());
        }
        if result.is_err(){self.finish_process(idx,ProcessResult::ProtectionFault);}
        else {self.resume_from_trap(idx);}
    }
}

#[cfg(test)]
#[test]
fn tc168_saved_order_operands_require_both_tags_and_exact_words() {
    let mut registry = crate::anka64::scoped_pointers::ScopedPointers::new(1);
    let scope = registry.enter_scope().unwrap();
    let p = registry.register(scope, 1, 0, 8, true).unwrap();
    for reg in [2, 4, 6] {
        let mut words = [0; 16];
        let mut kinds = [None; 6];
        words[reg..reg+2].copy_from_slice(&p.words());
        assert!(pointer(&words, &kinds, reg).is_err());
        kinds[reg/2] = Some(p);
        assert_eq!(pointer(&words, &kinds, reg), Ok(p));
        for lane in [reg, reg+1] {
            words[lane] ^= 1;
            assert!(pointer(&words, &kinds, reg).is_err());
            words[lane] ^= 1;
        }
    }
}

#[test]
fn tc169_saved_stride_requires_plain_nonzero_scalar() {
    let mut words = [0; 16];
    let mut kinds = [None; 6];
    assert_eq!(difference_stride(&words, &kinds), Err(()));
    words[4] = 24;
    assert_eq!(difference_stride(&words, &kinds), Ok(24));
    words[5] = 1;
    assert_eq!(difference_stride(&words, &kinds), Err(()));
    let mut registry = crate::anka64::scoped_pointers::ScopedPointers::new(1);
    let scope = registry.enter_scope().unwrap();
    let p = registry.register(scope, 1, 0, 8, true).unwrap();
    words[4..6].copy_from_slice(&p.words());
    kinds[2] = Some(p);
    assert_eq!(difference_stride(&words, &kinds), Err(()));
}
