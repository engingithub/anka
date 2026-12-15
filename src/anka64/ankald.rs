//! Phase 10.4 bootstrap harness for the ordinary userspace `ankald` linker.
//!
//! The linker itself lives in `userspace/system/compiler/ankald.c` and performs
//! all symbol resolution, layout, relocation, and entry selection inside Anka.
//! The generic runner provides transport/publication plumbing:
//!
//! 1. map exact sealed AOM bytes read-only,
//! 2. map a distinct scratch object read/write (never SEAL or EXECUTE),
//! 3. run the linker as an ordinary Anka process,
//! 4. read its non-authoritative result metadata,
//! 5. copy exactly `image_size` bytes into a fresh exact-size object and seal it.
//!
//! The protected wrapper additionally checks the guest result against validated
//! inputs. Host checks never select call targets or entry addresses, apply
//! relocations, merge manifests, or repair output bytes.

use super::fabric::Fabric;
use super::compiler_run_config::CompilerRunConfig;
use super::pointer_frames::{ValidatedPointerModule, ValidatedPointerProgram};
use super::os::{BootError, BootGrant, BootImage, BootInfo, BootMap, Kernel};
use super::placement::{
    PhysicalPlacementManager, PlacementError, VirtualLayoutBuilder,
    PLACEMENT_PAGE_SIZE,
};
use super::state::{DomainId, Generation, ObjectId, ObjectKind, ObjectState, Permissions};

pub const ANKALD_CONTROL_VADDR: u64 = 0x20000;
const ANKALD_VIRTUAL_LIMIT: u64 = 0x80_0000;
const ANKALD_RAM_SIZE: usize = 0x100_0000;
const ANKALD_PM_BASE: u64 = 0x10000;
const ANKALD_PM_SIZE: u64 = 0x700000;
const ANKALD_STACK_SIZE: u64 = 0x4000;
const ANKALD_TRAP_SIZE: u64 = PLACEMENT_PAGE_SIZE;
mod storage;
pub(crate) use storage::linker_storage_charge;
#[cfg(test)]
mod run_config_tests;

const CTRL_MODULE_COUNT: usize = 0;
const CTRL_DESCRIPTOR_VADDR: usize = 8;
const CTRL_OUTPUT_VADDR: usize = 16;
const CTRL_OUTPUT_CAPACITY: usize = 24;
const CTRL_ENTRY_VADDR: usize = 32;
const CTRL_ENTRY_LEN: usize = 40;
const CTRL_STATUS: u64 = 48;
const CTRL_CODE_SIZE: u64 = 56;
const CTRL_LIT_START: u64 = 64;
const CTRL_ENTRY: u64 = 72;
const CTRL_IMAGE_SIZE: u64 = 80;
// Trusted transport policy; no AOM header or guest reply selects this profile.
const CTRL_LINK_PROFILE: usize = 88;
const CTRL_PREFIX_SIZE: usize = 128;

