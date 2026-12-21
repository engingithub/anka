//! Reuse the existing fixed-point witness. All accepted producer bytes come
//! from guest CC2 and guest ankald, never the host-side source diagnostic.
use super::*;
use crate::anka64::ankald::AnkaldLinkedImage;
use crate::anka64::cc2_fixed_point::Cc2FixedPointWitness;
use crate::anka64::compiler_adapter::{producer, resources::{
    CompilerResourceBindings, OutputGrowthSupport, OutputRetryPolicy,
}};
use crate::anka64::compiler_run_config::CompilerRunConfig;
use crate::anka64::dev_runner::DeveloperExecutionAuthority;
use crate::anka64::guest_compiler::{install_trap_handler, seal_code_object};
use crate::anka64::pointer_frames::ValidatedPointerProgram;
use std::time::{Duration, Instant};

// Heap authentication and PFRAME exclusion both inspect the legacy transaction
// vector. Retaining every completed fetch makes this fixture progressively
// slower. Bound *diagnostic history*, not authorization or guest work.
const PRODUCER_QUANTUM: usize = 256;
fn producer_work_limit() -> u64 {
    crate::anka64::compiler_run_config::CompilerRunConfig::from_environment()
        .expect("selected compiler run policy").compile_dispatches as u64
}

pub(crate) fn collect_producer_trace(k: &mut Kernel) -> bool {
    // This helper is test-only and restricted to the synchronous CPU fixture.
    // A controller may retain terminal vector indices: never collect its trace.
    if !k.device_registry.devices.is_empty()
        || k.fabric.agents.values().any(|a| !matches!(a.kind, AgentKind::Cpu(_)))
    {
        return false;
    }
    // Refuses ALL collection if any transaction is still nonterminal; retains
    // monotonic transaction IDs, fault_log, protected kinds and heap tickets.
    k.fabric.discard_completed_compiler_trace()
}

struct ProducerProgress {
    label: &'static str,
    started: Instant,
    reported: Duration,
    timeout: Duration,
    dispatched: u64,
    workspace: Option<(AllocationOwner,AgentId,ScopedPointer)>,
    source_length: u64,
}

impl ProducerProgress {
    fn new(label: &'static str) -> Self {
        let seconds = match std::env::var("ANKA_PRODUCER_TIMEOUT_SECS") {
            Ok(value) => value.parse::<u64>()
                .expect("ANKA_PRODUCER_TIMEOUT_SECS must be a positive integer"),
            Err(std::env::VarError::NotPresent) => 300,
            Err(error) => panic!("ANKA_PRODUCER_TIMEOUT_SECS: {error}"),
        };
        assert!(seconds > 0, "ANKA_PRODUCER_TIMEOUT_SECS must be positive");
        eprintln!("protected CC2 [{label}]: starting; diagnostic timeout={seconds}s");
        Self { label, started: Instant::now(), reported: Duration::ZERO,
            timeout: Duration::from_secs(seconds), dispatched: 0, workspace: None, source_length: 0 }
    }

    // Observe the authentic workspace token captured from the loaded request,
    // not guessed physical memory or whichever register currently holds cx.
    // Only diagnostic reports read it; no scan on every dispatch slice.
    fn source_cursor(&self,k:&Kernel) -> Option<u64> {
        let (owner,agent,pointer)=self.workspace?;
        let mut bytes=[0u8;8];
        k.fabric.read_heap_bytes(owner,agent,pointer,&mut bytes).ok()?;
        Some(u64::from_le_bytes(bytes))
    }

    fn check(&mut self, k: &Kernel, key: ProcessKey, quantum: usize) {
        self.dispatched += quantum as u64;
        let elapsed = self.started.elapsed();
        let process = &k.processes[key.slot];
        if elapsed.saturating_sub(self.reported) >= Duration::from_secs(5) {
            eprintln!("protected CC2 [{}]: {:.1}s dispatched_budget={} pc={:#x} state={:?} source_cursor={:?}/{}",
                self.label, elapsed.as_secs_f64(), self.dispatched,
                process.core.pc, process.state,self.source_cursor(k),self.source_length);
            self.reported = elapsed;
        }
        assert!(elapsed < self.timeout,
            "protected CC2 [{}] diagnostic timeout after {:.1}s; dispatched_budget={} pc={:#x} state={:?} registers={:x?} source_cursor={:?}/{}. This is not proof of guest nontermination. ANKA_PRODUCER_TIMEOUT_SECS controls the per-stage wall limit.",
            self.label, elapsed.as_secs_f64(), self.dispatched, process.core.pc,
            process.state, process.core.r,self.source_cursor(k),self.source_length);
    }

