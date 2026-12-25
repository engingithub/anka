//! Development-only CC_B compilation bridge (Phase 9.3h.2).
//!
//! This module deliberately gives `compile` different semantics from `run`.
//! A developer-authorized C source is compiled by the real self-hosted CC_B
//! inside a transient Anka64 machine supervised by ankad.  The compiler seals
//! its output, but in compile-only mode it does not SYS_EXEC that output.
//!
//! The returned bytes are a host-side development artifact representation of
//! that sealed output.  Importing them into the development registry is a
//! separate step and still creates no execution authority.

use super::ankad::build_ankad_code_with_tables;
pub mod bootstrap_tables;
pub(crate) mod memory;
use memory::CompilerMemory;
use bootstrap_tables::{BootstrapTables, TABLE_HEADER, TABLE_CONTROL};
use super::fabric::Fabric;
use super::compiler_run_config::CompilerRunConfig;
use super::cc;
use super::guest_compiler::{
    build_6b4_compiler_with_source_controls, CCB_MODE_COMPILE_ONLY,
    LAYOUT_OUT, LAYOUT_SRC, LAYOUT_WS, OUTPUT_SIZE, SOURCE_SIZE, STACK_SIZE,
    WS_FUNC_COUNT, WS_LIT_POS, WS_MODE, WS_OUT_POS, WS_OUTPUT_LIMIT, WS_SIZE,
    WS_SELECTED_SOURCE_BASE, WS_SELECTED_SOURCE_LIMIT,
};
use super::guest_compiler::extended_compiler_source;
use super::os::{BootError, BootGrant, BootImage, BootInfo, BootMap, Kernel};
use super::placement::{PhysicalPlacementManager, PlacementError, VirtualLayoutBuilder, PLACEMENT_PAGE_SIZE};
use super::state::{ObjectId, ObjectKind, ObjectState, Permissions};
use super::isa::R10;

const ANKAD_OBJECT_SIZE: u64 = 0x2000;
const CHILD_TRAP_SIZE: u64 = PLACEMENT_PAGE_SIZE;
/// Bounded capacity policy for the extended bootstrap, independent of code
/// placement. Both processes reserve their suffixes from the actual sizes.
pub(crate) fn development_compiler_output_size() -> u64 { CompilerRunConfig::from_environment().expect("compiler policy").application_output_bytes as u64 }
/// TC134 self-compilation exceeds the application module bound. Construction
/// selects this reservation before execution; it never retries after exhaustion.
/// Application output/profile admission remains development_compiler_output_size().
pub(crate) fn bootstrap_compiler_output_size() -> u64 { CompilerRunConfig::from_environment().expect("compiler policy").bootstrap_output_bytes as u64 }
pub(crate) fn application_source_size() -> u64 { CompilerRunConfig::from_environment().expect("invalid compiler run policy").application_source_bytes as u64 }
pub(crate) fn producer_source_size() -> u64 { CompilerRunConfig::from_environment().expect("invalid compiler run policy").producer_source_bytes as u64 }
// Stage-3 bootstrap language-profile control word, checked by q47/q50.
// It changes parsing admission only; Fabric still authorizes every word access.
const WS_AC2_BOOTSTRAP_WORD_DEREF: u64 = 68480;


#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CompiledAomModule {
    /// Exact sealed AOM bytes produced by AnkaCC2 stage 3.
    pub bytes: Vec<u8>,
    /// Compile-only closure witness: only the compiler child may run.
    pub process_slots_observed: usize,
}
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CompiledCImage {
    /// Complete backing bytes required to reconstruct the executable image.
    /// With no literals this is exactly `code_size`.  With literals it keeps
    /// the fixed CC_B output arena so the literal segment remains at the same
    /// offset recorded by `lit_start`.
    pub bytes: Vec<u8>,
    pub code_size: u64,
    /// Zero means no literal segment.  Otherwise literals occupy
    /// `[lit_start, bytes.len())` and are read-only at execution time.
    pub lit_start: u64,
    pub function_count: u64,
    /// Closure witness for compile-only semantics.  CC_B itself is the only
    /// child ankad should create during a compile command.
    pub process_slots_observed: usize,
}

#[derive(Debug, PartialEq, Eq)]
pub enum DevelopmentCompileError {
    InvalidRunConfig(String),
    MemoryBudgetExceeded(String),
    ExecutionBudgetExhausted(String),
    #[cfg(test)]
    ExecutionDiagnostic(String),
    InvalidBootstrapTables,
    EmptyCompilerImage,
    CompilerImageTooLarge,
    SourceTooLarge,
    Placement(PlacementError),
    InitializationRejected,
    Boot(BootError),
    SupervisorDidNotExit,
    CompilerFault(u64),
    CompilerRejected(u64),
    OutputNotSealed,
    InvalidOutputGeometry,
    CompileCommandExecutedOutput,
    BootstrappedCompilerHasLiterals,
    AdapterStateChanged,
    AdapterReadDenied,
}

/// Compile one C translation unit through the real self-hosted CC_B.
///
/// This is intentionally a one-shot development bridge.  It uses ankad and
/// ordinary SYS_SPAWN/SYS_WAIT to construct the compiler process.  CC_B is
/// placed in compile-only mode through the workspace control word, so the
/// produced output is sealed but not executed.
pub fn compile_c_with_ccb(
    ccb_image: &[u8],
    source: &[u8],
) -> Result<CompiledCImage, DevelopmentCompileError> {
    compile_c_with_compiler_image(
        ccb_image,
        false,
        source,
        OUTPUT_SIZE as u64,
    )
}

/// Compile through the Phase-10 bootstrap CC_B with a bounded larger arena
/// and size-driven virtual placement.  This is intentionally separate
/// from `compile_c_with_ccb`: the ordinary development shell retains the
/// historical 80 KiB CC_B artifact geometry.
pub fn compile_c_with_extended_ccb(
    ccb_image: &[u8],
    source: &[u8],
) -> Result<CompiledCImage, DevelopmentCompileError> {
    compile_c_with_geometry(
        ccb_image,
        false,
        source,
        bootstrap_compiler_output_size(),
        None,
        1,
    )
}

/// Compile one AC2 stage-1 translation unit through a CC_B-built AnkaCC2 image.
///
/// Phase 10.1 deliberately reuses the already-audited compiler process ABI:
/// source/workspace/output mappings are identical to CC_B, while the compiler
/// image itself is an ordinary sealed Anka executable produced by CC_B.  This
/// bridge does not grant execution authority to the produced program; the
/// compiler is forced into compile-only mode exactly like `compile_c_with_ccb`.
pub fn compile_c_with_ankacc2_stage1(
    compiler_image: &[u8],
    source: &[u8],
) -> Result<CompiledCImage, DevelopmentCompileError> {
    compile_c_with_compiler_image(
        compiler_image,
        false,
        source,
        OUTPUT_SIZE as u64,
    )
}

/// Compile one AC2 stage-2 translation unit through the CC_B-built AnkaCC2
/// declarations/types/ABI compiler.
///
/// Phase 10.2 deliberately preserves the same supervised compiler ABI and
/// compile-only admission used by CC_B and stage 1.  The richer type system
/// therefore changes source semantics, not artifact or execution authority.
pub fn compile_c_with_ankacc2_stage2(
    compiler_image: &[u8],
    source: &[u8],
) -> Result<CompiledCImage, DevelopmentCompileError> {
    compile_c_with_compiler_image(
        compiler_image,
        false,
        source,
        OUTPUT_SIZE as u64,
    )
}


/// Compile one AC2 translation unit through the Phase 10.3 AOM-emitting
/// AnkaCC2 compiler.
///
/// The supervised process path is intentionally identical to the earlier
/// compiler stages.  The output object is sealed in compile-only mode, but its
/// bytes are an AOM module, not an executable image.  Successful object
/// emission therefore grants no execution authority.
pub fn compile_c_to_aom_stage3(
    compiler_image: &[u8],
    source: &[u8],
) -> Result<CompiledAomModule, DevelopmentCompileError> {
    let raw = compile_c_with_compiler_image(
        compiler_image,
        false,
        source,
        development_compiler_output_size(),
    )?;
    Ok(CompiledAomModule {
        bytes: raw.bytes,
        process_slots_observed: raw.process_slots_observed,
    })
}

/// Compile the exact compiler-source translation unit using the already-earned
/// Phase-10.6 bootstrap word-address profile. Only the lineage harness calls
/// this entry point; ordinary AOM compilation keeps the profile disabled.
pub(crate) fn compile_bootstrap_aom_stage3(
    compiler_image: &[u8], source: &[u8],
    _authority: &super::dev_runner::DeveloperExecutionAuthority,
) -> Result<CompiledAomModule, DevelopmentCompileError> {
    let raw = compile_c_with_geometry(compiler_image, false, source,
        bootstrap_compiler_output_size(), None, 1)?;
    Ok(CompiledAomModule { bytes: raw.bytes,
        process_slots_observed: raw.process_slots_observed })
}

