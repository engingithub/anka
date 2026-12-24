//! TC153 declaration and protected linkage witness. The separate provider
//! module is test-only sentinel code, not NLS runtime acceptance.
use super::*;
use crate::anka64::source_bundle::{SourceBundleMember,HeaderBinding,PreprocessingPolicy};
use crate::anka64::os::{ProcessResult,compiler_retry::service::RebuildService};
use crate::anka64::compiler_adapter::producer::PreparedProducer;

const CONSUMER:&[u8]=include_bytes!("../../../scripts/nls-interface-consumer.c");
const PROVIDER:&[u8]=include_bytes!("../../../scripts/nls-interface-provider.c");

fn bundle(source:&[u8])->SourceBundle {
    let headers:&[(&str,&[u8])]=&[
        ("libintl.h",include_bytes!("../../../userspace/include/libintl.h")),
        ("locale.h",include_bytes!("../../../userspace/include/locale.h")),
        ("anka/locale_types.h",include_bytes!("../../../userspace/include/anka/locale_types.h")),
    ];
    let mut members=vec![SourceBundleMember::new("/main.c",source.to_vec()).unwrap()];
    for (name,bytes) in headers {
        members.push(SourceBundleMember::new(*name,bytes.to_vec()).unwrap());
    }
    let mut bindings=Vec::new();
    for (requester,bytes) in std::iter::once(("/main.c",source)).chain(headers.iter().copied()){
        for line in std::str::from_utf8(bytes).unwrap().lines(){
            if let Some(spelling)=line.trim().strip_prefix("#include <").and_then(|s|s.strip_suffix('>')){
                assert!(headers.iter().any(|(name,_)|*name==spelling));
                let edge=HeaderBinding{requester:requester.into(),delimiter:60,spelling:spelling.into(),target:spelling.into()};
                if !bindings.contains(&edge){bindings.push(edge);}
            }
        }
    }
    SourceBundle::authorized("/main.c",members,PreprocessingPolicy::from_environment().unwrap(),bindings,None).unwrap()
}

#[test]
fn tc153_storage_preflight(){
    let (mut registry,_,mut profile)=RebuildService::selected_profiles().unwrap();
    if std::env::var_os("ANKA_COMPILER_STORAGE_CONFIG").is_none(){
        profile=crate::anka64::os::compiler_retry::storage_profile::CompilerStorageProfile::parse(
            include_str!("../../../config/compiler-storage-large.conf")).unwrap();
        let limits=registry.limits();
        registry=crate::anka64::os::compiler_retry::registry_config::CompilerRegistryConfig::new(
            limits.slots,limits.scopes,profile.global_bytes()).unwrap();
    }
    crate::anka64::os::compiler_retry::service::storage_checks::preflight(registry,profile,&[bundle(CONSUMER),bundle(PROVIDER)]).unwrap();
}

#[test]
#[ignore="TC153 exact compiler fixed point and protected declaration/linkage fixture, not a translation provider"]
fn tc153_guest_fixed_point_and_both_compilers(){
    tc153_storage_preflight();
    let exec=DeveloperExecutionAuthority::provision();
    let auth=RebuildPublicationAuthority::provision();
    let lineage=crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),
        include_bytes!("../../../userspace/system/compiler/ankapp.c"),
        include_bytes!("../../../userspace/system/compiler/ankald.c")).unwrap();
    assert_eq!(lineage.aom_1,lineage.aom_2);
    assert_eq!(lineage.cc2_1.bytes,lineage.cc2_2.bytes);
    eprintln!("TC153 exact fixed point: AOM={} image={} bytes",lineage.aom_1.len(),lineage.cc2_1.bytes.len());

    eprintln!("TC153 Stage-3: consumer import refusal then separate fixture linkage");
    let mut store=RebuildArtifactStore::new();
    let app=store.compile_module(store.epoch(),&lineage,&bundle(CONSUMER),Some(&exec),Some(&auth)).unwrap();
    let before=store.epoch();
    let frozen=store.freeze_modules(&[app]).unwrap();
    let err=store.link_modules(&frozen,Some(&exec),Some(&auth)).unwrap_err();
    assert!(matches!(&err,CompilerAdapterError::Link(AnkaldError::InvalidProtectedLayout)),"{err:?}");
    assert_eq!(store.epoch(),before);
    let provider=store.compile_module(store.epoch(),&lineage,&bundle(PROVIDER),Some(&exec),Some(&auth)).unwrap();
    let frozen=store.freeze_modules(&[app,provider]).unwrap();
    let linked=store.link_modules(&frozen,Some(&exec),Some(&auth)).unwrap();
    let receipt=store.linked_receipt(linked).unwrap().clone();
    for _ in 0..2 {
        let report=store.run_linked_c_application(&receipt,Some(&exec)).unwrap();
        assert_eq!(report.child_result,ProcessResult::Exited(42));
        assert!(report.byte_output.is_empty());
    }
    drop(store);

    eprintln!("TC153 ABI-2: consumer import refusal then separate fixture linkage");
    let producer=PreparedProducer::build(&lineage,&exec).unwrap();
    let mut service=RebuildService::new_with_prepared_producer(&lineage,&exec,&producer).unwrap();
    let mut epochs=Vec::new();
    for (name,source) in [("consumer",CONSUMER),("test-only provider",PROVIDER)] {
        let run=service.kernel.fabric.compiler_run_config;
        let job=service.submit(&bundle(source),run.application_output_bytes as u64,run.compile_dispatches as u64,&exec,&auth).unwrap();
        let mut debug=crate::anka64::execution_debug::ExecutionDebug::new("tc153-abi2").unwrap();
        let mut polls=0;
        let epoch=loop {
            if let Some(epoch)=service.poll(job,&exec,&auth).unwrap(){break epoch;}
            polls+=1;
            debug.check(&service.kernel,polls,||format!("module={name} {}",service.diagnostic_progress(job))).unwrap();
        };
        epochs.push(epoch);
        assert_eq!(service.storage_checkpoint("TC153 module complete").unwrap(),0);
        if epochs.len()==1 {
            let before=service.kernel.compiler_publication_epoch();
            let err=service.link(&epochs,&exec,&auth).unwrap_err();
            assert_eq!(err,"Link(InvalidProtectedLayout)");
            assert_eq!(service.kernel.compiler_publication_epoch(),before);
            assert_eq!(service.storage_checkpoint("TC153 refused link").unwrap(),0);
        }
    }
    let linked=service.link(&epochs,&exec,&auth).unwrap();
    for _ in 0..2 {
        assert_eq!(service.run(linked,&exec,|b|{assert!(b.is_empty());Ok(())}).unwrap(),ProcessResult::Exited(42));
    }
    assert_eq!(service.storage_checkpoint("TC153 complete").unwrap(),0);
    eprintln!("TC153 guest acceptance passed: complete-byte fixed point, both compiler paths, missing-provider refusals and test-only linkage");
}