#[derive(Clone, Copy, PartialEq, Eq)]
enum LinkProfile { Application, CompilerAbi2, LargeApplication }
impl LinkProfile {
    fn wire(self) -> u64 { match self { Self::Application => 0, Self::CompilerAbi2 => 2, Self::LargeApplication => 3 } }
    fn module_limit(self) -> u64 {
        match self {
            Self::Application => super::dev_compiler::development_compiler_output_size(),
            Self::CompilerAbi2 => CompilerRunConfig::from_environment().expect("compiler policy").producer_output_bytes as u64,
            Self::LargeApplication => LARGE_APPLICATION_LIMIT,
        }
    }
    fn image_limit(self) -> u64 {
        match self {Self::CompilerAbi2=>self.module_limit(),Self::LargeApplication=>LARGE_APPLICATION_LIMIT,Self::Application=>self.module_limit()}
    }
    fn entry_parameters(self) -> &'static [u64] {
        match self { Self::Application | Self::LargeApplication => &[], Self::CompilerAbi2 => &[2001, 1001] }
    }
}
/// Trusted application admission selected before linking, retained in the
/// publication receipt and checked again before loading. It carries no authority.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ApplicationLinkProfile { Standard, Large }
impl ApplicationLinkProfile {
    fn internal(self) -> LinkProfile {
        match self { Self::Standard => LinkProfile::Application, Self::Large => LinkProfile::LargeApplication }
    }
    pub(crate) fn module_limit(self) -> u64 { self.internal().module_limit() }
    pub(crate) fn wire(self) -> u64 { self.internal().wire() }
}
const MODULE_DESCRIPTOR_SIZE: usize = 16;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct AnkaldLinkedImage {
    pub bytes: Vec<u8>,
    pub code_size: u64,
    pub lit_start: u64,
    pub entry: u64,
    /// Ordinary userspace closure witness: ankald does not spawn linked output.
    pub process_slots_observed: usize,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct LinkedArtifactKey {
    pub object: ObjectId,
    pub generation: Generation,
}

/// Terminal linker execution retained for receipt-bound publication. Moving
/// out its Fabric drops all runnable process state; no caller supplies a
/// completion/drain certificate or manufactures this from arbitrary bytes.
pub(crate) struct AnkaldOutput {
    pub link_profile: u64,
    pub image: AnkaldLinkedImage,
    pub fabric: Fabric,
    pub placement: PhysicalPlacementManager,
    pub context: u64,
    pub process_slot: u64,
    pub process_generation: u64,
    pub domain: DomainId,
    pub linker_key: LinkedArtifactKey,
    pub input_keys: Vec<LinkedArtifactKey>,
    pub scratch_key: LinkedArtifactKey,
    pub control_key: LinkedArtifactKey,
}

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct LinkedArtifact {
    pub key: LinkedArtifactKey,
    pub logical_size: u64,
    pub code_size: u64,
    pub lit_start: u64,
    pub entry: u64,
    pub code_permissions: Permissions,
    pub rodata_permissions: Option<Permissions>,
}

#[derive(Debug, PartialEq, Eq)]
pub enum AnkaldError {
    InvalidRunConfig(String),
    ExecutionBudgetExhausted(String),
    #[cfg(test)]
    ExecutionDiagnostic(String),
    EmptyLinkerImage,
    LinkerImageOverlapsControl,
    EmptyInput,
    EmptyModule(usize),
    EntryNameTooLong,
    SizeOverflow,
    VirtualLayout(PlacementError),
    Placement(PlacementError),
    PhysicalExtentOutsideFabric,
    InitializationRejected,
    Boot(BootError),
    LinkerDidNotExit,
    LinkerRejected(u64),
    InvalidResultGeometry,
    ScratchUnexpectedlySealed,
    LinkedOutputMutatedInput,
    InvalidProtectedLayout,
    InvalidProtectedResult,
    LinkerStateChanged,
}

#[derive(Debug, PartialEq, Eq)]
pub enum AnkaldPublishError {
    EmptyImage,
    Placement(PlacementError),
    PhysicalExtentOutsideFabric,
    InitializationRejected,
}

fn put_u64(bytes: &mut [u8], offset: usize, value: u64) {
    bytes[offset..offset + 8].copy_from_slice(&value.to_le_bytes());
}

fn read_u64_physical(fabric: &Fabric, base: u64, offset: u64) -> u64 {
    let bytes = fabric.read_physical(base + offset, 8);
    u64::from_le_bytes(bytes.try_into().expect("eight-byte ankald control read"))
}

fn scratch_capacity(inputs: &[&[u8]]) -> Result<u64, AnkaldError> {
    // For structurally valid AOM v1, three times the sum of container sizes is
    // a conservative transport capacity without the host interpreting section
    // or symbol semantics.  The linker itself remains the authority for exact
    // layout and returns the exact image_size actually produced.
    let total = inputs.iter().try_fold(0u64, |acc, bytes| {
        let len = u64::try_from(bytes.len()).map_err(|_| AnkaldError::SizeOverflow)?;
        acc.checked_add(len).ok_or(AnkaldError::SizeOverflow)
    })?;
    total.checked_mul(3).ok_or(AnkaldError::SizeOverflow)
}

fn allocate_placed(
    fabric: &mut Fabric,
    placement: &mut PhysicalPlacementManager,
    label: &str,
    size: u64,
) -> Result<ObjectId, AnkaldError> {
    let object = fabric.alloc_object(label, size, ObjectKind::Memory);
    match placement.allocate_and_place_object(fabric, object) {
        Ok(_) => Ok(object),
        Err(err) => {
            assert!(fabric.rollback_unpublished_object(object),
                "fresh failed ankald transport object must rollback exactly");
            Err(AnkaldError::Placement(err))
        }
    }
}

fn initialize_exact(
    fabric: &mut Fabric,
    object: ObjectId,
    bytes: &[u8],
) -> Result<(), AnkaldError> {
    if !fabric.zero_object_extent(object) {
        return Err(AnkaldError::InitializationRejected);
    }
    if !bytes.is_empty() && !fabric.initialize_object(object, 0, bytes) {
        return Err(AnkaldError::InitializationRejected);
    }
    Ok(())
}

/// Run the real userspace linker against an explicit ordered AOM byte sequence.
///
/// `linker_image` is the direct executable bootstrap image produced by
/// extended CC_B from `userspace/system/compiler/ankald.c`.
pub fn run_ankald(
    linker_image: &[u8],
    inputs: &[&[u8]],
    entry_name: &str,
) -> Result<AnkaldLinkedImage, AnkaldError> {
    run_ankald_process(linker_image, inputs, entry_name, false, LinkProfile::Application).map(|output| output.image)
}

fn run_ankald_process(linker_image: &[u8], inputs: &[&[u8]], entry_name: &str, application_heap: bool, profile: LinkProfile)
    -> Result<AnkaldOutput, AnkaldError> {
    run_ankald_process_profile(linker_image,inputs,entry_name,application_heap,profile,false)
}

fn run_ankald_process_profile(linker_image:&[u8], inputs:&[&[u8]], entry_name:&str,
    application_heap:bool, profile:LinkProfile, bounded:bool)->Result<AnkaldOutput,AnkaldError> {
    let config = CompilerRunConfig::from_environment().map_err(AnkaldError::InvalidRunConfig)?;
    run_ankald_process_with_config(linker_image, inputs, entry_name, application_heap, profile, bounded, config)
}

fn run_ankald_process_with_config(linker_image:&[u8], inputs:&[&[u8]], entry_name:&str,
    application_heap:bool, profile:LinkProfile, bounded:bool, config:CompilerRunConfig)->Result<AnkaldOutput,AnkaldError> {
    let mut work = config.link();
    #[cfg(test)]
    let mut debug = super::execution_debug::ExecutionDebug::new("link")
        .map_err(AnkaldError::ExecutionDiagnostic)?;
    #[cfg(test)]
    if debug.enabled() { eprintln!("[DEBUG guest] phase=link {} modules={} input_bytes={:?}",
        work.detail("link"), inputs.len(), inputs.iter().map(|m| m.len()).collect::<Vec<_>>()); }
    if bounded && (application_heap || inputs.len()>4096) {
        return Err(AnkaldError::InitializationRejected);
    }
    if linker_image.is_empty() {
        return Err(AnkaldError::EmptyLinkerImage);
    }
    if linker_image.len() as u64 > ANKALD_CONTROL_VADDR {
        return Err(AnkaldError::LinkerImageOverlapsControl);
    }
    if inputs.is_empty() {
        return Err(AnkaldError::EmptyInput);
    }
    for (index, bytes) in inputs.iter().enumerate() {
        if bytes.is_empty() {
            return Err(AnkaldError::EmptyModule(index));
        }
    }
    if entry_name.is_empty() || entry_name.len() > 63 {
        return Err(AnkaldError::EntryNameTooLong);
    }

    let descriptor_bytes = inputs.len()
        .checked_mul(MODULE_DESCRIPTOR_SIZE)
        .ok_or(AnkaldError::SizeOverflow)?;
    let entry_offset = CTRL_PREFIX_SIZE
        .checked_add(descriptor_bytes)
        .ok_or(AnkaldError::SizeOverflow)?;
    let control_len = entry_offset
        .checked_add(entry_name.len())
        .ok_or(AnkaldError::SizeOverflow)?;
    // The guest implements byte reads by loading the containing 64-bit word
    // (`rb()` in ankald.c).  Preserve the exact semantic entry length in the
    // control fields, but give the transport object/grant/map enough zeroed
    // tail bytes for the final word read to remain inside one object.
    let control_backing_len = control_len
        .checked_add(7)
        .ok_or(AnkaldError::SizeOverflow)?
        & !7usize;
    let control_size = u64::try_from(control_backing_len)
        .map_err(|_| AnkaldError::SizeOverflow)?;
    let scratch_size = scratch_capacity(inputs)?;
    if scratch_size == 0 {
        return Err(AnkaldError::SizeOverflow);
    }

    let mut vlb = VirtualLayoutBuilder::after_image(
        ANKALD_CONTROL_VADDR,
        control_size,
        ANKALD_VIRTUAL_LIMIT,
    ).map_err(AnkaldError::VirtualLayout)?;
    let mut input_maps = Vec::with_capacity(inputs.len());
    for bytes in inputs {
        input_maps.push(vlb.reserve(bytes.len() as u64)
            .map_err(AnkaldError::VirtualLayout)?);
    }
    let scratch_map = vlb.reserve(scratch_size).map_err(AnkaldError::VirtualLayout)?;
    let stack_map = vlb.reserve(ANKALD_STACK_SIZE).map_err(AnkaldError::VirtualLayout)?;
    let trap_map = vlb.reserve(ANKALD_TRAP_SIZE).map_err(AnkaldError::VirtualLayout)?;

    // The protected publication retains this Fabric for later application
    // execution. Reserve its private heap at construction, outside the link
    // placement pool; code/dependency identity is never replaced to add a heap.
    let mut fabric = if bounded {
        Fabric::with_preprocessor_storage(ANKALD_RAM_SIZE)
            .map_err(|_|AnkaldError::InitializationRejected)?
    } else if application_heap {
        Fabric::with_application_heap(ANKALD_RAM_SIZE).map_err(|_| AnkaldError::InitializationRejected)?
    } else { Fabric::new(ANKALD_RAM_SIZE) };
    let mut placement = PhysicalPlacementManager::new(ANKALD_PM_BASE, ANKALD_PM_SIZE)
        .map_err(AnkaldError::Placement)?;

    let linker_obj = allocate_placed(&mut fabric, &mut placement, "ankald-code", linker_image.len() as u64)?;
    let control_obj = allocate_placed(&mut fabric, &mut placement, "ankald-control", control_size)?;
    let scratch_obj = allocate_placed(&mut fabric, &mut placement, "ankald-scratch", scratch_size)?;
    let mut input_objects = Vec::with_capacity(inputs.len());
    for (index, bytes) in inputs.iter().enumerate() {
        input_objects.push(allocate_placed(
            &mut fabric,
            &mut placement,
            &format!("ankald-input-{index}"),
            bytes.len() as u64,
        )?);
    }

    let pool_end = placement.pool().end().ok_or(AnkaldError::PhysicalExtentOutsideFabric)?;
    let mem_size = u64::try_from(fabric.mem_size()).map_err(|_| AnkaldError::SizeOverflow)?;
    if pool_end > mem_size {
        return Err(AnkaldError::PhysicalExtentOutsideFabric);
    }
    for object in std::iter::once(linker_obj)
        .chain(std::iter::once(control_obj))
        .chain(std::iter::once(scratch_obj))
        .chain(input_objects.iter().copied())
    {
        let extent = placement.allocated_extent(object)
            .ok_or(AnkaldError::PhysicalExtentOutsideFabric)?;
        if extent.end().map(|end| end <= mem_size) != Some(true) {
            return Err(AnkaldError::PhysicalExtentOutsideFabric);
        }
    }

    initialize_exact(&mut fabric, linker_obj, linker_image)?;
    assert!(fabric.seal_object(linker_obj), "ankald executable must seal exactly once");
    initialize_exact(&mut fabric, scratch_obj, &[])?;
    for (object, bytes) in input_objects.iter().copied().zip(inputs.iter().copied()) {
        initialize_exact(&mut fabric, object, bytes)?;
        assert!(fabric.seal_object(object), "AOM input transport object must seal exactly once");
    }

    let mut control = vec![0u8; control_backing_len];
    put_u64(&mut control, CTRL_MODULE_COUNT, inputs.len() as u64);
    put_u64(&mut control, CTRL_DESCRIPTOR_VADDR,
        ANKALD_CONTROL_VADDR + CTRL_PREFIX_SIZE as u64);
    put_u64(&mut control, CTRL_OUTPUT_VADDR, scratch_map.base);
    put_u64(&mut control, CTRL_OUTPUT_CAPACITY, scratch_size);
    put_u64(&mut control, CTRL_ENTRY_VADDR,
        ANKALD_CONTROL_VADDR + entry_offset as u64);
    put_u64(&mut control, CTRL_ENTRY_LEN, entry_name.len() as u64);
    put_u64(&mut control, CTRL_STATUS as usize, u64::MAX);
    put_u64(&mut control, CTRL_LINK_PROFILE, profile.wire());
    put_u64(&mut control,96,profile.module_limit());
    put_u64(&mut control,104,profile.image_limit());
    put_u64(&mut control,112,137);
    put_u64(&mut control,120,config.control_work as u64);
    for (index, (map, bytes)) in input_maps.iter().zip(inputs.iter()).enumerate() {
        let base = CTRL_PREFIX_SIZE + index * MODULE_DESCRIPTOR_SIZE;
        put_u64(&mut control, base, map.base);
        put_u64(&mut control, base + 8, bytes.len() as u64);
    }
    control[entry_offset..entry_offset + entry_name.len()].copy_from_slice(entry_name.as_bytes());
    initialize_exact(&mut fabric, control_obj, &control)?;
    let key = |object| LinkedArtifactKey { object, generation: fabric.objects[&object].generation };
    let linker_key = key(linker_obj);
    let scratch_key = key(scratch_obj);
    let control_key = key(control_obj);
    let input_keys: Vec<_> = input_objects.iter().copied().map(key).collect();

    let control_phys = placement.allocated_extent(control_obj)
        .expect("placed ankald control remains PM-owned").base;
    let scratch_phys = placement.allocated_extent(scratch_obj)
        .expect("placed ankald scratch remains PM-owned").base;
    let input_phys: Vec<u64> = input_objects.iter().map(|object| {
        placement.allocated_extent(*object)
            .expect("placed ankald input remains PM-owned").base
    }).collect();

    let mut grants = vec![
        BootGrant {
            obj: control_obj,
            offset: 0,
            size: control_size,
            perms: Permissions::RW,
        },
        BootGrant {
            obj: scratch_obj,
            offset: 0,
            size: scratch_size,
            perms: Permissions::RW,
        },
    ];
    let mut maps = vec![
        BootMap {
            vaddr: ANKALD_CONTROL_VADDR,
            size: control_size,
            obj: control_obj,
            obj_offset: 0,
        },
        BootMap {
            vaddr: scratch_map.base,
            size: scratch_size,
            obj: scratch_obj,
            obj_offset: 0,
        },
    ];
    for ((object, map), bytes) in input_objects.iter().zip(input_maps.iter()).zip(inputs.iter()) {
        grants.push(BootGrant {
            obj: *object,
            offset: 0,
            size: bytes.len() as u64,
            perms: Permissions::READ,
        });
        maps.push(BootMap {
            vaddr: map.base,
            size: bytes.len() as u64,
            obj: *object,
            obj_offset: 0,
        });
    }

    let info = BootInfo {
        image: BootImage {
            obj: linker_obj,
            code_offset: 0,
            code_size: linker_image.len() as u64,
            entry: 0,
            lit_start: 0,
        },
        grants,
        maps,
        code_vaddr: 0,
        stack_vaddr: stack_map.base,
        stack_size: stack_map.size,
        trap_vaddr: trap_map.base,
    };

    let hwm = fabric.physical_high_watermark()
        .ok_or(AnkaldError::PhysicalExtentOutsideFabric)?;
    let kernel_base = pool_end.max(hwm);
    let dynamic = stack_map.size.checked_add(trap_map.size)
        .ok_or(AnkaldError::SizeOverflow)?;
    if kernel_base.checked_add(dynamic).filter(|end| *end <= mem_size).is_none() {
        return Err(AnkaldError::PhysicalExtentOutsideFabric);
    }

    let mut kernel = Kernel::new(fabric);
    kernel.next_phys = kernel_base;
    kernel.boot(&info).map_err(AnkaldError::Boot)?;
    let init = &kernel.processes[0];
    let owner = (init.pid, init.generation, init.core.context_identity(), init.core.domain);
    if bounded {
        kernel.prepare_preprocessor_transport().map_err(|_|AnkaldError::LinkerStateChanged)?;
    }
    while let Some(quantum) = work.take() {
        if bounded {
            // Same selected total work as the ordinary path; splitting a round
            // never grants a fresh budget. Exit-only scalar transport prevents
            // guest syscalls from growing process/object/output tables.
            let mut remaining=quantum;
            while remaining>0 && !kernel.processes[0].exited() {
                let slice=remaining.min(super::os::preprocessor_transport::PREPROCESS_SLICE);
                kernel.run_preprocessor_slice(slice).map_err(|_|AnkaldError::LinkerStateChanged)?;
                remaining-=slice;
            }
        } else {kernel.run(quantum,1);}
        #[cfg(test)]
        debug.check(&kernel, work.rounds(), || format!("{} modules={} entry={entry_name}",
            work.detail("link"), inputs.len())).map_err(AnkaldError::ExecutionDiagnostic)?;
        if !kernel.fabric.compiler_trace_safe(scratch_obj) {
            return Err(AnkaldError::LinkerStateChanged);
        }
        if kernel.processes.first().is_some_and(|p| p.exited()) {break;}
        assert!(kernel.fabric.discard_completed_compiler_trace());
    }

    let init = kernel.processes.get(0).ok_or(AnkaldError::LinkerDidNotExit)?;
    if !init.exited() {
        return Err(AnkaldError::ExecutionBudgetExhausted(format!("{} last_pc={:#x}",
            work.detail("link"), init.core.pc)));
    }
    #[cfg(test)]
    if debug.enabled() {
        eprintln!("[DEBUG guest] phase=link terminal {} modules={} entry={entry_name} exit={}",
            work.detail("link"), inputs.len(), init.exit_code);
    }
    if kernel.processes.len() != 1 || owner.2 == 0
        || owner != (init.pid, init.generation, init.core.context_identity(), init.core.domain)
        || !init.async_requests.is_empty() || init.io_wait.is_some()
        || !kernel.fabric.compiler_trace_safe(scratch_obj)
        || kernel.fabric.objects.get(&linker_obj).is_none_or(|o|
            o.state != ObjectState::Sealed || o.generation != linker_key.generation)
        || kernel.fabric.objects.get(&control_obj).is_none_or(|o|
            o.state != ObjectState::Active || o.generation != control_key.generation)
        || kernel.fabric.read_physical(control_phys, 48) != &control[..48]
        || kernel.fabric.read_physical(control_phys + 88, control_size - 88) != &control[88..] {
        return Err(AnkaldError::LinkerStateChanged);
    }
    let status = read_u64_physical(&kernel.fabric, control_phys, CTRL_STATUS);
    if init.exit_code != 0 || status != 0 {
        return Err(AnkaldError::LinkerRejected(if status != 0 { status } else { init.exit_code }));
    }

    let scratch_state = kernel.fabric.objects.get(&scratch_obj)
        .ok_or(AnkaldError::InvalidResultGeometry)?;
    if scratch_state.state != ObjectState::Active || scratch_state.generation != scratch_key.generation {
        return Err(AnkaldError::ScratchUnexpectedlySealed);
    }

    // Read-only AOM grants must have kept every exact input byte unchanged.
    for ((phys, original), key) in input_phys.iter().zip(inputs.iter()).zip(&input_keys) {
        let now = kernel.fabric.read_physical(*phys, original.len() as u64);
        if now != *original {
            return Err(AnkaldError::LinkedOutputMutatedInput);
        }
        if kernel.fabric.objects.get(&key.object).is_none_or(|o|
            o.state != ObjectState::Sealed || o.generation != key.generation) {
            return Err(AnkaldError::LinkedOutputMutatedInput);
        }
    }

    let code_size = read_u64_physical(&kernel.fabric, control_phys, CTRL_CODE_SIZE);
    let lit_start = read_u64_physical(&kernel.fabric, control_phys, CTRL_LIT_START);
    let entry = read_u64_physical(&kernel.fabric, control_phys, CTRL_ENTRY);
    let image_size = read_u64_physical(&kernel.fabric, control_phys, CTRL_IMAGE_SIZE);
    if code_size == 0 || code_size > image_size || image_size > scratch_size
        || entry >= code_size || entry & 7 != 0
        || (lit_start == 0 && image_size != code_size)
        || (lit_start != 0 && (lit_start < code_size || lit_start >= image_size))
    {
        return Err(AnkaldError::InvalidResultGeometry);
    }

    if bounded && image_size>profile.image_limit() {return Err(AnkaldError::InvalidResultGeometry);}
    let image_len = usize::try_from(image_size).map_err(|_| AnkaldError::SizeOverflow)?;
    let bytes = if bounded {
        let mut bytes=Vec::new();
        bytes.try_reserve_exact(image_len).map_err(|_|AnkaldError::InitializationRejected)?;
        if bytes.capacity()>image_len {return Err(AnkaldError::InitializationRejected);}
        bytes.extend_from_slice(kernel.fabric.read_physical(scratch_phys,image_size));
        bytes
    } else {kernel.fabric.read_physical(scratch_phys,image_size).to_vec()};
    let image = AnkaldLinkedImage {
        bytes,
        code_size,
        lit_start,
        entry,
        process_slots_observed: kernel.processes.len(),
    };
    Ok(AnkaldOutput { link_profile: profile.wire(), image, fabric: kernel.fabric, placement, context: owner.2,
        process_slot: 0, process_generation: u64::from(owner.1) + 1, domain: owner.3,
        linker_key, input_keys, scratch_key, control_key })
}

pub(crate) const LARGE_APPLICATION_LIMIT: u64 = 2 * 1024 * 1024;

fn protected_geometry(inputs: &[ValidatedPointerModule], profile: LinkProfile) -> Result<(u64, u64, usize), AnkaldError> {
    if inputs.is_empty() { return Err(AnkaldError::EmptyInput); }
    if profile == LinkProfile::CompilerAbi2 && inputs.len() != 1 {
        return Err(AnkaldError::InvalidProtectedLayout);
    }
    let modules: Vec<_>=inputs.iter().map(|m|m.module()).collect();
    super::compiler_adapter::interfaces::validate_link_modules(&modules)
        .map_err(|_|AnkaldError::InvalidProtectedLayout)?;
    let mut code = 0u64;
    let literal_count:usize=inputs.iter().map(|i|i.literals().len()).sum();
    if literal_count>4096 {return Err(AnkaldError::InvalidProtectedLayout);}
    let mut metadata = 32u64 + u64::from(literal_count!=0)*8;
    let mut frames = 0usize;
    for input in inputs {
        let module = input.module();
        // Recheck here: a tool-validated module cannot widen application admission.
        if input.bytes().len() as u64 > profile.module_limit()
            || code % module.header.code_align != 0 {
            return Err(AnkaldError::InvalidProtectedLayout);
        }
        code = code.checked_add(module.code.len() as u64).ok_or(AnkaldError::InvalidProtectedLayout)?;
        metadata = metadata.checked_add(module.rodata.len() as u64 - 32 - u64::from(!input.literals().is_empty())*8)
            .ok_or(AnkaldError::InvalidProtectedLayout)?;
        frames = frames.checked_add(input.frames().len()).ok_or(AnkaldError::InvalidProtectedLayout)?;
        if frames > 4096 || code.checked_add(metadata).is_none_or(|n| n > profile.image_limit()) {
            return Err(AnkaldError::InvalidProtectedLayout);
        }
    }
    Ok((code, metadata, frames))
}

/// Guest-produced bytes are checked, never repaired. For an imported CALL the
/// checker decodes the guest's chosen address and checks the export AT that
/// address. It does not search by import name, select a target, or emit a CALL.
pub(crate) fn validate_protected_link_result(inputs: &[ValidatedPointerModule],
    image: &AnkaldLinkedImage) -> Result<(), AnkaldError> {
    validate_protected_link_profile(inputs, image, LinkProfile::Application)
}

fn validate_protected_link_profile(inputs: &[ValidatedPointerModule],
    image: &AnkaldLinkedImage, profile: LinkProfile) -> Result<(), AnkaldError> {
    use std::collections::{BTreeMap, BTreeSet};
    use super::desc::Sem;
    use super::isa::decode;

    let (code_size, metadata_size, frame_count) = protected_geometry(inputs, profile)?;
    let reject = || AnkaldError::InvalidProtectedResult;
    if image.code_size != code_size || image.lit_start != code_size || image.entry >= code_size || image.entry % 8 != 0
        || (profile == LinkProfile::CompilerAbi2 && image.entry != 0)
        || image.bytes.len() as u64 != code_size + metadata_size || image.process_slots_observed != 1 {
        return Err(reject());
    }
    let (code, metadata) = image.bytes.split_at(code_size as usize);
    let program = ValidatedPointerProgram::from_image(code, metadata)
        .map_err(|_| reject())?.ok_or_else(reject)?;
    if program.frames.len() != frame_count
        || program.literals.len()!=inputs.iter().map(|i|i.literals().len()).sum::<usize>() { return Err(reject()); }

    let mut exports_at = BTreeMap::new();
    let mut names = BTreeSet::new();
    let mut base = 0;
    for input in inputs {
        for symbol in input.module().symbols.iter().filter(|s| s.is_export()) {
            if !names.insert(symbol.name.as_str()) || exports_at.insert(base + symbol.value, symbol).is_some() {
                return Err(reject());
            }
        }
        base += input.module().code.len() as u64;
    }
    let entry = exports_at.get(&image.entry).ok_or_else(reject)?;
    if entry.name != "main" || entry.return_type != 1 || entry.parameter_types != profile.entry_parameters() {
        return Err(reject());
    }

    let mut base = 0u64;
    let mut prefix = 0usize;
    let mut literal_prefix=0usize;
    for input in inputs {
        let module = input.module();
        for (index, before) in input.frames().iter().enumerate() {
            let after = &program.frames[prefix + index];
            if after.entry != base + before.entry || after.end != base + before.end
                || after.size != before.size || after.locals != before.locals
                || after.exits.len() != before.exits.len()
                || after.exits.iter().zip(&before.exits).any(|(a, b)| *a != base + *b) {
                return Err(reject());
            }
        }
        for (index,before) in input.literals().iter().enumerate() {
            let after=&program.literals[literal_prefix+index];
            if after.site!=base+before.site || after.bytes!=before.bytes {return Err(reject());}
        }
        literal_prefix+=input.literals().len();
        let relocations: BTreeMap<_, _> = module.relocations.iter().map(|r| (r.offset, r)).collect();
        for (index, original) in module.code.chunks_exact(8).enumerate() {
            let offset = index as u64 * 8;
            let pc = base + offset;
            let before = u64::from_le_bytes(original.try_into().unwrap());
            let after = u64::from_le_bytes(code[pc as usize..pc as usize+8].try_into().unwrap());
            if decode(before as u32).desc.semantics == Sem::PointerFrame {
                let mapped = (before & 0x3ffffff) + prefix as u64;
                if after != ((before & !0x3ffffff) | mapped) { return Err(reject()); }
            } else if let Some(relocation) = relocations.get(&offset) {
                if after >> 32 != before >> 32 || after as u32 & !0x3fffff != 50 << 26 {
                    return Err(reject());
                }
                let decoded = decode(after as u32);
                let target = u64::try_from(pc as i128 + decoded.imm as i128 * 4).map_err(|_| reject())?;
                let target_export = exports_at.get(&target).ok_or_else(reject)?;
                let import = &module.symbols[relocation.symbol_index as usize];
                if target_export.name != import.name || target_export.kind != import.kind
                    || target_export.return_type != import.return_type
                    || target_export.parameter_types != import.parameter_types {
                    return Err(reject());
                }
            } else if before != after {
                return Err(reject());
            }
        }
        base += module.code.len() as u64;
        prefix += input.frames().len();
    }
    Ok(())
}

/// Structural protected composition only. Producer/dependency receipts and
/// publication are a separate boundary; this function grants no authority.
pub(crate) fn run_protected_ankald(linker_image: &[u8], inputs: &[ValidatedPointerModule])
    -> Result<AnkaldLinkedImage, AnkaldError> {
    run_protected_ankald_for_publication(linker_image, inputs).map(|output| output.image)
}

pub(crate) fn run_protected_ankald_for_publication(linker_image: &[u8], inputs: &[ValidatedPointerModule])
    -> Result<AnkaldOutput, AnkaldError> {
    run_application_ankald_for_publication(linker_image, inputs, ApplicationLinkProfile::Standard)
}

pub(crate) fn run_application_ankald_for_publication(linker_image: &[u8],
    inputs: &[ValidatedPointerModule], profile: ApplicationLinkProfile)
    -> Result<AnkaldOutput, AnkaldError> {
    protected_geometry(inputs, profile.internal())?;
    let bytes: Vec<_> = inputs.iter().map(ValidatedPointerModule::bytes).collect();
    let output = run_ankald_process(linker_image, &bytes, "main", true, profile.internal())?;
    validate_application_link_result(inputs, &output.image, profile)?;
    Ok(output)
}

/// Shared-service path: caller holds staging, image and transient-machine
/// reservations. Never return the isolated Fabric or its authority to callers.
/// All machine state is destroyed before this function returns on either path.
pub(crate) fn run_accounted_application_ankald(linker_image:&[u8],
    inputs:&[ValidatedPointerModule],profile:ApplicationLinkProfile)
    ->Result<AnkaldLinkedImage,AnkaldError> {
    linker_storage_charge(linker_image,inputs,profile)?;
    protected_geometry(inputs,profile.internal())?;
    let bytes:Vec<_>=inputs.iter().map(ValidatedPointerModule::bytes).collect();
    let output=run_ankald_process_profile(linker_image,&bytes,"main",false,profile.internal(),true)?;
    if output.link_profile!=profile.wire() {return Err(AnkaldError::InvalidProtectedResult);}
    validate_application_link_result(inputs,&output.image,profile)?;
    // Partial move drops output.fabric/placement/keys before returning. The
    // exact image remains covered by the caller's distinct image reservation.
    Ok(output.image)
}

pub(crate) fn validate_application_link_result(inputs: &[ValidatedPointerModule],
    image: &AnkaldLinkedImage, profile: ApplicationLinkProfile) -> Result<(), AnkaldError> {
    validate_protected_link_profile(inputs, image, profile.internal())
}

/// Explicit trusted application policy. The wire module cannot select this
/// profile. Legacy callers and compiler-producer entry ABI stay unchanged.
/// Placement still reserves all inputs, scratch, stack and trap before dispatch.
/// Returned bytes carry no execution/publication authority.
pub(crate) fn run_large_protected_ankald(linker_image: &[u8], inputs: &[ValidatedPointerModule])
    -> Result<AnkaldLinkedImage, AnkaldError> {
    protected_geometry(inputs, LinkProfile::LargeApplication)?;
    let bytes: Vec<_> = inputs.iter().map(ValidatedPointerModule::bytes).collect();
    let output = run_ankald_process(linker_image, &bytes, "main", false, LinkProfile::LargeApplication)?;
    validate_protected_link_profile(inputs, &output.image, LinkProfile::LargeApplication)?;
    Ok(output.image)
}

/// One protected compiler tool with the loader's exact two-pointer ABI.
/// This returns checked bytes only, not publication or execution authority.
pub(crate) fn run_compiler_producer_ankald(linker_image: &[u8], input: &ValidatedPointerModule)
    -> Result<AnkaldLinkedImage, AnkaldError> {
    let inputs = std::slice::from_ref(input);
    protected_geometry(inputs, LinkProfile::CompilerAbi2)?;
    let output = run_ankald_process(linker_image, &[input.bytes()], "main", false, LinkProfile::CompilerAbi2)?;
    validate_protected_link_profile(inputs, &output.image, LinkProfile::CompilerAbi2)?;
    Ok(output.image)
}

/// Publish exact bytes produced by `run_ankald` into a caller-owned Fabric.
///
/// This step performs no linking.  It copies exactly the already-computed
/// `image.bytes` into a fresh exact-size object and seals that object.  No
/// capability or execution authority is granted by this function.
pub fn publish_linked_image(
    fabric: &mut Fabric,
    placement: &mut PhysicalPlacementManager,
    label: &str,
    image: &AnkaldLinkedImage,
) -> Result<LinkedArtifact, AnkaldPublishError> {
    if image.bytes.is_empty() {
        return Err(AnkaldPublishError::EmptyImage);
    }
    let logical_size = u64::try_from(image.bytes.len())
        .map_err(|_| AnkaldPublishError::InitializationRejected)?;
    let object = fabric.alloc_object(label, logical_size, ObjectKind::Memory);
    let extent = match placement.allocate_and_place_object(fabric, object) {
        Ok(extent) => extent,
        Err(err) => {
            assert!(fabric.rollback_unpublished_object(object),
                "fresh failed linked artifact must rollback exactly");
            return Err(AnkaldPublishError::Placement(err));
        }
    };
    let mem_size = u64::try_from(fabric.mem_size())
        .map_err(|_| AnkaldPublishError::PhysicalExtentOutsideFabric)?;
    if extent.end().map(|end| end <= mem_size) != Some(true) {
        assert!(fabric.rollback_unpublished_object(object));
        placement.release_unplaced(fabric, object)
            .expect("failed linked artifact placement must release PM reservation");
        return Err(AnkaldPublishError::PhysicalExtentOutsideFabric);
    }
    if !fabric.zero_object_extent(object) || !fabric.initialize_object(object, 0, &image.bytes) {
        assert!(fabric.rollback_unpublished_object(object));
        placement.release_unplaced(fabric, object)
            .expect("failed linked artifact initialization must release PM reservation");
        return Err(AnkaldPublishError::InitializationRejected);
    }
    assert!(fabric.seal_object(object), "complete linked artifact must seal exactly once");
    let generation = fabric.objects.get(&object)
        .expect("sealed linked artifact remains present").generation;
    Ok(LinkedArtifact {
        key: LinkedArtifactKey { object, generation },
        logical_size,
        code_size: image.code_size,
        lit_start: image.lit_start,
        entry: image.entry,
        code_permissions: Permissions::RX,
        rodata_permissions: if image.lit_start == 0 { None } else { Some(Permissions::READ) },
    })
}

#[derive(Debug, PartialEq, Eq)]
pub enum AnkaldLinkPublishError {
    Link(AnkaldError),
    Publish(AnkaldPublishError),
}

/// Development/bootstrap convenience: execute the ordinary Anka linker first,
/// then publish its exact completed bytes into the caller-owned Fabric.
/// Link failure occurs before any mutation of the caller-owned Fabric/PM.
pub fn link_and_publish_with_ankald(
    linker_image: &[u8],
    inputs: &[&[u8]],
    entry_name: &str,
    fabric: &mut Fabric,
    placement: &mut PhysicalPlacementManager,
    label: &str,
) -> Result<LinkedArtifact, AnkaldLinkPublishError> {
    let image = run_ankald(linker_image, inputs, entry_name)
        .map_err(AnkaldLinkPublishError::Link)?;
    publish_linked_image(fabric, placement, label, &image)
        .map_err(AnkaldLinkPublishError::Publish)
}
