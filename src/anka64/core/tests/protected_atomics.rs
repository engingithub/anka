//! PAT1 execution via sealed words, frame admission, step and real Fabric.
use super::*;
use crate::anka64::{
    atomic::{Error,Instruction,Limits,Op,Op::*},
    pointer_frames::{FrameManifest,LocalStorage,ValidatedPointerProgram},
};

fn ins(op:Op, bytes:u8) -> Instruction {
    Instruction{op,bytes,address:R0,result:(op!=Store).then_some(R4),
        input:(op!=Load).then_some(R6),extra:(op.cas()||op.scaled()).then_some(R8),
        flag:op.cas().then_some(R12)}
}

fn limits(cells:usize,ranks:u64) -> Limits {
    Limits{cells,ranks,storage_bytes:Fabric::protected_atomic_bytes(cells).unwrap()}
}

fn next(c:&mut Anka64Core,f:&mut Fabric) {
    let result=c.step(f);
    assert!(matches!(result,StepResult::Continue),"at {:#x}: {:?}",c.pc,result);
}

fn machine(ops:&[Instruction],ranks:u64) -> (Fabric,Anka64Core,ObjectId) {
    let (mut f,text,data,d,mut c)=setup();
    let mut a=Asm64::new();
    a.pframe(0);
    a.plocal(R0,0);
    a.plocal(R2,1);
    for &k in ops {a.pat(k).unwrap();}
    let exit=a.here() as u64*4;
    a.punframe();
    a.ret();
    let code=a.to_bytes();
    let manifest=FrameManifest{entry:0,end:code.len() as u64,size:64,exits:vec![exit],
        locals:vec![
            LocalStorage{offset:0,length:16,alignment:16,writable:true,pointer_slot:ops[0].bytes==16},
            LocalStorage{offset:16,length:32,alignment:16,writable:true,pointer_slot:false},
        ]};
    let program=ValidatedPointerProgram::validate(&code,vec![manifest]).unwrap();
    load_program(&mut f,&a);
    seal_text(&mut f,text,d);
    f.register_agent(c.agent,AgentKind::Cpu(CoreId(0)),d);
    f.grant(d,data,0,4096,Permissions(11)).unwrap();
    assert!(c.admit_pointer_program(&mut f,program.clone(),0,0x8000,0x9000).is_err());
    f.configure_protected_atomics(limits(2,ranks)).unwrap();
    c.admit_pointer_program(&mut f,program,0,0x8000,0x9000).unwrap();
    for _ in 0..3 {next(&mut c,&mut f);}
    (f,c,data)
}

fn denied(c:&mut Anka64Core,f:&mut Fabric,reason:FaultReason) {
    let before=(c.r,c.pointer_pairs,c.pc,f.atomic_progress(),f.last_atomic_event());
    let flags=(c.flags.z,c.flags.n,c.flags.c,c.flags.v);
    let bytes=f.read_physical(0x10fc0,32).to_vec();
    let StepResult::Fault(fault)=c.step(f) else {panic!("expected fault")};
    assert_eq!(fault.reason,reason);
    assert_eq!((c.flags.z,c.flags.n,c.flags.c,c.flags.v),flags);
    assert_eq!((c.r,c.pointer_pairs,c.pc,f.atomic_progress(),f.last_atomic_event()),before);
    assert_eq!(f.read_physical(0x10fc0,32),bytes.as_slice());
}

