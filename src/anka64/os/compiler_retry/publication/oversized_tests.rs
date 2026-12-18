//! Fast boundary witnesses use ISA transport and a constructed valid AOM.
//! The separate ignored guest-compiler witness establishes actual C production.
use super::*;
use crate::anka64::fabric::HeapWorkLimits;
use crate::anka64::placement::{PhysicalExtent, VirtualExtent};
use crate::anka64::scoped_pointers::heap::{HeapPlacementLimits, RegistryLimits};
use crate::anka64::pointer_frames::{PointerModuleError, ValidatedPointerModule};
use super::super::super::capture::{CompilerCaptureError, CompilerCaptureSlice};
use super::super::super::capture::tests::staging_charge;
use crate::anka64::os::compiler_retry::storage_profile::CompilerStorageProfile;
use crate::anka64::scoped_pointers::heap::Resource;
use crate::anka64::scoped_pointers::ScopedPointer;

fn large_machine(owner_limit: u64) -> Kernel {
    // This fixture used to reserve 64 MiB globally, including a shadow cell for
    // every 16 bytes of its 16-MiB pool. TC142 enlarged protected-pointer host
    // metadata, exhausting that incidental ceiling before capture validation.
    // Honor the existing selected storage policy. The per-owner limits below
    // remain explicit boundary witnesses, especially the 1-MiB denial case.
    let profile=CompilerStorageProfile::from_environment().expect("invalid ANKA_COMPILER_STORAGE_CONFIG");
    large_machine_with_global(owner_limit,profile.global_bytes())
}
fn large_machine_with_global(owner_limit:u64,global_bytes:u64)->Kernel {
    let fabric = Fabric::with_private_heap_cpu_work(32 * 1024 * 1024,
        RegistryLimits { slots: 128, scopes: 64, owners: 16, cleanup: 64,
            global_bytes },
        HeapPlacementLimits {
            physical_pool: PhysicalExtent { base: 0x100000, size: 16 * 1024 * 1024 },
            physical_claims: 64,
            virtual_window: VirtualExtent { base: 0x40000000, size: 16 * 1024 * 1024 },
            per_owner_claims: 32,
        }, 1, HeapWorkLimits { tickets: 8, requests: 8 })
        .unwrap_or_else(|e|panic!("oversized fixture initialization: {e:?}; global_bytes={global_bytes}, owner_limit={owner_limit}; check ANKA_COMPILER_STORAGE_CONFIG"));
    let mut k = Kernel::new(fabric);
    k.enable_heap_service(owner_limit).unwrap();
    eprintln!("oversized publication fixture: owner_limit={owner_limit} global_limit={global_bytes} fixed_and_live_bytes={} shadow_cell_bytes={} pool_bytes={}",
        k.fabric.scoped_pointers.total_reserved_bytes(),std::mem::size_of::<Option<ScopedPointer>>(),16*1024*1024);
    k
}
fn preflight_capture(k:&mut Kernel,attempt:&CompilerOutputAttempt,used:u64,capacity:u64){
    let charge=staging_charge(used,capacity);
    let table=&mut k.fabric.scoped_pointers;
    let account=table.heap_account(attempt.owner).unwrap();
    let before=table.storage_usage(account).unwrap();
    eprintln!("oversized capture preflight: used={used} capacity={capacity} staging_request={charge} usage={before:?}");
    let held=table.reserve_transient_host_storage(account,charge,table.revision())
        .unwrap_or_else(|e|panic!("oversized capture preflight: {e:?}; ANKA_COMPILER_STORAGE_CONFIG selects the global ceiling; requested={charge}, usage={before:?}"));
    table.release_host_storage(held).unwrap();
    assert_eq!(table.storage_usage(account).unwrap(),before,"preflight must refund its entire staging reservation");
}
fn large_aom() -> Vec<u8> {
    let bytes = aom(false, 33000);
    assert!(bytes.len() > 262144 && bytes.len() < 524288);
    bytes
}
fn read_all(k: &Kernel, epoch: u64, length: usize) -> Vec<u8> {
    let mut bytes = vec![0; length];
    for (i, chunk) in bytes.chunks_mut(4096).enumerate() {
        k.read_compiler_publication(epoch, (i * 4096) as u64, chunk).unwrap();
    }
    bytes
}