/// Bootstrap the self-hosted CC_B image from the Rust AST seed (CC_A).
///
/// This is development tooling, not a host C compiler shortcut: CC_A itself
/// runs as an ordinary Anka process under ankad and compiles the active BT121 C
/// source in compile-only mode.  The resulting sealed bytes are cached by the
/// interactive development shell and used for subsequent user-source builds.
pub fn bootstrap_development_ccb() -> Result<Vec<u8>, DevelopmentCompileError> {
    // BT121 clean break: active development and compiler builds use one table
    // profile. The frozen canonical compiler is only a historical seed witness.
    bootstrap_extended_ccb()
}

/// Bootstrap the BT121 compiler used by both active development and CC2
/// construction. Historical canonical/AST compiler witnesses are seed tests,
/// not a selectable old table profile for this compiler.
pub fn bootstrap_extended_ccb() -> Result<Vec<u8>, DevelopmentCompileError> {
    let config = CompilerRunConfig::from_environment().map_err(DevelopmentCompileError::InvalidRunConfig)?;
    let source = extended_compiler_source();
    let source_limit = config.admit_bootstrap_source(source.len())
        .map_err(DevelopmentCompileError::InvalidRunConfig)?;
    let compiler_prog = build_6b4_compiler_with_source_controls();
    let cca_image = cc::compile(&compiler_prog).to_bytes();
    let ccb = run_compiler_with_config(&cca_image, true, source.as_bytes(),
        bootstrap_compiler_output_size(), None, 0, false, BootstrapTables::compiler(),
        source_limit, config)?.image;
    if ccb.lit_start != 0 {
        return Err(DevelopmentCompileError::BootstrappedCompilerHasLiterals);
    }
    Ok(ccb.bytes)
}

/// Execute exact linked compiler bytes at the linker-selected entry. A separate control launcher
/// CALLs the linker-selected entry with RX(code)/R(literals) authority. The
/// linked artifact itself is never prefixed, patched, or otherwise mutated.
pub(crate) fn compile_bootstrap_aom_with_linked_compiler(
    image: &super::ankald::AnkaldLinkedImage,
    source: &[u8],
    _authority: &super::dev_runner::DeveloperExecutionAuthority,
) -> Result<CompiledAomModule, DevelopmentCompileError> {
    compile_linked_aom_with_capacity(image, source, 1, bootstrap_compiler_output_size(),
        CompilerRunConfig::from_environment().map_err(DevelopmentCompileError::InvalidRunConfig)?.bootstrap_source_bytes as u64)
}

/// Ordinary applications never receive the compiler's raw word-address exception.
pub(crate) fn compile_application_aom_with_linked_compiler(
    image: &super::ankald::AnkaldLinkedImage,
    source: &[u8],
    _authority: &super::dev_runner::DeveloperExecutionAuthority,
) -> Result<CompiledAomModule, DevelopmentCompileError> {
    compile_linked_aom(image, source, 0)
}

pub(crate) fn compile_protected_application_aom_with_linked_compiler(
    image:&super::ankald::AnkaldLinkedImage,source:&[u8],
    _authority:&super::dev_runner::DeveloperExecutionAuthority) -> Result<CompiledAomModule,DevelopmentCompileError> {
    compile_linked_aom(image,source,2)
}

/// One bounded bootstrap reservation for the ABI-2 producer itself. Ordinary
/// application compilation retains its existing policy; automatic output
/// growth is exercised by the resulting producer through the shared service.
pub(crate) fn compile_protected_producer_aom(
    image: &super::ankald::AnkaldLinkedImage, source: &[u8],
    _authority: &super::dev_runner::DeveloperExecutionAuthority,
) -> Result<CompiledAomModule, DevelopmentCompileError> {
    // Construction capacity includes live metadata and the serialized module.
    // Select it explicitly; only the complete module becomes an artifact.
    compile_linked_aom_with_capacity(image, source, 3, CompilerRunConfig::from_environment().expect("compiler policy").producer_output_bytes as u64,
        producer_source_size())
}

fn compile_linked_aom(
    image: &super::ankald::AnkaldLinkedImage, source: &[u8], profile: u64,
) -> Result<CompiledAomModule, DevelopmentCompileError> {
    compile_linked_aom_with_capacity(image, source, profile, development_compiler_output_size(),
        application_source_size())
}

fn compile_linked_aom_with_capacity(
    image: &super::ankald::AnkaldLinkedImage, source: &[u8], profile: u64,
    capacity: u64, source_limit: u64,
) -> Result<CompiledAomModule, DevelopmentCompileError> {
    if image.code_size == 0 || image.code_size > image.bytes.len() as u64
        || image.entry >= image.code_size || image.entry % 4 != 0
        || (image.lit_start != 0 && (image.lit_start < image.code_size
            || image.lit_start >= image.bytes.len() as u64))
    {
        return Err(DevelopmentCompileError::InvalidOutputGeometry);
    }
    let raw = run_compiler_with_source_limit(&image.bytes, false, source,
        capacity, Some(image), profile, false, BootstrapTables::compiler(), source_limit)?.image;
    Ok(CompiledAomModule { bytes: raw.bytes,
        process_slots_observed: raw.process_slots_observed })
}

fn compile_c_with_compiler_image(
    compiler_image: &[u8],
    bootstrap_seed: bool,
    source: &[u8],
    output_limit: u64,
) -> Result<CompiledCImage, DevelopmentCompileError> {
    compile_c_with_geometry(compiler_image, bootstrap_seed, source, output_limit, None, 0)
}

fn compile_c_with_geometry(
    compiler_image: &[u8],
    bootstrap_seed: bool,
    source: &[u8],
    output_limit: u64,
    linked: Option<&super::ankald::AnkaldLinkedImage>,
    compiler_profile: u64,
) -> Result<CompiledCImage, DevelopmentCompileError> {
    run_compiler(compiler_image, bootstrap_seed, source, output_limit, linked,
        compiler_profile, false).map(|run| run.image)
}

struct CompilerRun {
    image: CompiledCImage,
    adapter: Option<super::compiler_adapter::CompilerOutput>,
}

pub(crate) fn compile_for_adapter(image: &super::ankald::AnkaldLinkedImage,
    source: &[u8]) -> Result<super::compiler_adapter::CompilerOutput, DevelopmentCompileError> {
    if image.code_size == 0 || image.code_size > image.bytes.len() as u64
        || image.entry >= image.code_size || image.entry % 4 != 0
        || (image.lit_start == 0 && image.code_size != image.bytes.len() as u64)
        || (image.lit_start != 0 && (image.lit_start < image.code_size
            || image.lit_start >= image.bytes.len() as u64)) {
        return Err(DevelopmentCompileError::InvalidOutputGeometry);
    }
    run_compiler(&image.bytes, false, source, development_compiler_output_size(),
        Some(image), 2, true)?.adapter.ok_or(DevelopmentCompileError::AdapterStateChanged)
}

fn run_compiler(compiler_image: &[u8], bootstrap_seed: bool, source: &[u8],
    output_limit: u64, linked: Option<&super::ankald::AnkaldLinkedImage>,
    compiler_profile: u64, strict_adapter: bool) -> Result<CompilerRun, DevelopmentCompileError> {
    run_compiler_with_tables(compiler_image,bootstrap_seed,source,output_limit,linked,
        compiler_profile,strict_adapter,BootstrapTables::compiler())
}

/// Explicit per-invocation reservation. No retry or silent capacity increase.
pub fn compile_c_with_bootstrap_tables(compiler_image: &[u8], source: &[u8],
    tables: BootstrapTables) -> Result<CompiledCImage,DevelopmentCompileError> {
    run_compiler_with_tables(compiler_image,false,source,development_compiler_output_size(),
        None,0,false,tables).map(|r|r.image)
}

fn run_compiler_with_tables(compiler_image: &[u8], bootstrap_seed: bool, source: &[u8],
    output_limit: u64, linked: Option<&super::ankald::AnkaldLinkedImage>,
    compiler_profile: u64, strict_adapter: bool, tables: BootstrapTables)
    -> Result<CompilerRun, DevelopmentCompileError> {
    run_compiler_with_source_limit(compiler_image, bootstrap_seed, source, output_limit,
        linked, compiler_profile, strict_adapter, tables,
        if bootstrap_seed || compiler_profile==1 {CompilerRunConfig::from_environment().map_err(DevelopmentCompileError::InvalidRunConfig)?.bootstrap_source_bytes as u64}
        else if compiler_profile==3 {producer_source_size()} else {application_source_size()})
}

// Every invocation selects one source role from the complete compiler policy.
// Producer construction and ordinary applications retain distinct semantics.
fn run_compiler_with_source_limit(compiler_image: &[u8], bootstrap_seed: bool, source: &[u8],
    output_limit: u64, linked: Option<&super::ankald::AnkaldLinkedImage>,
    compiler_profile: u64, strict_adapter: bool, tables: BootstrapTables, source_limit: u64)
    -> Result<CompilerRun, DevelopmentCompileError> {
    let config = CompilerRunConfig::from_environment().map_err(DevelopmentCompileError::InvalidRunConfig)?;
    run_compiler_with_config(compiler_image, bootstrap_seed, source, output_limit, linked,
        compiler_profile, strict_adapter, tables, source_limit, config)
}

