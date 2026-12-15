//! TC124 real VM/Fabric witnesses sharing the existing p107 fixed point.
use super::*;
use crate::anka64::{os::ProcessResult, source_bundle::SourceBundleMember};

// Used unchanged by Stage-3 and the actual ABI-2 concurrent service compiler.
// Explicit SYS_EXIT makes fault expectations independent of callable/raw entry.
pub(crate) const PROBE: &[u8] = br#"
int index(int *n){*n=*n+1;return 1;}
int *base(int *p,int *n){*n=*n+10;return p;}
int main(){
int a[4];char bytes[3];int scalar=0;int *p=&scalar;int **pp=&p;
int *one[1];int calls=0;int i=1;char c=1;int value=0;
int matrix[2][2];
a[0]=20;a[1]=22;a[2]=7;a[3]=9;
if(a[0]+a[1]*2!=64){return syscall(0,1,0,0);}
bytes[0]=20;bytes[1]=22;bytes[2]=255;
if((bytes[0]+bytes[c]!=42)|(bytes[2]!=255)){return syscall(0,2,0,0);}
1[a]=41;(a)[i]=1[a]+1;
if(a[1]!=42){return syscall(0,3,0,0);}
p=&a[2];p[0]=31;
if(a[2]!=31){return syscall(0,4,0,0);}
pp[0][0]=42;one[0]=p;
if((a[2]!=42)|(*one[0]!=42)){return syscall(0,5,0,0);}
base(a,&calls)[index(&calls)]=31;
if((calls!=11)|(a[1]+calls!=42)){return syscall(0,6,0,0);}
a[index(&calls)]=index(&calls);
if((calls!=13)|(a[1]!=1)){return syscall(0,7,0,0);}
value=0&&a[index(&calls)];
if((calls!=13)|(value!=0)){return syscall(0,8,0,0);}
matrix[0][1]=20;matrix[1][0]=22;
if((sizeof(matrix)!=32)|(matrix[0][1]+matrix[1][0]!=42)){return syscall(0,9,0,0);}
return syscall(0,42,0,0);
}
"#;

pub(crate) const INVALID: &[&[u8]] = &[
    b"int main(){int a[2];return a[];}\n",
    b"int main(){int a[2];return a[0;}\n",
    b"int main(){int a[2];return a[a];}\n",
    b"int main(){int a=2;return a[0];}\n",
    b"int main(){void *p=0;return p[0];}\n",
    b"int main(){int a[1];a=0;return 0;}\n",
    b"int main(){int a[2];a[0]=a;return 0;}\n",
    b"int main(){int a[2];return 1||a[a];}\n",
    // TC139 admits nested arrays; a zero inner extent is still invalid.
    b"int main(){int a[2][0];return 0;}\n",
];

pub(crate) const PROTECTED_CASES: &[(&[u8],ProcessResult)] = &[
    // Address formation at one-past does not load the element. Stepping back
    // into the same live capability is allowed; accessing one-past is not.
    (b"int main(){int a[2];int *p=&a[2];p[0-1]=42;return syscall(0,a[1],0,0);}\n",ProcessResult::Exited(42)),
    (b"int main(){int a[3];int *p=a+1;(p+1)[0]=42;return syscall(0,a[2],0,0);}\n",ProcessResult::Exited(42)),
    (b"int main(){char a[1];char *p=&a[1];return syscall(0,p!=0,0,0);}\n",ProcessResult::Exited(1)),
    (b"int main(){char a[1];return syscall(0,a[1],0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){char a[1];a[1]=1;return syscall(0,0,0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){char a[1];return syscall(0,a[0-1],0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){int a[1];return syscall(0,a[9223372036854775807],0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){int *p=0;return syscall(0,p[0],0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){int *p=0;return syscall(0,1||p[0],0,0);}\n",ProcessResult::Exited(1)),
    (b"int main(){char *p=malloc(8);free(p);return syscall(0,p[0],0,0);}\n",ProcessResult::ProtectionFault),
];

fn bundle(source:&[u8])->SourceBundle {
    SourceBundle::new("/subscript.c",[SourceBundleMember::new("/subscript.c",source.to_vec()).unwrap()]).unwrap()
}

pub(super) fn check_subscript(producer:&Cc2FixedPointWitness,
    execution:&DeveloperExecutionAuthority,publication:&RebuildPublicationAuthority) {
    for protected in [false,true] {
        let input=bundle(PROBE);let frozen=input.clone();
        let mut app=if protected {rebuild_protected_application(producer,&input,Some(execution),Some(publication))}
            else {rebuild_application(producer,&input,Some(execution))}.unwrap();
        assert_eq!(input,frozen);
        for _ in 0..2 {
            assert_eq!(app.run(Some(execution)).unwrap().child_result,ProcessResult::Exited(42),
                "TC124 typed accesses, pointer cells and single evaluation, protected={protected}");
        }
        for source in INVALID {
            let result=if protected {rebuild_protected_application(producer,&bundle(source),Some(execution),Some(publication))}
                else {rebuild_application(producer,&bundle(source),Some(execution))};
            assert!(matches!(result,Err(RebuildError::Compile(DevelopmentCompileError::CompilerRejected(_)))),
                "TC124 invalid source: {}",String::from_utf8_lossy(source));
        }
    }
    for (source,want) in PROTECTED_CASES {
        let mut app=rebuild_protected_application(producer,&bundle(source),Some(execution),Some(publication)).unwrap();
        assert_eq!(&app.run(Some(execution)).unwrap().child_result,want,"TC124 {}",String::from_utf8_lossy(source));
    }
    eprintln!("TC124: Stage-3 subscripting, lvalues, effects, bounds, lifetime and repeated retained-image execution passed");
}
