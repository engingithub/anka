//! Short real-machine checks, before the expensive self-hosted compiler witness.
//! Inputs are native-emitted AOM; this does not claim guest compiler acceptance.
use super::*;
use crate::anka64::os::ProcessResult;
use crate::anka64::userspace_rebuild::static_storage_tests::execution_cases;

fn published(modules: &[&[u8]]) -> (RebuildArtifactStore, LinkedRebuildReceipt) {
    let publication = RebuildPublicationAuthority::provision();
    let execution = DeveloperExecutionAuthority::provision();
    let mut store = RebuildArtifactStore::new();
    let mut epochs = Vec::new();
    for bytes in modules {
        let (output, mut binding) = prepared(bytes);
        binding.linker = ankald_image().clone();
        epochs.push(store.publish_as(store.epoch(), output, binding, Some(&publication),
            RebuildAdmissionRole::RelocatableModule).unwrap());
    }
    let request = store.freeze_modules(&epochs).unwrap();
    let epoch = store.link_modules(&request, Some(&execution), Some(&publication)).unwrap();
    let receipt = store.linked_receipt(epoch).unwrap().clone();
    (store, receipt)
}

#[test]
fn tc140_entry_callable_and_direct_remain_distinct_and_receipt_bound() {
    let case = execution_cases::CASES.iter()
        .find(|case| case.label == "stage3/scalar_null_zero").unwrap();
    let (mut store, receipt) = published(case.modules);
    let execution = DeveloperExecutionAuthority::provision();
    assert!(matches!(store.run_linked_c_application(&receipt, None),
        Err(CompilerAdapterError::ExecutionAuthorityRequired)));
    let mut changed = receipt.clone();
    *changed.image.bytes.last_mut().unwrap() ^= 1;
    assert!(store.run_linked_c_application(&changed, Some(&execution)).is_err());
    assert_eq!(store.run_linked_application(&receipt, Some(&execution)).unwrap().child_result,
        ProcessResult::ProtectionFault);
    for _ in 0..2 {
        assert_eq!(store.run_linked_c_application(&receipt, Some(&execution)).unwrap().child_result,
            ProcessResult::Exited(42));
    }
    assert_eq!(store.linked_receipt(receipt.epoch), Some(&receipt));
}

#[test]
fn tc140_entry_all_native_emitted_cases_execute_before_fixed_point() {
    let execution = DeveloperExecutionAuthority::provision();
    let mut failures = Vec::new();
    // Shared bootstrap failure must stop once, before independent case checks.
    let _ = ankald_image();
    for case in execution_cases::CASES {
        eprintln!("TC140 entry preflight: {}", case.label);
        // Each case owns an isolated store. Collect independent failures, so a
        // later case is not hidden by the first assertion and another long run.
        let result = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
            let (mut store, receipt) = published(case.modules);
            let want = if case.fault { ProcessResult::ProtectionFault } else { ProcessResult::Exited(42) };
            for _ in 0..2 {
                let report = store.run_linked_c_application(&receipt, Some(&execution)).unwrap();
                assert_eq!(report.child_result, want, "{}", case.label);
                assert!(report.byte_output.is_empty(), "{}", case.label);
            }
            assert_eq!(store.linked_receipt(receipt.epoch), Some(&receipt));
        }));
        if result.is_err() { failures.push(case.label); }
    }
    assert!(failures.is_empty(), "TC140 entry preflight failures: {failures:?}");
}
