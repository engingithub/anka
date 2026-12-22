//! Native-emitted, real protected machine execution before expensive self-hosting.
use super::*;
use crate::anka64::{os::ProcessResult,userspace_rebuild::{stdio_fixtures::MODULES,nano_adapters_tests::Namespace}};
#[test]
fn tc145_close_control_passes_and_retired_stream_reuse_faults(){
    // The same source first closes successfully with every standard binding.
    // Only the hostile suffix reuses the retired alias. A fault in fclose
    // itself cannot make this pair pass: its positive control must return 42.
    for (label,probe,stale) in crate::anka64::userspace_rebuild::stdio_fixtures::CLOSE_CASES {
        let auth=RebuildPublicationAuthority::provision();let exec=DeveloperExecutionAuthority::provision();
        let mut store=RebuildArtifactStore::new();let mut epochs=Vec::new();
        for bytes in MODULES[..MODULES.len()-1].iter().copied().chain(std::iter::once(*probe)) {
            let(output,mut binding)=prepared(bytes);binding.linker=ankald_image().clone();
            epochs.push(store.publish_as(store.epoch(),output,binding,Some(&auth),RebuildAdmissionRole::RelocatableModule).unwrap());
        }
        let request=store.freeze_modules(&epochs).unwrap();let epoch=store.link_modules(&request,Some(&exec),Some(&auth)).unwrap();
        let receipt=store.linked_receipt(epoch).unwrap().clone();let ns=Namespace::new();
        let report=store.run_linked_c_application_with_directories(&receipt,Some(&exec),ns.binding()).unwrap();
        let expected=if *stale {ProcessResult::ProtectionFault}else{ProcessResult::Exited(42)};
        assert_eq!(report.child_result,expected,"{label}");assert!(report.byte_output.is_empty());
        assert_eq!(store.linked_receipt(epoch),Some(&receipt));
    }
}
#[test]
fn tc145_native_modules_link_and_execute_with_fresh_protected_file_grants(){
    let auth=RebuildPublicationAuthority::provision();let exec=DeveloperExecutionAuthority::provision();
    let mut store=RebuildArtifactStore::new();let mut epochs=Vec::new();
    for bytes in MODULES{
        let(output,mut binding)=prepared(bytes);binding.linker=ankald_image().clone();
        epochs.push(store.publish_as(store.epoch(),output,binding,Some(&auth),RebuildAdmissionRole::RelocatableModule).unwrap());
    }
    let request=store.freeze_modules(&epochs).unwrap();let epoch=store.link_modules(&request,Some(&exec),Some(&auth)).unwrap();
    let receipt=store.linked_receipt(epoch).unwrap().clone();
    for _ in 0..2{
        let ns=Namespace::new();let report=store.run_linked_c_application_with_directories(&receipt,Some(&exec),ns.binding()).unwrap();
        assert_eq!(report.child_result,ProcessResult::Exited(42));assert!(report.byte_output.is_empty());
    }
    assert_eq!(store.linked_receipt(epoch),Some(&receipt));
}
