//! TC140 lifetime/initialization checks against the actual Fabric and core.
use super::*;
use crate::anka64::pointer_frames::ValidatedPointerProgram;
fn fixture()->(Fabric,Anka64Core,ValidatedPointerProgram,ObjectId){fixture_value(42)}
fn fixture_value(value:u64)->(Fabric,Anka64Core,ValidatedPointerProgram,ObjectId){
    fixture_geometry(value,false)
}
fn fixture_geometry(value:u64,odd:bool)->(Fabric,Anka64Core,ValidatedPointerProgram,ObjectId){
    let (mut f,text,_,domain,c)=setup();f.register_agent(c.agent,AgentKind::Cpu(CoreId(0)),domain);
    let mut a=Asm64::new();a.pframe(0);a.nop();a.nop();a.movi(R0,29);a.trap(0);a.nop();
    a.pmov(R4,R0);a.nop();a.punframe();a.nop();a.ret();a.nop();
    let mut code=a.to_bytes();if odd {code.truncate(44);}
    let length=code.len() as u64;
    let mut meta=Vec::new();
    let mut put=|words:&[u64]|{for n in words{meta.extend(n.to_le_bytes());}};
    put(&[1345400887,7,length,1,0,length,16,0,0,4,1]);
    put(&[0,8,8,1,0,0,0,value]);
    put(&[1,16,16,0,1,1,0,0,0,0,0,0,0,0,8,0]); // const pointer -> scalar
    put(&[2,16,16,1,1,1,0,0,0,0,0,2,0,0,16,0]); // self pointer
    put(&[3,16,16,1,1,0,0,0,0,0]); // semantic null
    put(&[16,0]);drop(put);
    let program=ValidatedPointerProgram::from_image(&code,&meta).unwrap().unwrap();
    f.write_physical(0,&code);f.write_physical(48,&meta);seal_text(&mut f,text,domain);
    (f,c,program,text)
}
#[test]
fn tc143_static_admission_uses_aligned_metadata_after_odd_instruction_count(){
    let (mut f,mut c,program,_)=fixture_geometry(42,true);
    assert_eq!(program.code.len(),44);
    c.admit_pointer_program(&mut f,program,0,0x8000,0x9000).unwrap();
    c.install_pointer(R4,Some(c.static_pointers[0])).unwrap();
    assert_eq!(c.pointer_read(&mut f,R4,Width::Double).unwrap(),42u64.to_le_bytes());
    c.retire_all_pointer_frames(&mut f);
    assert!(c.pointer_read(&mut f,R4,Width::Double).is_err());
}
#[test]
fn tc140_static_state_survives_frames_and_is_revoked_on_death(){
    let (mut f,mut c,program,_)=fixture();
    c.admit_pointer_program(&mut f,program,0,0x8000,0x9000).unwrap();
    assert_eq!(c.pointer_frames.as_ref().unwrap().stack_low,0x8040);
    let saved=c.static_pointers[0];
    c.install_pointer(R4,Some(saved)).unwrap();
    assert_eq!(c.pointer_read(&mut f,R4,Width::Double).unwrap(),42u64.to_le_bytes());
    c.pointer_write(&mut f,R4,Width::Double,43u64.to_le_bytes().to_vec()).unwrap();
    c.pointer_load(&mut f,R6,0x8010).unwrap();
    assert_eq!(c.captured_pointer(R6).unwrap().unwrap().words(),saved.words());
    c.install_pointer(R8,Some(c.static_pointers[1])).unwrap();
    assert!(c.pointer_write(&mut f,R8,Width::Double,vec![0;8]).is_err());
    c.pointer_load(&mut f,R6,0x8020).unwrap();
    assert_eq!(c.captured_pointer(R6).unwrap().unwrap().words(),c.static_pointers[2].words());
    c.pointer_load(&mut f,R6,0x8030).unwrap();assert_eq!(c.captured_pointer(R6).unwrap(),None);
    c.enter_pointer_frame(&mut f,0).unwrap();c.pc=32;c.leave_pointer_frame(&mut f).unwrap();
    c.install_pointer(R4,Some(saved)).unwrap();
    assert_eq!(c.pointer_read(&mut f,R4,Width::Double).unwrap(),43u64.to_le_bytes());
    c.retire_all_pointer_frames(&mut f);assert!(c.pointer_read(&mut f,R4,Width::Double).is_err());
}
#[test]
fn tc140_simultaneous_instances_have_distinct_storage_and_identity(){
    let (mut f,mut a,program,text)=fixture();
    let data=f.alloc_object("second-stack",0x1000,ObjectKind::Memory);f.place_object(data,0x20000);
    let domain=f.create_domain();f.grant(domain,text,0,0x1000,Permissions::RX).unwrap();
    f.grant(domain,data,0,0x1000,Permissions::RW).unwrap();
    let mut b=Anka64Core::new(AgentId(2),domain);f.register_agent(b.agent,AgentKind::Cpu(CoreId(1)),domain);
    b.address_map.add(0,0x1000,text);b.address_map.add(0x8000,0x1000,data);
    a.admit_pointer_program(&mut f,program.clone(),0,0x8000,0x9000).unwrap();
    b.admit_pointer_program(&mut f,program,0,0x8000,0x9000).unwrap();
    assert_ne!(a.static_pointers[0].words()[0],b.static_pointers[0].words()[0]);
    a.install_pointer(R4,Some(a.static_pointers[0])).unwrap();
    b.install_pointer(R4,Some(b.static_pointers[0])).unwrap();
    a.pointer_write(&mut f,R4,Width::Double,99u64.to_le_bytes().to_vec()).unwrap();
    assert_eq!(b.pointer_read(&mut f,R4,Width::Double).unwrap(),42u64.to_le_bytes());
    a.retire_all_pointer_frames(&mut f);
    assert_eq!(b.pointer_read(&mut f,R4,Width::Double).unwrap(),42u64.to_le_bytes());
    b.retire_all_pointer_frames(&mut f);
}
#[test]
fn tc140_denial_and_changed_sealed_plan_do_not_admit(){
    for scenario in 0..3 {
        let (mut f,mut c,mut program,_)=fixture();
        if scenario==0{f.structure_limits.tracked_objects=3;}
        if scenario==1{f.structure_limits.scratch_bytes=1;}
        if scenario==2{program.statics.wire_bytes[0]^=1;}
        let before=f.read_physical(0x10000,0x1000).to_vec();
        assert!(c.admit_pointer_program(&mut f,program,0,0x8000,0x9000).is_err());
        assert!(c.pointer_frames.is_none());assert!(c.static_pointers.is_empty());
        assert_eq!(before,f.read_physical(0x10000,0x1000));
    }
}
#[test]
fn tc140_static_manifest_geometry_and_views_are_checked(){
    let (_,_,p,_)=fixture();let limits=crate::anka64::structures::StructureLimits::default();
    let mut closed=p.statics.clone();closed.objects[1].relocations[0].length=9;
    assert!(closed.validate_closed().is_err());
    assert_eq!(p.statics.backing_bytes().unwrap(),64);
    let mut small=limits;small.tracked_objects=3;
    // Parse the actual complete immutable metadata, including the framing prefix.
    let (f,_,_,_)=fixture();let meta=f.read_physical(48,72+p.statics.wire_bytes.len() as u64);
    // Static trailer starts after a 32-byte header, 32-byte frame, and 8-byte literal count.
    let exact=&meta[..72+p.statics.wire_bytes.len()];
    assert_eq!(crate::anka64::static_storage::StaticManifest::image_backing_bytes(exact,limits).unwrap(),64);
    assert!(crate::anka64::static_storage::StaticManifest::image_backing_bytes(exact,small).is_err());
}

