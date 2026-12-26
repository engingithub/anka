//! TC135 actual guest entry/return, bounded execution and failure probes.
use super::*;
use crate::anka64::{os::ProcessResult,source_bundle::SourceBundleMember};
use crate::anka64::dev_runner::{DevelopmentRunConfig,run_accounted_c_application};
pub(crate) const PROBE:&[u8]=include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/bin/structure_probe.c"));
pub(crate) const CASES:&[(&str,&[u8],ProcessResult)]=&[
    ("complete structures",PROBE,ProcessResult::Exited(0)),
    ("nested structures retain parent",b"struct S{int x;int *p;};int walk(int n,int *p){struct S a={n,p};if(n==0){return *a.p;}int v=walk(n-1,a.p);if(a.x!=n){return 99;}return v;}int main(){int x=42;return walk(12,&x);}\n",ProcessResult::Exited(42)),
    ("nested escaped member stays dead",b"struct S{int x;};int *walk(int n){struct S a={n};if(n==0){return &a.x;}return walk(n-1);}int main(){int *p=walk(12);return *p;}\n",ProcessResult::ProtectionFault),
    ("member bounds",b"struct S{int x;int y;};int main(){struct S a={1,2};int *p=&a.x;return p[1];}\n",ProcessResult::ProtectionFault),
    ("negative member escape",b"struct S{int x;int y;};int main(){struct S a={1,2};int *p=&a.y;return p[0-1];}\n",ProcessResult::ProtectionFault),
    ("uninitialized later field",b"struct S{int x;int y;};int main(){struct S a;struct S b={3,4};a.x=42;b=a;return 99;}\n",ProcessResult::ProtectionFault),
    ("escaped member",b"struct S{int x;};int *f(){struct S a={42};return &a.x;}int main(){return *f();}\n",ProcessResult::ProtectionFault),
    ("external pointer survives container",b"struct S{int *p;};int *f(int *p){struct S a={p};return a.p;}int main(){int x=42;return *f(&x);}\n",ProcessResult::Exited(42)),
    ("stale shallow copy",b"struct S{int *p;};int main(){int *p=malloc(8);struct S a={p};struct S b;free(p);b=a;return 42;}\n",ProcessResult::Exited(42)),
    ("copied stale pointer cannot revive",b"struct S{int *p;};int main(){int *p=malloc(8);struct S a={p};struct S b;free(p);b=a;return *b.p;}\n",ProcessResult::ProtectionFault),
    ("heap typed assignment",b"struct S{int x;int *p;};int main(){int x=42;struct S a={7,&x};struct S *p=malloc(sizeof(a));*p=a;return *p->p;}\n",ProcessResult::Exited(42)),
    ("member pointer cannot free parent",b"struct S{int x;};int main(){struct S *p=malloc(sizeof(struct S));free(&p->x);return 99;}\n",ProcessResult::ProtectionFault),
    ("scaled index overflow",b"struct S{int x;int y;};int main(){struct S a[1]={{42,0}};return a[1152921504606846976].x;}\n",ProcessResult::ProtectionFault),
];
pub(crate) fn bundle(source:&[u8])->SourceBundle {
    SourceBundle::new("main.c",[SourceBundleMember::new("main.c",source.to_vec()).unwrap()]).unwrap()
}
#[test]
#[ignore="TC135 real Stage-3 self-compilation, structures and protected lifetime failures"]
fn tc135_structures_stage3_guest() {
    let config=DevelopmentRunConfig::from_environment().unwrap();
    eprintln!("TC135 Stage-3: run={config:?} structures={:?}",crate::anka64::structures::StructureLimits::from_environment().unwrap());
    let execution=DeveloperExecutionAuthority::provision();let publication=RebuildPublicationAuthority::provision();
    let producer=crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(Some(&execution),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    for (index,(label,source,want)) in CASES.iter().enumerate() {
        eprintln!("TC135 Stage-3 {}/{}: {label}: rebuild",index+1,CASES.len());
        let mut app=rebuild_protected_application(&producer,&bundle(source),Some(&execution),Some(&publication)).unwrap();
        eprintln!("TC135 Stage-3: {label}: execute");
        for _ in 0..2 {
            let report=run_accounted_c_application(&app.registry,&execution,&mut app.fabric,&mut app.placement,config).unwrap();
            assert_eq!(&report.child_result,want,"{label}");assert!(report.byte_output.is_empty());
        }
    }
}

#[path = "partial_store_tests.rs"]
pub(crate) mod partial_store;
