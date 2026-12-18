//! Exact-image application entry policy. Raw entry never mints return authority.
use super::*;

#[derive(Clone,Copy)]
pub(super) struct ApplicationEntry {
    object:ObjectId, generation:Generation, code_size:u64, image_size:u64,
    lit_start:u64, entry:u64, callable:bool,
}

impl Kernel {
    /// Trusted runner policy after independent execution authorization. Bind the
    /// guest linker entry to one sealed publication, including its generation.
    pub(crate) fn select_callable_application_entry(&mut self,object:ObjectId,
        generation:Generation,code_size:u64,image_size:u64,entry:u64)->Result<(),()> {
        let lit_start=code_size.checked_add(7).ok_or(())? & !7;
        self.select_application_entry(object,generation,code_size,image_size,lit_start,entry,true)
    }

    /// Raw process entry keeps its explicit-exit ABI; it receives no CALL token.
    pub(crate) fn select_direct_application_entry(&mut self,object:ObjectId,
        generation:Generation,code_size:u64,image_size:u64,lit_start:u64,entry:u64)->Result<(),()> {
        self.select_application_entry(object,generation,code_size,image_size,lit_start,entry,false)
    }

    fn select_application_entry(&mut self,object:ObjectId,generation:Generation,
        code_size:u64,image_size:u64,lit_start:u64,entry:u64,callable:bool)->Result<(),()> {
        if self.application_entry_binding.is_some() || code_size==0 || code_size%4!=0
            || code_size>image_size || entry>=code_size || entry%4!=0
            || (lit_start==0 && code_size!=image_size)
            || (lit_start!=0 && (lit_start<code_size || lit_start>=image_size)) {return Err(());}
        let obj=self.fabric.objects.get(&object).ok_or(())?;
        if obj.state!=ObjectState::Sealed || obj.generation!=generation || obj.size!=image_size {
            return Err(());
        }
        let base=self.fabric.translate(object,0).ok_or(())?;
        if base.checked_add(image_size).is_none_or(|n|n>self.fabric.mem_size()as u64) {return Err(());}
        let bytes=self.fabric.read_physical(base,image_size);
        if callable && bytes[code_size as usize..lit_start as usize].iter().any(|&b|b!=0){return Err(());}
        let metadata=if lit_start==0 {&[][..]} else {&bytes[lit_start as usize..]};
        let program=crate::anka64::pointer_frames::ValidatedPointerProgram::from_image(
            &bytes[..code_size as usize],metadata).map_err(|_|())?;
        if let Some(program)=program {
            if entry%4!=0 || !program.frames.iter().any(|frame|frame.entry==entry) {return Err(());}
        } else if callable {return Err(());}
        self.application_entry_binding=Some(ApplicationEntry {
            object,generation,code_size,image_size,lit_start,entry,callable});
        Ok(())
    }

    pub(super) fn selected_application_startup(&self,desc:&ProcessImageDesc,layout:&ProcessLayout)
        ->Result<Option<(u64,Option<[u8;16]>)>,()> {
        let Some(bound)=self.application_entry_binding else{return Ok(None);};
        if desc.code_obj!=bound.object {return Ok(None);}
        let object=self.fabric.objects.get(&bound.object).ok_or(())?;
        if object.state!=ObjectState::Sealed || object.generation!=bound.generation
            || object.size!=bound.image_size || desc.code_offset!=0 || desc.entry!=0
            || desc.code_size!=bound.code_size || desc.lit_start!=bound.lit_start
            || desc.image_size!=bound.image_size {return Err(());}
        let target=layout.code_vaddr.checked_add(bound.entry).ok_or(())?;
        if !bound.callable {return Ok(Some((target,None)));}
        let pc=layout.trap_vaddr.checked_add(16).ok_or(())?;
        let bytes=launcher(pc,target)?;
        Ok(Some((pc,Some(bytes))))
    }
}

pub(crate) fn launcher(pc:u64,target:u64)->Result<[u8;16],()> {
    let delta=target as i128-pc as i128;
    let words=delta/4;
    if pc%4!=0 || target%4!=0 || delta%4!=0
        || words< -(1i128<<21) || words>=1i128<<21 {return Err(());}
    let mut a=Asm64::new();
    a.call(words as i32);a.mov(R1,R0);a.movi(R0,SYS_EXIT as i32);a.trap(0);
    a.to_bytes().try_into().map_err(|_|())
}

