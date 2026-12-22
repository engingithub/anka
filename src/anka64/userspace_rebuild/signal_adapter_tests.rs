//! SA148 exact fixed-point and ordinary local adapter guest acceptance.
//! Native ingress is intentionally not launched through restricted applications.
use super::*;
use crate::anka64::source_bundle::{SourceBundleMember,HeaderBinding,PreprocessingPolicy};
use crate::anka64::os::{ProcessResult,compiler_retry::service::RebuildService};
use crate::anka64::compiler_adapter::producer::PreparedProducer;
const SOURCES:&[(&str,&[u8])]=&[
    ("signal",include_bytes!("../../../userspace/lib/signal.c")),
    ("errno",include_bytes!("../../../userspace/lib/errno.c")),
    ("probe",include_bytes!("../../../userspace/bin/signal_adapter_probe.c")),
];
fn bundle(source:&[u8])->SourceBundle {
    let headers:&[(&str,&[u8])]=&[
        ("signal.h",include_bytes!("../../../userspace/include/signal.h")),
        ("errno.h",include_bytes!("../../../userspace/include/errno.h")),
        ("anka/signal_adapter.h",include_bytes!("../../../userspace/include/anka/signal_adapter.h")),
        ("anka/signal_internal.h",include_bytes!("../../../userspace/include/anka/signal_internal.h")),
        ("anka/native_event.h",include_bytes!("../../../userspace/include/anka/native_event.h")),
    ];
    let mut members=vec![SourceBundleMember::new("/main.c",source.to_vec()).unwrap()];
    for(name,bytes)in headers{members.push(SourceBundleMember::new(*name,bytes.to_vec()).unwrap());}
    // Authority edges come only from literal includes in these exact members.
    let mut bindings=Vec::new();
    for(requester,bytes)in std::iter::once(("/main.c",source)).chain(headers.iter().copied()){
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
fn sa148_storage_preflight(){
    let (mut registry,_,mut profile)=RebuildService::selected_profiles().unwrap();
    if std::env::var_os("ANKA_COMPILER_STORAGE_CONFIG").is_none(){
        profile=crate::anka64::os::compiler_retry::storage_profile::CompilerStorageProfile::parse(
            include_str!("../../../config/compiler-storage-large.conf")).unwrap();
        let limits=registry.limits();
        registry=crate::anka64::os::compiler_retry::registry_config::CompilerRegistryConfig::new(
            limits.slots,limits.scopes,profile.global_bytes()).unwrap();
    }
    let sources:Vec<_>=SOURCES.iter().map(|(_,s)|bundle(s)).collect();
    crate::anka64::os::compiler_retry::service::storage_checks::preflight(registry,profile,&sources).unwrap();
}
#[test]
#[ignore="SA148 complete compiler fixed point, guest-built libraries, both paths and fresh local adapter state"]
fn sa148_guest_fixed_point_and_both_compilers(){
    sa148_storage_preflight();
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    eprintln!("SA148 compiler={:?}",crate::anka64::compiler_run_config::CompilerRunConfig::from_environment().unwrap());
    let lineage=crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),
        include_bytes!("../../../userspace/system/compiler/ankapp.c"),
        include_bytes!("../../../userspace/system/compiler/ankald.c")).unwrap();
    assert_eq!(lineage.aom_1,lineage.aom_2);assert_eq!(lineage.cc2_1.bytes,lineage.cc2_2.bytes);
    eprintln!("SA148 exact fixed point: AOM={} image={} bytes",lineage.aom_1.len(),lineage.cc2_1.bytes.len());
    let mut store=RebuildArtifactStore::new();let mut epochs=Vec::new();
    for(name,source)in SOURCES{eprintln!("SA148 Stage-3: {name}");epochs.push(store.compile_module(store.epoch(),&lineage,&bundle(source),Some(&exec),Some(&auth)).unwrap());}
    let request=store.freeze_modules(&epochs).unwrap();let epoch=store.link_modules(&request,Some(&exec),Some(&auth)).unwrap();
    let receipt=store.linked_receipt(epoch).unwrap().clone();
    for _ in 0..2{let r=store.run_linked_c_application(&receipt,Some(&exec)).unwrap();assert_eq!(r.child_result,ProcessResult::Exited(42));assert!(r.byte_output.is_empty());}
    drop(store);
    let producer=PreparedProducer::build(&lineage,&exec).unwrap();
    let mut service=RebuildService::new_with_prepared_producer(&lineage,&exec,&producer).unwrap();let mut epochs=Vec::new();
    for(name,source)in SOURCES{
        service.storage_checkpoint("SA148 before module").unwrap();let run=service.kernel.fabric.compiler_run_config;
        let job=service.submit(&bundle(source),run.application_output_bytes as u64,run.compile_dispatches as u64,&exec,&auth).unwrap();
        let mut debug=crate::anka64::execution_debug::ExecutionDebug::new("sa148-abi2").unwrap();let mut polls=0;
        loop{if let Some(epoch)=service.poll(job,&exec,&auth).unwrap(){epochs.push(epoch);break;}
            polls+=1;debug.check(&service.kernel,polls,||format!("module={name} {}",service.diagnostic_progress(job))).unwrap();}
    }
    let image=service.link(&epochs,&exec,&auth).unwrap();
    for _ in 0..2{assert_eq!(service.run(image,&exec,|b|{assert!(b.is_empty());Ok(())}).unwrap(),ProcessResult::Exited(42));}
    assert_eq!(service.storage_checkpoint("SA148 complete").unwrap(),0);
    eprintln!("SA148 guest acceptance passed: exact complete fixed point, Stage-3=42, ABI-2=42, fresh ordinary local adapter launches");
}
