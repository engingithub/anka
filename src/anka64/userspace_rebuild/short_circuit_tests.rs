//! TC122 real execution checks sharing the existing p107 compiler fixed point.
use super::*;
use crate::anka64::os::ProcessResult;
use crate::anka64::source_bundle::SourceBundleMember;

fn bundle(source: &[u8]) -> SourceBundle {
    SourceBundle::new("/logical.c", [SourceBundleMember::new("/logical.c",source.to_vec()).unwrap()]).unwrap()
}

pub(super) fn check_short_circuit(producer:&Cc2FixedPointWitness,
    execution:&DeveloperExecutionAuthority, publication:&RebuildPublicationAuthority) {
    // main remains the first definition; TC122 does not claim to close TC-3.
    // Direct process entry has no caller. Main uses SYS_EXIT on every path;
    // the called bump helper retains ordinary return semantics.
    let source=br#"int bump(int *p);
int main(){
int x=0;int a=0;int *p=&x;char c=2;
a=0&&bump(&x);if((a!=0)|(x!=0)){return syscall(0,1,0,0);}
a=7||bump(&x);if((a!=1)|(x!=0)){return syscall(0,2,0,0);}
a=1&&bump(&x);if((a!=1)|(x!=1)){return syscall(0,3,0,0);}
a=0||bump(&x);if((a!=1)|(x!=2)){return syscall(0,4,0,0);}
a=bump(&x)&&bump(&x);if((a!=1)|(x!=4)){return syscall(0,5,0,0);}
a=bump(&x)||bump(&x);if((a!=1)|(x!=5)){return syscall(0,6,0,0);}
a=0&bump(&x);if((a!=0)|(x!=6)){return syscall(0,7,0,0);}
a=1|bump(&x);if((a!=7)|(x!=7)){return syscall(0,8,0,0);}
if((1||0&&0)!=1){return syscall(0,9,0,0);}
if(((1||0)&&0)!=0){return syscall(0,10,0,0);}
if((2|0&&4)!=1){return syscall(0,11,0,0);}
if((0||1&0)!=0){return syscall(0,12,0,0);}
if((0||2==2)!=1){return syscall(0,13,0,0);}
if((1+2&&4*5)!=1){return syscall(0,14,0,0);}
if((18446744073709551615U&&1)!=1){return syscall(0,15,0,0);}
if((*p&&1)!=1){return syscall(0,16,0,0);}
if((p||0)!=1){return syscall(0,17,0,0);}
if((0||0||9)!=1){return syscall(0,18,0,0);}
if((7&&3&&9)!=1){return syscall(0,19,0,0);}
a=1/**/&&/**/2;if(a!=1){return syscall(0,20,0,0);}
if((c&&1)!=1){return syscall(0,21,0,0);}
a=bump(&x)&&(x==8);if((a!=1)|(x!=8)){return syscall(0,22,0,0);}
return syscall(0,42,0,0);
}
int bump(int *p){*p=*p+1;return *p;}
"#;
    for protected in [false,true] {
        let input=bundle(source);let frozen=input.clone();
        let mut app=if protected {rebuild_protected_application(producer,&input,Some(execution),Some(publication))}
            else {rebuild_application(producer,&input,Some(execution))}.unwrap();
        assert_eq!(input,frozen,"source bundle must remain immutable");
        assert_eq!(app.run(Some(execution)).unwrap().child_result,ProcessResult::Exited(42),
            "TC122 precedence/order/truth, protected={protected}");
        assert_eq!(app.run(Some(execution)).unwrap().child_result,ProcessResult::Exited(42),
            "TC122 fresh execution of retained images, protected={protected}");
        for invalid in [
            b"int main(){return 0&&;}\n".as_slice(),
            b"int main(){return 1||missing();}\n",
            b"void nothing();int main(){return 0&&nothing();}void nothing(){return;}\n",
            b"void nothing();int main(){return nothing()||1;}void nothing(){return;}\n",
            b"int main(){return 1&/**/&2;}\n",b"int main(){return 1| |2;}\n",
        ] {
            let input=bundle(invalid);
            let result=if protected {rebuild_protected_application(producer,&input,Some(execution),Some(publication))}
                else {rebuild_application(producer,&input,Some(execution))};
            assert!(matches!(result,Err(RebuildError::Compile(DevelopmentCompileError::CompilerRejected(_)))),
                "TC122 skipped RHS must still be checked, protected={protected}");
        }
    }
    // Keep explicit SYS_EXIT: an accidental root-return failure cannot pass a
    // fault test whose intended cause is the one-past dereference.
    for (expr,want) in [
        ("0&&*p",ProcessResult::Exited(0)),("1||*p",ProcessResult::Exited(1)),
        ("1||(0&&*p)",ProcessResult::Exited(1)),("0&&(1||*p)",ProcessResult::Exited(0)),
        ("1&&*p",ProcessResult::ProtectionFault),("0||*p",ProcessResult::ProtectionFault),
        ("0&*p",ProcessResult::ProtectionFault),("1|*p",ProcessResult::ProtectionFault),
    ] {
        let src=format!("int main(){{char b[1];char *p=b+1;return syscall(0,{expr},0,0);}}\n");
        let mut app=rebuild_protected_application(producer,&bundle(src.as_bytes()),Some(execution),Some(publication)).unwrap();
        assert_eq!(app.run(Some(execution)).unwrap().child_result,want,"TC122 {expr}");
    }
    let mut nulls=rebuild_protected_application(producer,&bundle(
        b"int main(){int *p=0;int x=1;int *q=&x;if((p&&1)!=0){return syscall(0,1,0,0);}if((p||0)!=0){return syscall(0,2,0,0);}if((q&&1)!=1){return syscall(0,3,0,0);}return syscall(0,42,0,0);}\n"),Some(execution),Some(publication)).unwrap();
    assert_eq!(nulls.run(Some(execution)).unwrap().child_result,ProcessResult::Exited(42));
    eprintln!("TC122: both compiler paths, skipped/evaluated faults, left-to-right effects, pointer truth and retained-image execution passed");
}