#[cfg(test)]
mod tests {
    use super::*;
    fn fixture()->(Kernel,ProcessImageDesc,ProcessLayout) {
        let mut a=Asm64::new();a.pframe(0);a.nop();a.movi(R0,42);a.nop();
        a.punframe();a.nop();a.ret();a.nop();
        let code=a.to_bytes();let n=code.len()as u64;let mut bytes=code;
        for w in [1345400887u64,6,n,1,0,n,16,0,0,0,0] {bytes.extend_from_slice(&w.to_le_bytes());}
        let mut f=Fabric::new(65536);let object=f.alloc_object("entry",bytes.len()as u64,ObjectKind::Memory);
        f.place_object(object,4096);assert!(f.initialize_object(object,0,&bytes));assert!(f.seal_object(object));
        let generation=f.objects[&object].generation;let mut k=Kernel::new(f);
        k.select_callable_application_entry(object,generation,n,bytes.len()as u64,0).unwrap();
        (k,ProcessImageDesc {code_obj:object,code_offset:0,code_size:n,lit_start:n,
            image_size:bytes.len()as u64,entry:0},
            ProcessLayout {code_vaddr:0,stack_vaddr:0x1000,stack_size:0x1000,trap_vaddr:0x2000})
    }
    #[test]
    fn c4_startup_real_call_targets_main_and_passes_return_value_to_exit() {
        let pc=0x14010u64;let target=0x2000u64;let b=launcher(pc,target).unwrap();
        let ins:Vec<_>=b.chunks_exact(4).map(|w|decode(u32::from_le_bytes(w.try_into().unwrap()))).collect();
        assert_eq!(ins[0].desc.semantics,crate::anka64::desc::Sem::Call);
        assert_eq!(pc as i128+ins[0].imm as i128*4,target as i128);
        assert_eq!((ins[1].rd,ins[1].rs1),(R1,R0));
        assert_eq!((ins[2].rd,ins[2].imm),(R0,SYS_EXIT as i64));
        assert_eq!(ins[3].desc.semantics,crate::anka64::desc::Sem::Trap);
    }
    #[test]
    fn c4_startup_rejects_unaligned_and_unencodable_targets() {
        for (pc,target) in [(1,0),(0,2),(0,1<<23),((1<<23)+4,0),(u64::MAX,0)] {
            assert!(launcher(pc,target).is_err());
        }
        assert!(launcher(1<<23,0).is_ok());
        assert!(launcher(0,(1<<23)-4).is_ok());
    }
    #[test]
    fn c4_startup_selection_binds_exact_current_image_and_geometry() {
        let(k,mut d,l)=fixture();
        assert!(k.selected_application_startup(&d,&l).unwrap().is_some());
        d.entry=8;assert!(k.selected_application_startup(&d,&l).is_err());d.entry=0;
        d.code_offset=8;assert!(k.selected_application_startup(&d,&l).is_err());d.code_offset=0;
        d.code_size+=8;assert!(k.selected_application_startup(&d,&l).is_err());d.code_size-=8;
        d.lit_start+=8;assert!(k.selected_application_startup(&d,&l).is_err());d.lit_start-=8;
        d.image_size+=8;assert!(k.selected_application_startup(&d,&l).is_err());d.image_size-=8;
        let mut k=k;k.fabric.objects.get_mut(&d.code_obj).unwrap().generation=Generation(99);
        assert!(k.selected_application_startup(&d,&l).is_err());
    }
    #[test]
    fn c4_startup_selection_does_not_retarget_other_images_or_replace_policy() {
        let(mut k,mut d,l)=fixture();let generation=k.fabric.objects[&d.code_obj].generation;
        assert!(k.select_callable_application_entry(d.code_obj,generation,d.code_size,d.image_size,0).is_err());
        d.code_obj=ObjectId(999);
        assert!(k.selected_application_startup(&d,&l).unwrap().is_none());
        let fresh=Kernel::new(Fabric::new(65536));
        assert!(fresh.selected_application_startup(&d,&l).unwrap().is_none());
    }
}

#[cfg(test)]
mod tc123_tests {
    use super::*;
    use crate::anka64::{ankald::{AnkaldLinkedImage,publish_linked_image},
        dev_shell::DevelopmentArtifactRegistry,
        dev_runner::{self,DeveloperExecutionAuthority,DevelopmentRunConfig},
        placement::PhysicalPlacementManager};

