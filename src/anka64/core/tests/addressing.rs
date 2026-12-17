//! Actual instruction execution, independent arithmetic oracle and exact spans.
use super::*;
use crate::anka64::fabric::AuthResult;

#[derive(Debug, Clone, Copy)]
enum Op { Ldb, Stb, Ldh, Sth, Ld, St, Xchg }
const OPS: [Op; 7] = [Op::Ldb, Op::Stb, Op::Ldh, Op::Sth, Op::Ld, Op::St, Op::Xchg];
impl Op {
    fn width(self) -> Width {
        match self { Self::Ldb | Self::Stb => Width::Byte,
            Self::Ldh | Self::Sth => Width::Half, _ => Width::Double }
    }
    fn kind(self) -> AccessKind {
        match self { Self::Ldb | Self::Ldh | Self::Ld => AccessKind::Read,
            Self::Xchg => AccessKind::Atomic, _ => AccessKind::Write }
    }
    fn emit(self, a: &mut Asm64, dst: u8, disp: i32) {
        match self { Self::Ldb => a.ldb(dst,R4,disp), Self::Stb => a.stb(dst,R4,disp),
            Self::Ldh => a.ldh(dst,R4,disp), Self::Sth => a.sth(dst,R4,disp),
            Self::Ld => a.ld(dst,R4,disp), Self::St => a.st(dst,R4,disp),
            Self::Xchg => a.xchg(dst,R4,disp) }
    }
}
fn fixture(op: Op, dst: u8, disp: i32, permission: Permissions)
    -> (Fabric, ObjectId, ObjectId, Anka64Core) {
    let (mut f,text,data,dom,mut c)=setup();
    f.domains.get_mut(&dom).unwrap().capabilities.clear();
    f.grant(dom,data,0,0x1000,permission);
    let mut a=Asm64::new();op.emit(&mut a,dst,disp);a.nop();
    load_program(&mut f,&a);seal_text(&mut f,text,dom);
    f.write_physical(0x10000,&[0x91,0x82,0x73,0x64,0x55,0x46,0x37,0xa8,0xab,0xcd]);
    c.r[R0 as usize]=0xfedc_ba98_7654_3210;c.r[R4 as usize]=0x8000;
    c.flags=Flags{z:true,n:false,c:true,v:true};
    (f,text,data,c)
}
fn all_memory_rights() -> Permissions { Permissions(Permissions::RW.0 | Permissions::ATOMIC.0) }
fn translation_fault(f: &mut Fabric, c: &mut Anka64Core, width: Width, kind: AccessKind, fetches: usize) {
    let before=c.r;let flags=(c.flags.z,c.flags.n,c.flags.c,c.flags.v);
    let kinds=c.pointer_pairs;let pc=c.pc;let returns=c.return_stack.clone();let halted=c.halted;
    let memory=f.read_physical(0,0x11000).to_vec();let count=f.diagnostic_transaction_counts().0;
    let result=c.step(f);
    assert!(matches!(result,StepResult::Fault(ref fault) if fault.reason==FaultReason::TranslationFault
        && fault.width==width && fault.length==width.bytes() && fault.kind==kind && fault.pc==Some(pc)),"{result:?}");
    assert_eq!(c.r,before);assert_eq!(c.pointer_pairs,kinds);assert_eq!(c.pc,pc);
    assert_eq!((c.flags.z,c.flags.n,c.flags.c,c.flags.v),flags);
    assert_eq!(c.return_stack,returns);assert_eq!(c.halted,halted);
    assert_eq!(f.read_physical(0,0x11000),memory.as_slice());
    assert_eq!(f.diagnostic_transaction_counts().0,count+fetches);
    for i in count..count+fetches {
        assert_eq!(f.transaction(i).request.kind,AccessKind::Fetch);
        assert_eq!(f.transaction(i).state,TxState::Committed);
    }
}

#[test]
fn checked_addressing_signed_displacements_match_wide_integer_oracle() {
    let (_,_,data,_,mut c)=setup();c.address_map=AddressMap::new();
    c.address_map.add(0,u64::MAX,data);
    let bases=[0,1,7,8,131072,(1u64<<63)-1,1u64<<63,u64::MAX-8,u64::MAX-1,u64::MAX];
    let displacements=[i64::MIN,-131072,-8,-1,0,1,8,131071,i64::MAX];
    for base in bases {for displacement in displacements {for width in [Width::Byte,Width::Half,Width::Word,Width::Double] {
        let exact=i128::from(base)+i128::from(displacement);
        let expected=exact>=0 && exact+i128::from(width.bytes())<=i128::from(u64::MAX);
        for kind in [AccessKind::Read,AccessKind::Write,AccessKind::Atomic,AccessKind::Fetch] {
            let r=c.scalar_request(base,displacement,width,kind);
            assert_eq!(r.is_ok(),expected,"base={base} disp={displacement} width={width:?}");
            if let Ok(r)=r {assert_eq!(r.object,data);assert_eq!(r.offset,exact as u64);
                assert_eq!(r.width,width);assert_eq!(r.length,width.bytes());assert_eq!(r.kind,kind);}
        }
    }}}
}

