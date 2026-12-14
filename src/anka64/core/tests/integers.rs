//! TC137 architectural conformance. No compiler-generated oracle is used.
use super::*;

fn program(op:u8,d:u8,a:u8,b:u8)->Asm64 {
    let mut asm=Asm64::new();
    match op {14=>asm.udiv(d,a,b),15=>asm.urem(d,a,b),24=>asm.addv(d,a,b),
        25=>asm.subv(d,a,b),26=>asm.mulv(d,a,b),27=>asm.shlv(d,a,b),
        28=>asm.lslv(d,a,b),29=>asm.asrv(d,a,b),30=>asm.lsrv(d,a,b),_=>unreachable!()}
    asm.nop();asm
}
fn oracle(op:u8,a:u64,b:u64)->Result<u64,FaultReason> {
    if op==14 || op==15 {
        return if b==0 {Err(FaultReason::DivideByZero)} else {Ok(if op==14 {a/b}else{a%b})};
    }
    if op>=27 && b>=64 {return Err(FaultReason::ArithmeticShift);}
    if op==28 {return Ok(a.wrapping_shl(b as u32));}
    if op==29 {return Ok(((a as i64)>>b) as u64);}
    if op==30 {return Ok(a>>b);}
    let x=a as i64 as i128;let y=b as i64 as i128;
    if op==27 && x<0 {return Err(FaultReason::ArithmeticOverflow);}
    let n=match op {24=>x+y,25=>x-y,26=>x*y,27=>x*(1i128<<b),_=>unreachable!()};
    i64::try_from(n).map(|n|n as u64).map_err(|_|FaultReason::ArithmeticOverflow)
}
#[test]
fn tc137_integer_cpu_values_aliases_and_fault_atomicity() {
    let edge=[0,1,2,3,7,63,64,65,u64::MAX,1<<63,(1<<63)-1,(1<<63)+1];
    for op in [14,15,24,25,26,27,28,29,30] {for d in [R0,R4,R6] {
        let(mut f,text,_,domain,mut c)=setup();
        load_program(&mut f,&program(op,d,R4,R6));seal_text(&mut f,text,domain);
        let memory=f.read_physical(0x10000,64).to_vec();
        for &a in &edge {for &b in &edge {
            c.pc=0;c.write_register(0,123);c.write_register(4,a);c.write_register(6,b);
            c.flags=Flags{z:true,n:false,c:true,v:true};let before=c.r;let kinds=c.pointer_pairs;
            match oracle(op,a,b) {
                Ok(expected)=>{
                    assert!(matches!(c.step(&mut f),StepResult::Continue),"op={op} a={a} b={b}");
                    for i in 0..16 {assert_eq!(c.r[i],if i==d as usize {expected}else{before[i]});}
                    assert_eq!(c.pc,4);
                }
                Err(reason)=>{
                    assert!(matches!(c.step(&mut f),StepResult::Fault(ref fault) if fault.reason==reason && fault.pc==Some(0)),"op={op} a={a} b={b}");
                    assert_eq!(c.r,before);assert_eq!(c.pointer_pairs,kinds);assert_eq!(c.pc,0);
                }
            }
            assert_eq!((c.flags.z,c.flags.n,c.flags.c,c.flags.v),(true,false,true,true));
            assert_eq!(f.read_physical(0x10000,64),memory.as_slice());
        }}
    }}
}
#[test]
fn tc137_integer_cpu_rejects_tagged_lanes_before_arithmetic() {
    for op in [14,15,24,25,26,27,28,29,30] {for right in [false,true] {for high in [false,true] {for stale in [false,true] {
        let(mut f,text,_,domain,mut c)=setup();let scope=f.scoped_pointers.enter_scope().unwrap();
        c.write_register(4,1);c.write_register(6,0);
        c.register_local_pointer(&mut f,scope,if right {R6}else{R4},0x8100,8,true).unwrap();
        c.register_local_pointer(&mut f,scope,R0,0x8200,8,true).unwrap();
        if stale {f.scoped_pointers.leave_scope(scope).unwrap();}
        let a=R4+u8::from(!right && high);let b=R6+u8::from(right && high);
        load_program(&mut f,&program(op,R0,a,b));seal_text(&mut f,text,domain);
        let before=c.r;let kinds=c.pointer_pairs;
        assert!(matches!(c.step(&mut f),StepResult::Fault(ref fault) if fault.reason==FaultReason::ArithmeticOperandKind));
        assert_eq!(c.r,before);assert_eq!(c.pointer_pairs,kinds);assert_eq!(c.pc,0);
    }}}}
}
#[test]
fn tc137_halfword_storage_preserves_adjacent_bytes_and_zero_extends() {
    let(mut f,text,_,domain,mut c)=setup();let mut a=Asm64::new();
    a.sth(R4,R6,2);a.ldh(R0,R6,2);a.nop();load_program(&mut f,&a);seal_text(&mut f,text,domain);
    c.write_register(4,u64::MAX);c.write_register(6,0x8000);
    assert!(matches!(c.step(&mut f),StepResult::Continue));
    assert_eq!(f.read_physical(0x10000,8),&[0,0,255,255,0,0,0,0]);
    assert!(matches!(c.step(&mut f),StepResult::Continue));assert_eq!(c.r[0],65535);
}
#[test]
fn tc137_checked_integer_encoding_rejects_reserved_function_bits() {
    for op in [14,15,24,25,26,27,28,29,30] {
        let bytes=program(op,R0,R4,R6).to_bytes();
        let word=u32::from_le_bytes(bytes[..4].try_into().unwrap());
        assert!(!crate::anka64::isa::decode(word).is_illegal());
        for bit in 0..14 {assert!(crate::anka64::isa::decode(word|(1<<bit)).is_illegal());}
    }
}