fn run_compiler_with_config(compiler_image: &[u8], bootstrap_seed: bool, source: &[u8],
    output_limit: u64, linked: Option<&super::ankald::AnkaldLinkedImage>,
    compiler_profile: u64, strict_adapter: bool, tables: BootstrapTables, source_limit: u64,
    config: CompilerRunConfig) -> Result<CompilerRun, DevelopmentCompileError> {
    let mut work = config.compile();
    #[cfg(test)]
    let mut debug = super::execution_debug::ExecutionDebug::new("compile")
        .map_err(DevelopmentCompileError::ExecutionDiagnostic)?;
    #[cfg(test)]
    if debug.enabled() { eprintln!("[DEBUG guest] phase=compile {} source_bytes={} source_limit={source_limit} bootstrap_seed={bootstrap_seed} output_capacity={output_limit}",
        work.detail("compile"), source.len()); }
    if compiler_image.is_empty() {
        return Err(DevelopmentCompileError::EmptyCompilerImage);
    }
    if compiler_image.len() > config.bootstrap_output_bytes {
        return Err(DevelopmentCompileError::CompilerImageTooLarge);
    }
    if bootstrap_seed {
        let selected = config.admit_bootstrap_source(source.len())
            .map_err(DevelopmentCompileError::InvalidRunConfig)?;
        if source_limit != selected {
            return Err(DevelopmentCompileError::InvalidRunConfig(
                "CC_A source limit differs from selected bootstrap_source_bytes".into()));
        }
    } else if source_limit != (if compiler_profile==3 {config.producer_source_bytes} else if compiler_profile==1 {config.bootstrap_source_bytes} else {config.application_source_bytes}) as u64 {
        return Err(DevelopmentCompileError::SourceTooLarge);
    }
    config.source_policy().validate().map_err(DevelopmentCompileError::InvalidRunConfig)?;
    if source.len().checked_add(8).is_none_or(|n| n > source_limit as usize)
        || (strict_adapter && source_limit != config.application_source_bytes as u64)
    {
        return Err(DevelopmentCompileError::SourceTooLarge);
    }
    if output_limit < OUTPUT_SIZE as u64
        || output_limit & (PLACEMENT_PAGE_SIZE - 1) != 0
    {
        return Err(DevelopmentCompileError::InvalidOutputGeometry);
    }

    let memory = CompilerMemory::selected(compiler_profile == 3)?;
    let memory_label = if compiler_profile == 3 { "producer" } else { "application" };
    let source_size = compiler_source_backing_size(source.len())?;
    let structures = super::structures::StructureLimits::from_environment()
        .map_err(DevelopmentCompileError::InvalidRunConfig)?;
    let locale = super::os::locales::LocaleLimits::selected()
        .map_err(|_| DevelopmentCompileError::InvalidRunConfig("invalid locale policy".into()))?;
    let stdio=super::os::stdio::StdioLimits::selected().map_err(|_| DevelopmentCompileError::InvalidRunConfig("invalid stdio policy".into()))?;
    let profile_bytes = strict_adapter.then(|| super::compiler_adapter::profile_bytes_for_policy(
        structures, config.source_policy(), config, locale,stdio));
    let mut objects = vec![ANKAD_OBJECT_SIZE, compiler_image.len() as u64, source_size,
        output_limit, WS_SIZE as u64, tables.capacity()];
    if let Some(bytes) = &profile_bytes { objects.push(bytes.len() as u64); }
    let required = memory.check_physical(memory_label, &objects, tables.stack_bytes(), linked.is_some())?;
    let layout = compiler_virtual_layout_with_memory(compiler_image.len(), bootstrap_seed,
        output_limit, source_size, tables, memory, memory_label)?;
    // Validate the relative CALL before allocating or copying any guest storage.
    let linked_launcher = linked.map(|image| linked_compiler_launcher(
        layout.child_launcher, layout.child_code, image.entry)).transpose()?;
    #[cfg(test)]
    if debug.enabled() { eprintln!("[DEBUG guest] phase=compile memory_profile={memory_label} selected={memory:?} required={required:?} launcher=0x{:x} compiler=0x{:x}",
        layout.child_launcher, layout.child_code); }
    let _ = required;

    let mut fabric = Fabric::new(memory.ram_bytes as usize);
    fabric.structure_limits = structures;
    fabric.locale_limits = locale;
    fabric.stdio_limits = stdio;
    fabric.compiler_source_policy = config.source_policy();
    fabric.compiler_run_config = config;
    let mut placement = PhysicalPlacementManager::new(
        memory.placement_base,
        memory.placement_bytes,
    ).map_err(DevelopmentCompileError::Placement)?;

    let ankad_obj = allocate_placed(
        &mut fabric, &mut placement, "dev-ankad", ANKAD_OBJECT_SIZE,
    )?;
    let compiler_obj = allocate_placed(
        &mut fabric, &mut placement, "dev-compiler", compiler_image.len() as u64,
    )?;
    let source_obj = allocate_placed(
        &mut fabric, &mut placement, "dev-c-source", source_size,
    )?;
    let output_obj = allocate_placed(
        &mut fabric,
        &mut placement,
        "dev-c-output",
        output_limit,
    )?;
    let workspace_obj = allocate_placed(
        &mut fabric, &mut placement, "dev-c-workspace", WS_SIZE as u64,
    )?;

    let tables_obj = allocate_placed(&mut fabric,&mut placement,"bootstrap-tables",tables.capacity())?;
    let tables_header = tables.header_with_virtual_limit(layout.tables_base, memory.virtual_bytes)?;

    for object in [ankad_obj, compiler_obj, source_obj, output_obj, workspace_obj, tables_obj] {
        if !fabric.zero_object_extent(object) {
            return Err(DevelopmentCompileError::InitializationRejected);
        }
    }

    if !fabric.initialize_object(tables_obj,0,&tables_header)
        || !fabric.initialize_object(workspace_obj,TABLE_CONTROL-LAYOUT_WS as u64,
            &layout.tables_base.to_le_bytes()) {
        return Err(DevelopmentCompileError::InitializationRejected);
    }

    for (i,value) in config.call_words()[1..].iter().enumerate() {
        if !fabric.initialize_object(workspace_obj,69800-LAYOUT_WS as u64+i as u64*8,&value.to_le_bytes()) {
            return Err(DevelopmentCompileError::InitializationRejected);
        }
    }
    for (i,value) in config.control_words()[2..7].iter().enumerate() {
        if !fabric.initialize_object(workspace_obj,69600-LAYOUT_WS as u64+i as u64*8,&value.to_le_bytes()) {
            return Err(DevelopmentCompileError::InitializationRejected);
        }
    }

    if !fabric.initialize_object(compiler_obj, 0, compiler_image)
        || !fabric.seal_object(compiler_obj)
    {
        return Err(DevelopmentCompileError::InitializationRejected);
    }
    let compiler_generation = fabric.objects[&compiler_obj].generation;
    let workspace_generation = fabric.objects[&workspace_obj].generation;

    let source_len = source.len() as u64;
    if !fabric.initialize_object(source_obj, 0, &source_len.to_le_bytes())
        || !fabric.initialize_object(source_obj, 8, source)
    {
        return Err(DevelopmentCompileError::InitializationRejected);
    }

    if strict_adapter && !fabric.seal_object(source_obj) {
        return Err(DevelopmentCompileError::InitializationRejected);
    }
    let source_generation = fabric.objects[&source_obj].generation;
    let arena_before = fabric.objects[&output_obj].generation;
    if strict_adapter && arena_before.0.checked_add(1).is_none() {
        return Err(DevelopmentCompileError::AdapterStateChanged);
    }
    // Bind immutable configuration before launch. It is not mapped into the
    // compiler; mutable workspace controls are checked against this profile.
    let profile_key = if let Some(bytes) = profile_bytes {
        let object = allocate_placed(&mut fabric, &mut placement, "rebuild-profile", bytes.len() as u64)?;
        if !fabric.zero_object_extent(object) || !fabric.initialize_object(object, 0, &bytes)
            || !fabric.seal_object(object) {
            return Err(DevelopmentCompileError::InitializationRejected);
        }
        Some(super::ankald::LinkedArtifactKey { object, generation: fabric.objects[&object].generation })
    } else { None };

    // The Rust AST seed compiler (CC_A) historically relies on the harness to
    // initialize the downward-growing literal frontier.  Canonical CC_B also
    // initializes it itself, so doing this here is redundant for CC_B but
    // required for bootstrap symmetry with the long-standing supervised
    // compiler harness.
    let lit_pos_offset = (WS_LIT_POS - LAYOUT_WS) as u64;
    if !fabric.initialize_object(
        workspace_obj,
        lit_pos_offset,
        &output_limit.to_le_bytes(),
    ) {
        return Err(DevelopmentCompileError::InitializationRejected);
    }

    // The compiler reads this per-invocation limit instead of baking the
    // development arena size into generated code.  Older direct harnesses may
    // leave the word zero and retain OUTPUT_SIZE compatibility.
    let output_limit_offset = (WS_OUTPUT_LIMIT - LAYOUT_WS) as u64;
    if !fabric.initialize_object(
        workspace_obj,
        output_limit_offset,
        &output_limit.to_le_bytes(),
    ) {
        return Err(DevelopmentCompileError::InitializationRejected);
    }

    // `compile` must not imply `run`.  Both the Rust AST seed compiler (CC_A)
    // and canonical self-hosted CC_B honor this workspace mode word.
    let mode_offset = (WS_MODE - LAYOUT_WS) as u64;
    if !fabric.initialize_object(
        workspace_obj,
        mode_offset,
        &CCB_MODE_COMPILE_ONLY.to_le_bytes(),
    ) {
        return Err(DevelopmentCompileError::InitializationRejected);
    }

    // Match the exact same language profile on CC2_0->CC2_1 and CC2_1->CC2_2.
    // Fresh workspace zeroing keeps the flag off on all ordinary compile paths.
    if !fabric.initialize_object(
        workspace_obj, WS_AC2_BOOTSTRAP_WORD_DEREF - LAYOUT_WS as u64,
        &compiler_profile.to_le_bytes(),
    ) {
        return Err(DevelopmentCompileError::InitializationRejected);
    }

    if bootstrap_seed || strict_adapter || source_size>SOURCE_SIZE as u64 {
        let payload_limit = if bootstrap_seed { source_size.min(source_limit)-8 } else { source_size-8 };
        for (at,value) in [(WS_SELECTED_SOURCE_BASE as u64,layout.source_base),
                          (WS_SELECTED_SOURCE_LIMIT as u64,payload_limit)] {
            if !fabric.initialize_object(workspace_obj,at-LAYOUT_WS as u64,&value.to_le_bytes()) {
                return Err(DevelopmentCompileError::InitializationRejected);
            }
        }
    }
    let ankad_code = if let Some(bytes) = linked_launcher {
        bytes
    } else {
        build_ankad_code_with_tables(
            compiler_image.len(), layout.parent_code, layout.child_code,
            output_limit, layout.child_stack, layout.child_trap, layout.source_base,source_size,
            Some((layout.tables_base,tables.capacity())), layout.child_stack_size,
        )
    };
    if ankad_code.len() as u64 > ANKAD_OBJECT_SIZE
        || !fabric.initialize_object(ankad_obj, 0, &ankad_code)
        || !fabric.seal_object(ankad_obj)
    {
        return Err(DevelopmentCompileError::InitializationRejected);
    }

    let mut info = BootInfo {
        image: BootImage {
            obj: ankad_obj,
            code_offset: 0,
            code_size: ANKAD_OBJECT_SIZE,
            entry: 0,
            lit_start: 0,
        },
        grants: vec![
            BootGrant {
                obj: compiler_obj,
                offset: 0,
                size: compiler_image.len() as u64,
                perms: Permissions::RX,
            },
            BootGrant {
                obj: source_obj,
                offset: 0,
                size: source_size,
                perms: Permissions::READ,
            },
            BootGrant {
                obj: output_obj,
                offset: 0,
                size: output_limit,
                perms: Permissions::RWS,
            },
            BootGrant {
                obj: workspace_obj,
                offset: 0,
                size: WS_SIZE as u64,
                perms: Permissions::RW,
            },
        ],
        maps: vec![
            BootMap {
                vaddr: layout.source_base,
                size: source_size,
                obj: source_obj,
                obj_offset: 0,
            },
            BootMap {
                vaddr: LAYOUT_WS as u64,
                size: WS_SIZE as u64,
                obj: workspace_obj,
                obj_offset: 0,
            },
            BootMap {
                vaddr: LAYOUT_OUT as u64,
                size: output_limit,
                obj: output_obj,
                obj_offset: 0,
            },
            BootMap {
                vaddr: layout.parent_code,
                size: compiler_image.len() as u64,
                obj: compiler_obj,
                obj_offset: 0,
            },
        ],
        code_vaddr: 0,
        stack_vaddr: layout.parent_stack,
        stack_size: memory.supervisor_stack_bytes,
        trap_vaddr: layout.parent_trap,
    };

    // Header is immutable to both launcher and child; table storage is RW,
    // never executable or sealable. The virtual reservation is disjoint.
    info.grants.extend([
        BootGrant {obj:tables_obj,offset:0,size:tables.capacity(),perms:Permissions::READ},
        BootGrant {obj:tables_obj,offset:TABLE_HEADER,size:tables.capacity()-TABLE_HEADER,perms:Permissions::RW},
    ]);
    info.maps.push(BootMap {vaddr:layout.tables_base,size:tables.capacity(),obj:tables_obj,obj_offset:0});

    if let Some(image) = linked {
        info.code_vaddr = layout.child_launcher;
        info.grants.retain(|grant| grant.obj != compiler_obj);
        info.grants.push(BootGrant { obj: compiler_obj, offset: 0,
            size: image.code_size, perms: Permissions::RX });
        if image.lit_start != 0 {
            info.grants.push(BootGrant { obj: compiler_obj, offset: image.lit_start,
                size: image.bytes.len() as u64 - image.lit_start, perms: Permissions::READ });
        }
        for map in &mut info.maps {
            if map.obj == compiler_obj { map.vaddr = layout.child_code; }
        }
        info.stack_vaddr = layout.child_stack;
        info.stack_size = layout.child_stack_size;
        info.trap_vaddr = layout.child_trap;
    }

    let output_phys = placement
        .allocated_extent(output_obj)
        .expect("placed output must remain owned by PM")
        .base;
    let workspace_phys = placement
        .allocated_extent(workspace_obj)
        .expect("placed workspace must remain owned by PM")
        .base;

    let mut kernel = Kernel::new(fabric);
    kernel.next_phys = memory.placement_base + memory.placement_bytes;
    kernel.boot(&info).map_err(DevelopmentCompileError::Boot)?;
    let owner = {
        let process = kernel.processes.first().ok_or(DevelopmentCompileError::SupervisorDidNotExit)?;
        (process.pid, process.generation, process.core.context_identity(), process.core.domain)
    };
    // Compiler machines have no devices or asynchronous transaction handles.
    // Bound retained diagnostic history without changing transaction execution.
    while let Some(quantum) = work.take() {
        kernel.run(quantum,1);
        #[cfg(test)]
        debug.check(&kernel, work.rounds(), || {
            let word = |offset: u64| u64::from_le_bytes(kernel.fabric
                .read_physical(workspace_phys + offset, 8).try_into().unwrap());
            format!("{} source_cursor={}/{} output_cursor={}/{} functions={} error={}",
                work.detail("compile"), word(0), source.len(), word((WS_OUT_POS - LAYOUT_WS) as u64),
                output_limit, word((WS_FUNC_COUNT - LAYOUT_WS) as u64), word(0x18))
        }).map_err(DevelopmentCompileError::ExecutionDiagnostic)?;
        if strict_adapter && !kernel.fabric.compiler_trace_safe(output_obj) {
            return Err(DevelopmentCompileError::CompileCommandExecutedOutput);
        }
        if kernel.processes.first().is_some_and(|p| p.exited()) {break;}
        assert!(kernel.fabric.discard_completed_compiler_trace());
    }

    let init = kernel.processes.get(0)
        .ok_or(DevelopmentCompileError::SupervisorDidNotExit)?;
    let read_ws = |offset: u64| -> u64 {
        let bytes = kernel.fabric.read_physical(workspace_phys + offset, 8);
        u64::from_le_bytes(bytes.try_into().expect("workspace u64 read"))
    };
    if !init.exited() {
        return Err(DevelopmentCompileError::ExecutionBudgetExhausted(format!(
            "{} source_cursor={}/{} output_cursor={}/{} functions={} error={} last_pcs={:?}",
            work.detail("compile"), read_ws(0), source.len(),
            read_ws((WS_OUT_POS - LAYOUT_WS) as u64), output_limit,
            read_ws((WS_FUNC_COUNT - LAYOUT_WS) as u64), read_ws(0x18),
            kernel.processes.iter().map(|p| p.core.pc).collect::<Vec<_>>())));
    }
    #[cfg(test)]
    if debug.enabled() {
        eprintln!("[DEBUG guest] phase=compile terminal {} source_cursor={}/{} output_cursor={}/{} exit={} error={}",
            work.detail("compile"), read_ws(0), source.len(),
            read_ws((WS_OUT_POS - LAYOUT_WS) as u64), output_limit, init.exit_code, read_ws(0x18));
    }

    if linked.is_some() && !matches!(init.result, Some(super::os::ProcessResult::Exited(_))) {
        return Err(DevelopmentCompileError::CompilerFault(1));
    }
    let wait_tag = if linked.is_some() { 0 } else { init.core.r[R10 as usize] };
    if wait_tag != 0 {
        return Err(DevelopmentCompileError::CompilerFault(wait_tag));
    }

    let table_phys=placement.allocated_extent(tables_obj)
        .ok_or(DevelopmentCompileError::InvalidBootstrapTables)?.base;
    if kernel.fabric.read_physical(table_phys,TABLE_HEADER) != tables_header
        || read_ws(TABLE_CONTROL-LAYOUT_WS as u64)!=layout.tables_base {
        return Err(DevelopmentCompileError::InvalidBootstrapTables);
    }

    eprintln!("TC138 compiler resources: control_peak={}/{} expression_peak={}/{} cases={}/{} fixups={}/{} comparison_work={}/{}",
        read_ws(69736-LAYOUT_WS as u64),config.control_depth,
        read_ws(69744-LAYOUT_WS as u64),config.expression_depth,
        read_ws(69680-LAYOUT_WS as u64),config.case_labels,
        read_ws(69688-LAYOUT_WS as u64),config.control_fixups,
        read_ws(69696-LAYOUT_WS as u64),config.control_work);
    let ws_error = read_ws(0x18);
    if ws_error != 0 {
        eprintln!("compiler source position={}",read_ws(0));
        let out_pos = read_ws((WS_OUT_POS - LAYOUT_WS) as u64);
        let lit_pos = read_ws((WS_LIT_POS - LAYOUT_WS) as u64);
        let function_count = read_ws((WS_FUNC_COUNT - LAYOUT_WS) as u64);
        eprintln!(
            "development compiler rejected source: error={} source_bytes={} out_pos={} lit_pos={} free_gap={} functions={} output_limit={}",
            ws_error,
            source.len(),
            out_pos,
            lit_pos,
            lit_pos.saturating_sub(out_pos),
            function_count,
            output_limit,
        );
        return Err(DevelopmentCompileError::CompilerRejected(ws_error));
    }
    if init.exit_code != 0 {
        return Err(DevelopmentCompileError::CompilerRejected(init.exit_code));
    }

    let output_object = kernel.fabric.objects.get(&output_obj)
        .ok_or(DevelopmentCompileError::OutputNotSealed)?;
    if output_object.state != ObjectState::Sealed {
        return Err(DevelopmentCompileError::OutputNotSealed);
    }

    let out_pos = read_ws((WS_OUT_POS - LAYOUT_WS) as u64);
    let function_count = read_ws((WS_FUNC_COUNT - LAYOUT_WS) as u64);
    let raw_lit_pos = read_ws((WS_LIT_POS - LAYOUT_WS) as u64);
    if strict_adapter {
        let source_object = kernel.fabric.objects.get(&source_obj)
            .ok_or(DevelopmentCompileError::AdapterStateChanged)?;
        let compiler_object = kernel.fabric.objects.get(&compiler_obj)
            .ok_or(DevelopmentCompileError::AdapterStateChanged)?;
        let workspace_object = kernel.fabric.objects.get(&workspace_obj)
            .ok_or(DevelopmentCompileError::AdapterStateChanged)?;
        if kernel.processes.len() != 1
            || owner != (init.pid, init.generation, init.core.context_identity(), init.core.domain)
            || !init.async_requests.is_empty() || init.io_wait.is_some()
            || compiler_object.state != ObjectState::Sealed || compiler_object.generation != compiler_generation
            || workspace_object.state != ObjectState::Active || workspace_object.generation != workspace_generation
            || source_object.state != ObjectState::Sealed || source_object.generation != source_generation
            || output_object.generation.0 != arena_before.0.checked_add(1).unwrap()
            || read_ws(0) != source_len || read_ws(8) != source_len
            || read_ws(16) != layout.source_base + 8
            || read_ws((WS_MODE-LAYOUT_WS) as u64) != CCB_MODE_COMPILE_ONLY
            || read_ws((WS_OUTPUT_LIMIT-LAYOUT_WS) as u64) != output_limit
            || read_ws(WS_AC2_BOOTSTRAP_WORD_DEREF-LAYOUT_WS as u64) != 2
            || read_ws(68488-LAYOUT_WS as u64) != layout.source_base
            || read_ws(68496-LAYOUT_WS as u64) != source_size-8
            || config.call_words()[1..].iter().enumerate().any(|(i,value)|
                read_ws(69800-LAYOUT_WS as u64+i as u64*8)!=*value)
            || config.control_words()[2..7].iter().enumerate().any(|(i,value)|
                read_ws(69600-LAYOUT_WS as u64+i as u64*8)!=*value)
            || out_pos < super::aom::AOM_HEADER_SIZE || out_pos % 8 != 0
            || out_pos > raw_lit_pos || raw_lit_pos > output_limit {
            return Err(DevelopmentCompileError::AdapterStateChanged);
        }
    }
    if out_pos == 0 || out_pos > output_limit || raw_lit_pos > output_limit {
        return Err(DevelopmentCompileError::InvalidOutputGeometry);
    }

    // Protected AOM emission uses the downward frontier for private compiler
    // metadata scratch. Its complete serialized output is [0, out_pos),
    // including the manifest and symbol tables; scratch is not artifact bytes.
    let is_aom=out_pos>=112 && kernel.fabric.read_physical(output_phys,8)==b"ANKAOM1\0";
    let lit_start = if is_aom || compiler_profile >= 2 || raw_lit_pos == output_limit {
        0
    } else {
        if raw_lit_pos < out_pos {
            return Err(DevelopmentCompileError::InvalidOutputGeometry);
        }
        raw_lit_pos
    };
    let image_size = if lit_start == 0 { out_pos } else { output_limit };
    let mut adapter_output = None;
    let bytes = if strict_adapter {
        let arena_key = super::ankald::LinkedArtifactKey {
            object: output_obj, generation: output_object.generation,
        };
        let reader = kernel.fabric.create_domain();
        if kernel.fabric.grant(reader, output_obj, 0, out_pos, Permissions::READ).is_none() {
            return Err(DevelopmentCompileError::AdapterReadDenied);
        }
        let staged = super::compiler_adapter::copy_sealed_prefix(&mut kernel.fabric,
            reader, arena_key, out_pos)?;
        adapter_output = Some((arena_key, reader));
        staged
    } else {
        kernel.fabric.read_physical(output_phys, image_size).to_vec()
    };

    // With compile-only mode ankad spawns exactly CC_B.  A third slot would be
    // evidence that the produced program was executed during `compile`.
    let process_slots_observed = kernel.processes.len();
    if process_slots_observed > if linked.is_some() { 1 } else { 2 } {
        return Err(DevelopmentCompileError::CompileCommandExecutedOutput);
    }

    let adapter = adapter_output.map(|(arena_key, reader)| {
        let compiler_key = super::ankald::LinkedArtifactKey {
            object: compiler_obj, generation: compiler_generation,
        };
        super::compiler_adapter::CompilerOutput {
            bytes: bytes.clone(), fabric: kernel.fabric, placement, reader,
            compiler_key, arena_key, workspace_object: workspace_obj,
            source_key: super::ankald::LinkedArtifactKey { object: source_obj, generation: source_generation },
            profile_key: profile_key.expect("strict adapter binds profile before launch"),
            process_slot: 0, process_generation: u64::from(owner.1) + 1,
            context: owner.2, domain: owner.3, source_length: source_len,
        }
    });
    Ok(CompilerRun { image: CompiledCImage {
        bytes, code_size: out_pos, lit_start, function_count, process_slots_observed,
    }, adapter })
}

