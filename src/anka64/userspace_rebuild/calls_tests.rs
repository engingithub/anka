//! TC144 guest construction uses the unchanged complete-byte fixed-point witness.
use super::*;
use crate::anka64::source_bundle::{SourceBundleMember,HeaderBinding,PreprocessingPolicy};
use crate::anka64::os::{ProcessResult,compiler_retry::service::RebuildService};
use crate::anka64::compiler_adapter::producer::PreparedProducer;
const SOURCES:&[(&str,&[u8])]=&[
    ("provider",b"int twice(int n){return n+n;}\n"),
    ("calls",include_bytes!("../../../userspace/bin/calls_probe.c")),
];
fn bundle(source:&[u8])->SourceBundle {
    SourceBundle::authorized("/main.c",vec![
        SourceBundleMember::new("/main.c",source.to_vec()).unwrap(),
        SourceBundleMember::new("stdarg.h",include_bytes!("../../../userspace/include/stdarg.h").to_vec()).unwrap(),
    ],PreprocessingPolicy::from_environment().unwrap(),vec![HeaderBinding{
        requester:"/main.c".into(),delimiter:60,spelling:"stdarg.h".into(),target:"stdarg.h".into(),
    }],None).unwrap()
}
#[test]
fn tc144_call_storage_preflight(){
    let (mut registry,_,mut profile)=RebuildService::selected_profiles().unwrap();
    if std::env::var_os("ANKA_COMPILER_STORAGE_CONFIG").is_none(){
        profile=crate::anka64::os::compiler_retry::storage_profile::CompilerStorageProfile::parse(
            include_str!("../../../config/compiler-storage-large.conf")).unwrap();
        let limits=registry.limits();registry=crate::anka64::os::compiler_retry::registry_config::CompilerRegistryConfig::new(
            limits.slots,limits.scopes,profile.global_bytes()).unwrap();
    }
    let sources:Vec<_>=SOURCES.iter().map(|(_,s)|bundle(s)).collect();
    crate::anka64::os::compiler_retry::service::storage_checks::preflight(registry,profile,&sources).unwrap();
}
#[test]
#[ignore="TC144 exact fixed point followed by Stage-3 and ABI-2 guest construction"]
fn tc144_guest_fixed_point_and_both_compilers(){
    tc144_call_storage_preflight();
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    eprintln!("TC144: complete-byte fixed point; call policy {:?}",crate::anka64::compiler_run_config::CompilerRunConfig::from_environment().unwrap());
    let lineage=crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),
        include_bytes!("../../../userspace/system/compiler/ankapp.c"),
        include_bytes!("../../../userspace/system/compiler/ankald.c")).unwrap();
    assert_eq!(lineage.aom_1,lineage.aom_2);
    assert_eq!(lineage.cc2_1.bytes,lineage.cc2_2.bytes);
    let mut store=RebuildArtifactStore::new();let mut epochs=Vec::new();
    for (name,source) in SOURCES {
        eprintln!("TC144 Stage-3: {name}");
        epochs.push(store.compile_module(store.epoch(),&lineage,&bundle(source),Some(&exec),Some(&auth)).unwrap());
    }
    let request=store.freeze_modules(&epochs).unwrap();
    let epoch=store.link_modules(&request,Some(&exec),Some(&auth)).unwrap();
    let receipt=store.linked_receipt(epoch).unwrap().clone();
    for _ in 0..2 {assert_eq!(store.run_linked_c_application(&receipt,Some(&exec)).unwrap().child_result,ProcessResult::Exited(42));}
    eprintln!("TC144 Stage-3: both modules linked; two fresh runs exited 42");
    drop(store);
    let producer=PreparedProducer::build(&lineage,&exec).unwrap();
    let mut service=RebuildService::new_with_prepared_producer(&lineage,&exec,&producer).unwrap();
    let mut epochs=Vec::new();
    for (name,source) in SOURCES {
        service.storage_checkpoint("TC144 before module").unwrap();
        let run=service.kernel.fabric.compiler_run_config;
        let job=service.submit(&bundle(source),run.application_output_bytes as u64,run.compile_dispatches as u64,&exec,&auth).unwrap();
        let mut debug=crate::anka64::execution_debug::ExecutionDebug::new("tc144-abi2").unwrap();let mut polls=0;
        loop {
            if let Some(epoch)=service.poll(job,&exec,&auth).unwrap(){epochs.push(epoch);break;}
            polls+=1;debug.check(&service.kernel,polls,||format!("module={name} {}",service.diagnostic_progress(job))).unwrap();
        }
    }
    let image=service.link(&epochs,&exec,&auth).unwrap();
    for _ in 0..2 {assert_eq!(service.run(image,&exec,|b|{assert!(b.is_empty());Ok(())}).unwrap(),ProcessResult::Exited(42));}
    assert_eq!(service.storage_checkpoint("TC144 complete").unwrap(),0);
    eprintln!("TC144 guest acceptance passed: exact fixed point, Stage-3=42, ABI-2=42, fresh launches");
}
