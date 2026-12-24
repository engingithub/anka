//! TC134 protection checks independent of native C diagnostics.
use super::*;
use crate::anka64::pointer_frames::ValidatedPointerProgram;

#[test]
fn tc143_literal_admission_uses_aligned_metadata_after_odd_instruction_count() {
    let (mut f,text,_,domain,mut c)=setup();
    f.register_agent(c.agent,AgentKind::Cpu(CoreId(0)),domain);
    let mut a=Asm64::new();a.pframe(0);a.movi(R0,29);a.trap(0);a.punframe();a.ret();
    let code=a.to_bytes();assert_eq!(code.len(),20);
    let words=[1345400887u64,7,20,1,0,20,16,0,1,8,4];
    let mut meta:Vec<_>=words.into_iter().flat_map(u64::to_le_bytes).collect();
    meta.extend_from_slice(b"abc\0\0\0\0\0");meta.extend_from_slice(&[0;16]);
    let program=ValidatedPointerProgram::from_image(&code,&meta).unwrap().unwrap();
    f.write_physical(0,&code);f.write_physical(20,&[0;4]);f.write_physical(24,&meta);
    seal_text(&mut f,text,domain);
    c.admit_pointer_program(&mut f,program,0,0x8000,0x9000).unwrap();
    let pointer=c.literal_pointers[0];
    assert_eq!(c.string_byte(&mut f,pointer,None).unwrap(),b'a');
    assert!(c.string_byte(&mut f,pointer,Some(b'z')).is_err());
    c.retire_all_pointer_frames(&mut f);
    assert!(c.string_span(&f,pointer,0,false).is_err());
}

#[test]
fn tc134_empty_spans_authenticate_without_byte_rights() {
    let (mut f,_,data,domain,mut c)=setup();
    f.register_agent(c.agent,AgentKind::Cpu(CoreId(0)),domain);
    let scope=f.scoped_pointers.enter_scope_for(c.context_id).unwrap();
    c.register_local_pointer(&mut f,scope,R4,0x8000,4,false).unwrap();
    let p=c.captured_pointer(R4).unwrap().unwrap();
    let end=f.scoped_pointers.add(p,domain.0,4).unwrap();
    f.domains.get_mut(&domain).unwrap().capabilities.clear();
    assert_eq!(c.string_span(&f,end,0,true).unwrap(),(data,4));
    assert!(c.string_span(&f,p,1,false).is_err());
    assert!(c.string_span(&f,p,1,true).is_err());
    assert!(c.string_span(&f,p,u64::MAX,false).is_err());
    f.scoped_pointers.leave_scope(scope).unwrap();
    assert!(c.string_span(&f,end,0,false).is_err());
}

#[test]
fn tc134_string_access_rejects_partial_and_stale_pointer_cells() {
    let (mut f,_,_,domain,mut c)=setup();
    f.register_agent(c.agent,AgentKind::Cpu(CoreId(0)),domain);
    let target_scope=f.scoped_pointers.enter_scope_for(c.context_id).unwrap();
    c.register_local_pointer(&mut f,target_scope,R6,0x8040,16,true).unwrap();
    let target=c.captured_pointer(R6).unwrap().unwrap();
    let source_scope=f.scoped_pointers.enter_scope_for(c.context_id).unwrap();
    c.register_local_pointer(&mut f,source_scope,R4,0x8000,4,true).unwrap();
    c.pointer_store(&mut f,R4,0x8040).unwrap();
    let before=f.read_physical(0x10040,16).to_vec();
    for stale in [false,true] {
        if stale {f.scoped_pointers.leave_scope(source_scope).unwrap();}
        for byte in 0..16 {
            let at=f.scoped_pointers.add(target,domain.0,byte).unwrap();
            assert!(c.string_span(&f,at,0,true).is_ok());
            assert!(c.string_byte(&mut f,at,None).is_err());
            assert!(c.string_byte(&mut f,at,Some(0)).is_err());
        }
        assert_eq!(f.read_physical(0x10040,16),before.as_slice());
    }
}

#[test]
fn tc134_write_only_byte_destination_and_revalidation() {
    let (mut f,_,data,domain,mut c)=setup();
    f.register_agent(c.agent,AgentKind::Cpu(CoreId(0)),domain);
    let scope=f.scoped_pointers.enter_scope_for(c.context_id).unwrap();
    c.register_local_pointer(&mut f,scope,R4,0x8000,4,true).unwrap();
    let p=c.captured_pointer(R4).unwrap().unwrap();
    f.domains.get_mut(&domain).unwrap().capabilities.clear();
    f.grant(domain,data,0,4,Permissions::WRITE).unwrap();
    assert!(c.string_byte(&mut f,p,None).is_err());
    c.string_byte(&mut f,p,Some(65)).unwrap();
    assert_eq!(f.read_physical(0x10000,1),b"A");
    // A previously successful preflight does not authorize the next write.
    assert!(c.string_span(&f,p,4,true).is_ok());
    f.domains.get_mut(&domain).unwrap().capabilities.clear();
    assert!(c.string_byte(&mut f,p,Some(66)).is_err());
    assert_eq!(f.read_physical(0x10000,1),b"A");
}

