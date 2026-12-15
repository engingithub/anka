//! TC133 real Stage-3 and ABI-2 cases. Native diagnostics cannot establish Fabric behavior.
use super::*;
use crate::anka64::{os::ProcessResult,source_bundle::SourceBundleMember};

pub(crate) const PROBE: &[u8] = br#"
int step(int *n);
int divide(int a,int b);
int main(){
int n=0;int x=0;int y=0;int lo=0-9223372036854775807-1;
int hi=9223372036854775807;char c=255;int a[2];
if((7/3!=2)|(7%3!=1)){return syscall(0,1,0,0);}
if((-7/3!=-2)|(-7%3!=-1)){return syscall(0,2,0,0);}
if((7/-3!=-2)|(7%-3!=1)){return syscall(0,3,0,0);}
if((-7/-3!=2)|(-7%-3!=-1)){return syscall(0,4,0,0);}
if((lo/1!=lo)|(lo%1!=0)){return syscall(0,5,0,0);}
if((lo/lo!=1)|(lo%lo!=0)){return syscall(0,6,0,0);}
if((hi/lo!=0)|(hi%lo!=hi)){return syscall(0,7,0,0);}
if((lo/hi!=-1)|(lo%hi!=-1)){return syscall(0,8,0,0);}
if((lo/-2!=4611686018427387904)|(lo%-2!=0)){return syscall(0,9,0,0);}
if((hi/1!=hi)|(0/-1!=0)){return syscall(0,10,0,0);}
if((20/3*2!=12)|(20/3/2!=3)|(20%6/2!=1)){return syscall(0,11,0,0);}
if((20/(8/2)!=5)|(3+20/4*2!=13)){return syscall(0,12,0,0);}
x=step(&n)/step(&n);y=step(&n)%step(&n);
if((n!=4)|(x!=0)|(y!=3)){return syscall(0,13,0,0);}
x=0&&(step(&n)/0);y=1||(step(&n)%0);
if((n!=4)|(x!=0)|(y!=1)){return syscall(0,14,0,0);}
if((c/10!=25)|(c%10!=5)){return syscall(0,15,0,0);}
a[0]=-7;a[1]=3;
if((a[0]/a[1]!=-2)|(a[0]%a[1]!=-1)){return syscall(0,16,0,0);}
if(divide(77,10)!=120){return syscall(0,17,0,0);}
if((7/ /* gap */3!=2)|(7%/**/3!=1)){return syscall(0,18,0,0);}
return syscall(0,0,0,0);
}
int step(int *n){*n=*n+1;return *n;}
int divide(int a,int b){int x=19;int q=a/b;int r=a%b;return a+b+x+q+r;}
"#;

pub(crate) const INVALID: &[&[u8]] = &[
    b"int main(){int *p=0;return p/1;}\n",
    b"int main(){int *p=0;return 1%p;}\n",
    b"int main(){int *p=0;return p%p;}\n",
    b"int main(){int *p=0;return 0&&(p/1);}\n",
    b"int main(){int *p=0;return 1||(1%p);}\n",
    b"int main(){int a[2];return a/2;}\n",
    b"void f();int main(){return f()/1;}void f(){return;}\n",
    b"void f();int main(){return 1%f();}void f(){return;}\n",
    b"struct S{int n;};int f(struct S *p){return *p/1;}\n",
    b"int main(){int x=1;(x/2)=3;return x;}\n",
    b"int main(){int x=1;return &(x%2);}\n",
    b"int main(){int *p=0;p=0/1;return 0;}\n",
    b"int main(){int *p=0;p=0%1;return 0;}\n",
    b"int main(){return 7%%3;}\n",
    b"int main(){return 7/;}\n",
    b"int main(){int a=7;a/ =3;return a;}\n",
    b"int main(){int a=7;a% =3;return a;}\n",
];

pub(crate) const PROTECTED_CASES: &[(&[u8],ProcessResult)] = &[
    (b"int main(){int z=0;return syscall(0,7/z,0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){int z=0;return syscall(0,7%z,0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){int n=0-9223372036854775807-1;return syscall(0,n/-1,0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){int n=0-9223372036854775807-1;return syscall(0,n%-1,0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){int z=0;return syscall(0,0&&(7/z),0,0);}\n",ProcessResult::Exited(0)),
    (b"int main(){int z=0;return syscall(0,1||(7%z),0,0);}\n",ProcessResult::Exited(1)),
    (b"int main(){int n=0-9223372036854775807-1;return syscall(0,0&&(n/-1),0,0);}\n",ProcessResult::Exited(0)),
    (b"int main(){int n=0-9223372036854775807-1;return syscall(0,1||(n%-1),0,0);}\n",ProcessResult::Exited(1)),
    (b"int main(){int z=0;return syscall(0,1&&(7/z),0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){int z=0;return syscall(0,0||(7%z),0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){int z=0;return syscall(0,0&(7/z),0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){int z=0;return syscall(0,1|(7%z),0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){int n=7;int *p=&n;return syscall(0,*p/3+*p%3,0,0);}\n",ProcessResult::Exited(3)),
    (b"int main(){int *p=0;return syscall(0,*p/3,0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){char *p=malloc(8);free(p);return syscall(0,p[0]%3,0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){int *p=malloc(8);*p=7;int x=*p/0;return syscall(0,99,0,0);}\n",ProcessResult::ProtectionFault),
];

fn bundle(source:&[u8])->SourceBundle {
    SourceBundle::new("/division.c",[SourceBundleMember::new("/division.c",source.to_vec()).unwrap()]).unwrap()
}
pub(super) fn check_division_remainder(producer:&Cc2FixedPointWitness,
    execution:&DeveloperExecutionAuthority,publication:&RebuildPublicationAuthority) {
    for protected in [false,true] {
        let input=bundle(PROBE);let frozen=input.clone();
        let mut app=if protected {rebuild_protected_application(producer,&input,Some(execution),Some(publication))}
            else {rebuild_application(producer,&input,Some(execution))}.unwrap();
        assert_eq!(input,frozen);
        for _ in 0..2 {
            let report=app.run(Some(execution)).unwrap();
            assert_eq!(report.child_result,ProcessResult::Exited(0),"TC133 arithmetic probe, protected={protected}");
            assert!(report.byte_output.is_empty());
        }
        for source in INVALID {
            let result=if protected {rebuild_protected_application(producer,&bundle(source),Some(execution),Some(publication))}
                else {rebuild_application(producer,&bundle(source),Some(execution))};
            assert!(matches!(result,Err(RebuildError::Compile(DevelopmentCompileError::CompilerRejected(_)))),
                "TC133 invalid source: {}",String::from_utf8_lossy(source));
        }
    }
    for (source,want) in PROTECTED_CASES {
        let mut app=rebuild_protected_application(producer,&bundle(source),Some(execution),Some(publication)).unwrap();
        for _ in 0..2 {
            let report=app.run(Some(execution)).unwrap();
            assert_eq!(&report.child_result,want,"TC133 {}",String::from_utf8_lossy(source));
            assert!(report.byte_output.is_empty());
        }
    }
    // These four cases also exercise the raw runner's architectural fault mapping.
    for (source,want) in &PROTECTED_CASES[..4] {
        let mut app=rebuild_application(producer,&bundle(source),Some(execution)).unwrap();
        assert_eq!(&app.run(Some(execution)).unwrap().child_result,want);
    }
    eprintln!("TC133: Stage-3 division/remainder, boundaries, order, rejection and terminal faults passed");
}
