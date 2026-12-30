//! TC127 real Stage-3/ABI-2 witnesses. Native adapters do not establish Fabric behavior.
use super::*;
use crate::anka64::{os::ProcessResult,source_bundle::SourceBundleMember};

pub(crate) const PROBE: &[u8] = br#"
int step(int *n);
int main(){
int n=0;int x=0;int a[2];char c=255;
if((3>2)!=1){return syscall(0,1,0,0);}
if((2>3)!=0){return syscall(0,2,0,0);}
if((3>3)!=0){return syscall(0,3,0,0);}
if((3>=3)!=1){return syscall(0,4,0,0);}
if((2>=3)!=0){return syscall(0,5,0,0);}
if((c>254)!=1){return syscall(0,6,0,0);}
if((-1>0)!=0){return syscall(0,7,0,0);}
if((-1>=-2)!=1){return syscall(0,8,0,0);}
x=0-9223372036854775807-1;
if((x>9223372036854775807)!=0){return syscall(0,9,0,0);}
if((9223372036854775807>=x)!=1){return syscall(0,10,0,0);}
if((x>=x)!=1){return syscall(0,11,0,0);}
if((8>>1>3)!=1){return syscall(0,12,0,0);}
if((3>2>1)!=0){return syscall(0,13,0,0);}
if((3>=2>=1)!=1){return syscall(0,14,0,0);}
if((1==3>2)!=1){return syscall(0,15,0,0);}
x=step(&n)>step(&n);
if((x!=0)|(n!=2)){return syscall(0,16,0,0);}
x=step(&n)>=step(&n);
if((x!=0)|(n!=4)){return syscall(0,17,0,0);}
x=0&&(step(&n)>0);
if((x!=0)|(n!=4)){return syscall(0,18,0,0);}
x=1||(step(&n)>=0);
if((x!=1)|(n!=4)){return syscall(0,19,0,0);}
a[0]=3;a[1]=2;
if((a[0]>a[1])!=1){return syscall(0,20,0,0);}
if((3>/* boundary */2)!=1){return syscall(0,21,0,0);}
return syscall(0,0,0,0);
}
int step(int *n){*n=*n+1;return *n;}
"#;

// TC168 permits ordering compatible object pointers in protected mode.
// The shared rejection list must also be invalid on that path.
pub(crate) const INVALID: &[&[u8]] = &[
    b"int main(){int a[2];char b[2];return &a[1]>&b[0];}\n",
    b"int main(){int a[2];char b[2];return &a[1]>=&b[0];}\n",
    b"int main(){int *p=0;return p>0;}\n",
    b"int main(){int *p=0;return 0>=p;}\n",
    b"int main(){int *p=0;return 1||(p>0);}\n",
    b"int main(){int *p=0;return 0&&(p>=0);}\n",
    b"int main(){return 1>;}\n",
    b"int main(){return >=1;}\n",
    b"int main(){return 1> =0;}\n",
    b"int main(){return 1>/* gap */=0;}\n",
    b"int main(){return 1>>=0;}\n",
    b"int main(){return 1>==0;}\n",
    b"int main(){int a=1;int b=0;(a>b)=1;return 0;}\n",
    b"int main(){int a=1;int b=0;return &(a>=b);}\n",
    b"int main(){int *p=0;p=1>2;return 0;}\n",
    b"void nothing();int main(){return nothing()>0;}void nothing(){return;}\n",
    b"void nothing();int main(){return 0>=nothing();}void nothing(){return;}\n",
    b"struct S{int x;};int compare(struct S *a){return *a>*a;}\n",
];

pub(crate) const PROTECTED_CASES: &[(&[u8],ProcessResult)] = &[
    (b"int main(){int x=3;int *p=&x;return syscall(0,*p>=3,0,0);}\n",ProcessResult::Exited(1)),
    (b"int main(){int *p=0;return syscall(0,0&&(*p>0),0,0);}\n",ProcessResult::Exited(0)),
    (b"int main(){int *p=0;return syscall(0,1||(*p>=0),0,0);}\n",ProcessResult::Exited(1)),
    (b"int main(){int *p=0;return syscall(0,*p>0,0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){int *p=0;return syscall(0,0>=*p,0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){char a[1];return syscall(0,a[1]>0,0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){char *p=malloc(8);free(p);return syscall(0,p[0]>=0,0,0);}\n",ProcessResult::ProtectionFault),
];

fn bundle(source:&[u8])->SourceBundle {
    SourceBundle::new("/compare.c",[SourceBundleMember::new("/compare.c",source.to_vec()).unwrap()]).unwrap()
}
pub(super) fn check_comparisons(producer:&Cc2FixedPointWitness,
    execution:&DeveloperExecutionAuthority,publication:&RebuildPublicationAuthority) {
    for protected in [false,true] {
        let input=bundle(PROBE);let frozen=input.clone();
        let mut app=if protected {rebuild_protected_application(producer,&input,Some(execution),Some(publication))}
            else {rebuild_application(producer,&input,Some(execution))}.unwrap();
        assert_eq!(input,frozen);
        for _ in 0..2 {
            assert_eq!(app.run(Some(execution)).unwrap().child_result,ProcessResult::Exited(0),
                "TC127 signed comparisons, boundaries, precedence and effects, protected={protected}");
        }
        for source in INVALID {
            let result=if protected {rebuild_protected_application(producer,&bundle(source),Some(execution),Some(publication))}
                else {rebuild_application(producer,&bundle(source),Some(execution))};
            assert!(matches!(result,Err(RebuildError::Compile(DevelopmentCompileError::CompilerRejected(_)))),
                "TC127 invalid source: {}",String::from_utf8_lossy(source));
        }
    }
    for (source,want) in PROTECTED_CASES {
        let mut app=rebuild_protected_application(producer,&bundle(source),Some(execution),Some(publication)).unwrap();
        assert_eq!(&app.run(Some(execution)).unwrap().child_result,want,"TC127 {}",String::from_utf8_lossy(source));
    }
    eprintln!("TC127: Stage-3 signed comparisons, order, rejection and protected faults passed");
}