#[test]
fn checked_addressing_cpu_wrap_cannot_reach_an_authorized_destination() {
    for op in OPS {for (base,disp) in [(u64::MAX,17i32),(0,-16i32)] {
        let (mut f,text,data,mut c)=fixture(op,R0,disp,all_memory_rights());
        c.address_map=AddressMap::new();c.address_map.add(0x4000,0x1000,text);
        c.address_map.add(0,0x1000,data);c.address_map.add(u64::MAX-0xfff,0xfff,data);
        c.pc=0x4000;c.r[R4 as usize]=base;
        let scope=f.scoped_pointers.enter_scope().unwrap();
        c.register_local_pointer(&mut f,scope,R0,0x80,8,true).unwrap();
        // Both wrapped destinations really are mapped and authorized. The
        // rejection must come from original address arithmetic, not permissions.
        let wrapped=base.wrapping_add(disp as i64 as u64);
        let request=c.scalar_request(wrapped,0,op.width(),op.kind()).unwrap();
        assert!(matches!(f.authorize(&request),AuthResult::Authorized(_)));
        translation_fault(&mut f,&mut c,op.width(),op.kind(),1);
    }}
}

#[test]
fn checked_addressing_cpu_valid_offsets_aliases_and_exact_widths() {
    for op in OPS {for dst in [R0,R4] {for disp in [-131072,-8,0,131071] {
        let (mut f,_,data,mut c)=fixture(op,dst,disp,all_memory_rights());
        // Keep the base nonnegative even at the largest positive I-format
        // displacement. The new mapping aliases the same data object.
        c.address_map.add(0x40000,0x1000,data);
        c.r[R4 as usize]=(0x40000i64-i64::from(disp)) as u64;
        let before=c.r;let memory=f.read_physical(0x10000,16).to_vec();
        let n=op.width().bytes() as usize;let mut old=[0u8;8];old[..n].copy_from_slice(&memory[..n]);
        let count=f.diagnostic_transaction_counts().0;
        assert!(matches!(c.step(&mut f),StepResult::Continue),"{op:?} disp={disp}");
        let mut expected=before;
        if op.kind()!=AccessKind::Write {expected[dst as usize]=u64::from_le_bytes(old);}
        assert_eq!(c.r,expected);assert_eq!(c.pc,4);
        assert_eq!((c.flags.z,c.flags.n,c.flags.c,c.flags.v),(true,false,true,true));
        let mut bytes=memory;
        if op.kind()!=AccessKind::Read {bytes[..n].copy_from_slice(&before[dst as usize].to_le_bytes()[..n]);}
        assert_eq!(f.read_physical(0x10000,16),bytes.as_slice());
        assert_eq!(f.diagnostic_transaction_counts().0,count+2);
        let tx=f.transaction(count+1);assert_eq!(tx.request.object,data);assert_eq!(tx.request.offset,0);
        assert_eq!(tx.request.width,op.width());assert_eq!(tx.request.length,n as u64);
        assert_eq!(tx.request.kind,op.kind());assert_eq!(tx.state,TxState::Committed);
        if op.kind()==AccessKind::Write {assert!(tx.read_data.is_none());}
    }}}
}

#[test]
fn checked_addressing_map_boundaries_overlap_and_object_offset() {
    let id=ObjectId(7);let mut m=AddressMap::new();m.add_at(100,8,id,32);
    assert_eq!(m.resolve_range_single_entry(100,8),Some((id,32)));
    assert_eq!(m.resolve(107),Some((id,39)));
    for (a,n) in [(100,0),(99,2),(108,1),(107,2),(u64::MAX,1)] {
        assert_eq!(m.resolve_range_single_entry(a,n),None);
    }
    for same in [true,false] {for reverse in [false,true] {
        let mut overlap=m.clone();overlap.add(104,1,if same{id}else{ObjectId(8)});
        if reverse {overlap.entries.reverse();}
        assert_eq!(overlap.resolve_range_single_entry(100,8),None);
        assert_eq!(overlap.resolve(104),None);
        assert_eq!(overlap.resolve(100),Some((id,32)));
    }}
    let mut joined=m.clone();joined.add_at(108,8,id,40);
    assert_eq!(joined.resolve_range_single_entry(104,8),None);
    assert_eq!(joined.resolve_range_single_entry(108,8),Some((id,40)));
    m.add(104,0,id);assert_eq!(m.resolve_range_single_entry(100,8),Some((id,32)));
    // Unrelated malformed high mapping cannot wrap into a low address.
    m.add(u64::MAX-4,8,id);assert_eq!(m.resolve(100),Some((id,32)));
    assert_eq!(m.resolve_range_single_entry(u64::MAX-6,4),None);
    let mut edge=AddressMap::new();edge.add_at(u64::MAX-8,8,id,u64::MAX-8);
    assert_eq!(edge.resolve_range_single_entry(u64::MAX-8,8),Some((id,u64::MAX-8)));
    assert_eq!(edge.resolve(u64::MAX),None);
    let mut bad=AddressMap::new();bad.add_at(100,8,id,u64::MAX);
    assert_eq!(bad.resolve(100),None);assert_eq!(bad.resolve(101),None);
    let mut duplicate=AddressMap::new();duplicate.add(100,8,id);duplicate.add(100,8,id);
    assert_eq!(duplicate.resolve_range_single_entry(100,8),None);
}

