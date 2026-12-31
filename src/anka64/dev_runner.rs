//! Anka64 development artifact execution bridge (Phase 9.3h.3).
//!
//! This module is deliberately narrower than a general host-side process
//! launcher.  The developer may explicitly authorize one run, but the bridge
//! does not execute the registered artifact directly:
//!
//!   DeveloperExecutionAuthority
//!     + exact current sealed ArtifactKey
//!     -> exact RX(code) / R(literals) authority presented to a tiny supervisor
//!     -> VLB-generated child layout
//!     -> ordinary guest SYS_SPAWN + SYS_WAIT
//!
//! The execution token is host-development policy, not a Fabric capability and
//! is never inherited by the child.  Ingress authority, placement, and execution
//! authority therefore remain distinct.

pub use super::os::arguments::ArgumentAuthority;
pub use super::os::clock::ClockAuthority;
pub use super::os::screen::{ScreenAuthority, ScreenReceiver};
mod socket_stream;
pub(crate) use socket_stream::{DeveloperSocketAuthority, OrderedStream, StreamProgress};
use super::dev_shell::{
    ArtifactKey, DevelopmentArtifact, DevelopmentArtifactRegistry, DevelopmentShellError,
};
use super::fabric::Fabric;
use super::isa::{Asm64, R0, R1, R2, R3, R4, R5, R6, R7, R8, R9, R10, R11};
use super::os::{
    BootError, BootGrant, BootImage, BootInfo, BootMap, Kernel, ProcessResult,
    SYS_EXIT, SYS_SPAWN, SYS_WAIT,
};
use super::placement::{
    PhysicalPlacementManager, PlacementError, VirtualLayoutBuilder,
    PLACEMENT_PAGE_SIZE,
};
use super::state::{ObjectId, ObjectKind, Permissions};

/// Explicit host-development authority to present a registered artifact to the
/// ordinary Anka spawn path.
///
/// This is intentionally a different type from `DeveloperIngressAuthority`.
/// Possessing permission to introduce bytes does not imply permission to run
/// them.  The token is never inserted into Fabric or exposed to guest code.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct DeveloperExecutionAuthority {
    _private: (),
}

impl DeveloperExecutionAuthority {
    pub fn provision() -> Self {
        Self { _private: () }
    }
}

/// Explicit permission to provision a private immutable input image. Execution
/// authority alone does not confer this loader/ingress permission.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct DeveloperInputAuthority { _private: () }
impl DeveloperInputAuthority {
    pub fn provision() -> Self { Self { _private: () } }
}

/// Virtual layout actually used for one process incarnation.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct DevelopmentProcessLayout {
    pub code_vaddr: u64,
    pub stack_vaddr: u64,
    pub stack_size: u64,
    pub trap_vaddr: u64,
}

/// Runtime policy for the one-shot Phase 9.3h.3 supervisor.
///
/// The defaults are intentionally modest and can be widened later for network
/// services without changing the authority model.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct DevelopmentRunConfig {
    pub virtual_limit: u64,
    pub supervisor_stack_size: u64,
    pub child_stack_size: u64,
    pub quantum: usize,
    pub max_rounds: usize,
    /// Operator-selected ceiling on quantum * max_rounds. Syscalls end a
    /// scheduling turn early, so rounds and instructions are distinct limits.
    pub dispatch_limit: usize,
    /// Separate finite ceiling for network wait/poll dispatch.
    pub socket_dispatch_limit: usize,
    /// Retained transaction slots for the CPU-only application realm.
    /// Selected independently from an earlier compiler/linker trace allocation.
    pub trace_records: usize,
}

impl Default for DevelopmentRunConfig {
    fn default() -> Self {
        Self {
            virtual_limit: 0x100_0000,
            supervisor_stack_size: 0x4000,
            child_stack_size: 0x4000,
            quantum: 50_000,
            max_rounds: 40_000,
            dispatch_limit: 2_000_000_000,
            socket_dispatch_limit: 2_000_000,
            trace_records: 16_384,
        }
    }
}

mod run_config;

/// Observable result of one development-shell `run` operation.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct DevelopmentRunReport {
    pub artifact: ArtifactKey,
    pub child_result: ProcessResult,
    pub byte_output: Vec<u8>,
    pub child_layout: DevelopmentProcessLayout,
    pub supervisor_layout: DevelopmentProcessLayout,
    pub artifact_parent_vaddr: u64,
    pub presented_code_permissions: Permissions,
    pub presented_literal_permissions: Option<Permissions>,
    /// A successful run must have created at least the supervisor and one child
    /// process slot.  The child is collected by SYS_WAIT before this report is
    /// returned.
    pub process_slots_observed: usize,
    pub(crate) stream: Option<StreamProgress>,
}

#[derive(Debug, PartialEq, Eq)]
pub enum DevelopmentRunError {
    #[cfg(test)]
    ExecutionDiagnostic(String),
    InvalidRunConfiguration(String),
    DeveloperExecutionAuthorityRequired,
    DeveloperInputAuthorityRequired,
    DeveloperEnvironmentAuthorityRequired,
    InvalidEnvironment,
    EnvironmentProvisionRejected,
    InputTooLarge,
    InputProvisionRejected,
    ArgumentProvisionRejected,
    SocketProvisionRejected,
    StoredAdmissionRejected,
    HeapServiceUnavailable,
    ResourceEnvelope,
    Artifact(DevelopmentShellError),
    InvalidArtifactGeometry,
    ArtifactPlacementMissing,
    ArtifactPlacementMismatch,
    PhysicalPoolOutsideFabric,
    KernelPhysicalMemoryExhausted,
    VirtualLayout(PlacementError),
    Placement(PlacementError),
    FabricInitializationRejected,
    Boot(BootError),
    SupervisorDidNotExit,
    SupervisorFailed(ProcessResult),
    SpawnRejected,
    InvalidWaitTag(u64),
}

const SUPERVISOR_OBJECT_SIZE: u64 = PLACEMENT_PAGE_SIZE;
const CONTROL_OBJECT_SIZE: u64 = 64;
const CONTROL_LAYOUT_OFFSET: u64 = 24;
const TRAP_SIZE: u64 = PLACEMENT_PAGE_SIZE;
const MOVI_MAX: u64 = 0x1_FFFF;

#[derive(Debug)]
struct PreparedRun {
    arguments: Option<ArgumentAuthority>,
    screen: Option<ScreenAuthority>,
    clock: Option<ClockAuthority>,
    #[cfg(feature = "qemu-kernel")]
    dispatch: Option<super::core::dispatch::Driver>,
    artifact: DevelopmentArtifact,
    supervisor_obj: ObjectId,
    control_obj: ObjectId,
    boot_info: BootInfo,
    child_layout: DevelopmentProcessLayout,
    supervisor_layout: DevelopmentProcessLayout,
    artifact_parent_vaddr: u64,
    kernel_phys_base: u64,
}

/// Run a registered artifact by friendly name or absolute logical Anka path.
///
/// `selector = "hello"` resolves the friendly development name.
/// `selector = "/bin/hello"` resolves the future logical Anka path.
///
/// The target Fabric is borrowed rather than consumed.  Internally it is moved
/// into a one-shot Kernel, the tiny supervisor performs SYS_SPAWN/SYS_WAIT, all
/// transient supervisor state is reclaimed, and the Fabric is restored.  The
/// registered artifact and its PM placement survive the run.
pub fn run_registered_artifact(
    registry: &DevelopmentArtifactRegistry,
    authority: Option<&DeveloperExecutionAuthority>,
    fabric: &mut Fabric,
    placement: &mut PhysicalPlacementManager,
    selector: &str,
) -> Result<DevelopmentRunReport, DevelopmentRunError> {
    run_registered_artifact_with_config(
        registry,
        authority,
        fabric,
        placement,
        selector,
        DevelopmentRunConfig::from_environment()
            .map_err(DevelopmentRunError::InvalidRunConfiguration)?,
    )
}

pub fn run_registered_artifact_with_config(
    registry: &DevelopmentArtifactRegistry,
    authority: Option<&DeveloperExecutionAuthority>,
    fabric: &mut Fabric,
    placement: &mut PhysicalPlacementManager,
    selector: &str,
    config: DevelopmentRunConfig,
) -> Result<DevelopmentRunReport, DevelopmentRunError> {
    let authority = authority
        .ok_or(DevelopmentRunError::DeveloperExecutionAuthorityRequired)?;

    let prepared = prepare_run(
        registry, authority, fabric, placement, selector, config,
    )?;
    execute_prepared_run(fabric, placement, prepared, config, None, false, false)
}

