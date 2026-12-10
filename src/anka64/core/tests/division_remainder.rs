//! TC133 architectural execution tests, independent of guest compiler lowering.
use super::*;

fn flags(f:Flags)->(bool,bool,bool,bool) {(f.z,f.n,f.c,f.v)}
fn instruction(rem:bool,d:u8,s:u8,t:u8)->Asm64 {
    let mut a=Asm64::new();if rem {a.rem(d,s,t)}else{a.div(d,s,t)};a.nop();a
}

#[test]
fn tc133_cpu_values_and_precise_faults() {
    let edge=[i64::MIN,i64::MIN+1,-65536,-255,-7,-3,-2,-1,0,1,2,3,7,255,65536,i64::MAX-1,i64::MAX];
    let mut pairs:Vec<(i64,i64)>=edge.iter().flat_map(|a|edge.iter().map(move |b|(*a,*b))).collect();
    let mut seed=133u64;
    for _ in 0..300 {
        seed^=seed<<13;seed^=seed>>7;seed^=seed<<17;let a=seed as i64;
        seed^=seed<<13;seed^=seed>>7;seed^=seed<<17;pairs.push((a,seed as i64));
    }
    for rem in [false,true] {
        let (mut fabric,text,_,domain,mut core)=setup();
        load_program(&mut fabric,&instruction(rem,R0,R4,R6));seal_text(&mut fabric,text,domain);
        let memory=fabric.read_physical(0x10000,64).to_vec();
        for &(a,b) in &pairs {
            core.pc=0;core.write_register(0,0x1234);core.write_register(4,a as u64);core.write_register(6,b as u64);
            core.flags=Flags{z:true,n:false,c:true,v:true};let before=core.r;let before_flags=flags(core.flags);
            let result=core.step(&mut fabric);
            if b==0 || (a==i64::MIN && b==-1) {
                let expected=if b==0 {FaultReason::DivideByZero}else{FaultReason::ArithmeticOverflow};
                match result {StepResult::Fault(f)=>{assert_eq!(f.reason,expected);assert_eq!(f.pc,Some(0));},other=>panic!("{other:?}")}
                assert_eq!(core.r,before);assert_eq!(core.pc,0);assert!(!core.halted);
            } else {
                // Widened oracle avoids the i64 overflow domain independently.
                let q=(a as i128)/(b as i128);let r=(a as i128)-q*(b as i128);
                assert!(matches!(result,StepResult::Continue));
                assert_eq!(core.r[0],(if rem {r}else{q}) as u64,"rem={rem}, a={a}, b={b}");
                assert_eq!(&core.r[1..],&before[1..]);assert_eq!(core.pc,4);
            }
            assert_eq!(flags(core.flags),before_flags);
            assert_eq!(fabric.read_physical(0x10000,64),memory.as_slice());
        }
    }
}

#[test]
fn tc133_cpu_aliases_snapshot_both_sources() {
    for rem in [false,true] {
        for (d,s,t) in [(4,4,6),(6,4,6),(4,4,4),(15,13,14),(12,12,12)] {
            let(mut fabric,text,_,domain,mut core)=setup();
            load_program(&mut fabric,&instruction(rem,d,s,t));seal_text(&mut fabric,text,domain);
            core.write_register(s as usize,(-7i64) as u64);
            if t!=s {core.write_register(t as usize,3);}
            let a=core.r[s as usize] as i64;let b=core.r[t as usize] as i64;
            let expected=if rem {a%b}else{a/b};let before=core.r;
            assert!(matches!(core.step(&mut fabric),StepResult::Continue));
            for i in 0..16 {assert_eq!(core.r[i],if i==d as usize {expected as u64}else{before[i]});}
        }
    }
}

#[test]
fn tc133_cpu_fault_preserves_destination_pointer_kind() {
    for rem in [false,true] {for (a,b) in [(7,0),(i64::MIN,-1)] {
        let(mut fabric,text,_,domain,mut core)=setup();
        let scope=fabric.scoped_pointers.enter_scope().unwrap();
        core.register_local_pointer(&mut fabric,scope,R0,0x8100,4,true).unwrap();
        core.write_register(4,a as u64);core.write_register(6,b as u64);
        core.flags=Flags{z:false,n:true,c:true,v:false};
        let before=core.r;let kinds=core.pointer_pairs;let before_flags=flags(core.flags);
        load_program(&mut fabric,&instruction(rem,R0,R4,R6));seal_text(&mut fabric,text,domain);
        assert!(matches!(core.step(&mut fabric),StepResult::Fault(_)));
        assert_eq!(core.r,before);assert_eq!(core.pointer_pairs,kinds);assert_eq!(flags(core.flags),before_flags);
        assert_eq!(core.pc,0);assert_eq!(core.privilege,Privilege::User);assert!(core.event_frames.is_empty());
        assert!(core.return_stack.is_empty());assert!(!core.halted);
    }}
}

#[test]
fn tc133_cpu_rejects_both_lanes_of_live_or_stale_tagged_operands() {
    for rem in [false,true] {for right in [false,true] {for high in [false,true] {for stale in [false,true] {
        let(mut fabric,text,_,domain,mut core)=setup();
        core.write_register(4,7);core.write_register(6,0);
        let scope=fabric.scoped_pointers.enter_scope().unwrap();let pair=if right {R6}else{R4};
        core.register_local_pointer(&mut fabric,scope,pair,0x8100,4,true).unwrap();
        if stale {fabric.scoped_pointers.leave_scope(scope).unwrap();}
        let s=if right {R4}else{R4+u8::from(high)};
        let t=if right {R6+u8::from(high)}else{R6};
        load_program(&mut fabric,&instruction(rem,R0,s,t));seal_text(&mut fabric,text,domain);
        let before=core.r;let kinds=core.pointer_pairs;
        assert!(matches!(core.step(&mut fabric),StepResult::Fault(f) if f.reason==FaultReason::ArithmeticOperandKind));
        assert_eq!(core.r,before);assert_eq!(core.pointer_pairs,kinds);assert_eq!(core.pc,0);
    }}}}
}

#[test]
fn tc133_cpu_success_is_scalar_and_clears_only_destination_kind() {
    for rem in [false,true] {
        let(mut fabric,text,_,domain,mut core)=setup();
        let scope=fabric.scoped_pointers.enter_scope().unwrap();
        core.register_local_pointer(&mut fabric,scope,R0,0x8100,4,true).unwrap();
        core.register_local_pointer(&mut fabric,scope,R8,0x8200,4,true).unwrap();
        core.write_register(4,7);core.write_register(6,3);let before=core.r;let kinds=core.pointer_pairs;
        load_program(&mut fabric,&instruction(rem,R0,R4,R6));seal_text(&mut fabric,text,domain);
        assert!(matches!(core.step(&mut fabric),StepResult::Continue));
        assert_eq!(core.r[0],if rem {1}else{2});assert_eq!(&core.r[1..],&before[1..]);
        assert!(core.pointer_pairs[0].is_none());assert_eq!(&core.pointer_pairs[1..],&kinds[1..]);
    }
}