#[test]
fn pat01_encoding_and_explicit_capacity() {
    let mut f=Fabric::new(64);
    let mut low=limits(1,1);
    low.storage_bytes-=1;
    assert_eq!(f.configure_protected_atomics(low),Err(Error::Capacity));
    assert!(!f.protected_atomics_enabled());
    assert!(Fabric::protected_atomic_bytes(usize::MAX).is_none());
    f.configure_protected_atomics(limits(1,1)).unwrap();
    assert_eq!(f.configure_protected_atomics(limits(1,2)),Err(Error::Busy));
    for k in [ins(Load,1),ins(WeakCas,16),ins(Nand,8),ins(Forward,16)] {
        let w=k.encode().unwrap();
        assert_eq!(Instruction::decode(w),Some(k));
        assert!(disassemble(&decode(w)).starts_with("pat."));
    }
    for bad in [
        Instruction{address:1,..ins(Load,8)},Instruction{input:Some(1),..ins(Add,8)},
        Instruction{flag:Some(7),..ins(Cas,16)},Instruction{flag:Some(4),..ins(Cas,8)},
        Instruction{result:Some(12),..ins(Load,16)},Instruction{extra:None,..ins(Forward,16)},
        ins(Load,3),ins(And,16),ins(AddressOr,8),
    ] {assert_eq!(bad.encode(),None);}
    let w=ins(Load,8).encode().unwrap();
    assert!(decode(w|63).is_illegal());
    assert!(decode(w&!(15<<6)).is_illegal());
}

#[test]
fn pat02_grants_rechecked_and_legacy_paths_excluded() {
    let (mut f,mut c,data)=machine(&[ins(Load,8)],10);
    let d=c.domain;
    f.domains.get_mut(&d).unwrap().capabilities.retain(|e|e.cap.object()!=data);
    for bits in [3,8,43] {f.grant(d,data,0,4096,Permissions(bits)).unwrap();}
    assert_eq!(c.reserve_protected_atomic(&mut f,0,8,Permissions(9),true),Err(Error::Authority));
    f.grant(d,data,0xfc0,8,Permissions(9)).unwrap();
    let epoch=c.reserve_protected_atomic(&mut f,0,8,Permissions(9),false).unwrap();
    denied(&mut c,&mut f,FaultReason::NoCapability);
    assert!(!f.try_write_physical(0x10fbf,&[1,2]));
    assert!(c.pointer_write(&mut f,R0,Width::Byte,vec![1]).is_err());
    assert!(!f.move_object(data,0x20000));
    assert!(!f.seal_object(data));
    f.revoke_atomic_grant(epoch).unwrap();
    assert!(f.revoke_atomic_grant(epoch).is_err());
    denied(&mut c,&mut f,FaultReason::NoCapability);
    f.revoke(data);
    assert_eq!(f.atomic_progress().unwrap().cells,0);
}

#[test]
fn pat03_cas_mismatch_hit_alias_and_rank_exhaustion() {
    let cas=Instruction{result:Some(R8),flag:Some(R6),..ins(Cas,1)};
    let (mut f,mut c,_)=machine(&[ins(Store,1),cas,cas,ins(Load,1)],3);
    c.pointer_add(&f,R0,R0,7).unwrap();
    c.reserve_protected_atomic(&mut f,0,1,Permissions(11),false).unwrap();
    c.write_register(6,0x1fe);
    next(&mut c,&mut f);
    c.write_register(8,1);
    next(&mut c,&mut f);
    assert_eq!((c.r[8],c.r[6]),(254,0));
    assert_eq!(f.last_atomic_event().unwrap().writer,1);
    c.write_register(8,0xfffe);
    c.write_register(6,254);
    next(&mut c,&mut f);
    assert_eq!((c.r[8],c.r[6]),(254,1));
    assert_eq!(f.last_atomic_event().unwrap().writer,3);
    assert_eq!(f.atomic_progress().unwrap().writes,2);
    assert_eq!(f.read_physical(0x10fc0,9),&[0,0,0,0,0,0,0,254,0]);
    denied(&mut c,&mut f,FaultReason::AtomicRankExhausted);
}

#[test]
fn pat04_operand_kind_alignment_and_register_invalidation() {
    let (mut f,mut c,data)=machine(&[ins(Add,4),ins(Load,4)],8);
    c.pointer_add(&f,R0,R0,1).unwrap();
    assert_eq!(c.reserve_protected_atomic(&mut f,0,4,Permissions(11),true),Err(Error::Alignment));
    c.pointer_add(&f,R0,R0,-1).unwrap();
    c.reserve_protected_atomic(&mut f,0,4,Permissions(11),true).unwrap();
    c.pointer_move(&f,R6,R2).unwrap();
    denied(&mut c,&mut f,FaultReason::ArithmeticOperandKind);
    c.write_register(6,1);
    c.pointer_move(&f,R4,R2).unwrap();
    next(&mut c,&mut f);
    assert!(c.pointer_pairs[2].is_none());
    f.domains.get_mut(&c.domain).unwrap().capabilities.retain(|e|e.cap.object()!=data);
    denied(&mut c,&mut f,FaultReason::NoCapability);
}

