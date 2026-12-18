//! TC142 complete libraries compiled by both guest compilers. Laptop-only acceptance.
use super::*;
use crate::anka64::source_bundle::{SourceBundleMember,HeaderBinding,PreprocessingPolicy};
use crate::anka64::os::{ProcessResult,compiler_retry::service::RebuildService};
use crate::anka64::compiler_adapter::producer::PreparedProducer;
macro_rules! source {
    ($path:literal) => {($path,include_bytes!(concat!("../../../",$path)) as &[u8])};
}
const SOURCES:&[(&str,&[u8])]=&[
source!("userspace/bin/unions_locale_probe.c"),
source!("userspace/lib/errno.c"),
source!("userspace/lib/ctype.c"),
source!("userspace/lib/locale.c"),
source!("userspace/lib/wctype.c"),
source!("userspace/lib/multibyte.c"),
source!("userspace/lib/unicode/alnum.c"),
source!("userspace/lib/unicode/alpha.c"),
source!("userspace/lib/unicode/blank.c"),
source!("userspace/lib/unicode/cntrl.c"),
source!("userspace/lib/unicode/digit.c"),
source!("userspace/lib/unicode/graph.c"),
source!("userspace/lib/unicode/lower.c"),
source!("userspace/lib/unicode/print.c"),
source!("userspace/lib/unicode/punct.c"),
source!("userspace/lib/unicode/space.c"),
source!("userspace/lib/unicode/tolower.c"),
source!("userspace/lib/unicode/toupper.c"),
source!("userspace/lib/unicode/upper.c"),
source!("userspace/lib/unicode/width.c"),
source!("userspace/lib/unicode/width2.c"),
source!("userspace/lib/unicode/xdigit.c"),
];
fn abi2_order()->Vec<usize>{
    // Exercise the previous timeout first, without omitting any module or
    // changing the original order of the linked inputs.
    let first=SOURCES.iter().position(|(name,_)|*name=="userspace/lib/unicode/toupper.c").unwrap();
    std::iter::once(first).chain((0..SOURCES.len()).filter(|i|*i!=first)).collect()
}
fn ordered_epochs(epochs:Vec<Option<u64>>)->Vec<u64>{
    epochs.into_iter().map(|epoch|epoch.expect("every selected module must be published")).collect()
}
#[test]
fn tc142_library_build_order_preserves_link_inputs(){
    let order=abi2_order();
    assert_eq!(SOURCES[order[0]].0,"userspace/lib/unicode/toupper.c");
    let mut sorted=order.clone();sorted.sort_unstable();
    assert_eq!(sorted,(0..SOURCES.len()).collect::<Vec<_>>());
    let mut epochs=vec![None;SOURCES.len()];
    for index in order {epochs[index]=Some(index as u64+100);}
    assert_eq!(ordered_epochs(epochs),(0..SOURCES.len()).map(|i|i as u64+100).collect::<Vec<_>>());
}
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
];
    let mut members=vec![SourceBundleMember::new("/main.c",source.to_vec()).unwrap()];
    for (name,bytes) in headers {members.push(SourceBundleMember::new(*name,bytes.to_vec()).unwrap());}
    let mut edges=Vec::new();
    for requester in &members {for (name,_) in headers {
        // Explicit selected root, requester, delimiter and spelling. No host resolver.
        edges.push(HeaderBinding{requester:requester.logical_name().into(),delimiter:60,spelling:(*name).into(),target:(*name).into()});
    }}
    SourceBundle::authorized("/main.c",members,PreprocessingPolicy::from_environment().unwrap(),edges,None).unwrap()
}
fn preflight()->Result<(),String>{
    let (registry,_,profile)=RebuildService::selected_profiles()?;
    let sources:Vec<_>=SOURCES.iter().map(|(_,s)|bundle(s)).collect();
    crate::anka64::os::compiler_retry::service::storage_checks::preflight(registry,profile,&sources)
}
#[test]
fn tc142_locale_storage_preflight(){
    use crate::anka64::os::compiler_retry::{registry_config::CompilerRegistryConfig,storage_profile::CompilerStorageProfile};
    if std::env::var_os("ANKA_COMPILER_STORAGE_CONFIG").is_some(){preflight().unwrap();}
    else {
        let p=CompilerStorageProfile::parse(include_str!("../../../config/compiler-storage-large.conf")).unwrap();
        let limits=CompilerRegistryConfig::service().limits();
        let r=CompilerRegistryConfig::new(limits.slots,limits.scopes,p.global_bytes()).unwrap();
        let sources:Vec<_>=SOURCES.iter().map(|(_,s)|bundle(s)).collect();
        crate::anka64::os::compiler_retry::service::storage_checks::preflight(r,p,&sources).unwrap();
    }
}
fn run(stage3:bool,abi2:bool){
    preflight().unwrap();let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    eprintln!("TC142: exact compiler fixed point; selected locale policy {:?}",crate::anka64::os::locales::LocaleLimits::selected().unwrap());
    let lineage=crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),
        include_bytes!("../../../userspace/system/compiler/ankapp.c"),include_bytes!("../../../userspace/system/compiler/ankald.c")).unwrap();
    if stage3 {
        let mut store=RebuildArtifactStore::new();let mut epochs=Vec::new();
        for (i,(name,source)) in SOURCES.iter().enumerate(){eprintln!("TC142 Stage-3 module {}/{} {name}",i+1,SOURCES.len());
            let b=bundle(source);let epoch=store.compile_module(store.epoch(),&lineage,&b,Some(&exec),Some(&auth)).unwrap();epochs.push(epoch);}
        let request=store.freeze_modules(&epochs).unwrap();let epoch=store.link_modules(&request,Some(&exec),Some(&auth)).unwrap();let receipt=store.linked_receipt(epoch).unwrap().clone();
        for _ in 0..2 {assert_eq!(store.run_linked_c_application(&receipt,Some(&exec)).unwrap().child_result,ProcessResult::Exited(42));}
        eprintln!("TC142 Stage-3 acceptance passed: all modules linked; two fresh runs exited 42");
    }
    if abi2 {
        let producer=PreparedProducer::build(&lineage,&exec).unwrap();let mut service=RebuildService::new_with_prepared_producer(&lineage,&exec,&producer).unwrap();let mut epochs=vec![None;SOURCES.len()];
        for (sequence,i) in abi2_order().into_iter().enumerate(){
            let (name,source)=SOURCES[i];
            eprintln!("TC142 ABI-2 module {}/{} {name} build_order={}/{}",i+1,SOURCES.len(),sequence+1,SOURCES.len());
            service.storage_checkpoint("TC142 before module").unwrap();
            let budget=service.kernel.fabric.compiler_run_config.compile_dispatches as u64;
            let started=std::time::Instant::now();
            let job=service.submit(&bundle(source),0x40000,budget,&exec,&auth).unwrap();
            let submit_seconds=started.elapsed().as_secs_f64();let compiling=std::time::Instant::now();
            let mut debug=crate::anka64::execution_debug::ExecutionDebug::new("tc142-abi2").unwrap();let mut polls=0;
            loop{
                let ready=service.poll(job,&exec,&auth).unwrap();polls+=1;
                if let Some(epoch)=ready{
                    epochs[i]=Some(epoch);
                    eprintln!("TC142 ABI-2 completed {name}: preprocess_submit_secs={submit_seconds:.3} compile_publish_secs={:.3} polls={polls}",compiling.elapsed().as_secs_f64());
                    break;
                }
                // ExecutionDebug invokes the closure only at a reporting
                // interval or deadline, not on each 256-instruction slice.
                debug.check(&service.kernel,polls,||format!("module={name} {}",service.diagnostic_progress(job))).unwrap();
            }
        }
        let epochs=ordered_epochs(epochs);
        let image=service.link(&epochs,&exec,&auth).unwrap();for _ in 0..2 {assert_eq!(service.run(image,&exec,|bytes|{assert!(bytes.is_empty());Ok(())}).unwrap(),ProcessResult::Exited(42));}
        assert_eq!(service.storage_checkpoint("TC142 complete").unwrap(),0);
    }
    eprintln!("TC142 selected guest acceptance passed: Stage-3={stage3}, ABI-2={abi2}");
}
#[test]
#[ignore="TC142 complete guest compiler and library build; use acceptance runner"]
fn tc142_guest_compilers_unions_locales(){run(true,true);}
#[test]
#[ignore="TC142 Stage-3 continuation"]
fn tc142_stage3_unions_locales(){run(true,false);}
#[test]
#[ignore="TC142 ABI-2 continuation"]
fn tc142_abi2_unions_locales(){run(false,true);}
