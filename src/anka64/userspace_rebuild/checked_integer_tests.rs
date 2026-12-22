//! TC146: exact compiler lineage, source-authorized header, and real guest runs.
use super::*;
use crate::anka64::source_bundle::{SourceBundleMember,HeaderBinding,PreprocessingPolicy};
use crate::anka64::os::{ProcessResult,compiler_retry::service::RebuildService};
use crate::anka64::compiler_adapter::producer::PreparedProducer;

const PROBE:&[u8]=include_bytes!("../../../userspace/bin/checked_integer_probe.c");
const CASES:&[(&str,&[u8],ProcessResult)]=&[
    ("arithmetic and effects",PROBE,ProcessResult::Exited(42)),
    ("null destination",b"#include <stdckdint.h>\nint main(){int *r=0;return ckd_mul(r,0,0);}\n",ProcessResult::ProtectionFault),
    ("one-past destination",b"#include <stdckdint.h>\nint main(){int a[2];return ckd_sub(&a[2],0,1);}\n",ProcessResult::ProtectionFault),
    ("retired during operand evaluation",b"#include <stdckdint.h>\nint retire(int *p){free(p);return 1;}int main(){int *p=malloc(8);return ckd_add(p,retire(p),1);}\n",ProcessResult::ProtectionFault),
];

fn bundle(source:&[u8])->SourceBundle {
    let mut members=vec![SourceBundleMember::new("/main.c",source.to_vec()).unwrap()];
    let mut bindings=Vec::new();
    for (name,bytes) in [
        ("stdckdint.h",include_bytes!("../../../userspace/include/stdckdint.h").as_slice()),
        ("limits.h",include_bytes!("../../../userspace/include/limits.h").as_slice()),
    ] {
        let spelling=format!("#include <{name}>");
        if std::str::from_utf8(source).unwrap().contains(spelling.as_str()) {
            members.push(SourceBundleMember::new(name,bytes.to_vec()).unwrap());
            bindings.push(HeaderBinding{requester:"/main.c".into(),delimiter:60,spelling:name.into(),target:name.into()});
        }
    }
    SourceBundle::authorized("/main.c",members,PreprocessingPolicy::from_environment().unwrap(),bindings,None).unwrap()
}

#[test]
fn tc146_storage_preflight(){
    let (mut registry,_,mut profile)=RebuildService::selected_profiles().unwrap();
    if std::env::var_os("ANKA_COMPILER_STORAGE_CONFIG").is_none(){
        profile=crate::anka64::os::compiler_retry::storage_profile::CompilerStorageProfile::parse(
            include_str!("../../../config/compiler-storage-large.conf")).unwrap();
        let limits=registry.limits();
        registry=crate::anka64::os::compiler_retry::registry_config::CompilerRegistryConfig::new(
            limits.slots,limits.scopes,profile.global_bytes()).unwrap();
    }
    let sources:Vec<_>=CASES.iter().map(|(_,source,_)|bundle(source)).collect();
    crate::anka64::os::compiler_retry::service::storage_checks::preflight(registry,profile,&sources).unwrap();
}

#[test]
#[ignore="TC146 exact fixed point and actual checked integer execution by both compilers"]
fn tc146_guest_fixed_point_and_both_compilers(){
    tc146_storage_preflight();
    let exec=DeveloperExecutionAuthority::provision();
    let auth=RebuildPublicationAuthority::provision();
    eprintln!("TC146 selected compiler policy {:?}",crate::anka64::compiler_run_config::CompilerRunConfig::from_environment().unwrap());
    let lineage=crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),
        include_bytes!("../../../userspace/system/compiler/ankapp.c"),
        include_bytes!("../../../userspace/system/compiler/ankald.c")).unwrap();
    assert_eq!(lineage.aom_1,lineage.aom_2);
    assert_eq!(lineage.cc2_1.bytes,lineage.cc2_2.bytes);
    eprintln!("TC146 exact fixed point: AOM={} image={} bytes",lineage.aom_1.len(),lineage.cc2_1.bytes.len());

    for (name,source,want) in CASES {
        eprintln!("TC146 Stage-3: {name}");
        let mut store=RebuildArtifactStore::new();
        let epoch=store.compile_module(store.epoch(),&lineage,&bundle(source),Some(&exec),Some(&auth)).unwrap();
        let frozen=store.freeze_modules(&[epoch]).unwrap();
        let linked=store.link_modules(&frozen,Some(&exec),Some(&auth)).unwrap();
        let receipt=store.linked_receipt(linked).unwrap().clone();
        for _ in 0..2 {
            let report=store.run_linked_c_application(&receipt,Some(&exec)).unwrap();
            assert_eq!(&report.child_result,want,"Stage-3 {name}");
            assert!(report.byte_output.is_empty());
        }
    }

    let producer=PreparedProducer::build(&lineage,&exec).unwrap();
    // Each case has independent publication custody. Reuse the exact producer,
    // not a fresh compiler build or a changed policy between cases.
    for (name,source,want) in CASES {
        eprintln!("TC146 ABI-2: {name}");
        let mut service=RebuildService::new_with_prepared_producer(&lineage,&exec,&producer).unwrap();
        service.storage_checkpoint("TC146 before module").unwrap();
        let run=service.kernel.fabric.compiler_run_config;
        let job=service.submit(&bundle(source),run.application_output_bytes as u64,run.compile_dispatches as u64,&exec,&auth).unwrap();
        let mut debug=crate::anka64::execution_debug::ExecutionDebug::new("tc146-abi2").unwrap();
        let mut polls=0;
        let epoch=loop {
            if let Some(epoch)=service.poll(job,&exec,&auth).unwrap(){break epoch;}
            polls+=1;
            debug.check(&service.kernel,polls,||format!("module={name} {}",service.diagnostic_progress(job))).unwrap();
        };
        let linked=service.link(&[epoch],&exec,&auth).unwrap();
        for _ in 0..2 {
            assert_eq!(&service.run(linked,&exec,|b|{assert!(b.is_empty());Ok(())}).unwrap(),want,"ABI-2 {name}");
        }
        assert_eq!(service.storage_checkpoint("TC146 complete").unwrap(),0);
    }
    eprintln!("TC146 guest acceptance passed: complete-byte fixed point, both compiler paths, fresh success and protected failure cases");
}
