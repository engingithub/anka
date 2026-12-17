//! TH141 one exact producer lineage, both compiler profiles, fresh execution.
use super::*;
use crate::anka64::source_bundle::{SourceBundleMember,HeaderBinding,PreprocessingPolicy,run_ankapp,AnkaPreprocessError};
use crate::anka64::os::{ProcessResult,compiler_retry::service::RebuildService};
use crate::anka64::compiler_adapter::producer::PreparedProducer;
const SOURCES:[&[u8];3]=[
    include_bytes!("../../../userspace/bin/target_headers_probe.c"),
    b"#include <errno.h>\nint th141_mark(void){errno=ENOMEM;return errno;}\n",
    include_bytes!("../../../userspace/lib/errno.c"),
];
fn bundle(source:&[u8])->SourceBundle {
    let headers=[("errno.h",include_bytes!("../../../userspace/include/errno.h").as_slice()),
        ("limits.h",include_bytes!("../../../userspace/include/limits.h").as_slice()),
        ("stddef.h",include_bytes!("../../../userspace/include/stddef.h").as_slice()),
        ("sys/types.h",include_bytes!("../../../userspace/include/sys/types.h").as_slice())];
    let mut members=vec![SourceBundleMember::new("/main.c",source.to_vec()).unwrap()];
    for (name,bytes) in headers {members.push(SourceBundleMember::new(name,bytes.to_vec()).unwrap());}
    let mut edges=Vec::new();
    for name in ["errno.h","limits.h","stddef.h","sys/types.h"] {edges.push(HeaderBinding {requester:"/main.c".into(),delimiter:60,spelling:name.into(),target:name.into()});}
    edges.push(HeaderBinding {requester:"sys/types.h".into(),delimiter:60,spelling:"stddef.h".into(),target:"stddef.h".into()});
    SourceBundle::authorized("/main.c",members,PreprocessingPolicy::from_environment().unwrap(),edges,None).unwrap()
}
// Fast reproduction of the measured simultaneous peak. Boot RAM/metadata and
// PP charges use current selections. The additional retained custody is the
// observed 127348736-byte service total minus its 73400320-byte boot charge.
// This historical floor catches the reported refusal; it does not purport to
// predict arbitrary future producer, publication, or concurrent-job growth.
fn preflight_storage()->Result<(),String> {
    let (registry,_,profile)=RebuildService::selected_profiles()?;
    preflight_storage_profile(registry,profile)
}
fn preflight_storage_profile(
    registry:crate::anka64::os::compiler_retry::registry_config::CompilerRegistryConfig,
    profile:crate::anka64::os::compiler_retry::storage_profile::CompilerStorageProfile)->Result<(),String> {
    let bundles:Vec<_>=SOURCES.iter().map(|source|bundle(source)).collect();
    crate::anka64::os::compiler_retry::service::storage_checks::preflight(registry,profile,&bundles)
}
#[test]
fn th141_target_headers_storage_preflight(){
    use crate::anka64::os::compiler_retry::{registry_config::CompilerRegistryConfig,storage_profile::CompilerStorageProfile};
    // The ordinary suite also runs without a selected file. Keep that default
    // intact; exercise the actual acceptance selection explicitly in this case.
    if std::env::var_os("ANKA_COMPILER_STORAGE_CONFIG").is_some() {preflight_storage().unwrap();}
    else {
        let p=CompilerStorageProfile::parse(include_str!("../../../config/compiler-storage-large.conf")).unwrap();
        let limits=CompilerRegistryConfig::service().limits();
        preflight_storage_profile(CompilerRegistryConfig::new(limits.slots,limits.scopes,p.global_bytes()).unwrap(),p).unwrap();
    }
}