fn literal_fixture()->(Fabric,Anka64Core,ValidatedPointerProgram,ObjectId) {
    let (mut f,text,_,domain,c)=setup();
    f.register_agent(c.agent,AgentKind::Cpu(CoreId(0)),domain);
    let mut a=Asm64::new();
    a.pframe(0);a.nop();a.nop();a.movi(R0,29);a.trap(0);a.nop();
    a.pmov(R4,R0);a.nop();a.punframe();a.nop();a.ret();a.nop();
    let code=a.to_bytes();assert_eq!(code.len(),48);
    let words=[1345400887u64,7,48,1,0,48,16,0,1,16,4];
    let mut meta:Vec<_>=words.iter().flat_map(|w|w.to_le_bytes()).collect();
    meta.extend_from_slice(b"abc\0\0\0\0\0");meta.extend_from_slice(&[0;16]);
    let program=ValidatedPointerProgram::from_image(&code,&meta).unwrap().unwrap();
    f.write_physical(0,&code);f.write_physical(code.len() as u64,&meta);
    seal_text(&mut f,text,domain);(f,c,program,text)
}

#[test]
fn tc134_literal_pointer_survives_frame_return_but_not_process_retirement() {
    let (mut f,mut c,program,_)=literal_fixture();
    c.admit_pointer_program(&mut f,program,0,0x8000,0x9000).unwrap();
    let p=c.literal_pointers[0];
    assert_eq!(c.string_byte(&mut f,p,None).unwrap(),97);
    assert!(c.string_byte(&mut f,p,Some(0)).is_err());
    for _ in 0..5 {assert!(matches!(c.step(&mut f),StepResult::Continue));}
    let (words,kinds)=c.protected_syscall_image().unwrap();
    let mut wrong=words;wrong[1]=1;
    assert!(c.commit_literal_reference(&f,wrong,kinds).is_err());
    c.commit_literal_reference(&f,words,kinds).unwrap();
    assert!(c.commit_literal_reference(&f,words,kinds).is_err());
    c.pc=c.event_return().unwrap();
    assert_eq!(c.captured_pointer(R0).unwrap(),Some(p));
    // Return retires the automatic frame, not its process-lifetime literal.
    c.pc=32;c.leave_pointer_frame(&mut f).unwrap();
    assert_eq!(c.string_byte(&mut f,p,None).unwrap(),97);
    c.retire_all_pointer_frames(&mut f);
    assert!(c.string_span(&f,p,0,false).is_err());
}

#[test]
fn tc134_literal_image_bytes_and_generation_are_pinned() {
    let (mut f,mut c,program,text)=literal_fixture();
    let mut wrong=program.clone();wrong.literals[0].bytes[0]=88;
    let before=format!("{:?}",f.scoped_pointers);
    assert!(c.admit_pointer_program(&mut f,wrong,0,0x8000,0x9000).is_err());
    assert_eq!(format!("{:?}",f.scoped_pointers),before);
    assert!(c.literal_scope.is_none());
    c.admit_pointer_program(&mut f,program,0,0x8000,0x9000).unwrap();
    let p=c.literal_pointers[0];
    let generation=f.objects[&text].generation;
    f.objects.get_mut(&text).unwrap().generation=Generation(generation.0+1);
    assert!(c.string_span(&f,p,0,false).is_err());
    c.retire_all_pointer_frames(&mut f);
}

#[test]
fn tc134_token_cursor_is_context_owned_single_use_and_does_not_extend_lifetime() {
    let (mut f,mut c,_)=protected_frame_fixture();
    c.enter_pointer_frame(&mut f,0).unwrap();c.lookup_pointer_local(&f,R4,0).unwrap();
    let p=c.captured_pointer(R4).unwrap().unwrap();
    c.write_register(0,32);c.write_register(1,1);c.install_pointer(R2,Some(p)).unwrap();
    c.enter_event(EventFrame{return_pc:4,return_privilege:Privilege::User,
        interrupts_were_enabled:true,cause:EventCause::Syscall});
    let (w,k)=c.protected_syscall_image().unwrap();
    c.commit_string_cursor(w,k,Some(p)).unwrap();
    assert!(c.commit_string_cursor(w,k,Some(p)).is_err());
    assert_eq!(c.string_cursor(),Some(p));
    let other=Anka64Core::new(c.agent,c.domain);assert!(other.string_cursor().is_none());
    c.retire_all_pointer_frames(&mut f); // Includes suspended event frames.
    assert!(c.string_cursor().is_none());assert!(c.string_span(&f,p,0,false).is_err());
}