/// Reserve the complete envelope and payload before copying. Small sources
/// retain the existing ABI window; larger sources receive a disjoint mapping.
fn compiler_source_backing_size(payload_bytes: usize) -> Result<u64, DevelopmentCompileError> {
    let envelope = u64::try_from(payload_bytes).ok().and_then(|n| n.checked_add(8))
        .ok_or(DevelopmentCompileError::SourceTooLarge)?;
    let rounded = envelope.checked_add(PLACEMENT_PAGE_SIZE - 1)
        .ok_or(DevelopmentCompileError::SourceTooLarge)? & !(PLACEMENT_PAGE_SIZE - 1);
    Ok(rounded.max(SOURCE_SIZE as u64))
}

fn allocate_placed(
    fabric: &mut Fabric,
    placement: &mut PhysicalPlacementManager,
    label: &str,
    size: u64,
) -> Result<ObjectId, DevelopmentCompileError> {
    let object = fabric.alloc_object(label, size, ObjectKind::Memory);
    placement
        .allocate_and_place_object(fabric, object)
        .map_err(DevelopmentCompileError::Placement)?;
    Ok(object)
}

// This launcher is mapped beside the compiler. AOM main is an ordinary function, so CALL
// must mint return authority. Its signed B-format range comes from the ISA;
// compiler entries follow the architectural four-byte instruction alignment.
fn linked_compiler_launcher(launcher_base: u64, code_base: u64, entry: u64)
    -> Result<Vec<u8>, DevelopmentCompileError> {
    let target = code_base.checked_add(entry)
        .ok_or(DevelopmentCompileError::InvalidOutputGeometry)?;
    let displacement = i128::from(target) - i128::from(launcher_base);
    let word_offset = i32::try_from(displacement / 4)
        .map_err(|_| DevelopmentCompileError::InvalidOutputGeometry)?;
    if target % 4 != 0 || launcher_base % 4 != 0 || !super::isa::fits_off22(word_offset as i64) {
        return Err(DevelopmentCompileError::InvalidOutputGeometry);
    }
    let mut launcher = super::isa::Asm64::new();
    launcher.call(word_offset);
    launcher.mov(super::isa::R1, super::isa::R0);
    launcher.movi(super::isa::R0, super::os::SYS_EXIT as i32);
    launcher.trap(0);
    Ok(launcher.to_bytes())
}

