//! Real protected execution of native-emitted modules, before the fixed point.
use super::*;
use crate::anka64::os::ProcessResult;
use crate::anka64::userspace_rebuild::unions_locale_fixtures::CASES;
#[test]
fn tc142_native_fixture_modules_pass_protected_admission(){
    // Check the actual Rust ISA/manifest admission boundary before constructing
    // any guest compiler or linker. A native C link is not this validation.
    for case in CASES {
        for (index,bytes) in case.modules.iter().enumerate() {
            crate::anka64::pointer_frames::ValidatedPointerModule::from_aom(bytes)
                .unwrap_or_else(|error|panic!("{} module {index}: {error:?}",case.name));
        }
    }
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
fn tc142_native_emitted_unions_locales_execute_in_fresh_protected_instances(){
    let exec=DeveloperExecutionAuthority::provision();let mut failed=Vec::new();
    // A shared compiler/linker construction failure is one prerequisite failure,
    // not independent fixture failures. Prepare it outside the catch loop.
    eprintln!("TC142 protected execution: preparing shared guest linker");
    let _ = ankald_image();
    for case in CASES {
        eprintln!("TC142 protected execution: {}",case.name);
        let result=std::panic::catch_unwind(std::panic::AssertUnwindSafe(||{
            let(mut store,receipt)=published(case.modules);
            let expected=if case.fault{ProcessResult::ProtectionFault}else{ProcessResult::Exited(42)};
            for _ in 0..2 {let r=store.run_linked_c_application(&receipt,Some(&exec)).unwrap();assert_eq!(r.child_result,expected,"{}",case.name);assert!(r.byte_output.is_empty());}
            assert_eq!(store.linked_receipt(receipt.epoch),Some(&receipt));
        }));
        if result.is_err(){failed.push(case.name);}
    }
    assert!(failed.is_empty(),"TC142 failed execution cases: {failed:?}");
}

#[cfg(feature = "qemu-kernel")]
#[test]
fn tc142_stepped_receipt_matches_ordinary_execution() {
    use crate::anka64::core::dispatch::Completion;
    let exec = DeveloperExecutionAuthority::provision();
    for name in ["stage3/static_alias", "abi2/invalid_bool", "stage3/complete"] {
        let case = CASES.iter().find(|case| case.name == name).unwrap();
        let (mut store, receipt) = published(case.modules);
        let mut bad = receipt.clone();
        *bad.image.bytes.last_mut().unwrap() ^= 1;
        assert!(store.run_linked_c_application_stepped(&bad, Some(&exec), |_| unreachable!()).is_err());
        assert!(store.run_linked_c_application_stepped(&receipt, None, |_| unreachable!()).is_err());
        let ordinary = store.run_linked_c_application(&receipt, Some(&exec)).unwrap();
        let stepped = store.run_linked_c_application_stepped(&receipt, Some(&exec), |i| {
            let d = crate::anka64::isa::decode(i.word);
            if d.desc.semantics == crate::anka64::desc::Sem::Movi {
                Completion::Movi { rd: d.rd, value: d.imm as u64 }
            } else { Completion::Rust }
        }).unwrap();
        assert_eq!(ordinary, stepped, "{name}");
        assert_eq!(stepped.child_result, if case.fault { ProcessResult::ProtectionFault } else { ProcessResult::Exited(42) });
        assert_eq!(store.linked_receipt(receipt.epoch), Some(&receipt));
    }
}
