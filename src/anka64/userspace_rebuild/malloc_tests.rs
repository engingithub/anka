//! Reuse the existing CC2 fixed-point witness: no second bootstrap per suite.
use super::*;
use crate::anka64::core::Anka64Core;
use crate::anka64::dev_runner::DevelopmentRunConfig;
use crate::anka64::execution_debug::ExecutionDebug;
use crate::anka64::fabric::HeapWorkLimits;
use crate::anka64::isa::Asm64;
use crate::anka64::os::{Kernel, ProcessResult, ProcessState};
use crate::anka64::os::compiler_retry::producer_tests::collect_producer_trace;
use crate::anka64::placement::{PhysicalExtent, VirtualExtent};
use crate::anka64::pointer_frames::ValidatedPointerProgram;
use crate::anka64::scoped_pointers::heap::{AllocationOwner, HeapPlacementLimits, RegistryLimits};
use crate::anka64::source_bundle::SourceBundleMember;
use crate::anka64::state::{AgentId, AgentKind, CoreId, ObjectKind, Permissions, ProcessKey};

fn bundle(source: &[u8]) -> SourceBundle {
    SourceBundle::new(
        "/bin/malloc_probe.c",
        [
            SourceBundleMember::new("/bin/malloc_probe.c", source.to_vec()).unwrap(),
            SourceBundleMember::new(
                "/include/stdlib.h",
                include_bytes!("../../../userspace/include/stdlib.h").to_vec(),
            )
            .unwrap(),
        ],
    )
    .unwrap()
}

pub(super) fn check_malloc_free(
    producer: &Cc2FixedPointWitness,
    execution: &DeveloperExecutionAuthority,
    publication: &RebuildPublicationAuthority,
) {
    let mut app = rebuild_protected_application(
        producer,
        &bundle(include_bytes!("../../../userspace/bin/malloc_probe.c")),
        Some(execution),
        Some(publication),
    )
    .unwrap();
    let report = app.run(Some(execution)).unwrap();
    assert_eq!(
        report.child_result,
        ProcessResult::Exited(0),
        "malloc probe output: {:?}",
        report.byte_output
    );
    assert_eq!(report.byte_output, [65, 0, 255, 66]);
    assert_eq!(
        app.fabric.scoped_pointers.total_reserved_bytes(),
        app.fabric.scoped_pointers.fixed_metadata_bytes()
    );
    // Re-run the same immutable publication in a fresh Kernel over the retained
    // Fabric. Cleanup-worker removal must leave the next run usable.
    assert_eq!(
        app.run(Some(execution)).unwrap().child_result,
        ProcessResult::Exited(0)
    );

    // Typed I/O must validate the private heap span and retain binary bytes.
    let source = b"int main(){char *p=malloc(4);int n=read_bytes(p,4);if(n!=4){return syscall(0,1,0,0);}n=write_bytes(p,4);free(p);return syscall(0,n-4,0,0);}\n";
    let mut io = rebuild_protected_application(
        producer,
        &bundle(source),
        Some(execution),
        Some(publication),
    )
    .unwrap();
    let ingress = crate::anka64::dev_runner::DeveloperInputAuthority::provision();
    let report = io
        .run_with_input(Some(execution), Some(&ingress), &[65, 0, 255, 66])
        .unwrap();
    assert_eq!(report.child_result, ProcessResult::Exited(0));
    assert_eq!(report.byte_output, [65, 0, 255, 66]);

    for (name, source) in [
        (
            "use-after-free",
            b"int main(){char *p=malloc(16);char *q=p;free(p);return syscall(0,*q,0,0);}\n".as_slice(),
        ),
        (
            "double-free",
            b"int main(){char *p=malloc(16);free(p);free(p);return syscall(0,0,0,0);}\n".as_slice(),
        ),
        (
            "interior-free",
            b"int main(){char *p=malloc(16);free(p+1);return syscall(0,0,0,0);}\n".as_slice(),
        ),
        (
            "local-free",
            b"int main(){char p;free(&p);return syscall(0,0,0,0);}\n".as_slice(),
        ),
        (
            "heap-cell-stale-alias",
            b"int main(){char *p=malloc(16);char **q=malloc(16);*q=p;free(p);p=*q;return syscall(0,0,0,0);}\n"
                .as_slice(),
        ),
    ] {
        let mut hostile = rebuild_protected_application(
            producer,
            &bundle(source),
            Some(execution),
            Some(publication),
        )
        .unwrap();
        assert_eq!(
            hostile.run(Some(execution)).unwrap().child_result,
            ProcessResult::ProtectionFault,
            "{name}"
        );
        assert_eq!(
            hostile.fabric.scoped_pointers.total_reserved_bytes(),
            hostile.fabric.scoped_pointers.fixed_metadata_bytes(),
            "{name}"
        );
    }
    for source in [
        b"int main(){char *p=1;return syscall(0,0,0,0);}\n".as_slice(),
        b"int main(){int n=0;free(n);return syscall(0,0,0,0);}\n".as_slice(),
        b"int main(){void *p=malloc(8);return syscall(0,*p,0,0);}\n".as_slice(),
    ] {
        assert!(matches!(
            rebuild_protected_application(
                producer,
                &bundle(source),
                Some(execution),
                Some(publication)
            ),
            Err(RebuildError::Compile(
                DevelopmentCompileError::CompilerRejected(9)
            ))
        ));
    }
    check_concurrent_c_clients(producer, execution);
    check_module_heap_return(producer, execution, publication);
    eprintln!(
        "protected malloc/free: C probe + typed I/O + hostile aliases + independent A/B/C reuse passed"
    );
}