#[test]
fn c26_oversized_publication_exact_bytes_independent_capacities_and_read_only() {
    let bytes = large_aom();
    // The convenience entry uses the selected application policy. Crossing
    // this fixture's old 256-KiB threshold no longer implies policy refusal.
    let application_limit=crate::anka64::dev_compiler::development_compiler_output_size();
    let application=ValidatedPointerModule::from_aom(&bytes);
    if bytes.len() as u64>application_limit {
        assert!(matches!(application,Err(PointerModuleError::Capacity)));
    } else {
        assert!(application.is_ok());
    }
    // An explicitly insufficient policy still fails; exact capacity succeeds.
    assert!(matches!(ValidatedPointerModule::from_aom_with_limit(&bytes, bytes.len() as u64 - 1),
        Err(PointerModuleError::Capacity)));
    assert!(ValidatedPointerModule::from_aom_with_limit(&bytes,bytes.len() as u64).is_ok());
    let mut k = large_machine(16 * 1024 * 1024);
    for (index, capacity) in [524288, 1048576].into_iter().enumerate() {
        let (mut a, inputs, _) = setup_bytes(&mut k, bytes.clone(), capacity);
        preflight_capture(&mut k,&a,bytes.len() as u64,capacity);
        freeze(&mut k, &mut a, &inputs);
        let h = retain(&mut k, &mut a);
        ready(&mut k, &h);
        let epoch = publish(&mut k, &h).unwrap();
        assert_eq!(epoch, index as u64 + 1);
        let receipt = k.compiler_publication_receipt(epoch).unwrap();
        assert_eq!(receipt.length, bytes.len() as u64);
        assert_eq!(receipt.context.output_capacity(), capacity);
        assert_eq!(receipt.permissions, Permissions::READ);
        assert_eq!(read_all(&k, epoch, bytes.len()), bytes);
        assert_eq!(read_all(&k, 1, bytes.len()), bytes);
        let record = &k.compiler_publications.records[&epoch];
        let (owner, pointer) = (record.job.key.custodian, record.pointer);
        let agent = k.processes[owner.process.slot].core.agent;
        assert!(k.fabric.write_heap_bytes(owner, agent, pointer, &[1]).is_err());
        assert!(k.read_compiler_publication(epoch, bytes.len() as u64, &mut [0]).is_err());
        assert!(k.read_compiler_publication(epoch, 0, &mut [0; 4097]).is_err());
    }
}

#[test]
fn c26_oversized_capture_quota_denial_preserves_previous_publication() {
    let mut k = large_machine(1024 * 1024);
    let (mut first, inputs, bytes) = setup(&mut k);
    freeze(&mut k, &mut first, &inputs);
    let h = retain(&mut k, &mut first); ready(&mut k, &h); publish(&mut k, &h).unwrap();
    let (mut denied, inputs, _) = setup_bytes(&mut k, large_aom(), 524288);
    freeze(&mut k, &mut denied, &inputs);
    assert!(matches!(k.run_compiler_capture_slice(&mut denied, 2000,
        RebuildAdmissionRole::RelocatableModule),
        Err(CompilerCaptureError::Runtime(CompilerRuntimeError::Heap(HeapError::Capacity(Resource::OwnerBytes))))));
    assert_eq!(k.compiler_publication_epoch(), 1);
    assert_eq!(read_all(&k, 1, bytes.len()), bytes);
    assert_eq!(k.processes[denied.owner.process.slot].state, ProcessState::Zombie);
}

#[test]
fn c26_oversized_capture_still_validates_last_symbol_and_refunds_stage() {
    let mut k = large_machine(16 * 1024 * 1024);
    let mut bytes = large_aom();
    let used=bytes.len() as u64;
    *bytes.last_mut().unwrap() = 1; // Invalid unused signature, beyond 256 KiB.
    let (mut a, inputs, _) = setup_bytes(&mut k, bytes, 524288);
    preflight_capture(&mut k,&a,used,524288);
    freeze(&mut k, &mut a, &inputs);
    let account = k.fabric.scoped_pointers.heap_account(a.owner).unwrap();
    let before = k.fabric.scoped_pointers.account_reserved_bytes(account).unwrap();
    assert!(matches!(k.run_compiler_capture_slice(&mut a, 2000,
        RebuildAdmissionRole::RelocatableModule), Err(CompilerCaptureError::Admission)));
    assert_eq!(k.fabric.scoped_pointers.account_reserved_bytes(account).unwrap(), before);
    assert_eq!(k.compiler_publication_epoch(), 0);
}