/// Development bytecode only. The callback may suspend the child while the
/// ordinary runner retains exclusive ownership of scheduling and teardown.
#[cfg(feature = "qemu-kernel")]
pub fn run_registered_stepped(
    registry: &DevelopmentArtifactRegistry,
    authority: &DeveloperExecutionAuthority,
    fabric: &mut Fabric,
    placement: &mut PhysicalPlacementManager,
    selector: &str,
    config: DevelopmentRunConfig,
    resume: impl FnMut(super::core::dispatch::Instruction) -> super::core::dispatch::Completion + Send + 'static,
) -> Result<DevelopmentRunReport, DevelopmentRunError> {
    let artifact = resolve_artifact(registry, fabric, selector)?;
    if artifact.kind != super::dev_shell::DevelopmentArtifactKind::Bytecode || artifact.entry != 0 {
        return Err(DevelopmentRunError::InvalidArtifactGeometry);
    }
    let mut prepared = prepare_run(registry, authority, fabric, placement, selector, config)?;
    prepared.dispatch = Some(super::core::dispatch::Driver::new(prepared.artifact.key, prepared.artifact.code_size, resume));
    execute_prepared_run(fabric, placement, prepared, config, None, false, false)
}

/// Explicit C-function entry, selected only after execution authority and
/// exact artifact validation. Direct bytecode/process-entry APIs stay unchanged.
pub(crate) fn run_registered_c_application_with_config(
    registry:&DevelopmentArtifactRegistry,authority:Option<&DeveloperExecutionAuthority>,
    fabric:&mut Fabric,placement:&mut PhysicalPlacementManager,selector:&str,
    config:DevelopmentRunConfig)->Result<DevelopmentRunReport,DevelopmentRunError> {
    let authority=authority.ok_or(DevelopmentRunError::DeveloperExecutionAuthorityRequired)?;
    let prepared=prepare_run(registry,authority,fabric,placement,selector,config)?;
    execute_prepared_run(fabric,placement,prepared,config,None,true,false)
}

enum FilesystemBinding{File(super::os::guest_files::Binding),Directory(super::os::guest_directories::Binding)}
pub(crate) fn run_c_application_with_directories(registry:&DevelopmentArtifactRegistry,
    authority:Option<&DeveloperExecutionAuthority>,fabric:&mut Fabric,placement:&mut PhysicalPlacementManager,
    binding:super::os::guest_directories::Binding)->Result<DevelopmentRunReport,DevelopmentRunError>{
    let authority=authority.ok_or(DevelopmentRunError::DeveloperExecutionAuthorityRequired)?;
    let config=DevelopmentRunConfig::from_environment().map_err(DevelopmentRunError::InvalidRunConfiguration)?;
    run_accounted_c_application_with_directories(registry,authority,fabric,placement,config,binding)
}
pub(crate) fn run_accounted_c_application_with_directories(registry:&DevelopmentArtifactRegistry,
    authority:&DeveloperExecutionAuthority,fabric:&mut Fabric,placement:&mut PhysicalPlacementManager,
    config:DevelopmentRunConfig,binding:super::os::guest_directories::Binding)->Result<DevelopmentRunReport,DevelopmentRunError>{
    run_accounted_c_application_with_directories_and_clock(
        registry,authority,fabric,placement,config,binding,None)
}

pub(crate) fn run_accounted_c_application_with_directories_and_clock(
    registry:&DevelopmentArtifactRegistry, authority:&DeveloperExecutionAuthority,
    fabric:&mut Fabric, placement:&mut PhysicalPlacementManager, config:DevelopmentRunConfig,
    binding:super::os::guest_directories::Binding, clock:Option<ClockAuthority>
)->Result<DevelopmentRunReport,DevelopmentRunError>{
    let mut prepared=prepare_run(registry,authority,fabric,placement,"rebuilt-application",config)?;
    prepared.clock=clock;
    execute_prepared_run_gated(fabric,placement,prepared,config,None,true,true,None,None,None,Some(FilesystemBinding::Directory(binding)),None)
}

/// Explicit file delegation to the exact new protected child before its first instruction.
pub(crate) fn run_c_application_with_files(registry:&DevelopmentArtifactRegistry,
    authority:Option<&DeveloperExecutionAuthority>,fabric:&mut Fabric,placement:&mut PhysicalPlacementManager,
    binding:super::os::guest_files::Binding)->Result<DevelopmentRunReport,DevelopmentRunError> {
    let authority=authority.ok_or(DevelopmentRunError::DeveloperExecutionAuthorityRequired)?;
    let config=DevelopmentRunConfig::from_environment().map_err(DevelopmentRunError::InvalidRunConfiguration)?;
    let prepared=prepare_run(registry,authority,fabric,placement,"rebuilt-application",config)?;
    execute_prepared_run_gated(fabric,placement,prepared,config,None,true,true,None,None,None,Some(FilesystemBinding::File(binding)),None)
}

/// Shared-service runner, selected only after parent-ledger admission.
pub(crate) fn run_accounted_c_application(
    registry:&DevelopmentArtifactRegistry,authority:&DeveloperExecutionAuthority,
    fabric:&mut Fabric,placement:&mut PhysicalPlacementManager,
    config:DevelopmentRunConfig)->Result<DevelopmentRunReport,DevelopmentRunError> {
    let prepared=prepare_run(registry,authority,fabric,placement,"rebuilt-application",config)?;
    execute_prepared_run(fabric,placement,prepared,config,None,true,true)
}

/// Permission to supply an explicit byte image. Never consult the host environment.
#[derive(Debug)]
pub(crate) struct DeveloperEnvironmentAuthority { _private: () }
impl DeveloperEnvironmentAuthority {
    pub(crate) fn provision() -> Self { Self { _private: () } }
}

pub(crate) fn run_accounted_c_application_with_environment(
    registry: &DevelopmentArtifactRegistry, authority: &DeveloperExecutionAuthority,
    grant: Option<&DeveloperEnvironmentAuthority>, fabric: &mut Fabric,
    placement: &mut PhysicalPlacementManager, config: DevelopmentRunConfig,
    environment: &[u8], stdin: Option<(&DeveloperInputAuthority, &[u8])>,
) -> Result<DevelopmentRunReport, DevelopmentRunError> {
    grant.ok_or(DevelopmentRunError::DeveloperEnvironmentAuthorityRequired)?;
    if !super::os::application_run::valid_environment(environment) {
        return Err(DevelopmentRunError::InvalidEnvironment);
    }
    let input = stdin.map(|(_, bytes)| bytes);
    if input.map_or(0, |bytes| bytes.len()) > super::os::application_run::INPUT_BYTES - environment.len() {
        return Err(DevelopmentRunError::InputTooLarge);
    }
    let prepared = prepare_run(registry, authority, fabric, placement, "rebuilt-application", config)?;
    execute_prepared_run_gated(fabric, placement, prepared, config, input, true, true,
        None, None, None, None, Some(environment))
}

/// Explicit input image for the charged C realm. Separate authority and limits
/// precede loading; the actual child receives it before executing an instruction.
pub(crate) fn run_accounted_c_application_with_input(
    registry:&DevelopmentArtifactRegistry,authority:&DeveloperExecutionAuthority,
    input_authority:Option<&DeveloperInputAuthority>,
    fabric:&mut Fabric,placement:&mut PhysicalPlacementManager,
    config:DevelopmentRunConfig,input:&[u8])->Result<DevelopmentRunReport,DevelopmentRunError> {
    run_accounted_c_application_with_clock(registry,authority,input_authority,
        fabric,placement,config,input,None)
}

/// TC211. Clock selection is a separate launch decision from input custody.
pub(crate) fn run_accounted_c_application_with_clock(
    registry:&DevelopmentArtifactRegistry,authority:&DeveloperExecutionAuthority,
    input_authority:Option<&DeveloperInputAuthority>,
    fabric:&mut Fabric,placement:&mut PhysicalPlacementManager,
    config:DevelopmentRunConfig,input:&[u8],clock:Option<ClockAuthority>)->Result<DevelopmentRunReport,DevelopmentRunError> {
    run_accounted_c_application_with_screen(registry,authority,input_authority,
        fabric,placement,config,input,clock,None)
}

/// TC212. A frame sink is independent of clock and input authority.
pub(crate) fn run_accounted_c_application_with_screen(
    registry:&DevelopmentArtifactRegistry,authority:&DeveloperExecutionAuthority,
    input_authority:Option<&DeveloperInputAuthority>,
    fabric:&mut Fabric,placement:&mut PhysicalPlacementManager,
    config:DevelopmentRunConfig,input:&[u8],clock:Option<ClockAuthority>,
    screen:Option<ScreenAuthority>)->Result<DevelopmentRunReport,DevelopmentRunError> {
    input_authority.ok_or(DevelopmentRunError::DeveloperInputAuthorityRequired)?;
    run_accounted_c_application_with_arguments(registry, authority, fabric, placement,
        config, input_authority.map(|grant| (grant, input)), clock, screen, None)
}

