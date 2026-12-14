//! TC137 actual fixed-point compiler and protected application acceptance.
use super::*;
use crate::anka64::os::ProcessResult;
use crate::anka64::dev_runner::{DevelopmentRunConfig,run_accounted_c_application};
pub(crate) use super::structures_tests::bundle;
pub(crate) const PROBE:&[u8]=include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/bin/types_probe.c"));
pub(crate) const CASES:&[(&str,&[u8],ProcessResult)]=&[
    ("complete TC137",PROBE,ProcessResult::Exited(42)),
    ("null pointer truth",b"int main(){int *p=0;return !p;}\n",ProcessResult::Exited(1)),
    ("live pointer truth",b"int main(){int a=1;int *p=&a;return !p;}\n",ProcessResult::Exited(0)),
    ("dynamic signed add",b"int main(){int n=9223372036854775807;return n+1;}\n",ProcessResult::ProtectionFault),
    ("dynamic signed subtract",b"int main(){int n=0-9223372036854775807-1;return n-1;}\n",ProcessResult::ProtectionFault),
    ("dynamic signed multiply",b"int main(){int n=9223372036854775807;return n*2;}\n",ProcessResult::ProtectionFault),
    ("dynamic shift count",b"int main(){int n=64;return 1U<<n;}\n",ProcessResult::ProtectionFault),
    ("dynamic negative left operand",b"int main(){int n=-1;return n<<1;}\n",ProcessResult::ProtectionFault),
    ("dynamic unsigned zero division",b"int main(){unsigned n=0;return 1U/n;}\n",ProcessResult::ProtectionFault),
    ("narrow pointed storage",b"int main(){short a[2];short *p=&a[0];*p=65535;a[1]=43;return *p+a[1];}\n",ProcessResult::Exited(42)),
];
#[test]
#[ignore="TC137 exact guest fixed point, type lowering, source transport and protected faults"]
fn tc137_types_stage3_guest() {
    let config=DevelopmentRunConfig::from_environment().unwrap();
    let policy=crate::anka64::compiler_run_config::CompilerRunConfig::from_environment().unwrap();
    eprintln!("TC137 Stage-3: run={config:?} compiler={policy:?}");
    let execution=DeveloperExecutionAuthority::provision();let publication=RebuildPublicationAuthority::provision();
    let producer=crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(Some(&execution),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    for (label,source,want) in CASES {
        eprintln!("TC137 Stage-3: {label}: compile and execute");
        let mut app=rebuild_protected_application(&producer,&bundle(source),Some(&execution),Some(&publication)).unwrap();
        let report=run_accounted_c_application(&app.registry,&execution,&mut app.fabric,&mut app.placement,config).unwrap();
        assert_eq!(&report.child_result,want,"{label}");assert!(report.byte_output.is_empty());
    }
    // Whitespace survives preprocessing, so the effective TU crosses 64 KiB.
    let mut large=vec![b' ';65537];large.extend_from_slice(b"int main(){return 42;}\n");
    assert!(policy.application_source_bytes>=large.len()+8,"select the documented TC137 source policy");
    eprintln!("TC137 Stage-3: source payload={} exceeds the old 64-KiB transport",large.len());
    let mut app=rebuild_protected_application(&producer,&bundle(&large),Some(&execution),Some(&publication)).unwrap();
    assert!(app.effective_source().len()>65536);
    // This is an ordinary C main, just like CASES above. Direct process entry
    // provides no CALL authority for its RET.
    let report=run_accounted_c_application(&app.registry,&execution,&mut app.fabric,&mut app.placement,config).unwrap();
    assert_eq!(report.child_result,ProcessResult::Exited(42));assert!(report.byte_output.is_empty());
}