#[test]
fn th141_errno_storage_context_isolation_and_retirement(){
    let (mut f,mut a,program,text)=fixture_value(0);
    let data=f.alloc_object("errno-peer-stack",0x1000,ObjectKind::Memory);f.place_object(data,0x20000);
    let domain=f.create_domain();f.grant(domain,text,0,0x1000,Permissions::RX).unwrap();
    f.grant(domain,data,0,0x1000,Permissions::RW).unwrap();
    let mut b=Anka64Core::new(AgentId(2),domain);f.register_agent(b.agent,AgentKind::Cpu(CoreId(1)),domain);
    b.address_map.add(0,0x1000,text);b.address_map.add(0x8000,0x1000,data);
    a.admit_pointer_program(&mut f,program.clone(),0,0x8000,0x9000).unwrap();
    b.admit_pointer_program(&mut f,program,0,0x8000,0x9000).unwrap();
    let saved=a.static_pointers[0];
    a.install_pointer(R4,Some(saved)).unwrap();b.install_pointer(R4,Some(b.static_pointers[0])).unwrap();
    assert_eq!(a.pointer_read(&mut f,R4,Width::Double).unwrap(),0u64.to_le_bytes());
    assert_eq!(b.pointer_read(&mut f,R4,Width::Double).unwrap(),0u64.to_le_bytes());
    a.pointer_write(&mut f,R4,Width::Double,4u64.to_le_bytes().to_vec()).unwrap();
    b.pointer_write(&mut f,R4,Width::Double,5u64.to_le_bytes().to_vec()).unwrap();
    assert_eq!(a.pointer_read(&mut f,R4,Width::Double).unwrap(),4u64.to_le_bytes());
    assert_eq!(b.pointer_read(&mut f,R4,Width::Double).unwrap(),5u64.to_le_bytes());
    b.install_pointer(R6,Some(saved)).unwrap();assert!(b.pointer_read(&mut f,R6,Width::Double).is_err());
    a.retire_all_pointer_frames(&mut f);
    assert!(a.pointer_write(&mut f,R4,Width::Double,6u64.to_le_bytes().to_vec()).is_err());
    assert_eq!(b.pointer_read(&mut f,R4,Width::Double).unwrap(),5u64.to_le_bytes());
    b.retire_all_pointer_frames(&mut f);
}
