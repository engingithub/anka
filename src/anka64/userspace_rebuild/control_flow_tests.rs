//! TC138 real guest conformance; these tests are run on the developer laptop.
use super::*;
use crate::anka64::os::ProcessResult;
use crate::anka64::dev_runner::{DevelopmentRunConfig,run_accounted_c_application};
pub(crate) use super::structures_tests::bundle;
pub(crate) const CASES:&[(&str,&[u8],ProcessResult)]=&[
    ("complete control flow",include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/bin/control_flow_probe.c")),ProcessResult::Exited(42)),
    ("old iteration pointer",b"int main(){int *p=0;for(int i=0;i<2;i++){int x=42;if(i==0){p=&x;continue;}return *p;}return 0;}\n",ProcessResult::ProtectionFault),
    ("break lifetime",b"int main(){int *p=0;while(1){int x=42;p=&x;break;}return *p;}\n",ProcessResult::ProtectionFault),
    ("for initializer lifetime",b"int main(){int *p=0;for(int i=0;i<1;i++){p=&i;}return *p;}\n",ProcessResult::ProtectionFault),
    ("switch skipped initializer",b"int main(){switch(1){int x=42;case 1:return x;}return 0;}\n",ProcessResult::ProtectionFault),
    ("iteration initialization reset",b"int main(){for(int i=0;i<2;i++){int x;if(i==0)x=42;else return x;}return 0;}\n",ProcessResult::ProtectionFault),
    ("checked update overflow",b"int main(){int x=9223372036854775807;x++;return x;}\n",ProcessResult::ProtectionFault),
    ("checked compound division",b"int main(){int x=42;int z=0;x/=z;return x;}\n",ProcessResult::ProtectionFault),
    ("checked shift assignment",b"int main(){unsigned x=42;int n=64;x<<=n;return x;}\n",ProcessResult::ProtectionFault),
    ("unsigned displacement cannot become negative",b"int main(){int a[2]={41,42};int *p=&a[1];unsigned n=-1;p+=n;return *p;}\n",ProcessResult::ProtectionFault),
    ("one past dereference",b"int main(){int a[1]={42};int *p=a;p++;return *p;}\n",ProcessResult::ProtectionFault),
    ("const pointee update",b"int main(){const int a=42;const int *p=&a;p+=1;return *p;}\n",ProcessResult::ProtectionFault),
    ("body initialization on switch entry",b"int main(){int r=0;switch(1){{int x=9;case 1:x=42;r=x;}}return r;}\n",ProcessResult::Exited(42)),
    ("one past and back",b"int main(){int a[1]={42};int *p=a;p++;--p;return *p;}\n",ProcessResult::Exited(42)),
];
#[test]
#[ignore="TC138 exact fixed point, complete syntax and protected lifetime acceptance"]
fn tc138_control_flow_stage3_guest() {
    let config=DevelopmentRunConfig::from_environment().unwrap();
    eprintln!("TC138 Stage-3: run={config:?} compiler={:?}",crate::anka64::compiler_run_config::CompilerRunConfig::from_environment().unwrap());
    let execution=DeveloperExecutionAuthority::provision();let publication=RebuildPublicationAuthority::provision();
    let producer=crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(Some(&execution),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    for (index,(label,source,want)) in CASES.iter().enumerate() {
        eprintln!("TC138 Stage-3 {}/{}: {label}: compile and execute",index+1,CASES.len());
        let mut app=rebuild_protected_application(&producer,&bundle(source),Some(&execution),Some(&publication)).unwrap();
        let report=run_accounted_c_application(&app.registry,&execution,&mut app.fabric,&mut app.placement,config).unwrap();
        assert_eq!(&report.child_result,want,"{label}");assert!(report.byte_output.is_empty());
    }
}