    fn image()->AnkaldLinkedImage {
        let mut a=Asm64::new();
        for value in [99,42] {
            a.pframe(if value==99 {0}else{1});a.nop();a.movi(R0,value);a.nop();
            a.punframe();a.nop();a.ret();a.nop();
        }
        let mut bytes=a.to_bytes();let code_size=bytes.len()as u64;
        for w in [1345400887u64,6,code_size,2,0,32,16,0,32,64,16,0,0,0,0] {
            bytes.extend_from_slice(&w.to_le_bytes());
        }
        AnkaldLinkedImage{bytes,code_size,lit_start:code_size,entry:32,process_slots_observed:1}
    }
    fn placed()->(Fabric,PhysicalPlacementManager,crate::anka64::ankald::LinkedArtifact) {
        let mut f=Fabric::with_application_heap(0x1000000).unwrap();
        let mut p=PhysicalPlacementManager::new(0x10000,0x700000).unwrap();
        let a=publish_linked_image(&mut f,&mut p,"tc123",&image()).unwrap();(f,p,a)
    }
    #[test]
    fn tc123_nonzero_callable_entry_runs_selected_function_on_each_fresh_process() {
        let(mut f,mut p,a)=placed();let mut registry=DevelopmentArtifactRegistry::new();
        registry.register_linked_application(&f,&a).unwrap();
        assert_eq!(registry.get("rebuilt-application").unwrap().entry,32);
        let exec=DeveloperExecutionAuthority::provision();
        assert!(dev_runner::run_registered_c_application_with_config(&registry,None,&mut f,&mut p,
            "rebuilt-application",DevelopmentRunConfig::default()).is_err());
        for _ in 0..2 {
            let run=dev_runner::run_registered_c_application_with_config(&registry,Some(&exec),&mut f,&mut p,
                "rebuilt-application",DevelopmentRunConfig::default()).unwrap();
            assert_eq!(run.child_result,ProcessResult::Exited(42));
        }
        // Raw entry has no caller: it must not silently inherit callable policy.
        let run=dev_runner::run_registered_artifact(&registry,Some(&exec),&mut f,&mut p,"rebuilt-application").unwrap();
        assert_eq!(run.child_result,ProcessResult::ProtectionFault);
    }
    #[test]
    fn tc123_selection_rejects_interior_metadata_unaligned_and_wrapped_entries() {
        for entry in [4,8,40,64,72,u64::MAX] {
            let(f,_,a)=placed();let mut k=Kernel::new(f);
            assert!(k.select_callable_application_entry(a.key.object,a.key.generation,a.code_size,a.logical_size,entry).is_err());
            assert!(k.application_entry_binding.is_none());
        }
    }
    #[test]
    fn tc123_exact_nonzero_binding_does_not_allow_reselection_or_generation_change() {
        let(f,_,a)=placed();let mut k=Kernel::new(f);
        k.select_callable_application_entry(a.key.object,a.key.generation,a.code_size,a.logical_size,32).unwrap();
        assert!(k.select_callable_application_entry(a.key.object,a.key.generation,a.code_size,a.logical_size,0).is_err());
        let d=ProcessImageDesc{code_obj:a.key.object,code_offset:0,code_size:a.code_size,
            lit_start:a.lit_start,image_size:a.logical_size,entry:0};
        let l=ProcessLayout{code_vaddr:4096,stack_vaddr:8192,stack_size:4096,trap_vaddr:16384};
        let (pc,bytes)=k.selected_application_startup(&d,&l).unwrap().unwrap();
        let bytes=bytes.unwrap();let call=decode(u32::from_le_bytes(bytes[..4].try_into().unwrap()));
        assert_eq!(pc as i128+call.imm as i128*4,4096+32);
        k.fabric.objects.get_mut(&a.key.object).unwrap().generation=Generation(a.key.generation.0+1);
        assert!(k.selected_application_startup(&d,&l).is_err());
    }
    #[test]
    fn tc123_raw_nonzero_entry_exits_without_a_callable_launcher() {
        let mut a=Asm64::new();a.halt();a.nop();a.movi(R1,23);a.movi(R0,SYS_EXIT as i32);a.trap(0);a.nop();
        let bytes=a.to_bytes();let n=bytes.len()as u64;
        let image=AnkaldLinkedImage{bytes,code_size:n,lit_start:0,entry:8,process_slots_observed:1};
        let mut f=Fabric::new(0x1000000);let mut p=PhysicalPlacementManager::new(0x10000,0x700000).unwrap();
        let a=publish_linked_image(&mut f,&mut p,"raw",&image).unwrap();let mut registry=DevelopmentArtifactRegistry::new();
        registry.register_linked_application(&f,&a).unwrap();
        let exec=DeveloperExecutionAuthority::provision();
        assert_eq!(dev_runner::run_registered_artifact(&registry,Some(&exec),&mut f,&mut p,"rebuilt-application")
            .unwrap().child_result,ProcessResult::Exited(23));
    }
    #[test]
    fn tc123_raw_protected_entry_initializes_selected_frame_without_call_authority() {
        let mut a=Asm64::new();
        a.pframe(0);a.nop();a.movi(R0,99);a.nop();a.punframe();a.nop();a.ret();a.nop();
        a.pframe(1);a.nop();a.movi(R1,23);a.nop();a.movi(R0,SYS_EXIT as i32);a.nop();
        a.trap(0);a.nop();a.punframe();a.nop();a.ret();a.nop();
        let mut bytes=a.to_bytes();let n=bytes.len()as u64;
        for w in [1345400887u64,6,n,2,0,32,16,0,32,n,16,0,0,0,0] {bytes.extend_from_slice(&w.to_le_bytes());}
        let image=AnkaldLinkedImage{bytes,code_size:n,lit_start:n,entry:32,process_slots_observed:1};
        let mut f=Fabric::with_application_heap(0x1000000).unwrap();
        let mut p=PhysicalPlacementManager::new(0x10000,0x700000).unwrap();
        let a=publish_linked_image(&mut f,&mut p,"raw-protected",&image).unwrap();
        let mut registry=DevelopmentArtifactRegistry::new();registry.register_linked_application(&f,&a).unwrap();
        let exec=DeveloperExecutionAuthority::provision();
        assert_eq!(dev_runner::run_registered_artifact(&registry,Some(&exec),&mut f,&mut p,"rebuilt-application")
            .unwrap().child_result,ProcessResult::Exited(23));
    }

}