#[test]
fn pat06_exact_view_null_reservation_and_event_image() {
    let (mut f,mut c,data)=machine(&[ins(Store,16),ins(Cas,16),ins(Load,16)],8);
    assert_eq!(c.reserve_protected_atomic(&mut f,0,8,Permissions(11),true),Err(Error::Kind));
    c.reserve_protected_atomic(&mut f,0,16,Permissions(11),false).unwrap();
    let p=c.captured_pointer(R2).unwrap().unwrap();
    let view=p.narrow(8,8).unwrap();
    c.install_pointer(R6,Some(view)).unwrap();
    next(&mut c,&mut f);
    c.install_pointer(R6,None).unwrap();
    c.pointer_add(&f,R8,R2,8).unwrap();
    next(&mut c,&mut f);
    assert_eq!(c.r[12],1);
    assert_eq!(c.captured_pointer(R4).unwrap(),Some(view));
    assert!(c.pointer_add(&f,R10,R4,9).is_err());
    let pc=c.pc;
    c.enter_event(EventFrame{return_pc:pc,return_privilege:Privilege::User,
        interrupts_were_enabled:true,cause:EventCause::TimerInterrupt});
    assert_eq!(c.event_return(),Some(pc));
    assert_eq!(c.captured_pointer(R4).unwrap(),Some(view));
    assert!(c.pointer_store(&mut f,R2,0x8fc0).is_err());
    assert!(c.pointer_write(&mut f,R0,Width::Byte,vec![1]).is_err());
    let q=crate::anka64::fabric::request(CPU0,c.domain,data,0xfc0,Width::Double,AccessKind::Atomic);
    assert!(f.execute_atomic_xchg(q,vec![0;8]).is_err());
    next(&mut c,&mut f);
    assert_eq!(c.captured_pointer(R4).unwrap(),None);
    next(&mut c,&mut f);
    assert_eq!(f.atomic_progress().unwrap().cells,0);
}

#[test]
fn pat06_mismatch_rejects_forged_desired() {
    let (mut f,mut c,_)=machine(&[ins(WeakCas,16)],4);
    c.reserve_protected_atomic(&mut f,0,16,Permissions(11),true).unwrap();
    c.pointer_move(&f,R8,R2).unwrap();
    c.write_register(6,c.r[2]);
    denied(&mut c,&mut f,FaultReason::ArithmeticOperandKind);
}

#[test]
fn pat06_checked_scale_and_one_past() {
    let (mut f,mut c,_)=machine(&[ins(Store,16),ins(Forward,16),ins(Load,16),ins(Forward,16)],8);
    c.reserve_protected_atomic(&mut f,0,16,Permissions(11),false).unwrap();
    c.pointer_move(&f,R6,R2).unwrap();
    next(&mut c,&mut f);
    c.write_register(6,2);
    c.write_register(8,16);
    next(&mut c,&mut f);
    next(&mut c,&mut f);
    assert_eq!(c.r[5],32);
    assert!(c.pointer_read(&mut f,R4,Width::Byte).is_err());
    c.write_register(6,1u64<<60);
    denied(&mut c,&mut f,FaultReason::InvalidSpan);
}