fn check_module_heap_return(
    producer: &Cc2FixedPointWitness,
    execution: &DeveloperExecutionAuthority,
    publication: &RebuildPublicationAuthority,
) {
    let mut store = RebuildArtifactStore::new();
    let mut epochs = Vec::new();
    for source in [
        b"char *buffer();int main(){char *p=buffer();int n=0;if(p==0){return syscall(0,1,0,0);}if(*p!=0){return syscall(0,2,0,0);}*p=42;n=write_bytes(p,1);free(p);return syscall(0,n-1,0,0);}\n".as_slice(),
        b"char *buffer(){return malloc(16);}\n".as_slice(),
    ] {
        epochs.push(store.compile_module(store.epoch(),producer,&bundle(source),Some(execution),Some(publication)).unwrap());
    }
    let request = store.freeze_modules(&epochs).unwrap();
    let epoch = store
        .link_modules(&request, Some(execution), Some(publication))
        .unwrap();
    let receipt = store.linked_receipt(epoch).unwrap().clone();
    for _ in 0..2 {
        let result = store
            .run_linked_application(&receipt, Some(execution))
            .unwrap();
        assert_eq!(result.child_result, ProcessResult::Exited(0));
        assert_eq!(result.byte_output, [42]);
        assert_eq!(store.linked_receipt(epoch), Some(&receipt));
    }
}

fn compile(
    producer: &Cc2FixedPointWitness,
    execution: &DeveloperExecutionAuthority,
    source: &[u8],
) -> crate::anka64::ankald::AnkaldLinkedImage {
    let (compiler, _, linker) = producer.application_tools().unwrap();
    let aom = crate::anka64::dev_compiler::compile_protected_application_aom_with_linked_compiler(
        compiler, source, execution,
    )
    .unwrap();
    run_ankald(&linker.bytes, &[&aom.bytes], "main").unwrap()
}

