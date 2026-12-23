//! TC145 real AnkaCC libraries and exact fixed-point acceptance.
use super::*;
use crate::anka64::source_bundle::{SourceBundleMember,HeaderBinding,PreprocessingPolicy};
use crate::anka64::os::{ProcessResult,compiler_retry::service::RebuildService};
use crate::anka64::compiler_adapter::producer::PreparedProducer;
use super::nano_adapters_tests::Namespace;
const SOURCES:&[(&str,&[u8])]=&[
    ("stdio",include_bytes!("../../../userspace/lib/stdio.c")),
    ("format",include_bytes!("../../../userspace/lib/format.c")),
    ("dirent",include_bytes!("../../../userspace/lib/dirent.c")),
    ("errno",include_bytes!("../../../userspace/lib/errno.c")),
    ("locale",include_bytes!("../../../userspace/lib/locale.c")),
    ("probe",include_bytes!("../../../userspace/bin/stdio_probe.c")),
];
fn bundle(source:&[u8])->SourceBundle {
    let headers:&[(&str,&[u8])]=&[
        ("stdio.h",include_bytes!("../../../userspace/include/stdio.h")),
        ("stddef.h",include_bytes!("../../../userspace/include/stddef.h")),
        ("stdarg.h",include_bytes!("../../../userspace/include/stdarg.h")),
        ("errno.h",include_bytes!("../../../userspace/include/errno.h")),
        ("stdlib.h",include_bytes!("../../../userspace/include/stdlib.h")),
        ("stdint.h",include_bytes!("../../../userspace/include/stdint.h")),
        ("inttypes.h",include_bytes!("../../../userspace/include/inttypes.h")),
        ("dirent.h",include_bytes!("../../../userspace/include/dirent.h")),
        ("locale.h",include_bytes!("../../../userspace/include/locale.h")),
        ("langinfo.h",include_bytes!("../../../userspace/include/langinfo.h")),
        ("anka/locale_types.h",include_bytes!("../../../userspace/include/anka/locale_types.h")),
        ("anka/path.h",include_bytes!("../../../userspace/include/anka/path.h")),
        ("anka/file.h",include_bytes!("../../../userspace/include/anka/file.h")),
        ("anka/directory.h",include_bytes!("../../../userspace/include/anka/directory.h")),
        ("anka/stdio_internal.h",include_bytes!("../../../userspace/include/anka/stdio_internal.h")),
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
fn tc145_stdio_storage_and_current_module_preflight(){
    let(registry,_,profile)=RebuildService::selected_profiles().unwrap();
    let sources:Vec<_>=SOURCES.iter().map(|(_,s)|bundle(s)).collect();
    crate::anka64::os::compiler_retry::service::storage_checks::preflight(registry,profile,&sources).unwrap();
    for bytes in super::stdio_fixtures::MODULES.iter().copied()
        .chain(super::stdio_fixtures::CLOSE_CASES.iter().map(|(_,bytes,_)|*bytes)){
        crate::anka64::pointer_frames::ValidatedPointerModule::from_aom(bytes).unwrap();
    }
}
#[test]
#[ignore="TC145 complete compiler fixed point, guest-built libraries, both paths and fresh file grants"]
fn tc145_guest_fixed_point_and_both_compilers(){
    tc145_stdio_storage_and_current_module_preflight();
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    eprintln!("TC145 policies: stdio={:?} compiler={:?}",crate::anka64::os::stdio::StdioLimits::selected().unwrap(),crate::anka64::compiler_run_config::CompilerRunConfig::from_environment().unwrap());
    let lineage=crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),
        include_bytes!("../../../userspace/system/compiler/ankapp.c"),
        include_bytes!("../../../userspace/system/compiler/ankald.c")).unwrap();
    assert_eq!(lineage.aom_1,lineage.aom_2);assert_eq!(lineage.cc2_1.bytes,lineage.cc2_2.bytes);
    eprintln!("TC145 exact fixed point: AOM={} image={} bytes",lineage.aom_1.len(),lineage.cc2_1.bytes.len());
    let mut store=RebuildArtifactStore::new();let mut epochs=Vec::new();
    for(name,source)in SOURCES{eprintln!("TC145 Stage-3: {name}");epochs.push(store.compile_module(store.epoch(),&lineage,&bundle(source),Some(&exec),Some(&auth)).unwrap());}
    let request=store.freeze_modules(&epochs).unwrap();let epoch=store.link_modules(&request,Some(&exec),Some(&auth)).unwrap();
    let receipt=store.linked_receipt(epoch).unwrap().clone();
    for _ in 0..2{let ns=Namespace::new();let r=store.run_linked_c_application_with_directories(&receipt,Some(&exec),ns.binding()).unwrap();assert_eq!(r.child_result,ProcessResult::Exited(42));assert!(r.byte_output.is_empty());}
    drop(store);
    let producer=PreparedProducer::build(&lineage,&exec).unwrap();
    let mut service=RebuildService::new_with_prepared_producer(&lineage,&exec,&producer).unwrap();let mut epochs=Vec::new();
    for(name,source)in SOURCES{
        service.storage_checkpoint("TC145 before module").unwrap();let run=service.kernel.fabric.compiler_run_config;
        let job=service.submit(&bundle(source),run.application_output_bytes as u64,run.compile_dispatches as u64,&exec,&auth).unwrap();
        let mut debug=crate::anka64::execution_debug::ExecutionDebug::new("tc145-abi2").unwrap();let mut polls=0;
        loop{if let Some(epoch)=service.poll(job,&exec,&auth).unwrap(){epochs.push(epoch);break;}
            polls+=1;debug.check(&service.kernel,polls,||format!("module={name} {}",service.diagnostic_progress(job))).unwrap();}
    }
    let image=service.link(&epochs,&exec,&auth).unwrap();
    for _ in 0..2{let ns=Namespace::new();assert_eq!(service.run_with_directories(image,&exec,ns.binding(),|b|{assert!(b.is_empty());Ok(())}).unwrap(),ProcessResult::Exited(42));}
    assert_eq!(service.storage_checkpoint("TC145 complete").unwrap(),0);
    eprintln!("TC145 guest acceptance passed: exact complete fixed point, Stage-3=42, ABI-2=42, fresh file-backed launches");
}
