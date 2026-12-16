//! TC140 actual guest pipeline. The native adapter is not the acceptance oracle.
use super::*;
use crate::anka64::os::ProcessResult;
use crate::anka64::source_bundle::SourceBundleMember;
#[path="static_storage_cases.rs"]
pub(crate) mod cases;
#[path="static_storage_execution_cases.rs"]
pub(crate) mod execution_cases;
pub(crate) fn bundle(source:&[u8])->SourceBundle {
    SourceBundle::new("/bin/static_probe.c",[SourceBundleMember::new("/bin/static_probe.c",source.to_vec()).unwrap()]).unwrap()
}
pub(crate) const FAULT_CASES:&[(&str,&[u8])]=&[
    ("literal backing remains read-only",b"char *p=\"hi\";int main(){p[0]=72;return 0;}\n"),
    ("one-past static pointer cannot be dereferenced",b"int a[2];int *p=&a[2];int main(){return *p;}\n"),
];
// Admitted neighbors run through the same callable entry as the hostile cases.
// A root RET fault must never stand in for a denied write or out-of-view read.
pub(crate) const ACCESS_CONTROLS:&[(&str,&[u8])]=&[
    ("literal read is admitted",b"char *p=\"hi\";int main(){return p[0]==104 ? 42 : 1;}\n"),
    ("one-past pointer may return in bounds",b"int a[2]={19,42};int *p=&a[2];int main(){return p[-1];}\n"),
];
#[test]
#[ignore="TC140 exact fixed point, static linkage, publication and protected execution"]
fn tc140_static_storage_stage3_guest(){
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    eprintln!("TC140 selected compiler={:?} structures={:?} application={:?}",
        crate::anka64::compiler_run_config::CompilerRunConfig::from_environment().unwrap(),
        crate::anka64::structures::StructureLimits::from_environment().unwrap(),
        crate::anka64::dev_runner::DevelopmentRunConfig::from_environment().unwrap());
    let producer=crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),
        include_bytes!("../../../userspace/system/compiler/ankapp.c"),
        include_bytes!("../../../userspace/system/compiler/ankald.c")).unwrap();
    for case in cases::CASES {
        eprintln!("TC140 Stage-3: {}: compile/link/run",case.label);
        let mut store=RebuildArtifactStore::new();let mut epochs=Vec::new();let mut rejected=false;
        for source in case.modules {
            let before=store.epoch();let result=store.compile_module(before,&producer,&bundle(source),Some(&exec),Some(&auth));
            if case.outcome==1 && result.is_err(){assert_eq!(store.epoch(),before);rejected=true;break;}
            epochs.push(result.unwrap_or_else(|e|panic!("{} compile: {e:?}",case.label)));
        }
        if case.outcome==1 {assert!(rejected,"{} must reject compilation",case.label);continue;}
        let before=store.epoch();
        let result=store.freeze_modules(&epochs).and_then(|request|store.link_modules(&request,Some(&exec),Some(&auth)));
        if case.outcome==2 {assert!(result.is_err(),"{} must reject link",case.label);assert_eq!(store.epoch(),before);continue;}
        let linked=result.unwrap_or_else(|e|panic!("{} link: {e:?}",case.label));
        let receipt=store.linked_receipt(linked).unwrap().clone();
        // A second launch starts a new initialized instance of the same exact artifact.
        for _ in 0..2 {
            let report=store.run_linked_c_application(&receipt,Some(&exec)).unwrap();
            assert_eq!(report.child_result,ProcessResult::Exited(42),"{}",case.label);
            assert!(report.byte_output.is_empty());
        }
        let mut changed=receipt.clone();*changed.image.bytes.last_mut().unwrap()^=1;
        assert!(store.run_linked_c_application(&changed,Some(&exec)).is_err());
        assert_eq!(store.linked_receipt(linked),Some(&receipt));
    }
    for (label,source,want) in ACCESS_CONTROLS.iter().map(|(label,source)|(*label,*source,ProcessResult::Exited(42)))
        .chain(FAULT_CASES.iter().map(|(label,source)|(*label,*source,ProcessResult::ProtectionFault))) {
        eprintln!("TC140 Stage-3: {label}");
        let mut store=RebuildArtifactStore::new();
        let module=store.compile_module(0,&producer,&bundle(source),Some(&exec),Some(&auth)).unwrap();
        let request=store.freeze_modules(&[module]).unwrap();
        let linked=store.link_modules(&request,Some(&exec),Some(&auth)).unwrap();
        let receipt=store.linked_receipt(linked).unwrap().clone();
        assert_eq!(store.run_linked_c_application(&receipt,Some(&exec)).unwrap().child_result,want,"{label}");
    }
}