#[derive(Debug)]
struct CompilerVirtualLayout {
    tables_base: u64,
    source_base: u64,
    parent_code: u64,
    parent_stack: u64,
    parent_trap: u64,
    child_code: u64,
    child_launcher: u64,
    child_stack: u64,
    child_stack_size: u64,
    child_trap: u64,
}

fn compiler_virtual_layout(
    compiler_len: usize, bootstrap_seed: bool, output_size: u64,
) -> Result<CompilerVirtualLayout, DevelopmentCompileError> {
    compiler_virtual_layout_with_source(compiler_len,bootstrap_seed,output_size,SOURCE_SIZE as u64)
}
fn compiler_virtual_layout_with_source(compiler_len:usize,bootstrap_seed:bool,output_size:u64,source_size:u64)
    -> Result<CompilerVirtualLayout,DevelopmentCompileError> {
    compiler_virtual_layout_with_tables(compiler_len,bootstrap_seed,output_size,source_size,
        BootstrapTables::compiler())
}
fn compiler_virtual_layout_with_tables(compiler_len:usize,bootstrap_seed:bool,output_size:u64,
    source_size:u64,tables:BootstrapTables) -> Result<CompilerVirtualLayout,DevelopmentCompileError> {
    compiler_virtual_layout_with_memory(compiler_len, bootstrap_seed, output_size, source_size,
        tables, CompilerMemory::selected(false)?, "application")
}
fn compiler_virtual_layout_with_memory(compiler_len:usize,bootstrap_seed:bool,output_size:u64,
    source_size:u64,tables:BootstrapTables,memory:CompilerMemory,label:&str)
    -> Result<CompilerVirtualLayout,DevelopmentCompileError> {
    let output_end = (LAYOUT_OUT as u64).checked_add(output_size)
        .ok_or(DevelopmentCompileError::InvalidOutputGeometry)?;
    // The occupied ABI prefix includes source, workspace, and the exact output
    // extent. Reserve every suffix through the existing virtual manager.
    // Measure first, then compare the complete end against the selected policy.
    // isize::MAX is the host representation bound, not a memory reservation.
    let mut parent = VirtualLayoutBuilder::after_image(0, output_end, isize::MAX as u64)
        .map_err(DevelopmentCompileError::Placement)?;
    let source_base=if source_size>SOURCE_SIZE as u64 { parent.reserve(source_size)
        .map_err(DevelopmentCompileError::Placement)?.base } else { LAYOUT_SRC as u64 };
    let tables_base = parent.reserve(tables.capacity())
        .map_err(DevelopmentCompileError::Placement)?.base;
    let parent_code = parent.reserve(compiler_len as u64)
        .map_err(DevelopmentCompileError::Placement)?.base;
    let parent_stack = parent.reserve(memory.supervisor_stack_bytes)
        .map_err(DevelopmentCompileError::Placement)?.base;
    let parent_trap = parent.reserve(CHILD_TRAP_SIZE)
        .map_err(DevelopmentCompileError::Placement)?.base;
    let mut child = VirtualLayoutBuilder::after_image(0, output_end, isize::MAX as u64)
        .map_err(DevelopmentCompileError::Placement)?;
    if source_size>SOURCE_SIZE as u64 { child.reserve(source_size).map_err(DevelopmentCompileError::Placement)?; }
    let child_tables=child.reserve(tables.capacity()).map_err(DevelopmentCompileError::Placement)?;
    if child_tables.base!=tables_base {return Err(DevelopmentCompileError::InvalidBootstrapTables);}
    // All three producers use PC-relative CALL/BCC and register-based returns.
    // Keep a small seed at zero; reserve a disjoint suffix when it outgrows that
    // window. Only data addresses are fixed by the bootstrap ABI. Image size is
    // admitted against the selected bootstrap_output_bytes before this layout.
    let child_code = if bootstrap_seed && compiler_len as u64 <= LAYOUT_SRC as u64 {
        0
    } else {
        child.reserve(compiler_len as u64)
            .map_err(DevelopmentCompileError::Placement)?.base
    };
    // Keep CALL independent of output/source/table sizes. This also reserves
    // the launcher's full mapping so it cannot alias stack, metadata or code.
    let child_launcher = child.reserve(ANKAD_OBJECT_SIZE)
        .map_err(DevelopmentCompileError::Placement)?.base;
    let child_stack = child.reserve(tables.stack_bytes())
        .map_err(DevelopmentCompileError::Placement)?.base;
    let child_trap = child.reserve(CHILD_TRAP_SIZE)
        .map_err(DevelopmentCompileError::Placement)?.base;
    memory.check_virtual(label, parent.next().max(child.next()))?;
    tables.header_with_virtual_limit(tables_base, memory.virtual_bytes)?;
    Ok(CompilerVirtualLayout { tables_base,source_base,parent_code, parent_stack, parent_trap,
        child_code, child_launcher, child_stack, child_stack_size:tables.stack_bytes(), child_trap })
}

