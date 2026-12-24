//! TC154 actual protected C32 conversions and separate-module linkage.
use super::*;
use crate::anka64::source_bundle::{SourceBundleMember,HeaderBinding,PreprocessingPolicy};
use crate::anka64::os::{ProcessResult,compiler_retry::service::RebuildService};
use crate::anka64::compiler_adapter::producer::PreparedProducer;

const LIBRARIES:&[(&str,&[u8])]=&[
    ("uchar",include_bytes!("../../../userspace/lib/uchar.c")),
    ("multibyte",include_bytes!("../../../userspace/lib/multibyte.c")),
    ("locale",include_bytes!("../../../userspace/lib/locale.c")),
    ("errno",include_bytes!("../../../userspace/lib/errno.c")),
];
const CASES:&[(&str,&[u8],ProcessResult)]=&[
    ("C32 conversion probe",include_bytes!("../../../userspace/bin/uchar_probe.c"),ProcessResult::Exited(42)),
    ("input-cell",include_bytes!("../../../scripts/fixtures/uchar/input-cell.c"),ProcessResult::ProtectionFault),
    ("output-cell",include_bytes!("../../../scripts/fixtures/uchar/output-cell.c"),ProcessResult::ProtectionFault),
    ("short-scalar",include_bytes!("../../../scripts/fixtures/uchar/short-scalar.c"),ProcessResult::ProtectionFault),
    ("short-encode",include_bytes!("../../../scripts/fixtures/uchar/short-encode.c"),ProcessResult::ProtectionFault),
    ("readonly-encode",include_bytes!("../../../scripts/fixtures/uchar/readonly-encode.c"),ProcessResult::ProtectionFault),
    ("stale-input",include_bytes!("../../../scripts/fixtures/uchar/stale-input.c"),ProcessResult::ProtectionFault),
    ("overlap-state",include_bytes!("../../../scripts/fixtures/uchar/overlap-state.c"),ProcessResult::ProtectionFault),
    ("readonly-state",include_bytes!("../../../scripts/fixtures/uchar/readonly-state.c"),ProcessResult::ProtectionFault),
    ("one-past-input",include_bytes!("../../../scripts/fixtures/uchar/one-past-input.c"),ProcessResult::ProtectionFault),
    ("overlap-encode",include_bytes!("../../../scripts/fixtures/uchar/overlap-encode.c"),ProcessResult::ProtectionFault),
    ("short-state",include_bytes!("../../../scripts/fixtures/uchar/short-state.c"),ProcessResult::ProtectionFault),
];