    fn done(&self) {
        eprintln!("protected CC2 [{}]: completed in {:.2}s; dispatched_budget={}",
            self.label, self.started.elapsed().as_secs_f64(), self.dispatched);
    }
}

fn compiler_registry() -> super::registry_config::CompilerRegistryConfig {
    let storage = super::storage_profile::CompilerStorageProfile::from_environment().unwrap();
    let selected = super::registry_config::CompilerRegistryConfig::service().limits();
    super::registry_config::CompilerRegistryConfig::new(selected.slots, selected.scopes, storage.global_bytes()).unwrap()
        .with_test_overrides("ANKA_COMPILER_REGISTRY").unwrap()
}

fn machine(image: &AnkaldLinkedImage) -> (Kernel, ProcessKey) {
    // Use the real configured service realm for this direct-entry compiler
    // fixture. Its RAM, private heap, quota and retained boot charge follow the
    // same selected profiles as the service; they stay charged until k dies.
    let storage = super::storage_profile::CompilerStorageProfile::from_environment().unwrap();
    let (k, _realm_storage, _) = super::service::realm_with_storage(compiler_registry(), storage).unwrap();
    install_producer(image, k)
}

fn machine_with_fabric(image: &AnkaldLinkedImage, fabric: Fabric) -> (Kernel, ProcessKey) {
    // Explicit small-registry fixtures retain their deliberate exhaustion.
    let mut k = Kernel::new(fabric);
    let storage = super::storage_profile::CompilerStorageProfile::from_environment().unwrap();
    k.enable_heap_service(storage.compiler_owner_bytes()).unwrap();
    install_producer(image, k)
}

#[path = "producer_geometry.rs"]
mod geometry;

fn install_producer(image: &AnkaldLinkedImage, mut k: Kernel) -> (Kernel, ProcessKey) {
    let memory = crate::anka64::dev_compiler::memory::CompilerMemory::selected(true).unwrap();
    let heap = k.fabric.scoped_pointers.heap_physical_pool().unwrap();
    let layout = geometry::layout(image.bytes.len() as u64,
        k.fabric.structure_limits.compiler_stack_bytes as u64, memory.placement_base,
        memory.virtual_bytes, k.fabric.mem_size() as u64, heap.base).unwrap();
    eprintln!("protected CC2 fixture: {layout:?}; heap={heap:?}; memory=ANKA_COMPILER_SERVICE_MEMORY_CONFIG stack=ANKA_STRUCTURES_CONFIG");
    let domain = k.fabric.create_domain();
    let agent = AgentId(200);
    k.fabric.register_agent(agent, AgentKind::Cpu(CoreId(0)), domain);
    let code = &image.bytes[..image.code_size as usize];
    let program = ValidatedPointerProgram::from_image(code,
        &image.bytes[image.lit_start as usize..]).unwrap().unwrap();
    // Admission authenticates literal/static wire bytes as well as instructions.
    // Keep the complete immutable image mapped; place the trap after its tail.
    assert_eq!(image.lit_start, (image.code_size + 7) & !7);
    assert!(image.bytes[image.code_size as usize..image.lit_start as usize]
        .iter().all(|&b| b == 0));
    assert!(image.bytes.len() <= k.fabric.compiler_run_config.producer_output_bytes);
    let size = layout.code_bytes;
    let object = k.fabric.alloc_object("protected-cc2", size, ObjectKind::Memory);
    assert!(k.fabric.place_object(object, layout.code_physical));
    k.fabric.write_physical(layout.code_physical, &image.bytes);
    install_trap_handler(&mut k.fabric, layout.code_physical, size);
    seal_code_object(&mut k.fabric, object, domain);
    let mut core = Anka64Core::new(agent, domain);
    core.address_map.add(0, size, object);
    core.trap_vector = size - 16;
    let stack = k.fabric.alloc_object("protected-cc2-stack", layout.stack_bytes, ObjectKind::Memory);
    assert!(k.fabric.place_object(stack, layout.stack_physical));
    k.fabric.grant(domain, stack, 0, layout.stack_bytes, Permissions::RW);
    core.address_map.add(layout.stack_virtual, layout.stack_bytes, stack);
    core.admit_pointer_program(&mut k.fabric, program, 0, layout.stack_virtual, layout.stack_top).unwrap();
    let key = k.spawn(core);
    (k, key)
}

