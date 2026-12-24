//! BA155 real guest acceptance. Native emission alone cannot establish protection.
use super::*;
use super::strings_tests::bundle;
use crate::anka64::compiler_adapter::producer::PreparedProducer;
use crate::anka64::dev_runner::{DevelopmentRunConfig,run_accounted_c_application};
use crate::anka64::os::{ProcessResult,compiler_retry::service::RebuildService};

const PROBE:&[u8]=include_bytes!("../../../userspace/bin/byte_access_probe.c");
const CASES:&[(&str,&[u8],ProcessResult)]=&[
    ("positive scan/copy and single evaluation",PROBE,ProcessResult::Exited(42)),
    ("complete TC134 witness",super::strings_tests::PROBE,ProcessResult::Exited(0)),
    ("protected pointer cell read",b"int main(){char *p=\"abc\";return anka_byte_check(&p,1,2);}",ProcessResult::ProtectionFault),
    ("protected pointer cell write",b"int main(){char *p=\"abc\";anka_byte_check(&p,255,3);return 99;}",ProcessResult::ProtectionFault),
    ("literal write",b"int main(){char *p=\"abc\";anka_byte_check(p,65,3);return 99;}",ProcessResult::ProtectionFault),
    ("one past",b"int main(){char s[1];return anka_byte_check(s+1,1,2);}",ProcessResult::ProtectionFault),
    ("stale heap",b"void *malloc(int bytes);void free(void *p);int main(){char *p=malloc(8);free(p);return anka_byte_check(p,1,2);}",ProcessResult::ProtectionFault),
    ("invalid runtime byte",b"int f(char *p,int n){return anka_byte_check(p,n,3);}int main(){char s[1];f(s,256);return 99;}",ProcessResult::ProtectionFault),
];

fn input(index:usize,source:&[u8])->SourceBundle { bundle(source,index<2) }

#[test]
fn ba155_storage_preflight(){
    let (mut registry,_,mut profile)=RebuildService::selected_profiles().unwrap();
    if std::env::var_os("ANKA_COMPILER_STORAGE_CONFIG").is_none(){
        profile=crate::anka64::os::compiler_retry::storage_profile::CompilerStorageProfile::parse(
            include_str!("../../../config/compiler-storage-large.conf")).unwrap();
        let limits=registry.limits();
        registry=crate::anka64::os::compiler_retry::registry_config::CompilerRegistryConfig::new(
            limits.slots,limits.scopes,profile.global_bytes()).unwrap();
    }
    let bundles:Vec<_>=CASES.iter().enumerate().map(|(i,(_,source,_))|input(i,source)).collect();
    crate::anka64::os::compiler_retry::service::storage_checks::preflight(registry,profile,&bundles).unwrap();
}

#[test]
#[ignore="BA155 exact guest compiler fixed point and both protected execution paths"]
fn ba155_guest_fixed_point_and_both_compilers(){
    ba155_storage_preflight();
    let exec=DeveloperExecutionAuthority::provision();
    let auth=RebuildPublicationAuthority::provision();
    let lineage=crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),
        include_bytes!("../../../userspace/system/compiler/ankapp.c"),
        include_bytes!("../../../userspace/system/compiler/ankald.c")).unwrap();
    assert_eq!(lineage.aom_1,lineage.aom_2);
    assert_eq!(lineage.cc2_1.bytes,lineage.cc2_2.bytes);
    eprintln!("BA155 exact fixed point: AOM={} image={} bytes",lineage.aom_1.len(),lineage.cc2_1.bytes.len());
    // TC134 already established this exact Stage-3 application realm.
    // The generic receipt runner retains completed transactions; using it for
    // the long string/heap witness makes validation rescan growing history.
    // Protected rebuild still requires publication and execution authority and
    // uses the exact guest linker image. Only the test harness's execution
    // selection changes; do not increase the configured trace or run limits.
    let config=DevelopmentRunConfig::from_environment().unwrap();
    eprintln!("BA155 Stage-3 bounded application config: {config:?}");
    for (i,(label,source,want)) in CASES.iter().enumerate(){
        eprintln!("BA155 Stage-3 {}/{}: {label}: rebuild BEGIN",i+1,CASES.len());
        let bundle=input(i,source);
        let frozen=bundle.clone();
        let mut app=rebuild_protected_application(&lineage,&bundle,Some(&exec),Some(&auth)).unwrap();
        assert_eq!(bundle,frozen);
        eprintln!("BA155 Stage-3: {label}: bounded execution BEGIN");
        let before=app.fabric.diagnostic_transaction_counts().1;
        let report=run_accounted_c_application(&app.registry,&exec,&mut app.fabric,&mut app.placement,config).unwrap();
        assert_eq!(&report.child_result,want,"Stage-3 {label}");
        assert!(report.byte_output.is_empty());
        let (retained,next_id)=app.fabric.diagnostic_transaction_counts();
        assert!(next_id>before,"Stage-3 {label}: no guest transactions");
        assert!(retained<=config.trace_records,"Stage-3 {label}: retained={retained} selected={}",config.trace_records);
        eprintln!("BA155 Stage-3: {label}: {:?} retained={retained} selected={} transactions={}",
            report.child_result,config.trace_records,next_id-before);
    }
    let producer=PreparedProducer::build(&lineage,&exec).unwrap();
    for (i,(label,source,want)) in CASES.iter().enumerate(){
        eprintln!("BA155 ABI-2 {}/{}: {label}",i+1,CASES.len());
        // Isolate every application and its storage/publication lifetime.
        let mut service=RebuildService::new_with_prepared_producer(&lineage,&exec,&producer).unwrap();
        let run=service.kernel.fabric.compiler_run_config;
        let job=service.submit(&input(i,source),run.application_output_bytes as u64,run.compile_dispatches as u64,&exec,&auth).unwrap();
        let mut debug=crate::anka64::execution_debug::ExecutionDebug::new("ba155-abi2").unwrap();
        let mut polls=0;
        let epoch=loop {
            if let Some(epoch)=service.poll(job,&exec,&auth).unwrap(){break epoch;}
            polls+=1;
            debug.check(&service.kernel,polls,||format!("case={label} {}",service.diagnostic_progress(job))).unwrap();
        };
        let linked=service.link(&[epoch],&exec,&auth).unwrap();
        let result=service.run(linked,&exec,|b|{assert!(b.is_empty());Ok(())}).unwrap();
        assert_eq!(&result,want,"ABI-2 {label}");
        assert_eq!(service.storage_checkpoint("BA155 case complete").unwrap(),0);
    }
    eprintln!("BA155 guest acceptance passed: complete-byte fixed point, both compiler paths, TC134 witness and focused faults");
}