fn bundle(source:&[u8])->SourceBundle {
    let headers:&[(&str,&[u8])]=&[
        ("stddef.h",include_bytes!("../../../userspace/include/stddef.h")),
        ("errno.h",include_bytes!("../../../userspace/include/errno.h")),
        ("limits.h",include_bytes!("../../../userspace/include/limits.h")),
        ("anka/locale_types.h",include_bytes!("../../../userspace/include/anka/locale_types.h")),
        ("ctype.h",include_bytes!("../../../userspace/include/ctype.h")),
        ("locale.h",include_bytes!("../../../userspace/include/locale.h")),
        ("wctype.h",include_bytes!("../../../userspace/include/wctype.h")),
        ("wchar.h",include_bytes!("../../../userspace/include/wchar.h")),
        ("langinfo.h",include_bytes!("../../../userspace/include/langinfo.h")),
        ("uchar.h",include_bytes!("../../../userspace/include/uchar.h")),
        ("stdint.h",include_bytes!("../../../userspace/include/stdint.h")),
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
fn tc154_storage_preflight(){
    let (mut registry,_,mut profile)=RebuildService::selected_profiles().unwrap();
    if std::env::var_os("ANKA_COMPILER_STORAGE_CONFIG").is_none(){
        profile=crate::anka64::os::compiler_retry::storage_profile::CompilerStorageProfile::parse(
            include_str!("../../../config/compiler-storage-large.conf")).unwrap();
        let limits=registry.limits();
        registry=crate::anka64::os::compiler_retry::registry_config::CompilerRegistryConfig::new(
            limits.slots,limits.scopes,profile.global_bytes()).unwrap();
    }
    let bundles:Vec<_>=LIBRARIES.iter().map(|(_,source)|bundle(source)).chain(CASES.iter().map(|(_,source,_)|bundle(source))).collect();
    crate::anka64::os::compiler_retry::service::storage_checks::preflight(registry,profile,&bundles).unwrap();
}


fn tc154_lineage(exec:&DeveloperExecutionAuthority)->Cc2FixedPointWitness {
    let lineage=crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(Some(exec),
        include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),
        include_bytes!("../../../userspace/system/compiler/ankapp.c"),
        include_bytes!("../../../userspace/system/compiler/ankald.c")).unwrap();
    assert_eq!(lineage.aom_1,lineage.aom_2);
    assert_eq!(lineage.cc2_1.bytes,lineage.cc2_2.bytes);
    eprintln!("TC154 exact fixed point: AOM={} image={} bytes",lineage.aom_1.len(),lineage.cc2_1.bytes.len());

    lineage
}

#[test]
#[ignore="TC154 exact fixed point, actual separately linked C32 conversions and protected refusal witnesses"]
fn tc154_guest_fixed_point_and_both_compilers(){
    tc154_storage_preflight();
    let exec=DeveloperExecutionAuthority::provision();
    let auth=RebuildPublicationAuthority::provision();
    let lineage=tc154_lineage(&exec);

    let mut store=RebuildArtifactStore::new();
    let mut libraries=Vec::new();
    for (name,source) in LIBRARIES {
        eprintln!("TC154 Stage-3 compile library {name}");
        libraries.push(store.compile_module(store.epoch(),&lineage,&bundle(source),Some(&exec),Some(&auth)).unwrap());
    }
    for (index,(name,source,want)) in CASES.iter().enumerate(){
        eprintln!("TC154 Stage-3 {}/{} {name}: compile",index+1,CASES.len());
        let app=store.compile_module(store.epoch(),&lineage,&bundle(source),Some(&exec),Some(&auth)).unwrap();
        if index==0{
            let before=store.epoch();
            let frozen=store.freeze_modules(&[app]).unwrap();
            let err=store.link_modules(&frozen,Some(&exec),Some(&auth)).unwrap_err();
            assert!(matches!(&err,CompilerAdapterError::Link(AnkaldError::InvalidProtectedLayout)),"{err:?}");
            assert_eq!(store.epoch(),before);
        }
        let mut epochs=vec![app];epochs.extend_from_slice(&libraries);
        eprintln!("TC154 Stage-3 {name}: link and execute");
        let frozen=store.freeze_modules(&epochs).unwrap();
        let linked=store.link_modules(&frozen,Some(&exec),Some(&auth)).unwrap();
        let receipt=store.linked_receipt(linked).unwrap().clone();
        let report=store.run_linked_c_application(&receipt,Some(&exec)).unwrap();
        assert_eq!(&report.child_result,want,"Stage-3 {name}");
        assert!(report.byte_output.is_empty());
        eprintln!("TC154 Stage-3 {name}: {:?}",report.child_result);
    }
    drop(store);

    tc154_abi2_cases(&lineage,&exec,&auth,0..CASES.len(),false);
    eprintln!("TC154 guest acceptance passed: complete-byte fixed point, both compiler paths, actual conversions and 11 protected refusals per path");
}

/// Advance the existing authorized heap cleanup worker, never bypass accounting
/// or refund a live allocation. The configured service cleanup budget is shared
/// with compiler retirement. A blocked job may return false, so exact counter
/// restoration below remains necessary in addition to quiescence.
fn tc154_drain(service:&mut RebuildService) {
    let rounds=service.kernel.fabric.compiler_run_config.service_cleanup_rounds;
    for _ in 0..rounds {
        if !service.kernel.advance_heap_cleanup(){return;}
    }
    panic!("TC154 linked-publication cleanup exceeds configured service_cleanup_rounds={rounds}");
}

fn tc154_abi2_cases(
    lineage:&Cc2FixedPointWitness, exec:&DeveloperExecutionAuthority,
    auth:&RebuildPublicationAuthority, indices:impl IntoIterator<Item=usize>,
    include_control:bool,
) {
    let producer=PreparedProducer::build(lineage,exec).unwrap();
    let mut service=RebuildService::new_with_prepared_producer(lineage,exec,&producer).unwrap();
    let mut libraries=Vec::new();
    let compile=|service:&mut RebuildService,name:&str,source:&[u8]|{
        eprintln!("TC154 ABI-2 compile {name}");
        let run=service.kernel.fabric.compiler_run_config;
        let job=service.submit(&bundle(source),run.application_output_bytes as u64,run.compile_dispatches as u64,exec,auth).unwrap();
        let mut debug=crate::anka64::execution_debug::ExecutionDebug::new("tc154-abi2").unwrap();
        let mut polls=0;
        let epoch=loop{
            if let Some(epoch)=service.poll(job,exec,auth).unwrap(){break epoch;}
            polls+=1;
            debug.check(&service.kernel,polls,||format!("module={name} {}",service.diagnostic_progress(job))).unwrap();
        };
        assert_eq!(service.storage_checkpoint("TC154 module complete").unwrap(),0);
        epoch
    };
    for (name,source) in LIBRARIES {libraries.push(compile(&mut service,name,source));}
    let control=include_control.then_some(0);
    for index in control.into_iter().chain(indices) {
        let (name,source,want)=&CASES[index];
        eprintln!("TC154 ABI-2 {}/{} {name}",index+1,CASES.len());
        let app=compile(&mut service,name,source);
        tc154_drain(&mut service);
        let baseline=service.storage_counts("TC154 pre-link custody").unwrap();
        assert_eq!(baseline[2],0);
        if index==0 {
            let before=service.kernel.compiler_publication_epoch();
            let err=service.link(&[app],exec,auth).unwrap_err();
            assert_eq!(err,"Link(InvalidProtectedLayout)");
            assert_eq!(service.kernel.compiler_publication_epoch(),before);
            tc154_drain(&mut service);
            assert_eq!(service.storage_counts("TC154 refused link").unwrap(),baseline);
        }
        let mut epochs=vec![app];epochs.extend_from_slice(&libraries);
        let linked=service.link(&epochs,exec,auth).unwrap();
        let result=service.run(linked,exec,|b|{assert!(b.is_empty());Ok(())}).unwrap();
        assert_eq!(&result,want,"ABI-2 {name}");
        eprintln!("TC154 ABI-2 {name}: {result:?}");
        let published=service.storage_counts("TC154 linked custody").unwrap();
        assert!(published[1]>baseline[1],"link must have retained custody");
        assert_eq!(published[2],0);
        service.kernel.discard_linked_compiler_publication(linked,Some(auth)).unwrap();
        assert!(service.kernel.linked_compiler_receipt(linked).is_err());
        tc154_drain(&mut service);
        let reclaimed=service.storage_counts("TC154 reclaimed link").unwrap();
        assert_eq!(reclaimed,baseline,"TC154 {name}: exact link-only refund");
        assert_eq!(service.kernel.compiler_publication_epoch(),linked);
        for epoch in epochs {
            assert!(service.kernel.compiler_publication_receipt(epoch).is_some(),
                "TC154 {name}: linked publication cleanup must preserve module {epoch}");
        }
        eprintln!("TC154 ABI-2 {name}: link reclaimed {} retained bytes",published[1]-reclaimed[1]);
    }
}

#[test]
#[ignore="TC154 focused continuation after the recorded retained-storage refusal"]
fn tc154_guest_abi2_continuation(){
    tc154_storage_preflight();
    let exec=DeveloperExecutionAuthority::provision();
    let auth=RebuildPublicationAuthority::provision();
    let lineage=tc154_lineage(&exec);
    // Earlier laptop run completed indices 0..8. Recheck the positive
    // control and all four unexecuted cases in a fresh service, with cleanup
    // now verified after each linked result. Do not re-run the Stage-3 prefix.
    assert_eq!(CASES[8].0,"readonly-state");
    assert_eq!(CASES[9].0,"one-past-input");
    assert_eq!(CASES[10].0,"overlap-encode");
    assert_eq!(CASES[11].0,"short-state");
    assert_eq!(CASES.len(),12);
    tc154_abi2_cases(&lineage,&exec,&auth,8..CASES.len(),true);
    eprintln!("TC154 ABI-2 continuation passed: complete-byte fixed point, positive control, four outstanding protected refusals and exact link cleanup");
}