// Trusted test loader: exact CC2/ankald output and the ordinary validated frame
// manifest. It neither issues heap pointers nor simulates allocator outcomes.
fn spawn(
    k: &mut Kernel,
    image: &crate::anka64::ankald::AnkaldLinkedImage,
    serial: u64,
) -> ProcessKey {
    assert_eq!(image.entry, 0);
    assert!(image.bytes.len() < 0x10000, "fixture image overlaps its stack");
    assert_eq!(image.lit_start, (image.code_size + 7) & !7);
    assert!(image.bytes[image.code_size as usize..image.lit_start as usize]
        .iter().all(|&b| b == 0));
    let code = &image.bytes[..image.code_size as usize];
    let program =
        ValidatedPointerProgram::from_image(code, &image.bytes[image.lit_start as usize..])
            .unwrap()
            .unwrap();
    let domain = k.fabric.create_domain();
    let agent = AgentId(200 + serial);
    k.fabric
        .register_agent(agent, AgentKind::Cpu(CoreId(0)), domain);
    let base = 0x10000 + serial * 0x40000;
    let code_obj =
        k.fabric
            .alloc_object("malloc-client-code", image.bytes.len() as u64, ObjectKind::Memory);
    assert!(k.fabric.place_object(code_obj, base));
    k.fabric.write_physical(base, &image.bytes);
    assert!(k.fabric.seal_object(code_obj));
    k.fabric
        .grant(domain, code_obj, 0, image.bytes.len() as u64, Permissions::RX);
    let stack = k
        .fabric
        .alloc_object("malloc-client-stack", 0x10000, ObjectKind::Memory);
    assert!(k.fabric.place_object(stack, base + 0x10000));
    k.fabric.grant(domain, stack, 0, 0x10000, Permissions::RW);
    let mut asm = Asm64::new();
    asm.halt();
    let trap_bytes = asm.to_bytes();
    let trap = k.fabric.alloc_object(
        "malloc-client-trap",
        trap_bytes.len() as u64,
        ObjectKind::Memory,
    );
    assert!(k.fabric.place_object(trap, base + 0x20000));
    k.fabric.write_physical(base + 0x20000, &trap_bytes);
    assert!(k.fabric.seal_object(trap));
    k.fabric
        .grant(domain, trap, 0, trap_bytes.len() as u64, Permissions::RX);
    let mut core = Anka64Core::new(agent, domain);
    core.address_map.add(0, image.bytes.len() as u64, code_obj);
    core.address_map.add(0x20000, 0x10000, stack);
    core.address_map.add(0x40000, trap_bytes.len() as u64, trap);
    core.trap_vector = 0x40000;
    core.interrupts_enabled = false;
    core.admit_pointer_program(&mut k.fabric, program, 0, 0x20000, 0x30000)
        .unwrap();
    k.spawn(core)
}

fn owner(k: &Kernel, key: ProcessKey) -> AllocationOwner {
    k.processes[key.slot].core.heap_owner().unwrap()
}

fn concurrent_fabric() -> Fabric {
    Fabric::with_private_heap_cpu_work(
        0x1000000,
        RegistryLimits {
            slots: 1024,
            scopes: 1024,
            owners: 8,
            cleanup: 16,
            global_bytes: 0x1000000,
        },
        HeapPlacementLimits {
            physical_pool: PhysicalExtent {
                base: 0x800000,
                size: 0x4000,
            },
            physical_claims: 16,
            virtual_window: VirtualExtent {
                base: 0x40000000,
                size: 0x4000,
            },
            per_owner_claims: 8,
        },
        1,
        HeapWorkLimits {
            tickets: 4,
            requests: 4,
        },
    )
    .unwrap()
}

// The 32-step interleaving and 512-step completion slices are fixture scheduling
// choices, preserving A/B overlap and C's extent observation. The total work is
// selected by the existing application policy (quantum * max_rounds); no old
// 2,000/20,000-round ceiling overrides that selection. Units are per-process
// scheduler allowances, not a count of all instructions across every client.
fn run_clients_until(
    k: &mut Kernel,
    phase: &'static str,
    config: DevelopmentRunConfig,
    slice: usize,
    mut done: impl FnMut(&Kernel) -> bool,
) {
    let limit = config.dispatch_budget().unwrap();
    let mut remaining = limit;
    let mut rounds = 0;
    let mut peak_trace = 0;
    let mut debug = ExecutionDebug::new(phase).unwrap();
    assert!(slice > 0);
    assert!(collect_producer_trace(k), "{phase}: live work or device handles");
    eprintln!("P107 {phase}: begin slice={slice} dispatch_allowance={limit} policy=ANKA_APPLICATION_RUN_CONFIG");
    while !done(k) {
        assert!(remaining > 0, "P107 {phase}: exhausted selected dispatch_allowance={limit}; policy=ANKA_APPLICATION_RUN_CONFIG");
        let quantum = slice.min(remaining);
        k.run(quantum, 1);
        remaining -= quantum;
        rounds += 1;
        peak_trace = peak_trace.max(k.fabric.diagnostic_transaction_counts().0);
        // Same CPU-only, no-live-transaction guard used by producer fixtures.
        // Do not discard faults, reset transaction IDs or touch heap work.
        assert!(collect_producer_trace(k), "{phase}: live work or device handles");
        debug.check(k, rounds, || format!(
            "dispatch_allowance={}/{} slice={slice} peak_round_trace={peak_trace} reserved_bytes={}",
            limit - remaining, limit, k.fabric.scoped_pointers.total_reserved_bytes(),
        )).unwrap();
    }
    eprintln!("P107 {phase}: reached phase boundary rounds={rounds} dispatch_allowance={}/{} peak_round_trace={peak_trace}", limit - remaining, limit);
}