#[test]
fn pat08_two_cpus_recurring_and_interrupted_waiter() {
    let rounds=std::env::var("ANKA_AT08_ROUNDS").unwrap_or_else(|_|"64".into()).parse::<usize>().unwrap();
    assert!(rounds>0);
    let (mut f,text,stack,d,mut a)=setup();
    let other=f.alloc_object("cpu1-stack",4096,ObjectKind::Memory);
    let shared=f.alloc_object("shared",4096,ObjectKind::Memory);
    assert!(f.place_object(other,0x20000) && f.place_object(shared,0x30000));
    let d2=f.create_domain();
    f.grant(d2,other,0,4096,Permissions::RW).unwrap();
    f.grant(d2,shared,0,4096,Permissions(11)).unwrap();
    f.grant(d,shared,0,4096,Permissions(11)).unwrap();
    let mut b=Anka64Core::new(AgentId(1),d2);
    b.address_map.add(0,4096,text);
    b.address_map.add(0x8000,4096,other);
    let mut asm=Asm64::new();
    asm.pframe(0);
    asm.pat(ins(Add,8)).unwrap();
    asm.bcc(Cond::Al,-1);
    asm.punframe();
    asm.ret();
    let bytes=asm.to_bytes();
    let program=ValidatedPointerProgram::validate(&bytes,vec![FrameManifest{
        entry:0,end:20,size:16,exits:vec![12],locals:vec![]}]).unwrap();
    load_program(&mut f,&asm);
    seal_text(&mut f,text,d);
    f.grant(d2,text,0,4096,Permissions::RX).unwrap();
    f.configure_protected_atomics(limits(1,u64::MAX)).unwrap();
    for c in [&mut a,&mut b] {
        c.address_map.add(0xa000,4096,shared);
        f.register_agent(c.agent,AgentKind::Cpu(CoreId(c.agent.0)),c.domain);
    }
    for c in [&mut a,&mut b] {
        c.admit_pointer_program(&mut f,program.clone(),0,0x8000,0x9000).unwrap();
        next(c,&mut f);
        let scope=f.scoped_pointers.enter_scope_for(c.context_id).unwrap();
        c.register_local_pointer(&mut f,scope,R0,0xa000,8,true).unwrap();
        c.write_register(6,1);
    }
    assert_ne!(stack,other);
    a.reserve_protected_atomic(&mut f,R0,8,Permissions(11),true).unwrap();
    let mut count=0;
    for i in 0..rounds {
        if i%2==0 {
            a.enter_event(EventFrame{return_pc:4,return_privilege:Privilege::User,
                interrupts_were_enabled:true,cause:EventCause::TimerInterrupt});
        }
        next(&mut b,&mut f);
        assert_eq!(b.r[4],count);
        count+=1;
        next(&mut b,&mut f);
        if i%2==0 {assert_eq!(a.event_return(),Some(4));}
        next(&mut a,&mut f);
        assert_eq!(a.r[4],count);
        count+=1;
        next(&mut a,&mut f);
        assert_eq!(f.atomic_progress().unwrap().rank,count);
    }
    assert_eq!(f.read_physical(0x30000,8),&count.to_le_bytes());
    eprintln!("PAT1 alternating rounds={rounds} completed={count} both CPUs served");
}

