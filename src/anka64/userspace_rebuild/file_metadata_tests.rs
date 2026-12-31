//! FM150: developer-laptop protected guest acceptance. No host Rust execution
//! is required by the native compiler diagnostic runner.
use super::*;
use crate::anka64::{source_bundle::{SourceBundleMember,HeaderBinding,PreprocessingPolicy},
    os::{ProcessResult,compiler_retry::service::RebuildService,guest_directories::Binding},
    compiler_adapter::producer::PreparedProducer,
    authority_persistence::{Verdict,ordinary_file::{self,directories as dr,snapshots as fs,metadata as fm}},
    directories_demo::{Lab,namespace}};
use std::sync::atomic::{AtomicU64,Ordering};

const PROBE:&[u8]=include_bytes!("../../../userspace/bin/file_metadata_probe.c");
fn bundle()->SourceBundle{
    let root="/bin/fm150.c";
    let headers=[
        ("sys/stat.h",include_bytes!("../../../userspace/include/sys/stat.h").as_slice()),
        ("sys/types.h",include_bytes!("../../../userspace/include/sys/types.h").as_slice()),
        ("stddef.h",include_bytes!("../../../userspace/include/stddef.h").as_slice()),
        ("anka/metadata.h",include_bytes!("../../../userspace/include/anka/metadata.h").as_slice()),
        ("anka/path.h",include_bytes!("../../../userspace/include/anka/path.h").as_slice()),
        ("stdlib.h",include_bytes!("../../../userspace/include/stdlib.h").as_slice()),
        ("errno.h",include_bytes!("../../../userspace/include/errno.h").as_slice()),
        ("limits.h",include_bytes!("../../../userspace/include/limits.h").as_slice()),
        ("dirent.h",include_bytes!("../../../userspace/include/dirent.h").as_slice())];
    let libs=[
        ("stat.c",include_bytes!("../../../userspace/lib/stat.c").as_slice()),
        ("dirent.c",include_bytes!("../../../userspace/lib/dirent.c").as_slice()),
        ("errno.c",include_bytes!("../../../userspace/lib/errno.c").as_slice())];
    let mut members=vec![SourceBundleMember::new(root,PROBE.to_vec()).unwrap()];
    let mut bindings=Vec::new();
    for (name,bytes) in libs{
        let path=format!("/lib/{name}");
        members.push(SourceBundleMember::new(&path,bytes.to_vec()).unwrap());
        bindings.push(HeaderBinding{requester:root.into(),delimiter:34,spelling:format!("../lib/{name}"),target:path});
    }
    for (name,bytes) in headers{
        let path=format!("/include/{name}");
        members.push(SourceBundleMember::new(&path,bytes.to_vec()).unwrap());
        let spelling=format!("#include <{name}>");
        for (requester,contents) in std::iter::once((root,PROBE))
            .chain(libs.iter().map(|(n,b)|(*n,*b)))
            .chain(headers.iter().map(|(n,b)|(*n,*b))){
            if !std::str::from_utf8(contents).unwrap().contains(spelling.as_str()){continue}
            let requester=if requester==root{root.to_owned()}else if requester.ends_with(".c"){format!("/lib/{requester}")}else{format!("/include/{requester}")};
            bindings.push(HeaderBinding{requester,delimiter:60,spelling:name.into(),target:path.clone()});
        }
    }
    SourceBundle::authorized(root,members,PreprocessingPolicy::from_environment().unwrap(),bindings,None).unwrap()
}
/// Known epoch-zero fixture demonstrates that epoch zero is not missing time;
/// this is synthetic test evidence, not a production clock provider.
struct Policy(u64);
impl dr::Evidence for Policy{
    fn authorize(&mut self,s:dr::Scope<'_>)->Verdict{Lab.authorize(s)}
    fn file(&mut self,s:fs::Scope<'_>)->Verdict{Lab.file(s)}
    fn metadata_realm(&mut self,n:ordinary_file::Namespace)->Option<u64>{(n==namespace()).then_some(self.0)}
    fn metadata_authorize(&mut self,r:fm::Request)->Verdict{
        if r.namespace==namespace() && r.view.key.realm==self.0 && r.session!=0 &&
            r.actor.execution!=0 && r.view.revision!=0 && r.view.version!=0{Verdict::Valid}else{Verdict::Invalid}
    }
    fn metadata_time(&mut self,r:fm::Request,field:fm::Field)->Option<fm::TimeEvidence>{
        (self.metadata_authorize(r)==Verdict::Valid).then_some(fm::TimeEvidence{request:r,field,time:fm::WallTime{seconds:0,nanoseconds:42,source:1,sample:1},verdict:Verdict::Valid})
    }
}
pub(super) struct Namespace{path:std::path::PathBuf,realm:u64}
impl Namespace{
    pub(super) fn new()->Self{
        static NEXT:AtomicU64=AtomicU64::new(1);
        let realm=NEXT.fetch_add(1,Ordering::Relaxed);
        Self{path:std::env::temp_dir().join(format!("anka-fm150-{}-{}",std::process::id(),realm)),realm}
    }
    pub(super) fn binding(&self)->Binding{
        let file=fs::Profile::parse(include_str!("../../../config/ordinary-file-snapshots.conf")).unwrap();
        let profile=dr::Profile::parse(include_str!("../../../config/directories.conf"),file).unwrap();
        let store=dr::Store::provision(&self.path,namespace(),profile).unwrap();
        Binding::new(store,dr::ALL,ordinary_file::READ|ordinary_file::WRITE,Box::new(Policy(self.realm)),Vec::new()).unwrap()
    }
}
impl Drop for Namespace{fn drop(&mut self){let _=std::fs::remove_dir_all(&self.path);}}

#[test]
fn fm150_storage_preflight(){
    let(registry,_,profile)=RebuildService::selected_profiles().unwrap();
    crate::anka64::os::compiler_retry::service::storage_checks::preflight(registry,profile,&[bundle()]).unwrap();
}
#[test]
#[ignore="FM150 exact compiler fixed point and protected metadata through both compiler paths"]
fn fm150_guest_fixed_point_and_both_compilers(){
    fm150_storage_preflight();
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    let lineage=crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),
        include_bytes!("../../../userspace/system/compiler/ankapp.c"),
        include_bytes!("../../../userspace/system/compiler/ankald.c")).unwrap();
    assert_eq!(lineage.aom_1,lineage.aom_2);assert_eq!(lineage.cc2_1.bytes,lineage.cc2_2.bytes);
    eprintln!("FM150 exact fixed point: AOM={} image={} bytes",lineage.aom_1.len(),lineage.cc2_1.bytes.len());
    let mut store=RebuildArtifactStore::new();
    let epoch=store.compile_module(store.epoch(),&lineage,&bundle(),Some(&exec),Some(&auth)).unwrap();
    let frozen=store.freeze_modules(&[epoch]).unwrap();let linked=store.link_modules(&frozen,Some(&exec),Some(&auth)).unwrap();
    let receipt=store.linked_receipt(linked).unwrap().clone();
    for _ in 0..2 {
        let ns=Namespace::new();let report=store.run_linked_c_application_with_directories(&receipt,Some(&exec),ns.binding()).unwrap();
        assert_eq!(report.child_result,ProcessResult::Exited(42));assert!(report.byte_output.is_empty());
    }
    drop(store);
    let producer=PreparedProducer::build(&lineage,&exec).unwrap();
    let mut service=RebuildService::new_with_prepared_producer(&lineage,&exec,&producer).unwrap();
    let run=service.kernel.fabric.compiler_run_config;
    let job=service.submit(&bundle(),run.application_output_bytes as u64,run.compile_dispatches as u64,&exec,&auth).unwrap();
    let mut debug=crate::anka64::execution_debug::ExecutionDebug::new("fm150-abi2").unwrap();let mut polls=0;
    let epoch=loop{
        if let Some(epoch)=service.poll(job,&exec,&auth).unwrap(){break epoch;}
        polls+=1;debug.check(&service.kernel,polls,||service.diagnostic_progress(job)).unwrap();
    };
    let linked=service.link(&[epoch],&exec,&auth).unwrap();
    for _ in 0..2{
        let ns=Namespace::new();assert_eq!(service.run_with_directories(linked,&exec,ns.binding(),|b|{assert!(b.is_empty());Ok(())}).unwrap(),ProcessResult::Exited(42));
    }
    assert_eq!(service.storage_checkpoint("FM150 complete").unwrap(),0);
    eprintln!("FM150 guest acceptance passed: exact complete fixed point, Stage-3=42, ABI-2=42, fresh file-backed launches");
}