fn drain_client_cleanup(k: &mut Kernel, phase: &'static str, config: DevelopmentRunConfig) {
    let mut debug = ExecutionDebug::new(phase).unwrap();
    for round in 0..config.max_rounds {
        let progressed = k.advance_heap_cleanup();
        assert!(collect_producer_trace(k), "{phase}: live work or device handles");
        debug.check(k, round + 1, || format!("cleanup_round_limit={} policy=ANKA_APPLICATION_RUN_CONFIG", config.max_rounds)).unwrap();
        if !progressed {
            eprintln!("P107 {phase}: cleanup idle after {} polls", round + 1);
            return;
        }
    }
    panic!("P107 {phase}: cleanup exhausted max_rounds={}; policy=ANKA_APPLICATION_RUN_CONFIG", config.max_rounds);
}

#[test]
fn p107_concurrent_fixture_bounds_trace_with_increasing_work() {
    use crate::anka64::ankald::AnkaldLinkedImage;
    use crate::anka64::isa::{Cond, R0, R1, R4};
    // Cheap harness regression, not compiler/guest-source acceptance. Exercise
    // the real two-process scheduler and the same driver used by A/B/C below.
    let config = DevelopmentRunConfig::from_environment().unwrap();
    let mut observations = Vec::new();
    for iterations in [128, 4096] {
        let mut a = Asm64::new();
        a.pframe(0); a.nop(); a.movi(R4, iterations); a.nop();
        let again = a.here();
        a.subi(R4, R4, 1); a.nop(); a.cmpi(R4, 0); a.nop();
        a.bcc(Cond::Ne, again - a.here()); a.nop();
        // Direct process entry has no CALL return authority. Exit via the real
        // syscall, retaining the required (unreached) manifest RET epilogue.
        a.movi(R0, 0); a.nop(); a.movi(R1, 42); a.nop(); a.trap(0); a.nop();
        a.punframe(); a.nop(); a.ret();
        if iterations == 128 { a.nop(); } // exercise both code/metadata alignments
        let mut bytes = a.to_bytes();
        let code_size = bytes.len() as u64;
        assert_eq!(code_size % 8, if iterations == 128 { 0 } else { 4 });
        let lit_start = (code_size + 7) & !7;
        bytes.resize(lit_start as usize, 0);
        bytes.extend([1345400887u64,6, code_size, 1, 0, code_size, 16, 0,0,0,0]
            .into_iter().flat_map(u64::to_le_bytes));
        let image = AnkaldLinkedImage { bytes, code_size, lit_start,
            entry: 0, process_slots_observed: 0 };
        let mut k = Kernel::new(concurrent_fabric());
        k.enable_heap_service(8192).unwrap();
        let left = spawn(&mut k, &image, 0);
        let right = spawn(&mut k, &image, 1);
        let before = k.fabric.diagnostic_transaction_counts().1;
        run_clients_until(&mut k, "malloc-trace-regression", config, 32, |k|
            k.processes[left.slot].result.is_some() && k.processes[right.slot].result.is_some());
        for key in [left, right] {
            assert_eq!(k.processes[key.slot].result, Some(ProcessResult::Exited(42)));
            assert_eq!(k.processes[key.slot].core.r[R4 as usize], 0);
        }
        let (retained, next_id) = k.fabric.diagnostic_transaction_counts();
        assert_eq!(retained, 0, "completed work must not accumulate as history");
        observations.push(next_id - before);
        drain_client_cleanup(&mut k, "malloc-trace-cleanup", config);
        assert_eq!(k.fabric.scoped_pointers.total_reserved_bytes(),
            k.fabric.scoped_pointers.fixed_metadata_bytes());
    }
    assert!(observations[1] > observations[0], "more actual work with monotonic IDs");
}