fn lineage(exec:&DeveloperExecutionAuthority)->Cc2FixedPointWitness {
    preflight_storage().unwrap();
    eprintln!("TH141 fixed point: preprocessing={:?}",PreprocessingPolicy::from_environment().unwrap());
    crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(Some(exec),
        include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),
        include_bytes!("../../../userspace/system/compiler/ankapp.c"),
        include_bytes!("../../../userspace/system/compiler/ankald.c")).unwrap()
}
#[test]
#[ignore="TH141: exact self-hosting, source maps, protected errno, Stage-3 and ABI-2"]
fn th141_target_headers_guest_integration(){
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    let started=std::time::Instant::now();
    let lineage=lineage(&exec);
    let (_,pp,_)=lineage.application_tools().unwrap();
    for (source,want) in [
        (b"#line 42 \"plural.y\"\n__LINE__ __FILE__\n".as_slice(),b"\n42 \"plural.y\"\n".as_slice()),
        (b"#define N 42\n#line N \"x\"\n__LINE__\n".as_slice(),b"\n\n42\n".as_slice()),
        (b"#line 2147483647\n__LINE__\n__LINE__\n".as_slice(),b"\n2147483647\n2147483648\n".as_slice()),
    ] {
        let b=bundle(source);let result=run_ankapp(&pp.bytes,&b).unwrap();
        assert_eq!(result.bytes,want);assert!(result.source_map.matches(&b,&result.bytes));
        assert!(result.source_map.locate(&b,1).is_some());
    }
    for source in [b"#line 0\n__LINE__\n".as_slice(),b"#line 42 \"a\" \"b\"\n".as_slice(),b"#line 1 \"\\0\"\n".as_slice()] {
        assert_eq!(run_ankapp(&pp.bytes,&bundle(source)),Err(AnkaPreprocessError::PreprocessorRejected(24)));
    }
    eprintln!("TH141 Stage-3: headers, cross-module errno and fresh launches");
    let mut store=RebuildArtifactStore::new();let mut epochs=Vec::new();
    for source in SOURCES {
        let b=bundle(source);let epoch=store.compile_module(store.epoch(),&lineage,&b,Some(&exec),Some(&auth)).unwrap();
        let r=store.receipt(epoch).unwrap();assert!(r.source_map.matches(&b,&r.effective_source));epochs.push(epoch);
    }
    let frozen=store.freeze_modules(&epochs).unwrap();let linked=store.link_modules(&frozen,Some(&exec),Some(&auth)).unwrap();
    let receipt=store.linked_receipt(linked).unwrap().clone();
    for _ in 0..2 {assert_eq!(store.run_linked_c_application(&receipt,Some(&exec)).unwrap().child_result,ProcessResult::Exited(42));}
    drop(store);
    abi2(&lineage,&exec,&auth);
    eprintln!("TH141 guest acceptance passed: fixed point; maps; Stage-3/ABI-2=42; fresh errno; denied header; elapsed={:?}",started.elapsed());
}

fn abi2(lineage:&Cc2FixedPointWitness,exec:&DeveloperExecutionAuthority,auth:&RebuildPublicationAuthority) {
    eprintln!("TH141 ABI-2: prepare immutable producer once; fresh service realm");
    let producer=PreparedProducer::build(lineage,exec).unwrap();
    let mut service=RebuildService::new_with_prepared_producer(lineage,exec,&producer).unwrap();
    let mut epochs=Vec::new();
    for (index,source) in SOURCES.into_iter().enumerate() {
        service.storage_checkpoint(&format!("TH141 ABI-2 module {index}")).unwrap();
        let work=service.kernel.fabric.compiler_run_config.compile_dispatches as u64;
        let job=service.submit(&bundle(source),0x40000,work,exec,auth).unwrap();
        let mut debug=crate::anka64::execution_debug::ExecutionDebug::new("th141-abi2").unwrap();let mut polls=0;
        loop {
            let result=service.poll(job,exec,auth).unwrap();polls+=1;
            debug.check(&service.kernel,polls,||"TH141 current request".into()).unwrap();
            if let Some(epoch)=result {epochs.push(epoch);break;}
        }
    }
    let linked=service.link(&epochs,exec,auth).unwrap();
    for _ in 0..2 {assert_eq!(service.run(linked,exec,|b|{assert!(b.is_empty());Ok(())}).unwrap(),ProcessResult::Exited(42));}
    let denied=bundle(SOURCES[0]).with_bindings(vec![]).unwrap();
    let work=service.kernel.fabric.compiler_run_config.compile_dispatches as u64;
    let refused=service.submit(&denied,0x40000,work,exec,auth).unwrap_err();
    assert!(refused.contains("Preprocess(PreprocessorRejected(2))"),
        "denied include must reach authorization refusal, not an unrelated quota failure: {refused}");
    assert_eq!(service.storage_checkpoint("TH141 ABI-2 completed").unwrap(),0);
}

#[test]
#[ignore="TH141 continuation: rebuild required lineage, then ABI-2; earlier Stage-3 acceptance is separate"]
fn th141_target_headers_abi2_continuation(){
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    let started=std::time::Instant::now();let lineage=lineage(&exec);
    abi2(&lineage,&exec,&auth);
    eprintln!("TH141 ABI-2 continuation passed: fixed point; modules/linked launches=42; fresh errno; denied header; elapsed={:?}. Stage-3 was not rerun.",started.elapsed());
}