/// TC213. Argument startup never borrows the application input stream.
pub(crate) fn run_accounted_c_application_with_arguments(
    registry: &DevelopmentArtifactRegistry, authority: &DeveloperExecutionAuthority,
    fabric: &mut Fabric, placement: &mut PhysicalPlacementManager,
    config: DevelopmentRunConfig, stdin: Option<(&DeveloperInputAuthority, &[u8])>,
    clock: Option<ClockAuthority>, screen: Option<ScreenAuthority>,
    arguments: Option<ArgumentAuthority>,
) -> Result<DevelopmentRunReport, DevelopmentRunError> {
    let input = stdin.map(|(_, bytes)| bytes);
    if input.is_some_and(|bytes| bytes.len() > super::os::application_run::INPUT_BYTES) {
        return Err(DevelopmentRunError::InputTooLarge);
    }
    let mut prepared = prepare_run(registry, authority, fabric, placement, "rebuilt-application", config)?;
    prepared.clock = clock;
    prepared.screen = screen;
    prepared.arguments = arguments;
    execute_prepared_run(fabric, placement, prepared, config, input, true, true)
}

/// Bounded ordered transport; takes its own socket authority and never attaches
/// a finite input image, console grant, NIC, or DMA object to the application.
pub(crate) fn run_accounted_c_application_with_socket(
    registry:&DevelopmentArtifactRegistry,authority:&DeveloperExecutionAuthority,
    fabric:&mut Fabric,placement:&mut PhysicalPlacementManager,config:DevelopmentRunConfig,
    stream:OrderedStream<'_>)->Result<DevelopmentRunReport,DevelopmentRunError> {
    let prepared=prepare_run(registry,authority,fabric,placement,"rebuilt-application",config)?;
    execute_prepared_run_stream(fabric,placement,prepared,config,None,true,true,Some(stream))
}

/// Receipt-managed outbound Select; the peer only sees bounded Ethernet frames.
pub(crate) fn run_accounted_c_application_with_select(
    registry:&DevelopmentArtifactRegistry,authority:&DeveloperExecutionAuthority,
    fabric:&mut Fabric,placement:&mut PhysicalPlacementManager,config:DevelopmentRunConfig,
    select:super::os::compiler_retry::service::frame_port::tcp::outbound::SelectStream<'_>)
    ->Result<DevelopmentRunReport,DevelopmentRunError> {
    let prepared=prepare_run(registry,authority,fabric,placement,"rebuilt-application",config)?;
    execute_prepared_run_transport(fabric,placement,prepared,config,None,true,true,None,Some(select))
}

/// Run the exact registered artifact with an explicitly authorized input image.
/// The trusted bridge attaches it to the actual spawned child before that child
/// executes any instruction. No source is implicitly inherited from its parent.
pub fn run_registered_artifact_with_input(
    registry: &DevelopmentArtifactRegistry,
    authority: Option<&DeveloperExecutionAuthority>,
    input_authority: Option<&DeveloperInputAuthority>,
    fabric: &mut Fabric,
    placement: &mut PhysicalPlacementManager,
    selector: &str,
    input: &[u8],
) -> Result<DevelopmentRunReport, DevelopmentRunError> {
    let authority = authority.ok_or(DevelopmentRunError::DeveloperExecutionAuthorityRequired)?;
    input_authority.ok_or(DevelopmentRunError::DeveloperInputAuthorityRequired)?;
    if input.len() > super::os::MAX_PROCESS_INPUT { return Err(DevelopmentRunError::InputTooLarge); }
    let config = DevelopmentRunConfig::from_environment()
        .map_err(DevelopmentRunError::InvalidRunConfiguration)?;
    let prepared = prepare_run(registry, authority, fabric, placement, selector, config)?;
    execute_prepared_run(fabric, placement, prepared, config, Some(input), false, false)
}

fn resolve_artifact<'a>(
    registry: &'a DevelopmentArtifactRegistry,
    fabric: &Fabric,
    selector: &str,
) -> Result<&'a DevelopmentArtifact, DevelopmentRunError> {
    let result = if selector.starts_with('/') {
        registry.resolve_current_by_logical_path(fabric, selector)
    } else {
        registry.resolve_current(fabric, selector)
    };
    result.map_err(DevelopmentRunError::Artifact)
}

fn validate_artifact_geometry(
    fabric: &Fabric,
    placement: &PhysicalPlacementManager,
    artifact: &DevelopmentArtifact,
) -> Result<(), DevelopmentRunError> {
    let object = fabric.objects.get(&artifact.key.object)
        .ok_or(DevelopmentRunError::Artifact(DevelopmentShellError::ArtifactObjectMissing))?;

    if object.size != artifact.logical_size
        || artifact.entry >= artifact.code_size || artifact.entry % 4 != 0
        || artifact.code_size == 0
        || artifact.code_size > artifact.logical_size
    {
        return Err(DevelopmentRunError::InvalidArtifactGeometry);
    }

    if artifact.lit_start == 0 {
        if artifact.code_size != artifact.logical_size {
            return Err(DevelopmentRunError::InvalidArtifactGeometry);
        }
    } else if artifact.lit_start < artifact.code_size
        || artifact.lit_start >= artifact.logical_size
    {
        return Err(DevelopmentRunError::InvalidArtifactGeometry);
    }

    let managed = placement.allocated_extent(artifact.key.object)
        .ok_or(DevelopmentRunError::ArtifactPlacementMissing)?;
    let fabric_base = fabric.physical_base(artifact.key.object)
        .ok_or(DevelopmentRunError::ArtifactPlacementMissing)?;
    if managed.base != fabric_base {
        return Err(DevelopmentRunError::ArtifactPlacementMismatch);
    }

    let mem_size = u64::try_from(fabric.mem_size())
        .map_err(|_| DevelopmentRunError::PhysicalPoolOutsideFabric)?;
    if managed.end().map(|end| end <= mem_size) != Some(true) {
        return Err(DevelopmentRunError::ArtifactPlacementMismatch);
    }

    Ok(())
}