#[cfg(test)]
mod virtual_layout_tests {
    use super::*;

    #[test]
    fn tc135_linked_compiler_honors_selected_work_before_publication() {
        use super::super::isa::{Asm64, R0, R1, R2, R3};
        let mut asm = Asm64::new();
        asm.movi(R1, (LAYOUT_OUT / 2) as i32); asm.add(R1, R1, R1);
        asm.movi(R2, 42); asm.st(R2, R1, 0);
        asm.movi(R3, (WS_OUT_POS / 2) as i32); asm.add(R3, R3, R3);
        asm.movi(R2, 8); asm.st(R2, R3, 0);
        asm.movi(R0, super::super::os::SYS_SEAL as i32); asm.trap(0);
        asm.movi(R0, 0); asm.ret();
        let bytes = asm.to_bytes();
        let image = super::super::ankald::AnkaldLinkedImage {
            code_size: bytes.len() as u64, bytes, lit_start: 0, entry: 0, process_slots_observed: 1,
        };
        let run = |limit| run_compiler_with_config(&image.bytes, false, b"probe",
            development_compiler_output_size(), Some(&image), 2, false, BootstrapTables::compiler(),
            application_source_size(),
            CompilerRunConfig { quantum: 7, compile_dispatches: limit, link_dispatches: 1,
                ..CompilerRunConfig::default() });
        match run(3) {
            Err(DevelopmentCompileError::ExecutionBudgetExhausted(detail)) => {
                assert!(detail.contains("compile_dispatches=3/3"), "{detail}");
                assert!(detail.contains("scheduler_rounds=1"), "{detail}");
            }
            _ => panic!("short compiler allowance must refuse before returning output"),
        }
        assert_eq!(run(256).unwrap().image.bytes, 42u64.to_le_bytes());
    }