/// One row per fresh frame. Both the initial store and the tested operation
/// go through fetch and execute. No oracle values are supplied to this test.
#[test]
#[ignore = "requires AT08 corpus and trace paths"]
fn pat08_export() {
    use std::io::Write;
    let input=std::fs::read_to_string(std::env::var_os("AT08_VECTORS").unwrap()).unwrap();
    let mut out=std::fs::File::create(std::env::var_os("AT08_TRACE").unwrap()).unwrap();
    let mut rows=0;
    for line in input.lines() {
        let mut fields=line.split_ascii_whitespace();
        let id=fields.next().unwrap();
        let word=u32::from_str_radix(fields.next().unwrap(),16).unwrap();
        let op=Instruction::decode(word).unwrap();
        let raw:[u64;3]=fields.map(|s|s.parse::<u64>().unwrap()).collect::<Vec<_>>().try_into().unwrap();
        let [initial,y,x]=raw;
        let n=op.bytes;
        let (mut f,mut c,_)=machine(&[ins(Store,n),op],8);
        let grant=c.reserve_protected_atomic(&mut f,0,n,Permissions(11),false).unwrap();
        let root=c.captured_pointer(R2).unwrap().unwrap();
        let value=|v:u64| if v==u64::MAX {None} else {
            Some(f.scoped_pointers.add(root,c.domain.0,v as i64).unwrap())
        };
        let initial_p=if n==16 {value(initial)} else {None};
        let input_p=if n==16 && !op.op.address() {value(y)} else {None};
        let expected_p=if n==16 && op.op.cas() {value(x)} else {None};
        if n==16 {c.install_pointer(R6,initial_p).unwrap();} else {c.write_register(6,initial);}
        next(&mut c,&mut f);
        if n==16 && !op.op.address() {c.install_pointer(R6,input_p).unwrap();}
        else {c.write_register(6,y);}
        if n==16 && op.op.cas() {c.install_pointer(R8,expected_p).unwrap();}
        else {c.write_register(8,x);}
        c.write_register(12,9);
        let before=(c.r,c.pointer_pairs,c.pc);
        let result=c.step(&mut f);
        let (status,old,flag)=match result {
            StepResult::Continue=>{
                assert_eq!(c.pc,before.2+4);
                let old=if op.result.is_none() {
                        assert_eq!((c.r,c.pointer_pairs),(before.0,before.1));
                        "-".to_owned()
                    }
                    else if n==16 {
                        c.captured_pointer(R4).unwrap().map_or("null".to_owned(),|p|{
                            assert_eq!(p.words()[0],root.words()[0]);
                            p.words()[1].to_string()
                        })
                    } else {
                        assert!(c.pointer_pairs[2].is_none());
                        c.r[4].to_string()
                    };
                let flag=if op.op.cas() {c.r[12].to_string()} else {
                    assert_eq!(c.r[12],9); "-".to_owned()
                };
                ("ok".to_owned(),old,flag)
            }
            StepResult::Fault(record)=>{
                assert_eq!(before,(c.r,c.pointer_pairs,c.pc));
                (record.reason.to_string(),"-".to_owned(),"-".to_owned())
            }
            _=>panic!("unexpected halt"),
        };
        let (bits,pos,tag)=f.pat_test_cell(grant);
        let memory=if n==16 {
            assert_eq!(tag.map_or([0,0],|p|p.words()),[bits,pos]);
            tag.map_or("null".to_owned(),|p|{
                assert_eq!(p.words()[0],root.words()[0]);
                pos.to_string()
            })
        } else {assert!(tag.is_none());bits.to_string()};
        let event=f.last_atomic_event().unwrap();
        let progress=f.atomic_progress().unwrap();
        writeln!(out,"{id}\t{status}\t{old}\t{flag}\t{memory}\t{}\t{}\t{}",
            progress.rank,event.writer,progress.writes).unwrap();
        rows+=1;
    }
    assert!(rows>0);
    eprintln!("AT08 MCPUR rows={rows}");
}

#[test]
fn pat08_prepared_dma_cannot_publish_through_a_new_reservation() {
    let (mut f,mut c,_)=machine(&[ins(Load,8)],2);
    let shared=f.alloc_object("shared-dma",64,ObjectKind::Memory);
    assert!(f.place_object(shared,0x30000));
    f.grant(c.domain,shared,0,64,Permissions(11)).unwrap();
    let device=f.create_domain();
    f.register_agent(DMA0,AgentKind::Dma,device);
    f.grant(device,shared,0,64,Permissions::RW).unwrap();
    c.address_map.add(0xa000,64,shared);
    let scope=f.scoped_pointers.enter_scope_for(c.context_id).unwrap();
    c.register_local_pointer(&mut f,scope,R0,0xa008,8,true).unwrap();
    let request=crate::anka64::fabric::dma_request(DMA0,device,shared,7,2,AccessKind::Write);
    let ticket=f.submit(request,Some(vec![0xaa,0xbb]));
    f.advance(ticket);
    f.advance(ticket);
    assert!(matches!(f.transaction(ticket).state,TxState::Prepared));
    c.reserve_protected_atomic(&mut f,0,8,Permissions(11),true).unwrap();
    f.advance(ticket);
    assert!(matches!(f.transaction(ticket).state,TxState::Faulted));
    assert_eq!(f.read_physical(0x30007,2),&[0,0]);
    next(&mut c,&mut f);
    assert_eq!(c.r[4],0);
    assert_eq!(f.atomic_progress().unwrap().writes,0);
}