fn check_concurrent_c_clients(
    producer: &Cc2FixedPointWitness,
    execution: &DeveloperExecutionAuthority,
) {
    let config = DevelopmentRunConfig::from_environment().unwrap();
    config.dispatch_budget().unwrap();
    eprintln!("P107 concurrent malloc clients: building A/B/C; policy={config:?}");
    let a_image=compile(producer,execution,b"int main(){char *p=malloc(8192);char *q=0;int i=0;if(p==0){return syscall(0,1,0,0);}*p=99;*(p+8191)=77;q=malloc(1);if(q!=0){return syscall(0,2,0,0);}while(i<80){i=i+1;}return syscall(0,0,0,0);}\n");
    let b_image=compile(producer,execution,b"int main(){char *p=malloc(4096);int i=0;if(p==0){return syscall(0,1,0,0);}*p=65;*(p+4095)=255;while(i<1200){i=i+1;}if((*p!=65)|(*(p+4095)!=255)){return syscall(0,2,0,0);}free(p);return syscall(0,0,0,0);}\n");
    let c_image=compile(producer,execution,b"int main(){char *p=malloc(8192);int i=0;if(p==0){return syscall(0,1,0,0);}while(i<8192){if(*(p+i)!=0){return syscall(0,2,0,0);}i=i+1;}*p=42;free(p);return syscall(0,0,0,0);}\n");
    let mut k = Kernel::new(concurrent_fabric());
    k.enable_heap_service(8192).unwrap();
    let a = spawn(&mut k, &a_image, 0);
    let b = spawn(&mut k, &b_image, 1);
    let mut a_extent = None;
    run_clients_until(&mut k, "malloc-A-B", config, 32, |k| {
        if let Some(extent) = k.fabric.diagnostic_heap_extents(owner(k, a)).first() {
            a_extent = Some(*extent);
        }
        k.processes[a.slot].state != ProcessState::Running
    });
    assert_eq!(k.processes[a.slot].result, Some(ProcessResult::Exited(0)));
    assert_eq!(k.processes[b.slot].state, ProcessState::Running);
    let b_extents = k.fabric.diagnostic_heap_extents(owner(&k, b));
    assert_eq!(b_extents.len(), 1);
    drain_client_cleanup(&mut k, "malloc-A-cleanup", config);
    assert!(k.fabric.diagnostic_heap_extents(owner(&k, a)).is_empty());
    let c = spawn(&mut k, &c_image, 2);
    run_clients_until(&mut k, "malloc-C-allocation", config, 32, |k|
        !k.fabric.diagnostic_heap_extents(owner(k, c)).is_empty()
            || k.processes[c.slot].result.is_some());
    assert_eq!(
        k.fabric.diagnostic_heap_extents(owner(&k, c)),
        vec![a_extent.expect("A acquired backing")]
    );
    assert_eq!(k.fabric.diagnostic_heap_extents(owner(&k, b)), b_extents);
    run_clients_until(&mut k, "malloc-B-C-completion", config, 512, |k|
        k.processes[b.slot].result.is_some() && k.processes[c.slot].result.is_some());
    assert_eq!(k.processes[b.slot].result, Some(ProcessResult::Exited(0)));
    assert_eq!(k.processes[c.slot].result, Some(ProcessResult::Exited(0)));
    drain_client_cleanup(&mut k, "malloc-final-cleanup", config);
    assert_eq!(
        k.fabric.scoped_pointers.total_reserved_bytes(),
        k.fabric.scoped_pointers.fixed_metadata_bytes()
    );
}