fn budget(source: &[u8], capacity: u64) -> OutputRetryBudget {
    producer_retry_policy(CompilerRunConfig::from_environment().expect("selected compiler run policy")).start(
        CompilerReplyContext::new(71, 1, CompilerResourceBindings {
            source: 21, tools: 22, profile: 23, dependencies: 24, plan: 25,
        }, source.len() as u64, capacity, OutputGrowthSupport::CompilerOutput).unwrap()
    ).unwrap()
}

fn producer_retry_policy(config: CompilerRunConfig) -> OutputRetryPolicy {
    OutputRetryPolicy::new(config.application_output_bytes as u64,
        config.service_retries as u64, config.compile_dispatches as u64)
        .expect("selected producer retry policy")
}

#[test]
fn tc144_producer_output_policy_preserves_selected_capacity_retries_and_work() {
    use crate::anka64::compiler_adapter::resources::CompilerResourceError;
    for (capacity, retries, work) in [(65536usize, 2usize, 4096usize), (2097152, 5, 8192)] {
        let config = CompilerRunConfig { application_output_bytes: capacity,
            service_retries: retries, compile_dispatches: work, ..CompilerRunConfig::default() };
        let policy = producer_retry_policy(config);
        let context = |bytes| CompilerReplyContext::new(71, 1, CompilerResourceBindings {
            source: 21, tools: 22, profile: 23, dependencies: 24, plan: 25,
        }, 1, bytes, OutputGrowthSupport::CompilerOutput).unwrap();
        let mut budget = policy.start(context(capacity as u64)).unwrap();
        assert_eq!(budget.context().output_capacity(), capacity as u64);
        assert_eq!(budget.remaining_retries(), retries as u64);
        assert!(matches!(policy.start(context(capacity as u64 + 4096)),
            Err(CompilerResourceError::CapacityBudgetDenied)));
        budget.reserve_work(work as u64).unwrap();
        assert_eq!(budget.spent_work(), work as u64);
        assert!(matches!(budget.reserve_work(1), Err(CompilerResourceError::WorkBudgetDenied)));
        assert_eq!(budget.spent_work(), work as u64);
    }
}

// Test-only output capture. Fabric reads are bounded to 4096 bytes even when
// the allocation and the successful artifact are larger. Derive every chunk
// from the original protected token and reauthenticate each read.
fn read_producer_output(k: &Kernel, attempt: &CompilerOutputAttempt, used: u64)
    -> Result<Vec<u8>, HeapError>
{
    k.fabric.authenticate_heap_token(attempt.owner, attempt.agent, attempt.output)?;
    let capacity = attempt.budget.as_ref().ok_or(HeapError::Size)?
        .context().output_capacity();
    if used > capacity { return Err(HeapError::Size); }
    let length = usize::try_from(used).map_err(|_| HeapError::Size)?;
    let mut output = vec![0; length];
    for (index, chunk) in output.chunks_mut(4096).enumerate() {
        let offset = i64::try_from(index * 4096).map_err(|_| HeapError::Size)?;
        let pointer = k.fabric.scoped_pointers.add_heap_pointer(
            attempt.output, attempt.owner, offset)?;
        k.fabric.read_heap_bytes(attempt.owner, attempt.agent, pointer, chunk)?;
    }
    Ok(output)
}