fn prepare_run(
    registry: &DevelopmentArtifactRegistry,
    _authority: &DeveloperExecutionAuthority,
    fabric: &mut Fabric,
    placement: &mut PhysicalPlacementManager,
    selector: &str,
    config: DevelopmentRunConfig,
) -> Result<PreparedRun, DevelopmentRunError> {
    prepare_run_geometry(registry,fabric,placement,selector,config)
}
fn prepare_run_geometry(registry:&DevelopmentArtifactRegistry,fabric:&mut Fabric,
    placement:&mut PhysicalPlacementManager,selector:&str,config:DevelopmentRunConfig)
    ->Result<PreparedRun,DevelopmentRunError> {
    config.dispatch_budget().map_err(DevelopmentRunError::InvalidRunConfiguration)?;
    config.trace_storage_bytes().map_err(DevelopmentRunError::InvalidRunConfiguration)?;
    let artifact = resolve_artifact(registry, fabric, selector)?.clone();
    validate_artifact_geometry(fabric, placement, &artifact)?;

    if config.supervisor_stack_size < PLACEMENT_PAGE_SIZE
        || config.child_stack_size < PLACEMENT_PAGE_SIZE
    {
        return Err(DevelopmentRunError::VirtualLayout(
            PlacementError::InvalidVirtualLayout,
        ));
    }

    // Child image -> stack -> trap.  `logical_size`, not merely `code_size`,
    // keeps the stack above a high two-ended literal segment.
    let mut child_vlb = VirtualLayoutBuilder::after_image(
        0,
        artifact.logical_size,
        config.virtual_limit,
    ).map_err(DevelopmentRunError::VirtualLayout)?;
    let static_bytes=if artifact.code_size.checked_add(7).map(|n|n & !7)==Some(artifact.lit_start) && artifact.lit_start!=0 {
        let physical=fabric.physical_base(artifact.key.object).ok_or(DevelopmentRunError::ArtifactPlacementMissing)?;
        let metadata=fabric.read_physical(physical+artifact.lit_start,artifact.logical_size-artifact.lit_start);
        super::static_storage::StaticManifest::image_backing_bytes(metadata,fabric.structure_limits)
            .map_err(|_|DevelopmentRunError::InvalidRunConfiguration("TC140 static storage exceeds selected structure policy or has invalid geometry".into()))?
    } else {0};
    let child_storage=config.child_stack_size.checked_add(static_bytes)
        .ok_or_else(||DevelopmentRunError::InvalidRunConfiguration("TC140 stack plus static storage overflows".into()))?;
    let child_stack = child_vlb.reserve(child_storage)
        .map_err(DevelopmentRunError::VirtualLayout)?;
    let child_trap = child_vlb.reserve(TRAP_SIZE)
        .map_err(DevelopmentRunError::VirtualLayout)?;
    let child_layout = DevelopmentProcessLayout {
        code_vaddr: 0,
        stack_vaddr: child_stack.base,
        stack_size: child_stack.size,
        trap_vaddr: child_trap.base,
    };

    // Supervisor image -> control -> artifact mapping -> stack -> trap.
    // Control comes first so its address remains a small immediate even when a
    // literal-bearing artifact preserves a large backing arena.
    let mut supervisor_vlb = VirtualLayoutBuilder::after_image(
        0,
        SUPERVISOR_OBJECT_SIZE,
        config.virtual_limit,
    ).map_err(DevelopmentRunError::VirtualLayout)?;
    let control_map = supervisor_vlb.reserve(CONTROL_OBJECT_SIZE)
        .map_err(DevelopmentRunError::VirtualLayout)?;
    let artifact_map = supervisor_vlb.reserve(artifact.logical_size)
        .map_err(DevelopmentRunError::VirtualLayout)?;
    let supervisor_stack = supervisor_vlb.reserve(config.supervisor_stack_size)
        .map_err(DevelopmentRunError::VirtualLayout)?;
    let supervisor_trap = supervisor_vlb.reserve(TRAP_SIZE)
        .map_err(DevelopmentRunError::VirtualLayout)?;
    let supervisor_layout = DevelopmentProcessLayout {
        code_vaddr: 0,
        stack_vaddr: supervisor_stack.base,
        stack_size: supervisor_stack.size,
        trap_vaddr: supervisor_trap.base,
    };

    if control_map.base > MOVI_MAX {
        return Err(DevelopmentRunError::VirtualLayout(
            PlacementError::InvalidVirtualLayout,
        ));
    }

    let pool_end = placement.pool().end()
        .ok_or(DevelopmentRunError::PhysicalPoolOutsideFabric)?;
    let mem_size = u64::try_from(fabric.mem_size())
        .map_err(|_| DevelopmentRunError::PhysicalPoolOutsideFabric)?;
    if pool_end > mem_size {
        return Err(DevelopmentRunError::PhysicalPoolOutsideFabric);
    }
    let fabric_hwm = fabric.physical_high_watermark()
        .ok_or(DevelopmentRunError::KernelPhysicalMemoryExhausted)?;
    let kernel_phys_base = pool_end.max(fabric_hwm);

    // Kernel-owned stack/trap extents deliberately begin above both the PM pool
    // and every already-placed Fabric object.  This preserves the 9.3g scope
    // boundary without assuming that PM owns every physical placement.
    let dynamic_required = supervisor_stack.size
        .checked_add(TRAP_SIZE)
        .and_then(|v| v.checked_add(child_stack.size))
        .and_then(|v| v.checked_add(TRAP_SIZE))
        .ok_or(DevelopmentRunError::KernelPhysicalMemoryExhausted)?;
    if kernel_phys_base.checked_add(dynamic_required)
        .filter(|end| *end <= mem_size)
        .is_none()
    {
        return Err(DevelopmentRunError::KernelPhysicalMemoryExhausted);
    }

    let supervisor_code = build_spawn_supervisor(control_map.base);
    if supervisor_code.len() as u64 > SUPERVISOR_OBJECT_SIZE {
        return Err(DevelopmentRunError::FabricInitializationRejected);
    }
    let control_bytes = build_control_block(
        artifact_map.base,
        &artifact,
        child_layout,
    );

    // Allocate both transient PM-managed objects before initializing either.
    // A failure on the second reservation can therefore roll back exact object
    // identity in reverse allocation order.
    let supervisor_obj = allocate_transient_object(
        fabric,
        placement,
        "dev-run-supervisor",
        SUPERVISOR_OBJECT_SIZE,
    )?;

    let control_obj = match allocate_transient_object(
        fabric,
        placement,
        "dev-run-control",
        CONTROL_OBJECT_SIZE,
    ) {
        Ok(obj) => obj,
        Err(err) => {
            rollback_active_transient(fabric, placement, supervisor_obj);
            return Err(err);
        }
    };

    if !fabric.zero_object_extent(supervisor_obj)
        || !fabric.zero_object_extent(control_obj)
    {
        rollback_active_transient(fabric, placement, control_obj);
        rollback_active_transient(fabric, placement, supervisor_obj);
        return Err(DevelopmentRunError::FabricInitializationRejected);
    }

    assert!(fabric.initialize_object(supervisor_obj, 0, &supervisor_code),
        "zeroed transient supervisor must accept exact in-bounds initialization");
    assert!(fabric.initialize_object(control_obj, 0, &control_bytes),
        "zeroed transient control object must accept exact in-bounds initialization");
    assert!(fabric.seal_object(supervisor_obj),
        "fresh development supervisor must seal once");
    assert!(fabric.seal_object(control_obj),
        "fresh development control object must seal once");

    let mut grants = vec![
        // DeveloperExecutionAuthority authorizes this exact ordinary Anka RX
        // presentation.  Boot is the trusted root for the one-shot supervisor;
        // the child still receives authority only by SYS_SPAWN derivation.
        BootGrant {
            obj: artifact.key.object,
            offset: 0,
            size: artifact.code_size,
            perms: Permissions::RX,
        },
        BootGrant {
            obj: control_obj,
            offset: 0,
            size: CONTROL_OBJECT_SIZE,
            perms: Permissions::READ,
        },
    ];
    if artifact.lit_start != 0 {
        grants.push(BootGrant {
            obj: artifact.key.object,
            offset: artifact.lit_start,
            size: artifact.logical_size - artifact.lit_start,
            perms: Permissions::READ,
        });
    }

    let boot_info = BootInfo {
        image: BootImage {
            obj: supervisor_obj,
            code_offset: 0,
            code_size: supervisor_code.len() as u64,
            entry: 0,
            lit_start: 0,
        },
        grants,
        maps: vec![
            BootMap {
                vaddr: control_map.base,
                size: CONTROL_OBJECT_SIZE,
                obj: control_obj,
                obj_offset: 0,
            },
            BootMap {
                vaddr: artifact_map.base,
                size: artifact.logical_size,
                obj: artifact.key.object,
                obj_offset: 0,
            },
        ],
        code_vaddr: supervisor_layout.code_vaddr,
        stack_vaddr: supervisor_layout.stack_vaddr,
        stack_size: supervisor_layout.stack_size,
        trap_vaddr: supervisor_layout.trap_vaddr,
    };

    Ok(PreparedRun {
        arguments: None,
        screen: None,
        clock: None,
        #[cfg(feature = "qemu-kernel")]
        dispatch: None,
        artifact,
        supervisor_obj,
        control_obj,
        boot_info,
        child_layout,
        supervisor_layout,
        artifact_parent_vaddr: artifact_map.base,
        kernel_phys_base,
    })
}

fn execute_prepared_run(
    fabric: &mut Fabric,
    placement: &mut PhysicalPlacementManager,
    prepared: PreparedRun,
    config: DevelopmentRunConfig,
    input: Option<&[u8]>,
    callable_entry: bool,
    bounded: bool,
) -> Result<DevelopmentRunReport, DevelopmentRunError> {
    execute_prepared_run_stream(fabric,placement,prepared,config,input,callable_entry,bounded,None)
}