    #[test]
    fn tc138_compiled_backward_branches_follow_the_real_isa() {
        // Exercise the actual Stage-3 emitter, Rust decoder and linked execution
        // before the much longer complete self-hosting acceptance. The compiler
        // stub publishes a sentinel after loops, continue, switch and a return.
        let authority = super::super::dev_runner::DeveloperExecutionAuthority::provision();
        let ccb = bootstrap_extended_ccb().expect("CC_B construction");
        let seed = compile_c_with_extended_ccb(&ccb,
            include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),
                "/userspace/system/compiler/ankacc2_stage3.c")))
            .expect("CC_B builds current Stage-3");
        let linker = compile_c_with_extended_ccb(&ccb,
            include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),
                "/userspace/system/compiler/ankald.c")))
            .expect("CC_B builds current linker");
        // SYS_SEAL takes the output virtual address in R1. Propagate its result
        // so a refused seal cannot be disguised as successful compiler exit.
        let source = b"int helper(int n){int i=0;for(i=0;i<n;i=i+1){if(i==1)continue;}do{i=i-1;}while(i>3);switch(i){case 3:return 42;default:return 0;}}int main(){*73728=helper(5);*49224=8;return syscall(5,73728,0,0);}";
        let module = compile_bootstrap_aom_stage3(&seed.bytes, source, &authority)
            .expect("Stage-3 emits bootstrap control probe");
        let parsed = super::super::aom::AomModule::parse(&module.bytes)
            .expect("complete bootstrap module");
        let mut backward = 0;
        let mut forward = 0;
        for (index, bytes) in parsed.code.chunks_exact(4).enumerate() {
            let instruction = super::super::isa::decode(u32::from_le_bytes(bytes.try_into().unwrap()));
            if instruction.desc.semantics != super::super::desc::Sem::Branch { continue; }
            let pc = (index * 4) as i64;
            let target = pc + instruction.imm * 4;
            assert!(0 <= target && target < parsed.code.len() as i64,
                "branch pc={pc:#x} displacement={} target={target:#x} code_bytes={}",
                instruction.imm, parsed.code.len());
            backward += usize::from(target < pc);
            forward += usize::from(target > pc);
        }
        assert!(backward > 0 && forward > 0);
        let linked = super::super::ankald::run_ankald(&linker.bytes, &[&module.bytes], "main")
            .expect("link the exact emitted probe");
        let output = compile_bootstrap_aom_with_linked_compiler(&linked, b"probe", &authority)
            .expect("execute compiled branches on the real CPU and Fabric");
        assert_eq!(output.bytes, 42u64.to_le_bytes());
        assert_eq!(output.process_slots_observed, 1);

        // Exercise complete source-bundle members through the guest preprocessor,
        // compiler and linker before the full self-hosting chain. Direct-parser
        // admission alone cannot establish that preprocessing accepts a fixture.
        let preprocessor = compile_c_with_extended_ccb(&ccb,
            include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),
                "/userspace/system/compiler/ankapp.c")))
            .expect("CC_B builds current preprocessor");
        for (label, source, _) in super::super::userspace_rebuild::control_flow_tests::CASES {
            eprintln!("TC138 seed pipeline: {label}: preprocess, compile, link and validate");
            let bundle = super::super::userspace_rebuild::control_flow_tests::bundle(source);
            let effective = super::super::source_bundle::run_ankapp_with_capacity(
                &preprocessor.bytes, &bundle, application_source_size() - 8)
                .unwrap_or_else(|error| panic!("{label}: guest preprocess: {error:?}"));
            let image = compile_c_with_geometry(&seed.bytes, false, &effective.bytes,
                development_compiler_output_size(), None, 2)
                .unwrap_or_else(|error| panic!("{label}: seed compile: {error:?}"));
            super::super::pointer_frames::ValidatedPointerModule::from_aom(&image.bytes)
                .unwrap_or_else(|error| panic!("{label}: protected module: {error:?}"));
            let linked = super::super::ankald::run_ankald(&linker.bytes, &[&image.bytes], "main")
                .unwrap_or_else(|error| panic!("{label}: guest link: {error:?}"));
            assert!(linked.lit_start > 0, "{label}: protected metadata present");
            let checked = super::super::pointer_frames::ValidatedPointerProgram::from_image(
                &linked.bytes[..linked.code_size as usize], &linked.bytes[linked.lit_start as usize..])
                .unwrap_or_else(|error| panic!("{label}: linked protected manifest: {error:?}"));
            assert!(checked.is_some(), "{label}: closed protected program");
        }
    }

    #[test]
    fn tc135_linked_launcher_checks_actual_call_range_and_alignment() {
        use super::super::isa::{decode, OFF22_MIN, OFF22_MAX};
        for base in [0u64, 32 << 20, (1 << 63) - (1 << 25)] {
            for words in [OFF22_MIN, -1, 0, 1, 1 << 19, 572_150, OFF22_MAX] {
                let target = i128::from(base) + i128::from(words) * 4;
                if target < 0 { continue; }
                let bytes = linked_compiler_launcher(base, target as u64, 0).unwrap();
                let call = decode(u32::from_le_bytes(bytes[..4].try_into().unwrap()));
                assert_eq!(call.desc.name, "call");
                assert_eq!(call.imm, words as i64);
            }
        }
        let base = 32u64 << 20;
        for target in [base + 1, base + 2, base + 3, base + 6,
            base + (OFF22_MAX as u64 + 1) * 4,
            (base as i64 + (OFF22_MIN as i64 - 1) * 4) as u64, u64::MAX - 3] {
            assert!(matches!(linked_compiler_launcher(base, target, 0),
                Err(DevelopmentCompileError::InvalidOutputGeometry)), "target={target}");
        }
        assert!(linked_compiler_launcher(base + 1, base, 0).is_err());
        assert!(matches!(linked_compiler_launcher(base, u64::MAX - 7, 8),
            Err(DevelopmentCompileError::InvalidOutputGeometry)));
    }

    #[test]
    fn tc144_linked_producer_uses_selected_memory_and_relative_call() {
        use super::super::isa::{Asm64, R0, R1, R2, R3};
        // Replay the failed construction geometry with a tiny compiler stub.
        // The real source is transported unchanged, but this stub only writes
        // a sentinel, seals output and returns through minted CALL authority.
        let mut asm = Asm64::new();
        asm.movi(R1, (LAYOUT_OUT / 2) as i32); asm.add(R1, R1, R1);
        asm.movi(R2, 42); asm.st(R2, R1, 0);
        asm.movi(R3, (WS_OUT_POS / 2) as i32); asm.add(R3, R3, R3);
        asm.movi(R2, 8); asm.st(R2, R3, 0);
        asm.movi(R0, super::super::os::SYS_SEAL as i32); asm.trap(0);
        asm.movi(R0, 0); asm.ret();
        let entry = 375_768;
        let mut bytes = vec![0; entry as usize];
        bytes.extend_from_slice(&asm.to_bytes());
        let image = super::super::ankald::AnkaldLinkedImage {
            code_size: bytes.len() as u64, bytes, lit_start: 0,
            entry, process_slots_observed: 1,
        };
        let source = super::super::compiler_adapter::producer::SOURCE;
        let source_size = compiler_source_backing_size(source.len()).unwrap();
        let selected = CompilerRunConfig::from_environment().unwrap();
        let layout = compiler_virtual_layout_with_memory(image.bytes.len(), false,
            selected.producer_output_bytes as u64, source_size, BootstrapTables::compiler(),
            CompilerMemory::selected(true).unwrap(), "producer").unwrap();
        assert!(layout.child_launcher >= layout.child_code + image.bytes.len() as u64);
        assert!(layout.child_stack >= layout.child_launcher + ANKAD_OBJECT_SIZE);
        let authority = super::super::dev_runner::DeveloperExecutionAuthority::provision();
        let result = compile_protected_producer_aom(&image, source, &authority).unwrap();
        assert_eq!(result.bytes, 42u64.to_le_bytes());
        assert_eq!(result.process_slots_observed, 1);
    }

    #[test]
    fn tc134_producer_input_limit_preserves_application_admission() {
        let source = vec![b' '; application_source_size() as usize];
        for strict in [false, true] {
            assert!(matches!(run_compiler(&[0; 8], false, &source,
                development_compiler_output_size(), None, 2, strict),
                Err(DevelopmentCompileError::SourceTooLarge)));
        }
        assert!(super::super::compiler_adapter::producer::SOURCE.len() + 8
            <= producer_source_size() as usize);
    }

    #[test]
    fn tc134_bootstrap_exhaustion_is_rejection_and_construction_capacity_fits() {
        let source = include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),
            "/userspace/system/compiler/ankacc2_stage3.c"));
        let ccb = bootstrap_extended_ccb().expect("CC_B construction");
        let seed = compile_c_with_extended_ccb(&ccb, source).expect("CC_B builds Stage-3");
        assert!(matches!(compile_c_with_geometry(&seed.bytes, false, source,
            OUTPUT_SIZE as u64, None, 1),
            Err(DevelopmentCompileError::CompilerRejected(8))),
            "an exhausted output must reject without faulting on read-only source");
        let authority = super::super::dev_runner::DeveloperExecutionAuthority::provision();
        let module = compile_bootstrap_aom_stage3(&seed.bytes, source, &authority)
            .expect("the explicit construction reservation fits exact self-source");
        assert!(module.bytes.len() > OUTPUT_SIZE as usize);
        assert!(module.bytes.len() <= bootstrap_compiler_output_size() as usize);
        assert_eq!(module.process_slots_observed, 2);
    }

    #[test]
    fn adapter_rejects_fetch_of_its_own_sealed_output_without_a_child() {
        use super::super::isa::{Asm64, R0, R1, R2};
        let mut asm = Asm64::new();
        asm.movi(R1, LAYOUT_OUT as i32); asm.movi(R2, 0); asm.st(R2, R1, 0);
        asm.movi(R0, super::super::os::SYS_SEAL as i32); asm.trap(0);
        let call_at = asm.to_bytes().len();
        asm.call(0); asm.movi(R0, 0); asm.ret();
        let length = asm.to_bytes().len();
        let layout = compiler_virtual_layout(length, false, development_compiler_output_size()).unwrap();
        let target = LAYOUT_OUT as i64 - layout.child_code as i64 - call_at as i64;
        let mut call = Asm64::new(); call.call((target / 4) as i32);
        asm.words_mut()[call_at / 4] = call.words_mut()[0];
        let bytes = asm.to_bytes();
        let image = super::super::ankald::AnkaldLinkedImage {
            code_size: bytes.len() as u64, bytes, lit_start: 0, entry: 0, process_slots_observed: 1,
        };
        assert!(matches!(compile_for_adapter(&image, b"probe"),
            Err(DevelopmentCompileError::CompileCommandExecutedOutput)));
    }

    #[test]
    fn p106_bootstrap_profile_is_enabled_on_both_edges_but_not_ordinary_aom() {
        use super::super::isa::{Asm64, R0, R1, R2, R3};
        // A tiny guest compiler observes the control word through Fabric and
        // emits it as sealed output. No CC_B bootstrap is needed for this ABI
        // regression: exercise both real execution bridges directly.
        let mut asm = Asm64::new();
        asm.movi(R3, (WS_AC2_BOOTSTRAP_WORD_DEREF / 2) as i32);
        asm.add(R3, R3, R3);
        asm.ld(R2, R3, 0);
        asm.movi(R1, (LAYOUT_OUT / 2) as i32);
        asm.add(R1, R1, R1);
        asm.st(R2, R1, 0);
        asm.movi(R3, (WS_OUT_POS / 2) as i32);
        asm.add(R3, R3, R3);
        asm.movi(R2, 8);
        asm.st(R2, R3, 0);
        asm.movi(R0, super::super::os::SYS_SEAL as i32);
        asm.trap(0);
        asm.movi(R1, 0);
        asm.movi(R0, super::super::os::SYS_EXIT as i32);
        asm.trap(0);
        let bytes = asm.to_bytes();
        let authority = super::super::dev_runner::DeveloperExecutionAuthority::provision();
        let ordinary = compile_c_to_aom_stage3(&bytes, b"probe").unwrap();
        assert_eq!(ordinary.bytes, 0u64.to_le_bytes());
        let first_edge = compile_bootstrap_aom_stage3(&bytes, b"probe", &authority).unwrap();
        assert_eq!(first_edge.bytes, 1u64.to_le_bytes());
        let linked = super::super::ankald::AnkaldLinkedImage {
            code_size: bytes.len() as u64, bytes, lit_start: 0,
            entry: 0, process_slots_observed: 1,
        };
        let second_edge = compile_bootstrap_aom_with_linked_compiler(&linked, b"probe", &authority).unwrap();
        assert_eq!(second_edge.bytes, 1u64.to_le_bytes());
        let application = compile_application_aom_with_linked_compiler(&linked, b"probe", &authority).unwrap();
        assert_eq!(application.bytes, 0u64.to_le_bytes());
    }

    #[test]
    fn p106_linked_compiler_uses_nonzero_entry_and_protected_return() {
        use super::super::isa::{Asm64, R0, R1, R2, R3};
        let mut asm = Asm64::new();
        asm.halt(); asm.halt(); // Decoys at zero/four; linked entry is eight.
        asm.movi(R1, (LAYOUT_OUT / 2) as i32);
        asm.add(R1, R1, R1);
        asm.movi(R2, 42);
        asm.st(R2, R1, 0);
        asm.movi(R3, (WS_OUT_POS / 2) as i32);
        asm.add(R3, R3, R3);
        asm.movi(R2, 8);
        asm.st(R2, R3, 0);
        asm.movi(R0, 5); // SYS_SEAL(output)
        asm.trap(0);
        asm.movi(R0, 0);
        asm.ret(); // Must consume return authority minted by the launcher CALL.
        let bytes = asm.to_bytes();
        let image = super::super::ankald::AnkaldLinkedImage {
            code_size: bytes.len() as u64, bytes, lit_start: 0,
            entry: 8, process_slots_observed: 1,
        };
        let authority = super::super::dev_runner::DeveloperExecutionAuthority::provision();
        let result = compile_bootstrap_aom_with_linked_compiler(&image, b"probe", &authority).unwrap();
        assert_eq!(result.bytes, 42u64.to_le_bytes());
        assert_eq!(result.process_slots_observed, 1);
        let mut wrong_entry = image; wrong_entry.entry = 0;
        assert!(compile_bootstrap_aom_with_linked_compiler(&wrong_entry, b"probe", &authority).is_err());
    }

    #[test]
    fn protected_aom_transport_excludes_downward_compiler_scratch() {
        use super::super::isa::{Asm64,R0,R1,R2,R3};
        let mut asm=Asm64::new();
        asm.movi(R1,(LAYOUT_OUT/2) as i32);asm.add(R1,R1,R1);
        asm.movi(R2,42);asm.st(R2,R1,0);
        asm.movi(R3,(WS_OUT_POS/2) as i32);asm.add(R3,R3,R3);
        asm.movi(R2,8);asm.st(R2,R3,0);
        asm.movi(R3,(WS_LIT_POS/2) as i32);asm.add(R3,R3,R3);
        asm.movi(R2,131048);asm.add(R2,R2,R2);asm.st(R2,R3,0);
        asm.movi(R0,5);asm.trap(0);asm.movi(R0,0);asm.ret();
        let bytes=asm.to_bytes();
        let image=super::super::ankald::AnkaldLinkedImage{code_size:bytes.len() as u64,bytes,lit_start:0,entry:0,process_slots_observed:1};
        let authority=super::super::dev_runner::DeveloperExecutionAuthority::provision();
        let result=compile_protected_application_aom_with_linked_compiler(&image,b"probe",&authority).unwrap();
        assert_eq!(result.bytes,42u64.to_le_bytes());
    }

    #[test]
    fn extended_bootstrap_layout_separates_output_code_stack_and_trap() {
        let size = development_compiler_output_size();
        let layout = compiler_virtual_layout(114_688, false, size).unwrap();
        let output_end = LAYOUT_OUT as u64 + size;
        assert!(output_end <= layout.parent_code);
        assert!(layout.parent_code + 114_688 <= layout.parent_stack);
        assert!(layout.parent_stack + CompilerMemory::selected(false).unwrap().supervisor_stack_bytes <= layout.parent_trap);
        assert!(output_end <= layout.child_code);
        assert!(layout.child_code + 114_688 <= layout.child_stack);
        assert!(layout.child_stack + STACK_SIZE as u64 <= layout.child_trap);
    }
    #[test]
    fn enlarged_exact_source_is_disjoint_from_compiler_and_output() {
        let layout=compiler_virtual_layout_with_source(180_000,false,development_compiler_output_size(),application_source_size()).unwrap();
        assert!(layout.source_base>=LAYOUT_OUT as u64+development_compiler_output_size());
        assert!(layout.source_base+application_source_size()<=layout.parent_code);
        assert!(layout.source_base+application_source_size()<=layout.child_code);
    }
    #[test]
    fn tc143_seed_layout_relocates_growth_without_moving_fixed_data() {
        let layout = compiler_virtual_layout(0x6000, true, development_compiler_output_size()).unwrap();
        assert_eq!(layout.child_code, 0);
        assert!(layout.child_stack >= LAYOUT_OUT as u64 + development_compiler_output_size());
        let tables = BootstrapTables::compiler();
        for source_size in [SOURCE_SIZE as u64, SOURCE_SIZE as u64 + PLACEMENT_PAGE_SIZE] {
            for bytes in [LAYOUT_SRC as usize, LAYOUT_SRC as usize + 4, LAYOUT_WS as usize + 4] {
                let layout = compiler_virtual_layout_with_tables(bytes, true,
                    development_compiler_output_size(), source_size, tables).unwrap();
                if bytes <= LAYOUT_SRC as usize {
                    assert_eq!(layout.child_code, 0);
                } else {
                    assert_eq!(layout.child_code, layout.parent_code);
                    assert!(layout.child_code >= layout.tables_base + tables.capacity());
                }
                assert_eq!(layout.source_base == LAYOUT_SRC as u64, source_size <= SOURCE_SIZE as u64);
                assert!(layout.child_code + bytes as u64 <= layout.child_stack);
                assert!(layout.child_stack + layout.child_stack_size <= layout.child_trap);
                assert!(layout.parent_code + bytes as u64 <= layout.parent_stack);
            }
        }
        assert!(compiler_virtual_layout(CompilerMemory::selected(false).unwrap().virtual_bytes as usize, true,
            OUTPUT_SIZE as u64).is_err());
    }
}

#[cfg(test)]
#[path = "dev_compiler/bootstrap_tables_tests.rs"]
mod bootstrap_tables_tests;

#[cfg(test)]
#[path = "dev_compiler/seed_source_tests.rs"]
mod seed_source_tests;

#[cfg(test)]
#[path = "dev_compiler/fp03_tests.rs"]
mod fp03_tests;