#[test]
fn c26_oversized_capture_does_not_admit_linked_image_role() {
    let mut k = large_machine(16 * 1024 * 1024);
    let (mut a, _, _) = setup_bytes(&mut k, large_aom(), 524288);
    assert!(matches!(k.run_compiler_capture_slice(&mut a, 2000,
        RebuildAdmissionRole::LinkedImage), Err(CompilerCaptureError::Admission)));
}

#[test]
fn c26_oversized_closed_capture_excludes_unused_arena_tail() {
    let mut k = large_machine(16 * 1024 * 1024);
    let bytes = large_aom();
    let (mut a, _, _) = setup_bytes(&mut k, bytes.clone(), 524288);
    preflight_capture(&mut k,&a,bytes.len() as u64,524288);
    let tail = k.fabric.scoped_pointers.add_heap_pointer(a.output, a.owner, bytes.len() as i64).unwrap();
    k.fabric.write_heap_bytes(a.owner, a.agent, tail, &[0xa5; 8]).unwrap();
    match k.run_compiler_capture_slice(&mut a, 2000, RebuildAdmissionRole::ClosedTranslationUnit).unwrap() {
        CompilerCaptureSlice::Captured(capture) => assert_eq!(capture.bytes(), bytes),
        _ => panic!("expected exact closed AOM capture"),
    };
}

#[test]
fn tc142_oversized_capture_global_boundary_preserves_owner_and_refunds_stage(){
    let bytes=large_aom();let capacity=524288;
    let page=crate::anka64::placement::PLACEMENT_PAGE_SIZE;
    let round=|n:u64|n.checked_add(page-1).unwrap()/page*page;
    let charge=round(staging_charge(bytes.len() as u64,capacity));
    // Measure current fixed tables, protected-pointer shadow storage and live
    // fixture allocations. No assumption about the host Rust pointer layout.
    let exact={
        let mut k=large_machine(16*1024*1024);
        let (a,_,_)=setup_bytes(&mut k,bytes.clone(),capacity);
        let account=k.fabric.scoped_pointers.heap_account(a.owner).unwrap();
        let usage=k.fabric.scoped_pointers.storage_usage(account).unwrap();
        assert!(usage.owner_limit-usage.owner_used>=charge,"owner quota must not mask the global boundary");
        round(usage.global_used.checked_add(charge).unwrap())
    };
    for (limit,admitted) in [(exact,true),(exact-page,false)] {
        let mut k=large_machine_with_global(16*1024*1024,limit);
        let (mut a,_,_)=setup_bytes(&mut k,bytes.clone(),capacity);
        let account=k.fabric.scoped_pointers.heap_account(a.owner).unwrap();
        let before=k.fabric.scoped_pointers.storage_usage(account).unwrap();
        assert_eq!(charge<=before.global_limit-before.global_used,admitted);
        match k.run_compiler_capture_slice(&mut a,2000,RebuildAdmissionRole::ClosedTranslationUnit) {
            Ok(CompilerCaptureSlice::Captured(capture))=>{
                assert!(admitted,"explicit insufficient global ceiling must be honored");
                assert_eq!(capture.bytes(),bytes);
            },
            Err(CompilerCaptureError::Runtime(CompilerRuntimeError::Heap(HeapError::Capacity(Resource::GlobalBytes))))=>{
                assert!(!admitted,"exact page-aligned global allowance must admit capture");
            },
            Err(e)=>panic!("wrong capture failure boundary: {e:?}"),
            _=>panic!("fixture must finish in one bounded slice"),
        }
        assert_eq!(k.fabric.scoped_pointers.storage_usage(account).unwrap(),before,
            "success must refund transient staging; refusal must leave accounting unchanged");
        assert_eq!(k.compiler_publication_epoch(),0);
    }
}
