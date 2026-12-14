//! TC125 real guest witnesses; native diagnostics cannot establish protected execution.
use super::*;
use crate::anka64::{os::ProcessResult, source_bundle::SourceBundleMember};

pub(crate) const PROBE: &[u8] = br#"
int next(int *n);
int main(){
int x=7;int n=4;int a[2];char c=255;
if(-x!=0-7){return syscall(0,1,0,0);}
if(- -x!=7){return syscall(0,2,0,0);}
if(3*-4+5!=0-7){return syscall(0,3,0,0);}
if(3- -4!=7){return syscall(0,4,0,0);}
if(-c!=0-255){return syscall(0,5,0,0);}
a[0]=7;a[1]=9;
if(-a[1]+a[0]!=0-2){return syscall(0,6,0,0);}
x=-next(&n);
if((x!=0-5)|(n!=5)){return syscall(0,7,0,0);}
x=0&&-next(&n);
if((x!=0)|(n!=5)){return syscall(0,8,0,0);}
if(-9223372036854775807!=0-9223372036854775807){return syscall(0,9,0,0);}
x=0-9223372036854775807-1;
if(x!=-9223372036854775807-1){return syscall(0,10,0,0);}
if(-/* distinct unary tokens */-7!=7){return syscall(0,11,0,0);}
return syscall(0,0,0,0);
}
int next(int *n){*n=*n+1;return *n;}
"#;

pub(crate) const INVALID: &[&[u8]] = &[
    b"int main(){int *p=0;return -p;}\n",
    b"int main(){int a[1];return -a;}\n",
    b"int main(){int x=1;return -&x;}\n",
    b"int main(){int x=1;-x=2;return x;}\n",
    b"int main(){int x=1;return &(-x);}\n",
    b"int main(){int *p=0;return 1||-p;}\n",
    b"int main(){return -;}\n",
    b"int main(){int x=1;return --x;}\n",
    b"int main(){return 3--4;}\n",
    b"int main(){return -(-9223372036854775807-1);}\n",
];

// TC137 supersedes the old signed-minimum wrapping expectation. Check both
// ordinary and protected application paths, including unevaluated operands.
pub(crate) const ARITHMETIC_CASES: &[(&[u8],ProcessResult)] = &[
    (b"int main(){int x=0-9223372036854775807-1;return syscall(0,-x,0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){int x=0-9223372036854775807-1;return syscall(0,0&&-x,0,0);}\n",ProcessResult::Exited(0)),
    (b"int main(){int x=0-9223372036854775807-1;return syscall(0,1||-x,0,0);}\n",ProcessResult::Exited(1)),
    (b"int main(){int x=0-9223372036854775807-1;return syscall(0,sizeof(-x),0,0);}\n",ProcessResult::Exited(8)),
    (b"int main(){unsigned int x=9223372036854775808U;return syscall(0,-x==x,0,0);}\n",ProcessResult::Exited(1)),
];

pub(crate) const PROTECTED_CASES: &[(&[u8],ProcessResult)] = &[
    (b"int main(){int a[2];int *p=&a[2];p[-1]=7;return syscall(0,-p[-1]+7,0,0);}\n",ProcessResult::Exited(0)),
    (b"int main(){int *p=-0;return syscall(0,p!=-(-0),0,0);}\n",ProcessResult::Exited(0)),
    (b"int main(){int *p=0;return syscall(0,1||-*p,0,0);}\n",ProcessResult::Exited(1)),
    (b"int main(){int *p=0;return syscall(0,-*p,0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){char a[1];return syscall(0,-a[-1],0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){char *p=malloc(8);free(p);return syscall(0,-p[0],0,0);}\n",ProcessResult::ProtectionFault),
];

fn bundle(source:&[u8])->SourceBundle {
    SourceBundle::new("/negate.c",[SourceBundleMember::new("/negate.c",source.to_vec()).unwrap()]).unwrap()
}

pub(super) fn check_unary_minus(producer:&Cc2FixedPointWitness,
    execution:&DeveloperExecutionAuthority,publication:&RebuildPublicationAuthority) {
    for protected in [false,true] {
        let input=bundle(PROBE);let frozen=input.clone();
        let mut app=if protected {rebuild_protected_application(producer,&input,Some(execution),Some(publication))}
            else {rebuild_application(producer,&input,Some(execution))}.unwrap();
        assert_eq!(input,frozen);
        for _ in 0..2 {
            assert_eq!(app.run(Some(execution)).unwrap().child_result,ProcessResult::Exited(0),
                "TC125 scalar negation, promotion, precedence and effects, protected={protected}");
        }
        for source in INVALID {
            let result=if protected {rebuild_protected_application(producer,&bundle(source),Some(execution),Some(publication))}
                else {rebuild_application(producer,&bundle(source),Some(execution))};
            assert!(matches!(result,Err(RebuildError::Compile(DevelopmentCompileError::CompilerRejected(_)))),
                "TC125 invalid source: {}",String::from_utf8_lossy(source));
        }
        for (source,want) in ARITHMETIC_CASES {
            let mut app=if protected {rebuild_protected_application(producer,&bundle(source),Some(execution),Some(publication))}
                else {rebuild_application(producer,&bundle(source),Some(execution))}.unwrap();
            assert_eq!(&app.run(Some(execution)).unwrap().child_result,want,
                "TC137 unary arithmetic, protected={protected}: {}",String::from_utf8_lossy(source));
        }
    }
    for (source,want) in PROTECTED_CASES {
        let mut app=rebuild_protected_application(producer,&bundle(source),Some(execution),Some(publication)).unwrap();
        assert_eq!(&app.run(Some(execution)).unwrap().child_result,want,"TC125 {}",String::from_utf8_lossy(source));
    }
    eprintln!("TC125: Stage-3 unary negation, scalar promotion, operand effects and protected faults passed");
}
