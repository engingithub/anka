//! Real protected execution of native-emitted modules, before the fixed point.
use super::*;
use crate::anka64::os::ProcessResult;
use crate::anka64::userspace_rebuild::calls_fixtures::CASES;
#[test]
fn tc144_native_fixture_modules_pass_protected_admission(){
    // Check the actual Rust ISA/manifest admission boundary before constructing
    // any guest compiler or linker. A native C link is not this validation.
    let mut failures=Vec::new();
    for case in CASES {
        for (index,bytes) in case.modules.iter().enumerate() {
            if let Err(error)=crate::anka64::pointer_frames::ValidatedPointerModule::from_aom(bytes){
                failures.push(format!("{} module {index}: {error:?}",case.name));
            }
        }
    }
    assert!(failures.is_empty(),"TC144 module admission failures: {failures:?}");
}
fn published(modules:&[&[u8]])->(RebuildArtifactStore,LinkedRebuildReceipt){
    let auth=RebuildPublicationAuthority::provision();let exec=DeveloperExecutionAuthority::provision();
    let mut store=RebuildArtifactStore::new();let mut epochs=Vec::new();
    for bytes in modules {let(output,mut binding)=prepared(bytes);binding.linker=ankald_image().clone();
        epochs.push(store.publish_as(store.epoch(),output,binding,Some(&auth),RebuildAdmissionRole::RelocatableModule).unwrap());}
    let request=store.freeze_modules(&epochs).unwrap();let epoch=store.link_modules(&request,Some(&exec),Some(&auth)).unwrap();
    let receipt=store.linked_receipt(epoch).unwrap().clone();(store,receipt)
}
#[test]
fn tc144_native_emitted_protected_calls_execute_in_fresh_protected_instances(){
    let exec=DeveloperExecutionAuthority::provision();let mut failed=Vec::new();
    // A shared compiler/linker construction failure is one prerequisite failure,
    // not independent fixture failures. Prepare it outside the catch loop.
    eprintln!("TC144 protected execution: preparing shared guest linker");
    let _ = ankald_image();
    for case in CASES {
        eprintln!("TC144 protected execution: {}",case.name);
        let result=std::panic::catch_unwind(std::panic::AssertUnwindSafe(||{
            let(mut store,receipt)=published(case.modules);
            let expected=if case.fault{ProcessResult::ProtectionFault}else{ProcessResult::Exited(42)};
            for _ in 0..2 {let r=store.run_linked_c_application(&receipt,Some(&exec)).unwrap();assert_eq!(r.child_result,expected,"{}",case.name);assert!(r.byte_output.is_empty());}
            assert_eq!(store.linked_receipt(receipt.epoch),Some(&receipt));
        }));
        if result.is_err(){failed.push(case.name);}
    }
    assert!(failed.is_empty(),"TC144 failed execution cases: {failed:?}");
}