// Exercise production capture, independent retention and real cleanup. Only the diagnostic
// comparison Vec escapes: it is test-owned, never publication authority.
fn observe(label: &'static str, image: &AnkaldLinkedImage, source: &[u8], capacity: u64)
    -> (CompilerReplyMetadata, Vec<u8>)
{
    observe_workspace(label,image,source,capacity,None)
}

fn observe_workspace(label: &'static str,image: &AnkaldLinkedImage,source: &[u8],capacity: u64,
    directory: Option<crate::anka64::compiler_adapter::resources::growth::workspace::WorkspaceDirectory>)
    -> (CompilerReplyMetadata,Vec<u8>)
{
    use super::capture::{CompilerCaptureError, CompilerCaptureSlice};
    use crate::anka64::compiler_adapter::RebuildAdmissionRole;
    let (mut k, key) = machine(image);
    let input=if directory.is_some() { k.ingest_compiler_directory_source(source) }
        else { k.ingest_compiler_input(super::inputs::CompilerInputRole::EffectiveSource,source) }.unwrap();
    let loaded=match directory {
        Some(d)=>k.load_compiler_input_with_workspace(key,budget(source,capacity),&input,d),
        None=>k.load_compiler_request_from_input(key,budget(source,capacity),&input),
    };
    k.discard_compiler_input(&input).unwrap();
    let mut attempt=loaded.unwrap();
    let mut progress = ProducerProgress::new(label);
    let request=k.processes[key.slot].core.authenticated_pointer(&k.fabric,R0).unwrap().unwrap();
    let cell=k.fabric.scoped_pointers.add_heap_pointer(request,attempt.owner,288).unwrap();
    let workspace=k.fabric.load_heap_pointer_cell(attempt.owner,attempt.agent,cell).unwrap().unwrap();
    progress.workspace=Some((attempt.owner,attempt.agent,workspace));
    progress.source_length=source.len() as u64;
    assert!(collect_producer_trace(&mut k));
    let mut remaining = producer_work_limit();
    while remaining > 0 {
        let quantum = remaining.min(PRODUCER_QUANTUM as u64) as usize;
        remaining -= quantum as u64;
        let mut capture_failure = None;
        let result = match k.run_compiler_capture_slice(&mut attempt, quantum,
            RebuildAdmissionRole::RelocatableModule) {
            Ok(CompilerCaptureSlice::Running) => None,
            Ok(CompilerCaptureSlice::Captured(capture)) => {
                // Retain first; capture's Drop then closes the producer owner.
                Some(Ok(capture.retain().expect("independent candidate reservation")))
            }
            Err(CompilerCaptureError::Runtime(CompilerRuntimeError::TerminalMetadata(report))) =>
                Some(Err(report)),
            Ok(CompilerCaptureSlice::AwaitingCleanup(pending)) => panic!(
                "protected CC2 [{label}] needs output growth: selected_capacity={capacity}; pending={pending:?}; check application_output_bytes in ANKA_COMPILER_RUN_CONFIG"),
            Err(error) => { capture_failure = Some(error); None },
        };
        // The capture result can own a guard borrowing Kernel. Let that result
        // drop at the match statement boundary before reading any diagnostics.
        if let Some(error) = capture_failure {
            let process = &k.processes[key.slot];
            let (frames, locals) = process.core.diagnostic_frame_usage();
            panic!("production capture/admission failed: {error:?}; pc={:#x} frames={} live_locals={} source_cursor={:?}/{} registry={:?}",
                process.core.pc, frames, locals, progress.source_cursor(&k), source.len(),
                compiler_registry());
        }
        progress.check(&k, key, quantum);
        assert!(collect_producer_trace(&mut k), "producer trace has live work or device handles");
        if let Some(result) = result {
            assert!(k.fabric.read_heap_bytes(attempt.owner, attempt.agent, attempt.output, &mut [0;8]).is_err());
            let result = match result {
                Err(report) => (report, Vec::new()),
                Ok(handle) => {
                    let mut ready = false;
                    for _ in 0..k.fabric.compiler_run_config.service_cleanup_rounds {
                        if k.poll_compiler_candidate(&handle).unwrap() { ready = true; break; }
                        progress.check(&k, key, 0);
                    }
                    assert!(ready, "retained candidate requires exact producer cleanup");
                    let view = k.compiler_candidate(&handle).unwrap().unwrap();
                    assert_eq!(view.producer, attempt.owner);
                    assert_eq!(view.role, RebuildAdmissionRole::RelocatableModule);
                    let bytes = view.bytes.to_vec(); // Test-owned comparison only.
                    k.discard_compiler_candidate(&handle).unwrap();
                    (CompilerReplyMetadata::SuccessMetadata { used_output: bytes.len() as u64 }, bytes)
                }
            };
            progress.done();
            return result;
        }
        assert_eq!(k.processes[key.slot].state, ProcessState::Running,
            "ABI-2 producer faulted: pc={:#x}", k.processes[key.slot].core.pc);
    }
    panic!("ABI-2 producer exhausted its work budget");
}

// Test-owned capture bytes must still pass module validation, guest linking,
// publication and explicit developer execution authority before running.
fn execute_tc122(linker: &[u8], bytes: &[u8], authority: &DeveloperExecutionAuthority)
    -> ProcessResult
{
    use crate::anka64::{ankald, dev_runner, dev_shell, placement, pointer_frames};
    let module = pointer_frames::ValidatedPointerModule::from_aom(bytes).unwrap();
    let image = ankald::run_protected_ankald(linker, &[module]).unwrap();
    let mut fabric = Fabric::with_application_heap(0x1000000).unwrap();
    let mut placement = placement::PhysicalPlacementManager::new(0x10000, 0x700000).unwrap();
    let artifact = ankald::publish_linked_image(
        &mut fabric, &mut placement, "logical-probe", &image).unwrap();
    let mut registry = dev_shell::DevelopmentArtifactRegistry::new();
    registry.register_linked_application(&fabric, &artifact).unwrap();
    dev_runner::run_registered_artifact(
        &registry, Some(authority), &mut fabric, &mut placement, "rebuilt-application")
        .unwrap().child_result
}

pub(crate) fn check_protected_producer(lineage: &Cc2FixedPointWitness,
    authority: &DeveloperExecutionAuthority)
{
    let output_capacity = CompilerRunConfig::from_environment()
        .expect("selected compiler run policy").application_output_bytes as u64;
    let image = producer::build(lineage, authority)
        .unwrap_or_else(|error| panic!("build protected ABI-2 CC2: {error}"));
    eprintln!("protected CC2 producer: code={} backing={} entry={}",
        image.code_size, image.bytes.len(), image.entry);
    let program = ValidatedPointerProgram::from_image(&image.bytes[..image.code_size as usize],
        &image.bytes[image.lit_start as usize..]).unwrap().unwrap();
    let entry = program.frames.iter().find(|frame| frame.entry == 0).unwrap();
    eprintln!("protected CC2 frame budget: entry_locals={} largest_frame_locals={} ABI_regions=5 registry={:?}",
        entry.locals.len(), program.frames.iter().map(|frame| frame.locals.len()).max().unwrap(),
        compiler_registry());
    // TC120: direct protected lexer, not only preprocessed source. All
    // accepted bytes still pass production capture and independent retention.
    let plain = b"int main(){int x=40;return x+2;}";
    let commented = b"/*lead*/int/**/main(){int/**/x=40;//line\r\nreturn x/**/+2;} //tail";
    let (plain_report, plain_bytes) = observe("TC120 plain", &image, plain, output_capacity);
    let (comment_report, comment_bytes) = observe("TC120 comments", &image, commented, output_capacity);
    assert!(matches!(plain_report, CompilerReplyMetadata::SuccessMetadata { .. }));
    assert!(matches!(comment_report, CompilerReplyMetadata::SuccessMetadata { .. }));
    assert_eq!(comment_bytes, plain_bytes);
    let malformed = b"int main(){return 42;}/*/";
    let (report, bytes) = observe("TC120 unterminated", &image, malformed, output_capacity);
    assert!(matches!(report, CompilerReplyMetadata::SourceRejected { diagnostic: 27, cursor }
        if cursor == malformed.len() as u64));
    assert!(bytes.is_empty(), "malformed source must not retain a partial artifact");
    let (report, bytes) = observe("TC120 token boundary", &image,
        b"int main(){return 4/**/2;}", output_capacity);
    assert!(matches!(report, CompilerReplyMetadata::SourceRejected { .. }));
    assert!(bytes.is_empty());

    // TC122 direct protected compiler path, without relying on preprocessing.
    // A standalone entry has no caller: every main exit uses SYS_EXIT.
    // bump remains an ordinary called function and must return to its caller.
    let (_, _, linker) = lineage.application_tools().unwrap();
    let logical = br#"int bump(int *p);
int main(){int x=0;int a=0;int *p=&x;char c=2;
a=0&&bump(&x);if((a!=0)|(x!=0)){return syscall(0,1,0,0);}
a=1||bump(&x);if((a!=1)|(x!=0)){return syscall(0,2,0,0);}
a=bump(&x)&&(x==1);if((a!=1)|(x!=1)){return syscall(0,3,0,0);}
a=bump(&x)||bump(&x);if((a!=1)|(x!=2)){return syscall(0,4,0,0);}
a=0&bump(&x);if((a!=0)|(x!=3)){return syscall(0,5,0,0);}
if((1||0&&0)!=1){return syscall(0,6,0,0);}
if((2|0&&4)!=1){return syscall(0,7,0,0);}
if((18446744073709551615U&&1)!=1){return syscall(0,8,0,0);}
if((p||0)!=1){return syscall(0,9,0,0);}
if((c&&1)!=1){return syscall(0,10,0,0);}
return syscall(0,42,0,0);}
int bump(int *p){*p=*p+1;return *p;}
"#;
    let (report,bytes)=observe("TC122 logical",&image,logical,output_capacity);
    assert!(matches!(report,CompilerReplyMetadata::SuccessMetadata { .. }));
    assert!(!bytes.is_empty());
    let (_,repeated)=observe("TC122 deterministic",&image,logical,output_capacity);
    assert_eq!(bytes,repeated);
    assert_eq!(execute_tc122(&linker.bytes, &bytes, authority), ProcessResult::Exited(42));
    assert_eq!(execute_tc122(&linker.bytes, &repeated, authority), ProcessResult::Exited(42));
    for (expr, expected) in [
        ("0&&*p", ProcessResult::Exited(0)), ("1||*p", ProcessResult::Exited(1)),
        ("1||(0&&*p)", ProcessResult::Exited(1)), ("0&&(1||*p)", ProcessResult::Exited(0)),
        ("1&&*p", ProcessResult::ProtectionFault), ("0||*p", ProcessResult::ProtectionFault),
        ("0&*p", ProcessResult::ProtectionFault), ("1|*p", ProcessResult::ProtectionFault),
    ] {
        let source = format!("int main(){{char b[1];char *p=b+1;return syscall(0,{expr},0,0);}}");
        eprintln!("protected CC2 TC122 direct fault selection: expression={expr:?}");
        let (report, bytes) = observe("TC122 direct fault selection", &image, source.as_bytes(), output_capacity);
        assert!(matches!(report, CompilerReplyMetadata::SuccessMetadata { .. }));
        assert_eq!(execute_tc122(&linker.bytes, &bytes, authority), expected, "ABI-2 {expr}");
    }
    for bad in [b"int main(){return 0&&;}".as_slice(),
        b"void nothing();int main(){return 0&&nothing();}void nothing(){return;}",
        b"int main(){return 1| |2;}"] {
        let (report,bytes)=observe("TC122 rejected RHS",&image,bad,output_capacity);
        assert!(matches!(report,CompilerReplyMetadata::SourceRejected { .. }));
        assert!(bytes.is_empty(),"rejected logical source cannot retain an artifact");
    }

    publication_tests::check(&image,lineage,authority);

    let (report, bytes) = observe("source rejection", &image, b"int main(){return missing;}", output_capacity);
    assert!(matches!(report, CompilerReplyMetadata::SourceRejected { .. }));
    assert!(bytes.is_empty());
    // Shared with the native output preflight; 65 crosses the former 64-function limit.
    let tables = include_bytes!("fixtures/producer_tables.c");
    let (report, bytes) = observe("tables beyond former fixed capacity", &image, tables, output_capacity);
    assert!(matches!(report, CompilerReplyMetadata::SuccessMetadata { .. }));
    assert_eq!(crate::anka64::aom::AomModule::parse(&bytes).unwrap().symbols.len(),65);
    eprintln!("protected CC2 ABI 2: real retry/publication integration and terminal rejection passed");
}

#[path = "producer_entry_tests.rs"]
mod entry_tests;

#[path = "producer_publication_tests.rs"]
mod publication_tests;

#[path = "workspace_producer_tests.rs"]
mod workspace_tests;