#[test]
fn checked_addressing_cpu_mapping_failures_leave_no_operand_transaction() {
    for op in OPS {for case in 0..6 {
        let (mut f,text,data,mut c)=fixture(op,R0,0,all_memory_rights());
        let n=op.width().bytes();c.address_map=AddressMap::new();c.address_map.add(0,0x1000,text);
        match case {
            0=>c.address_map.add(0x8000,n-1,data),
            1=>{c.address_map.add(0x8000,8,data);c.address_map.add(0x8000+n-1,1,data);},
            2=>c.address_map.add_at(0x8000,8,data,u64::MAX),
            3=>{c.address_map.add_at(0x7fff,16,data,u64::MAX);},
            4=>c.address_map.add(0x8000,u64::MAX,data),
            _=>{if n>1 {c.address_map.add(0x8000,n-1,data);c.address_map.add_at(0x8000+n-1,8,data,n-1);}},
        }
        translation_fault(&mut f,&mut c,op.width(),op.kind(),1);
    }}
}

#[test]
fn checked_addressing_keeps_write_only_and_stale_authority_checks() {
    for op in OPS {
        let (mut f,_,data,mut c)=fixture(op,R0,0,all_memory_rights());
        f.revoke(data);let regs=c.r;let memory=f.read_physical(0x10000,16).to_vec();
        assert!(matches!(c.step(&mut f),StepResult::Fault(ref e) if e.reason==FaultReason::StaleGeneration));
        assert_eq!(c.r,regs);assert_eq!(c.pc,0);assert_eq!(f.read_physical(0x10000,16),memory.as_slice());
        assert_eq!(f.transaction(1).state,TxState::Faulted);assert!(f.transaction(1).physical_address.is_none());
    }
    for op in [Op::Stb,Op::Sth,Op::St] {
        let (mut f,_,_,mut c)=fixture(op,R0,0,Permissions::WRITE);
        assert!(matches!(c.step(&mut f),StepResult::Continue));assert!(f.transaction(1).read_data.is_none());
    }
    for op in OPS {
        let wrong=if op.kind()==AccessKind::Read {Permissions::WRITE}else{Permissions::READ};
        let (mut f,_,_,mut c)=fixture(op,R0,0,wrong);let regs=c.r;
        assert!(matches!(c.step(&mut f),StepResult::Fault(ref e) if e.reason==FaultReason::WrongPermission));
        assert_eq!(c.r,regs);assert_eq!(c.pc,0);assert!(f.transaction(1).physical_address.is_none());
    }
}

#[test]
fn checked_addressing_fetch_requires_complete_unique_nonwrapping_span() {
    for case in 0..5 {
        let (mut f,text,_,mut c)=fixture(Op::Ld,R0,0,all_memory_rights());
        c.address_map=AddressMap::new();
        match case {
            0=>c.address_map.add(0,3,text),
            1=>{c.address_map.add(0,2,text);c.address_map.add_at(2,2,text,2);},
            2=>{c.address_map.add(0,8,text);c.address_map.add_at(2,1,text,2);},
            3=>{c.pc=u64::MAX-3;c.address_map.add(c.pc,4,text);},
            _=>c.address_map.add_at(0,8,text,u64::MAX-1),
        }
        translation_fault(&mut f,&mut c,Width::Word,AccessKind::Fetch,0);
    }
}

#[test]
fn checked_addressing_shared_pointer_and_scalar_mapping_reject_ambiguity() {
    let (_,_,data,_,mut c)=setup();c.address_map.add(0x8002,1,data);
    assert!(c.scalar_request(0x8000,0,Width::Word,AccessKind::Read).is_err());
    assert!(matches!(c.checked_pointer_mapping(0x8000,4),Err(PointerMachineError::Unmapped)));
    assert_eq!(c.address_map.resolve_range_single_entry(0x8000,4),None);
    assert_eq!(c.checked_pointer_mapping(0x8004,4).unwrap(),(data,4));
}