fn execute_prepared_run_stream(fabric:&mut Fabric,placement:&mut PhysicalPlacementManager,
    prepared:PreparedRun,config:DevelopmentRunConfig,input:Option<&[u8]>,callable_entry:bool,
    bounded:bool,stream:Option<OrderedStream<'_>>) -> Result<DevelopmentRunReport,DevelopmentRunError> {
    execute_prepared_run_transport(fabric,placement,prepared,config,input,callable_entry,bounded,stream,None)
}
fn execute_prepared_run_transport(fabric:&mut Fabric,placement:&mut PhysicalPlacementManager,
    prepared:PreparedRun,config:DevelopmentRunConfig,input:Option<&[u8]>,callable_entry:bool,
    bounded:bool,stream:Option<OrderedStream<'_>>,
    select:Option<super::os::compiler_retry::service::frame_port::tcp::outbound::SelectStream<'_>>)
    ->Result<DevelopmentRunReport,DevelopmentRunError> {
    execute_prepared_run_gated(fabric,placement,prepared,config,input,callable_entry,bounded,stream,select,None,None,None)
}

/// The stored-image caller supplies current execution admission. No developer
/// token is manufactured. Only the trusted supervisor executes before the gate;
/// the new child's first instruction is scheduled only after successful commit.
pub(crate) fn run_accounted_stored_application(
    registry:&DevelopmentArtifactRegistry,fabric:&mut Fabric,placement:&mut PhysicalPlacementManager,
    config:DevelopmentRunConfig,admit:&mut dyn FnMut()->bool,
)->Result<DevelopmentRunReport,DevelopmentRunError> {
    let prepared=prepare_run_geometry(registry,fabric,placement,"rebuilt-application",config)?;
    execute_prepared_run_gated(fabric,placement,prepared,config,None,true,true,None,None,Some(admit),None,None)
}
/// RR110 bootstrap pump: current boot admission precedes the first child
/// instruction, then the ordinary typed socket/NIC adapter runs that child.
pub(crate) fn run_accounted_stored_application_with_select(
    registry:&DevelopmentArtifactRegistry,fabric:&mut Fabric,placement:&mut PhysicalPlacementManager,
    config:DevelopmentRunConfig,select:super::os::compiler_retry::service::frame_port::tcp::outbound::SelectStream<'_>,
    admit:&mut dyn FnMut()->bool,
)->Result<DevelopmentRunReport,DevelopmentRunError> {
    let prepared=prepare_run_geometry(registry,fabric,placement,"rebuilt-application",config)?;
    execute_prepared_run_gated(fabric,placement,prepared,config,None,true,true,None,Some(select),Some(admit),None,None)
}
fn execute_prepared_run_gated(fabric:&mut Fabric,placement:&mut PhysicalPlacementManager,
    prepared:PreparedRun,config:DevelopmentRunConfig,input:Option<&[u8]>,callable_entry:bool,
    bounded:bool,stream:Option<OrderedStream<'_>>,
    mut select:Option<super::os::compiler_retry::service::frame_port::tcp::outbound::SelectStream<'_>>,
    mut admit:Option<&mut dyn FnMut()->bool>,
    mut files:Option<FilesystemBinding>, environment:Option<&[u8]>)
    ->Result<DevelopmentRunReport,DevelopmentRunError> {
    let gated=admit.is_some();
    let outbound=select.is_some();
    if outbound && (!bounded || !callable_entry || input.is_some() || stream.is_some()) {
        return Err(DevelopmentRunError::SocketProvisionRejected);
    }
    let PreparedRun {
        arguments,
        screen,
        clock,
        #[cfg(feature = "qemu-kernel")]
        dispatch,
        artifact,
        supervisor_obj,
        control_obj,
        boot_info,
        child_layout,
        supervisor_layout,
        artifact_parent_vaddr,
        kernel_phys_base,
    } = prepared;

    #[cfg(test)]
    let mut debug = match super::execution_debug::ExecutionDebug::new("application") {
        Ok(debug) => debug,
        Err(error) => {
            teardown_sealed_transient(fabric, placement, control_obj);
            teardown_sealed_transient(fabric, placement, supervisor_obj);
            return Err(DevelopmentRunError::ExecutionDiagnostic(error));
        }
    };
    // Keep timeout errors on the ordinary failure/teardown path. In particular,
    // never return with the caller's Fabric still replaced by the placeholder.
    #[cfg(test)]
    let mut debug_error = None;

    // Kernel owns Fabric while guest code executes.  A tiny placeholder keeps
    // the caller's borrow valid; `Kernel::into_fabric` restores the same machine
    // state after transient supervisor teardown.
    let owned_fabric = std::mem::replace(fabric, Fabric::new(0));
    let mut kernel = Kernel::new(owned_fabric);
    kernel.next_phys = kernel_phys_base;
    #[cfg(feature = "qemu-kernel")]
    { kernel.dispatch = dispatch; }

    let entry_selection = if callable_entry {
        kernel.select_callable_application_entry(artifact.key.object,artifact.key.generation,
            artifact.code_size,artifact.logical_size,artifact.entry)
    } else if artifact.entry != 0 {
        kernel.select_direct_application_entry(artifact.key.object,artifact.key.generation,
            artifact.code_size,artifact.logical_size,artifact.lit_start,artifact.entry)
    } else { Ok(()) };
    if (callable_entry && artifact.code_size.checked_add(7).map(|n|n & !7)!=Some(artifact.lit_start)) || entry_selection.is_err() {
        teardown_sealed_transient(&mut kernel.fabric,placement,control_obj);
        teardown_sealed_transient(&mut kernel.fabric,placement,supervisor_obj);
        *fabric=kernel.into_fabric();
        return Err(DevelopmentRunError::InvalidArtifactGeometry);
    }

    if let Err(err) = kernel.boot(&boot_info) {
        teardown_sealed_transient(&mut kernel.fabric, placement, control_obj);
        teardown_sealed_transient(&mut kernel.fabric, placement, supervisor_obj);
        *fabric = kernel.into_fabric();
        return Err(DevelopmentRunError::Boot(err));
    }

    if kernel.fabric.has_private_heap() {
        if kernel.enable_application_heap_service(if outbound {0x1000000}else{0x100000}).is_err() {
            kernel.finish_process(0, ProcessResult::ProtectionFault);
            kernel.reclaim_process(0);
            scrub_kernel_dynamic_region(&mut kernel,kernel_phys_base);
            teardown_sealed_transient(&mut kernel.fabric,placement,control_obj);
            teardown_sealed_transient(&mut kernel.fabric,placement,supervisor_obj);
            *fabric=kernel.into_fabric();
            return Err(DevelopmentRunError::HeapServiceUnavailable);
        }
    }

    if bounded {
        if let Err(error) = kernel.prepare_application_run(config.trace_records) {
            eprintln!("application resource envelope refused: {error}; trace_records={} (ANKA_APPLICATION_RUN_CONFIG)", config.trace_records);
            kernel.finish_process(0, ProcessResult::ProtectionFault);
            kernel.reclaim_process(0);
            scrub_kernel_dynamic_region(&mut kernel,kernel_phys_base);
            teardown_sealed_transient(&mut kernel.fabric,placement,control_obj);
            teardown_sealed_transient(&mut kernel.fabric,placement,supervisor_obj);
            *fabric=kernel.into_fabric();
            return Err(DevelopmentRunError::ResourceEnvelope);
        }
    }
    let mut input_rounds=0usize;
    let mut bridge=stream.map(socket_stream::Bridge::new);
    if input.is_some() || bridge.is_some() || outbound || gated || files.is_some() || environment.is_some() || clock.is_some() || screen.is_some() || arguments.is_some() {
        // One-instruction rounds until ordinary SYS_SPAWN publishes the child.
        // The scheduler captures its process range before running the parent;
        // a newly created child cannot execute in its birth round.
        let parent = super::state::ProcessKey { slot: 0, generation: kernel.processes[0].generation };
        let mut target = None;
        for _ in 0..config.max_rounds {
            if let Some((slot, proc)) = kernel.processes.iter().enumerate().find(|(_, p)|
                p.parent == Some(parent) && p.state == super::os::ProcessState::Running
                && p.core.address_map.resolve(child_layout.code_vaddr)
                    == Some((artifact.key.object, 0))) {
                target = Some(super::state::ProcessKey { slot, generation: proc.generation });
                break;
            }
            if kernel.processes[0].exited() { break; }
            kernel.run(1, 1);
            input_rounds+=1;
        }
        let admitted = if gated {
            // Child construction, pointer-program validation and ordinary spawn
            // have completed. No child instruction has run or handle escaped.
            // Panic destroys/scrubs this private realm before outer quota refund.
            let decision=std::panic::catch_unwind(std::panic::AssertUnwindSafe(||
                target.is_some() && admit.as_mut().unwrap()()));
            match decision {Ok(ok)=>ok,Err(payload)=>{
                kernel.fabric.scrub_retired_private_memory();
                super::os::typed_socket::select::download::scrub(&mut kernel.byte_output);
                std::panic::resume_unwind(payload)
            }}
        } else { true };
        let attached = if !admitted { false } else if outbound {
            let run=std::panic::catch_unwind(std::panic::AssertUnwindSafe(||target.is_some_and(|key|select.take().unwrap().run(&mut kernel,key,
                config.quantum.saturating_mul(config.max_rounds).saturating_sub(input_rounds).min(config.socket_dispatch_limit))
                .map_err(|e|eprintln!("guest Select: {e}")).is_ok())));
            match run {Ok(attached)=>attached,Err(payload)=>{
                // The Select stack has unwound: no driver/DMA borrower remains.
                // Scrub the privately owned child realm and partial output
                // before propagating a provider panic to the charged runner.
                kernel.fabric.scrub_retired_private_memory();
                super::os::typed_socket::select::download::scrub(&mut kernel.byte_output);
                std::panic::resume_unwind(payload)
            }}
        } else if let Some(bytes) = environment {
            target.is_some_and(|key| {
                let ready = input.is_none_or(|data| kernel.provision_process_input(key, data).is_ok())
                    && kernel.bind_environment(key, bytes).is_ok();
                if !ready { kernel.finish_process(key.slot, ProcessResult::ProtectionFault); }
                ready
            })
        } else if files.is_some() {target.is_some_and(|key|match files.take().unwrap(){FilesystemBinding::File(b)=>kernel.bind_guest_files(key,b).is_ok(),FilesystemBinding::Directory(b)=>kernel.bind_guest_directories(key,b).is_ok()})
        } else if gated { true } else {target.is_some_and(|key|match (&mut bridge,input) {
            (Some(b),None)=>b.attach(&mut kernel,key).is_ok(),
            (None,Some(bytes))=>kernel.provision_process_input(key,bytes).is_ok(),
            (None,None) if clock.is_some() || screen.is_some() || arguments.is_some()=>true,
            _=>false,
        })};
        // Clock authority is independent of input and filesystem custody.
        let attached = attached && clock.is_none_or(|grant| target.is_some_and(|key| {
            let ready = kernel.bind_clock(key, grant).is_ok();
            if !ready { kernel.finish_process(key.slot, ProcessResult::ProtectionFault); }
            ready
        }));
        let attached = attached && screen.is_none_or(|grant| target.is_some_and(|key| {
            let ready = kernel.bind_screen(key, grant).is_ok();
            if !ready { kernel.finish_process(key.slot, ProcessResult::ProtectionFault); }
            ready
        }));
        let arguments_failed = attached && arguments.is_some_and(|grant| {
            !target.is_some_and(|key| {
                let ready = kernel.bind_arguments(key, grant).is_ok();
                if !ready { kernel.finish_process(key.slot, ProcessResult::ProtectionFault); }
                ready
            })
        });
        if !attached || arguments_failed {
            kernel.finish_process(0, ProcessResult::ProtectionFault);
            kernel.reclaim_process(0);
            scrub_kernel_dynamic_region(&mut kernel, kernel_phys_base);
            teardown_sealed_transient(&mut kernel.fabric, placement, control_obj);
            teardown_sealed_transient(&mut kernel.fabric, placement, supervisor_obj);
            *fabric = kernel.into_fabric();
            return Err(if arguments_failed {DevelopmentRunError::ArgumentProvisionRejected}
                else if gated {DevelopmentRunError::StoredAdmissionRejected}
                else if bridge.is_some() || outbound {DevelopmentRunError::SocketProvisionRejected}
                else if environment.is_some() {DevelopmentRunError::EnvironmentProvisionRejected}
                else{DevelopmentRunError::InputProvisionRejected});
        }
    }

    if bounded && !outbound {
        // Preserve a finite aggregate dispatch ceiling. Every scheduler round
        // includes ordinary wake/wait/cleanup; no device can outlive the realm.
        let rounds=config.dispatch_budget()
            .map_err(DevelopmentRunError::InvalidRunConfiguration)?;
        // Network waits have a separate operator-selected finite ceiling.
        let rounds=if bridge.is_some(){rounds.min(config.socket_dispatch_limit)}else{rounds};
        for _round in input_rounds..rounds {
            if kernel.processes[0].exited() {break;}
            kernel.run(1,1);
            #[cfg(test)]
            if _round % 1024 == 0 {
                if let Err(error) = debug.check(&kernel, _round + 1, ||
                    format!("quantum=1 round_limit={rounds}")) {
                    debug_error = Some(error);
                    break;
                }
            }
            if let Some(b)=bridge.as_mut() {
                if b.after_round(&mut kernel).is_err() {
                    kernel.finish_process(0,ProcessResult::ProtectionFault);
                    break;
                }
            }
        }
    } else if !outbound {
        #[cfg(not(test))]
        kernel.run(config.quantum, config.max_rounds);
        #[cfg(test)]
        if debug.enabled() {
            for round in 0..config.max_rounds {
                if kernel.processes.first().is_none_or(|p| p.exited()) { break; }
                kernel.run(config.quantum, 1);
                if let Err(error) = debug.check(&kernel, round + 1, ||
                    format!("quantum={} round_limit={}", config.quantum, config.max_rounds)) {
                    debug_error = Some(error);
                    break;
                }
            }
        } else { kernel.run(config.quantum, config.max_rounds); }
    }

    #[cfg(test)]
    let debug_failed = debug_error.is_some();
    #[cfg(not(test))]
    let debug_failed = false;
    if debug_failed || kernel.processes.is_empty() || !kernel.processes[0].exited() {
        eprintln!("development run did not exit: quantum={}, max_rounds={}, dispatch_limit={}",
            config.quantum,config.max_rounds,config.dispatch_limit);
        if !kernel.processes.is_empty() {
            kernel.finish_process(0, ProcessResult::ProtectionFault);
            kernel.reclaim_process(0);
        }
        scrub_kernel_dynamic_region(&mut kernel, kernel_phys_base);
        teardown_sealed_transient(&mut kernel.fabric, placement, control_obj);
        teardown_sealed_transient(&mut kernel.fabric, placement, supervisor_obj);
        *fabric = kernel.into_fabric();
        #[cfg(test)]
        if let Some(error) = debug_error { return Err(DevelopmentRunError::ExecutionDiagnostic(error)); }
        return Err(DevelopmentRunError::SupervisorDidNotExit);
    }

    let supervisor_result = kernel.processes[0].result.clone()
        .expect("exited supervisor must have ProcessResult");
    if !matches!(supervisor_result, ProcessResult::Exited(_)) {
        kernel.reclaim_process(0);
        scrub_kernel_dynamic_region(&mut kernel, kernel_phys_base);
        teardown_sealed_transient(&mut kernel.fabric, placement, control_obj);
        teardown_sealed_transient(&mut kernel.fabric, placement, supervisor_obj);
        *fabric = kernel.into_fabric();
        return Err(DevelopmentRunError::SupervisorFailed(supervisor_result));
    }

    let wait_tag = kernel.processes[0].core.r[R9 as usize];
    let wait_detail = kernel.processes[0].core.r[R10 as usize];
    let child_result = match wait_tag {
        0 => ProcessResult::Exited(wait_detail),
        1 => ProcessResult::SupervisorFault,
        2 => ProcessResult::ProtectionFault,
        3 => ProcessResult::Forced,
        4 if wait_detail == 0 => ProcessResult::Aborted,
        u64::MAX => {
            kernel.reclaim_process(0);
            scrub_kernel_dynamic_region(&mut kernel, kernel_phys_base);
            teardown_sealed_transient(&mut kernel.fabric, placement, control_obj);
            teardown_sealed_transient(&mut kernel.fabric, placement, supervisor_obj);
            *fabric = kernel.into_fabric();
            return Err(DevelopmentRunError::SpawnRejected);
        }
        other => {
            kernel.reclaim_process(0);
            scrub_kernel_dynamic_region(&mut kernel, kernel_phys_base);
            teardown_sealed_transient(&mut kernel.fabric, placement, control_obj);
            teardown_sealed_transient(&mut kernel.fabric, placement, supervisor_obj);
            *fabric = kernel.into_fabric();
            return Err(DevelopmentRunError::InvalidWaitTag(other));
        }
    };

    let process_slots_observed = kernel.processes.len();
    let byte_output = std::mem::take(&mut kernel.byte_output);

    // SYS_WAIT has already reclaimed the child.  Reclaim init explicitly so no
    // supervisor domain/capability survives the host development command.
    kernel.reclaim_process(0);
    scrub_kernel_dynamic_region(&mut kernel, kernel_phys_base);

    // The transient PM objects are not process-owned resources; remove them
    // after the supervisor domain has disappeared, then return their extents.
    teardown_sealed_transient(&mut kernel.fabric, placement, control_obj);
    teardown_sealed_transient(&mut kernel.fabric, placement, supervisor_obj);

    *fabric = kernel.into_fabric();

    Ok(DevelopmentRunReport {
        artifact: artifact.key,
        child_result,
        byte_output,
        child_layout,
        supervisor_layout,
        artifact_parent_vaddr,
        presented_code_permissions: Permissions::RX,
        presented_literal_permissions: if artifact.lit_start != 0 {
            Some(Permissions::READ)
        } else {
            None
        },
        process_slots_observed,
        stream:bridge.map(|b|b.progress),
    })
}

fn build_spawn_supervisor(control_vaddr: u64) -> Vec<u8> {
    assert!(control_vaddr <= MOVI_MAX,
        "development control mapping must fit MOVI signed-positive range");

    let mut asm = Asm64::new();
    asm.movi(R11, control_vaddr as i32);
    asm.ld(R1, R11, 0);   // parent virtual address naming artifact
    asm.ld(R2, R11, 8);   // code_size
    asm.ld(R3, R11, 16);  // lit_start (0 if none)
    asm.movi(R4, 0);      // no extra child grants
    asm.movi(R5, 0);
    asm.movi(R6, 0);      // no extra child maps
    asm.movi(R7, 0);
    asm.lea(R8, R11, CONTROL_LAYOUT_OFFSET as i32); // explicit VLB SpawnLayout
    asm.movi(R0, SYS_SPAWN as i32);
    asm.trap(0);

    // SYS_SPAWN returns a lifecycle handle.  Waiting on that exact handle is
    // the constructive witness that execution still goes through normal Anka
    // lifecycle authority rather than a host-created child core.
    asm.mov(R9, R0);
    asm.mov(R1, R9);
    asm.movi(R0, SYS_WAIT as i32);
    asm.trap(0);

    // Preserve structured WAIT result for the host-side report, then exit the
    // transient supervisor normally with the child's detail as convenience.
    asm.mov(R9, R0);
    asm.mov(R10, R1);
    asm.mov(R1, R10);
    asm.movi(R0, SYS_EXIT as i32);
    asm.trap(0);
    asm.to_bytes()
}

fn build_control_block(
    artifact_parent_vaddr: u64,
    artifact: &DevelopmentArtifact,
    child_layout: DevelopmentProcessLayout,
) -> [u8; CONTROL_OBJECT_SIZE as usize] {
    let mut bytes = [0u8; CONTROL_OBJECT_SIZE as usize];
    let fields = [
        artifact_parent_vaddr,
        artifact.code_size,
        artifact.lit_start,
        child_layout.code_vaddr,
        child_layout.stack_vaddr,
        child_layout.stack_size,
        child_layout.trap_vaddr,
        0, // SpawnLayout reserved field
    ];
    for (i, value) in fields.iter().enumerate() {
        let start = i * 8;
        bytes[start..start + 8].copy_from_slice(&value.to_le_bytes());
    }
    bytes
}

fn allocate_transient_object(
    fabric: &mut Fabric,
    placement: &mut PhysicalPlacementManager,
    label: &str,
    size: u64,
) -> Result<ObjectId, DevelopmentRunError> {
    let object = fabric.alloc_object(label, size, ObjectKind::Memory);
    let extent = match placement.allocate_and_place_object(fabric, object) {
        Ok(extent) => extent,
        Err(err) => {
            assert!(fabric.rollback_unpublished_object(object),
                "fresh failed development-run object must rollback exactly");
            return Err(DevelopmentRunError::Placement(err));
        }
    };

    let mem_size = u64::try_from(fabric.mem_size())
        .map_err(|_| DevelopmentRunError::PhysicalPoolOutsideFabric)?;
    if extent.end().map(|end| end <= mem_size) != Some(true) {
        rollback_active_transient(fabric, placement, object);
        return Err(DevelopmentRunError::PhysicalPoolOutsideFabric);
    }
    Ok(object)
}

fn rollback_active_transient(
    fabric: &mut Fabric,
    placement: &mut PhysicalPlacementManager,
    object: ObjectId,
) {
    assert!(fabric.rollback_unpublished_object(object),
        "transient Active development object must remain unpublished during rollback");
    placement.release_unplaced(fabric, object)
        .expect("rolled-back transient object must release PM reservation");
}

fn teardown_sealed_transient(
    fabric: &mut Fabric,
    placement: &mut PhysicalPlacementManager,
    object: ObjectId,
) {
    fabric.destroy_object(object);
    placement.release_unplaced(fabric, object)
        .expect("destroyed transient object must release PM reservation");
}

fn scrub_kernel_dynamic_region(kernel: &mut Kernel, base: u64) {
    if kernel.next_phys > base {
        kernel.fabric.zero_physical(base, kernel.next_phys - base);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::anka64::dev_shell::{
        DevelopmentArtifactLoader, DevelopmentMode, DeveloperIngressAuthority,
    };
    use std::fs;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[test]
    fn tc134_run_config_handles_many_traps_without_more_total_dispatch() {
        use crate::anka64::{isa::{Asm64,Cond,R0,R1,R4},os::SYS_YIELD};
        let mut a=Asm64::new();a.movi(R4,15000);
        let again=a.here();a.movi(R0,SYS_YIELD as i32);a.trap(0);
        a.subi(R4,R4,1);a.cmpi(R4,0);
        // Anka branches are relative to this instruction, not the next one.
        // Target the yield; targeting word zero would reset the loop counter.
        a.bcc(Cond::Ne,again-a.here());
        a.movi(R1,42);a.movi(R0,SYS_EXIT as i32);a.trap(0);
        let path=temp_bytecode("string-trap-budget",0);fs::write(&path,a.to_bytes()).unwrap();
        let ingress=DeveloperIngressAuthority::provision();
        let execution=DeveloperExecutionAuthority::provision();
        let selected=DevelopmentRunConfig::parse(include_str!(concat!(env!("CARGO_MANIFEST_DIR"),"/config/application-run.conf"))).unwrap();
        let legacy=DevelopmentRunConfig {quantum:200_000,max_rounds:10_000,..DevelopmentRunConfig::default()};
        assert_eq!(selected.dispatch_budget(),legacy.dispatch_budget());
        for config in [legacy,selected] {
            let mut fabric=Fabric::new(0x400000);
            let mut placement=PhysicalPlacementManager::new(0x10000,0x80000).unwrap();
            let mut loader=DevelopmentArtifactLoader::new(DevelopmentMode::Development);
            loader.import_bytecode_file(Some(&ingress),&mut fabric,&mut placement,"traps",&path).unwrap();
            let result=run_registered_artifact_with_config(loader.registry(),Some(&execution),
                &mut fabric,&mut placement,"traps",config);
            if config==selected {assert_eq!(result.unwrap().child_result,ProcessResult::Exited(42));}
            else {assert_eq!(result,Err(DevelopmentRunError::SupervisorDidNotExit));}
        }
        fs::remove_file(path).unwrap();
    }

    fn temp_bytecode(tag: &str, exit_code: u64) -> std::path::PathBuf {
        let mut asm = crate::anka64::isa::Asm64::new();
        asm.movi(crate::anka64::isa::R1, exit_code as i32);
        asm.movi(crate::anka64::isa::R0, SYS_EXIT as i32);
        asm.trap(0);
        let bytes = asm.to_bytes();

        let nonce = SystemTime::now()
            .duration_since(UNIX_EPOCH).unwrap().as_nanos();
        let path = std::env::temp_dir().join(format!(
            "anka64-p93h3-{tag}-{}-{nonce}.anka", std::process::id()));
        fs::write(&path, bytes).unwrap();
        path
    }

    fn imported_exit_artifact(exit_code: u64) -> (
        DevelopmentArtifactLoader,
        Fabric,
        PhysicalPlacementManager,
        std::path::PathBuf,
    ) {
        let path = temp_bytecode("exit", exit_code);
        let ingress = DeveloperIngressAuthority::provision();
        let mut fabric = Fabric::new(0x400000);
        let mut placement = PhysicalPlacementManager::new(0x10000, 0x80000).unwrap();
        let mut loader = DevelopmentArtifactLoader::new(DevelopmentMode::Development);
        loader.import_bytecode_file(
            Some(&ingress), &mut fabric, &mut placement, "hello", &path,
        ).unwrap();
        (loader, fabric, placement, path)
    }

    #[test]
    fn p108_input_bridge_requires_separate_authority_and_binds_actual_child() {
        let (loader, mut fabric, mut placement, path) = imported_exit_artifact(42);
        let execution = DeveloperExecutionAuthority::provision();
        let input = DeveloperInputAuthority::provision();
        assert_eq!(run_registered_artifact_with_input(loader.registry(), Some(&execution),
            None, &mut fabric, &mut placement, "hello", &[7]),
            Err(DevelopmentRunError::DeveloperInputAuthorityRequired));
        assert_eq!(run_registered_artifact_with_input(loader.registry(), None,
            Some(&input), &mut fabric, &mut placement, "hello", &[7]),
            Err(DevelopmentRunError::DeveloperExecutionAuthorityRequired));
        let report = run_registered_artifact_with_input(loader.registry(), Some(&execution),
            Some(&input), &mut fabric, &mut placement, "hello", &[7]).unwrap();
        assert_eq!(report.child_result, ProcessResult::Exited(42));
        // Each subsequent run is a new machine-owned input binding, not leftovers.
        let report = run_registered_artifact_with_input(loader.registry(), Some(&execution),
            Some(&input), &mut fabric, &mut placement, "hello", &[]).unwrap();
        assert_eq!(report.child_result, ProcessResult::Exited(42));
        fs::remove_file(path).unwrap();
    }

    #[test]
    fn tc145_resource_envelope_failure_reclaims_transient_placement() {
        // A raw realm without the cleanup worker deliberately fails the
        // accounted envelope. Rejection must not leak supervisor/control PM
        // extents or prevent a subsequent authorized ordinary run.
        let (loader,mut fabric,mut placement,path)=imported_exit_artifact(42);
        let execution=DeveloperExecutionAuthority::provision();
        let config=DevelopmentRunConfig::default();
        let before=placement.allocated_count();
        for _ in 0..2 {
            let prepared=prepare_run(loader.registry(),&execution,&mut fabric,&mut placement,"hello",config).unwrap();
            assert_eq!(placement.allocated_count(),before+2);
            assert_eq!(execute_prepared_run(&mut fabric,&mut placement,prepared,config,None,false,true),
                Err(DevelopmentRunError::ResourceEnvelope));
            assert_eq!(placement.allocated_count(),before);
        }
        assert_eq!(run_registered_artifact_with_config(loader.registry(),Some(&execution),
            &mut fabric,&mut placement,"hello",config).unwrap().child_result,ProcessResult::Exited(42));
        assert_eq!(placement.allocated_count(),before);
        fs::remove_file(path).unwrap();
    }

    #[test]
    fn p93h3_ingress_authority_is_not_execution_authority() {
        let (loader, mut fabric, mut placement, path) = imported_exit_artifact(42);
        let objects_before = fabric.objects.len();
        let allocations_before = placement.allocated_count();
        let domains_before = fabric.domains.len();

        assert_eq!(
            run_registered_artifact(
                loader.registry(), None, &mut fabric, &mut placement, "hello",
            ),
            Err(DevelopmentRunError::DeveloperExecutionAuthorityRequired),
        );
        assert_eq!(fabric.objects.len(), objects_before);
        assert_eq!(placement.allocated_count(), allocations_before);
        assert_eq!(fabric.domains.len(), domains_before);
        fs::remove_file(path).unwrap();
    }


    #[test]
    fn p93h3_authority_presentation_prepares_exact_rx_without_executing() {
        let (loader, mut fabric, mut placement, path) = imported_exit_artifact(42);
        let execution = DeveloperExecutionAuthority::provision();
        let artifact = loader.registry().get("hello").unwrap().clone();
        let allocations_before = placement.allocated_count();

        let prepared = prepare_run(
            loader.registry(),
            &execution,
            &mut fabric,
            &mut placement,
            "hello",
            DevelopmentRunConfig::default(),
        ).unwrap();

        assert!(fabric.domains.is_empty(),
            "authority presentation plan must not itself create a runnable domain");
        assert_eq!(prepared.artifact.key, artifact.key);
        assert!(prepared.boot_info.grants.iter().any(|g|
            g.obj == artifact.key.object
                && g.offset == 0
                && g.size == artifact.code_size
                && g.perms == Permissions::RX
        ));
        assert!(!prepared.boot_info.grants.iter().any(|g|
            g.obj == artifact.key.object && g.perms.contains(Permissions::WRITE)
        ));
        assert_eq!(placement.allocated_count(), allocations_before + 2,
            "preparation allocates only transient supervisor/control PM objects");

        teardown_sealed_transient(&mut fabric, &mut placement, prepared.control_obj);
        teardown_sealed_transient(&mut fabric, &mut placement, prepared.supervisor_obj);
        assert_eq!(placement.allocated_count(), allocations_before);
        fs::remove_file(path).unwrap();
    }

    #[test]
    fn p93h3_registered_bytecode_runs_through_vlb_and_sys_spawn() {
        let (loader, mut fabric, mut placement, path) = imported_exit_artifact(42);
        let execution = DeveloperExecutionAuthority::provision();
        let artifact_key = loader.registry().get("hello").unwrap().key;
        let artifact_extent = placement.allocated_extent(artifact_key.object).unwrap();
        let allocations_before = placement.allocated_count();

        let report = run_registered_artifact(
            loader.registry(), Some(&execution), &mut fabric, &mut placement, "hello",
        ).unwrap();

        assert_eq!(report.artifact, artifact_key);
        assert_eq!(report.child_result, ProcessResult::Exited(42));
        assert_eq!(report.presented_code_permissions, Permissions::RX);
        assert_eq!(report.presented_literal_permissions, None);
        assert!(report.process_slots_observed >= 2,
            "ordinary SYS_SPAWN must create a child process slot");
        assert_eq!(report.child_layout.code_vaddr, 0);
        assert!(report.child_layout.stack_vaddr >= PLACEMENT_PAGE_SIZE);
        assert!(fabric.domains.is_empty(),
            "transient supervisor authority must be removed after run");
        assert_eq!(placement.allocated_count(), allocations_before,
            "transient supervisor/control PM extents must be released");
        assert_eq!(placement.allocated_extent(artifact_key.object), Some(artifact_extent));
        assert_eq!(
            loader.registry().resolve_current(&fabric, "hello").unwrap().key,
            artifact_key,
        );
        fs::remove_file(path).unwrap();
    }

    #[test]
    fn p93h3_logical_path_selector_uses_same_exact_artifact() {
        // Raw bytecode has no logical path, so this witness first proves name
        // lookup is not silently treated as an absolute logical path.
        let (loader, mut fabric, mut placement, path) = imported_exit_artifact(7);
        let execution = DeveloperExecutionAuthority::provision();
        assert_eq!(
            run_registered_artifact(
                loader.registry(), Some(&execution), &mut fabric, &mut placement, "/bin/hello",
            ),
            Err(DevelopmentRunError::Artifact(DevelopmentShellError::ArtifactNotFound)),
        );
        fs::remove_file(path).unwrap();
    }

    #[test]
    fn p93h3_stale_artifact_is_rejected_before_authority_presentation() {
        let (loader, mut fabric, mut placement, path) = imported_exit_artifact(42);
        let execution = DeveloperExecutionAuthority::provision();
        let key = loader.registry().get("hello").unwrap().key;
        fabric.revoke(key.object);
        let allocations_before = placement.allocated_count();
        let objects_before = fabric.objects.len();

        assert_eq!(
            run_registered_artifact(
                loader.registry(), Some(&execution), &mut fabric, &mut placement, "hello",
            ),
            Err(DevelopmentRunError::Artifact(
                DevelopmentShellError::StaleArtifactGeneration,
            )),
        );
        assert_eq!(placement.allocated_count(), allocations_before);
        assert_eq!(fabric.objects.len(), objects_before);
        assert!(fabric.domains.is_empty());
        fs::remove_file(path).unwrap();
    }

    #[test]
    fn p93h3_pm_fabric_disagreement_blocks_run_before_spawn() {
        let (loader, mut fabric, mut placement, path) = imported_exit_artifact(42);
        let execution = DeveloperExecutionAuthority::provision();
        let key = loader.registry().get("hello").unwrap().key;
        let old_extent = placement.allocated_extent(key.object).unwrap();
        let moved = old_extent.end().unwrap() + PLACEMENT_PAGE_SIZE;
        assert!(fabric.move_object(key.object, moved));

        assert_eq!(
            run_registered_artifact(
                loader.registry(), Some(&execution), &mut fabric, &mut placement, "hello",
            ),
            Err(DevelopmentRunError::ArtifactPlacementMismatch),
        );
        assert!(fabric.domains.is_empty());
        assert_eq!(placement.allocated_extent(key.object), Some(old_extent));
        fs::remove_file(path).unwrap();
    }
}

#[cfg(feature = "qemu-kernel")]
mod linked_dispatch;
#[cfg(feature = "qemu-kernel")]
pub use linked_dispatch::{run_development_console_clocked_stepped, ConsoleInput, run_development_console_stepped, run_development_modules_stepped};
#[cfg(feature = "qemu-kernel")]
pub(crate) use linked_dispatch::{Resume,run_callable_stepped};
