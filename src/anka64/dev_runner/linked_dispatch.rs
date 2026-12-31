//! Protected developer execution. All application admission stays in Anka.
use super::*;
use crate::anka64::{
    ankald,
    core::dispatch::{Completion, Driver, Instruction},
    dev_shell::DeveloperIngressAuthority,
    pointer_frames::ValidatedPointerModule,
};

pub(crate) type Resume = Box<dyn FnMut(Instruction) -> Completion + Send>;

pub(crate) fn run_callable_stepped(
    registry: &DevelopmentArtifactRegistry,
    authority: &DeveloperExecutionAuthority,
    fabric: &mut Fabric,
    placement: &mut PhysicalPlacementManager,
    config: DevelopmentRunConfig,
    resume: Resume,
    console: Option<ConsoleInput<'_>>,
) -> Result<DevelopmentRunReport, DevelopmentRunError> {
    run_callable_clocked(registry, authority, fabric, placement, config, resume, console, None)
}

fn run_callable_clocked(
    registry: &DevelopmentArtifactRegistry,
    authority: &DeveloperExecutionAuthority,
    fabric: &mut Fabric,
    placement: &mut PhysicalPlacementManager,
    config: DevelopmentRunConfig,
    resume: Resume,
    console: Option<ConsoleInput<'_>>,
    clock: Option<ClockAuthority>,
) -> Result<DevelopmentRunReport, DevelopmentRunError> {
    let input = match console {
        Some(ConsoleInput::Image(_, bytes)) => {
            if bytes.len() > super::super::os::application_run::INPUT_BYTES {
                return Err(DevelopmentRunError::InputTooLarge);
            }
            Some(bytes)
        }
        _ => None,
    };
    let mut prepared = prepare_run(
        registry,
        authority,
        fabric,
        placement,
        "rebuilt-application",
        config,
    )?;
    prepared.clock = clock;
    prepared.dispatch = Some(
        Driver::new(prepared.artifact.key, prepared.artifact.code_size, resume)
            .callable(prepared.artifact.entry),
    );
    execute_prepared_run(
        fabric,
        placement,
        prepared,
        config,
        input,
        true,
        console.is_some(),
    )
}

/// A finite input image requires its own developer authority, even at EOF.
#[derive(Clone, Copy)]
pub enum ConsoleInput<'a> {
    Absent,
    Image(&'a DeveloperInputAuthority, &'a [u8]),
}

/// Explicit local developer ingress. Run the guest linker, check its result
/// against every input and publish the validated image in a fresh bounded Fabric.
/// This path cannot create a rebuild receipt or authorize hosted boot.
pub fn run_development_modules_stepped(
    _ingress: &DeveloperIngressAuthority,
    execution: &DeveloperExecutionAuthority,
    linker: &[u8],
    modules: &[&[u8]],
    config: DevelopmentRunConfig,
    resume: impl FnMut(Instruction) -> Completion + Send + 'static,
) -> Result<DevelopmentRunReport, String> {
    run_development_console_stepped(
        _ingress,
        execution,
        linker,
        modules,
        config,
        ConsoleInput::Absent,
        resume,
    )
}

/// Apply the kernel's bounded application policy before the first child step.
pub fn run_development_console_stepped(
    _ingress: &DeveloperIngressAuthority,
    execution: &DeveloperExecutionAuthority,
    linker: &[u8],
    modules: &[&[u8]],
    config: DevelopmentRunConfig,
    console: ConsoleInput<'_>,
    resume: impl FnMut(Instruction) -> Completion + Send + 'static,
) -> Result<DevelopmentRunReport, String> {
    run_development_console_clocked_stepped(
        _ingress, execution, linker, modules, config, console, None, resume,
    )
}

/// TC211. Existing callers receive no clock. Only the launcher selects a source.
pub fn run_development_console_clocked_stepped(
    _ingress: &DeveloperIngressAuthority,
    execution: &DeveloperExecutionAuthority,
    linker: &[u8],
    modules: &[&[u8]],
    config: DevelopmentRunConfig,
    console: ConsoleInput<'_>,
    clock: Option<ClockAuthority>,
    resume: impl FnMut(Instruction) -> Completion + Send + 'static,
) -> Result<DevelopmentRunReport, String> {
    if matches!(console,ConsoleInput::Image(_, bytes) if bytes.len() > super::super::os::application_run::INPUT_BYTES)
    {
        return Err("input exceeds application limit".into());
    }
    let inputs = modules
        .iter()
        .map(|m| ValidatedPointerModule::from_aom(m))
        .collect::<Result<Vec<_>, _>>()
        .map_err(|e| format!("module admission {e:?}"))?;
    // The linker retains compiler transactions. A bounded application needs
    // its own trace capacity, heap and process identities, as in published/execution.rs.
    let image =
        ankald::run_protected_ankald(linker, &inputs).map_err(|e| format!("guest link {e:?}"))?;
    let mut fabric = Fabric::with_application_heap(0x1000000).map_err(|e| format!("heap {e:?}"))?;
    if !fabric.application_run_storage_ok() {
        return Err("application storage".into());
    }
    let mut placement =
        PhysicalPlacementManager::new(0x10000, 0x700000).map_err(|e| format!("placement {e:?}"))?;
    let result = (|| {
        let artifact =
            ankald::publish_linked_image(&mut fabric, &mut placement, "qemu-application", &image)
                .map_err(|e| format!("publication {e:?}"))?;
        let mut registry = DevelopmentArtifactRegistry::new();
        registry
            .register_linked_application(&fabric, &artifact)
            .map_err(|e| format!("registration {e:?}"))?;
        run_callable_clocked(
            &registry,
            execution,
            &mut fabric,
            &mut placement,
            config,
            Box::new(resume),
            Some(console),
            clock,
        )
        .map_err(|e| format!("execution {e:?}"))
    })();
    fabric.scrub_retired_private_memory();
    result
}