#[test]
fn ba155_atomic_byte_rules_and_unchanged_scalar_access() {
    let (mut f,_,data,domain,mut c)=setup();
    f.register_agent(c.agent,AgentKind::Cpu(CoreId(0)),domain);
    let scope=f.scoped_pointers.enter_scope_for(c.context_id).unwrap();
    c.register_local_pointer(&mut f,scope,R2,0x8000,32,true).unwrap();
    c.write_register(1,255);c.write_register(4,3);
    assert_eq!(c.checked_byte_instruction(&mut f,true).unwrap(),0);
    c.write_register(1,1);c.write_register(4,2);
    assert_eq!(c.checked_byte_instruction(&mut f,false).unwrap(),255);
    c.write_register(1,256);c.write_register(4,3);
    assert!(c.checked_byte_instruction(&mut f,true).is_err());
    assert_eq!(f.read_physical(0x10000,1),&[255]);
    c.register_local_pointer(&mut f,scope,R6,0x8000,1,true).unwrap();
    c.pointer_store(&mut f,R6,0x8010).unwrap();
    let p=c.captured_pointer(R2).unwrap().unwrap();
    let overlap=f.scoped_pointers.add(p,domain.0,17).unwrap();
    c.install_pointer(R2,Some(overlap)).unwrap();
    let before=f.read_physical(0x10010,16).to_vec();
    c.write_register(1,1);c.write_register(4,2);
    assert!(c.checked_byte_instruction(&mut f,false).is_err());
    c.write_register(4,3);
    assert!(c.checked_byte_instruction(&mut f,true).is_err());
    assert_eq!(f.read_physical(0x10010,16),before.as_slice());
    // Ordinary scalar reads retain their pre-BA155 semantics.
    assert!(c.pointer_read_payload(&mut f,R2,Width::Byte).is_ok());
    c.install_pointer(R2,Some(p)).unwrap();
    f.domains.get_mut(&domain).unwrap().capabilities.clear();
    assert!(c.checked_byte_instruction(&mut f,true).is_err());
    f.grant(domain,data,0,32,Permissions::RW).unwrap();
    f.scoped_pointers.leave_scope(scope).unwrap();
    assert!(c.checked_byte_instruction(&mut f,true).is_err());
    assert_eq!(f.read_physical(0x10000,1),&[255]);
}

#[test]
fn ba155_sealed_instruction_sites_execute_without_trap() {
    let aom=include_bytes!("../../../../scripts/fixtures/ba155-byte-sites.aom");
    let w=|at:usize|u64::from_le_bytes(aom[at..at+8].try_into().unwrap()) as usize;
    let code=&aom[w(32)..w(32)+w(40)];
    let meta=&aom[w(56)..w(56)+w(64)];
    let program=ValidatedPointerProgram::from_image(code,meta).unwrap().unwrap();
    let read=(0..code.len()).step_by(4).find(|&pc|program.calls.byte_site(pc as u64)==Some(2)).unwrap();
    let write=(0..code.len()).step_by(4).find(|&pc|program.calls.byte_site(pc as u64)==Some(3)).unwrap();
    assert!(write<read);
    // This fixture uses &s with a scalar local, so it requires no kernel
    // array-view service. Check every instruction, not just SYS_BYTE_CHECK.
    assert!(code.chunks_exact(4).all(|bytes|
        u32::from_le_bytes(bytes.try_into().unwrap())>>26!=57));
    // Validate exact words, scalar type and wire identity before execution.
    let mut wrong=code.to_vec();wrong[read]|=1;
    let (mut f,text,_,domain,mut c)=setup();
    if let Ok(Some(malformed))=ValidatedPointerProgram::from_image(&wrong,meta) {
        assert!(malformed.calls.validate(&wrong,&malformed.frames,f.compiler_run_config,&std::collections::BTreeSet::new()).is_err());
    }
    f.register_agent(c.agent,AgentKind::Cpu(CoreId(0)),domain);
    f.write_physical(0,code);f.write_physical(((code.len()+7)&!7) as u64,meta);
    seal_text(&mut f,text,domain);
    c.admit_pointer_program(&mut f,program,0,0x8000,0x9000).unwrap();
    for _ in 0..code.len()/4{
        if c.pc==read as u64 {break;}
        let pc=c.pc;
        assert!(matches!(c.step(&mut f),StepResult::Continue),"pc={pc:#x}");
        assert!(c.event_frames.is_empty() && c.privilege==Privilege::User,
            "unexpected event transition at pc={pc:#x}");
    }
    assert_eq!(c.pc,read as u64);
    assert!(matches!(c.step(&mut f),StepResult::Continue));
    assert_eq!(c.r[4],255);
    assert_eq!(c.pc,read as u64+4);
}
