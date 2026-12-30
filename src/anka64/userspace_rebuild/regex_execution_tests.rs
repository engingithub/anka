//! TC185. Native differential fixtures are inputs, never executable authority.
//! A real guest ankald must reproduce the image before protected publication.
use super::*;
use crate::anka64::{
    ankald::{self, ApplicationLinkProfile},
    calls::CallMetadata,
    compiler_adapter::producer::PreparedProducer,
    compiler_run_config::CompilerRunConfig,
    dev_runner::{self, DevelopmentRunConfig},
    os::{compiler_retry::service::RebuildService, ProcessResult},
    placement::VirtualLayoutBuilder,
    pointer_frames::{FrameError, FrameManifest, ValidatedPointerModule, ValidatedPointerProgram},
    source_bundle::SourceBundleMember,
    state::Permissions,
};
use std::{fs, path::PathBuf, time::Instant};

fn directory() -> PathBuf {
    PathBuf::from(std::env::var_os("TC185_INPUTS").expect("use check-anka110-regex-execution-runtime.sh"))
}

fn order() -> Vec<String> {
    let names: Vec<_> = fs::read_to_string(directory().join("order.txt")).unwrap()
        .lines().map(str::to_owned).collect();
    assert_eq!(names.first().map(String::as_str), Some("regex"));
    assert_eq!(names.last().map(String::as_str), Some("consumer"));
    assert_eq!(names.iter().collect::<std::collections::BTreeSet<_>>().len(), names.len());
    names
}

fn input(index: usize) -> Vec<u8> {
    fs::read(directory().join(format!("{index}.aom"))).unwrap()
}

fn check_work(label: &str, calls: &CallMetadata, code: &[u8], frames: &[FrameManifest],
              imports: &std::collections::BTreeSet<u64>) {
    let selected = CompilerRunConfig::from_environment().unwrap();
    let used = calls.validate_counted(code, frames, selected, imports)
        .unwrap_or_else(|e| panic!("TC185 {label} call validation: {e:?}"));
    let check = |steps| calls.validate(code, frames,
        CompilerRunConfig { call_validation_steps: steps, ..selected }, imports);
    let exact = usize::try_from(used).unwrap();
    eprintln!("TC185 {label} call validation steps={exact} selected={}", selected.call_validation_steps);
    assert_eq!(check(1_000_000), Err(FrameError::Capacity), "former policy");
    assert_eq!(check(exact), Ok(()));
    assert_eq!(check(exact - 1), Err(FrameError::Capacity));
    let mut malformed = calls.clone();
    malformed.modules[0].sites[0].pc = 0;
    assert_eq!(malformed.validate(code, frames, selected, imports), Err(FrameError::Manifest));
}

// Exercise the actual application registry before spending a guest link.
// Use an isolated Fabric. No reference bytes are ever published or executed.
fn check_frame_pressure(inputs: &[ValidatedPointerModule], program: &ValidatedPointerProgram,
                        stack_bytes: u64) {
    use crate::anka64::{
        core::PointerMachineError,
        fabric::request,
        scoped_pointers::PointerError,
        state::{AccessKind, AgentId, AgentKind, CoreId, ObjectKind, Width},
    };
    let mut fabric = Fabric::with_application_heap(0x1000000).expect("TC185 application heap");
    let domain = fabric.create_domain();
    let cpu = AgentId(0);
    fabric.register_agent(cpu, AgentKind::Cpu(CoreId(0)), domain);
    let stack = fabric.alloc_object("tc185-frame-check", stack_bytes, ObjectKind::Memory);
    assert!(fabric.place_object(stack, 0x10000));
    fabric.grant(domain, stack, 0, stack_bytes, Permissions::RW).unwrap();
    assert!(fabric.protect_pointer_stack(stack, 7, domain));
    let mut cursor = stack_bytes;
    let mut active = Vec::new();
    let mut live = 0;
    for name in ["main", "regexec", "re_search_internal", "check_matching", "transit_state",
                 "build_trtable", "group_nodes_into_DFAstates", "bitset_set_all"] {
        let module = if name == "main" { inputs.last().unwrap() } else { &inputs[0] };
        let entry = module.module().symbol(name).unwrap().value;
        let frame = module.frames().iter().find(|f| f.entry == entry).unwrap();
        cursor = cursor.checked_sub(frame.size).expect("TC185 child_stack_size");
        let address = 0x10000 + cursor;
        let mut whole = request(cpu, domain, stack, cursor, Width::Byte, AccessKind::Read);
        whole.length = frame.size;
        let locals = || frame.locals.iter().map(|local| {
            let mut r = whole;
            r.offset += local.offset;
            r.length = local.length;
            (r, address + local.offset, local.writable)
        }).collect::<Vec<_>>();
        let n = frame.locals.len();
        let selected = fabric.structure_limits.tracked_objects;
        assert!(n <= selected, "{name} needs {n} registrations, tracked_objects={selected}");
        if name == "build_trtable" {
            for limit in [4096, n - 1] {
                fabric.structure_limits.tracked_objects = limit;
                assert!(matches!(fabric.issue_pointer_frame(7, whole, address, locals()),
                    Err(PointerMachineError::Pointer(PointerError::InvalidRange))));
            }
            fabric.structure_limits.tracked_objects = n;
        }
        active.push(fabric.issue_pointer_frame(7, whole, address, locals()).unwrap());
        fabric.structure_limits.tracked_objects = selected;
        live += n;
    }
    // Literal and static identities coexist with automatic frames. Heap
    // demand and callable lifetimes are still checked by both real launches.
    let persistent = program.literals.len() + program.statics.objects.len();
    fabric.scoped_pointers.preflight_frame(persistent).expect("TC185 persistent slots");
    eprintln!("TC185 frames live={live} persistent={persistent} stack={} tracked_objects={} application_live_locals={}",
        stack_bytes - cursor, fabric.structure_limits.tracked_objects,
        fabric.structure_limits.application_live_locals);
    for (scope, locals) in active.into_iter().rev() {
        fabric.retire_pointer_frame(scope, &locals).unwrap();
    }
}

#[test]
#[ignore = "TC185 pinned modules, real guest linker and protected regex execution"]
fn tc185_protected_regex() {
    let start = Instant::now();
    let profile = ApplicationLinkProfile::Large;
    let limit = profile.module_limit();
    let config = DevelopmentRunConfig::from_environment().unwrap();
    let names = order();
    let inputs: Vec<_> = names.iter().enumerate().map(|(i, name)| {
        let bytes = input(i);
        eprintln!("TC185 admission {i} {name} bytes={} limit={limit}", bytes.len());
        ValidatedPointerModule::from_aom_with_limit(&bytes, limit)
            .unwrap_or_else(|e| panic!("TC185 admission {name}: {e:?}"))
    }).collect();
    let regex = &inputs[0];
    let imports = regex.module().relocations.iter().map(|r| r.offset).collect();
    check_work("regex", regex.calls(), &regex.module().code, regex.frames(), &imports);
    let reference = fs::read(directory().join("reference.bin")).unwrap();
    let size = reference.len() as u64;
    assert!(size <= limit);
    // Check the untrusted reference without publishing it. Guest ankald
    // still runs below and its output undergoes full independent validation.
    {
        let code_size: usize = inputs.iter().map(|m| m.module().code.len()).sum();
        let program = ValidatedPointerProgram::from_image(&reference[..code_size],
            &reference[(code_size + 7) & !7..]).unwrap().unwrap();
        check_frame_pressure(&inputs, &program, config.child_stack_size);
        check_work("linked", &program.calls, &program.code, &program.frames,
                   &std::collections::BTreeSet::new());
    }
    let layout = VirtualLayoutBuilder::after_image(0, size, config.virtual_limit).unwrap();
    let end = layout.layout_start();
    assert!(VirtualLayoutBuilder::after_image(0, size, end-1).is_err());
    assert!(VirtualLayoutBuilder::after_image(0, size, end).is_ok());
    eprintln!("TC185 guest link modules={} image={size} virtual={} elapsed={:?}",
        names.len(), config.virtual_limit, start.elapsed());
    let linker = crate::anka64::ankald_tests::ankald_image();
    let mut output = ankald::run_application_ankald_for_publication(
        &linker.bytes, &inputs, profile).expect("TC185 guest ankald or trusted link validation");
    assert_eq!(output.link_profile, profile.wire());
    assert!(output.image.bytes == reference, "TC185 guest and native linked images differ");
    assert_ne!(output.image.entry, 0);
    let artifact = publish_linked_image(&mut output.fabric, &mut output.placement,
        "tc185-regex", &output.image).unwrap();
    let mut registry = DevelopmentArtifactRegistry::new();
    registry.register_linked_application(&output.fabric, &artifact).unwrap();
    let exec = DeveloperExecutionAuthority::provision();
    eprintln!("TC185 protected launch entry={:#x} code={} elapsed={:?}",
        output.image.entry, output.image.code_size, start.elapsed());
    for pass in 1..=2 {
        let report = dev_runner::run_registered_c_application_with_config(
            &registry, Some(&exec), &mut output.fabric, &mut output.placement,
            "rebuilt-application", config).expect("TC185 protected launch");
        eprintln!("TC185 run={pass} result={:?} layout={:?} elapsed={:?}",
            report.child_result, report.child_layout, start.elapsed());
        assert_eq!(report.child_result, ProcessResult::Exited(42),
            "1=regcomp failed, 2=regexec failed, 3=unexpected match range");
        assert!(report.byte_output.is_empty());
        assert_eq!(report.presented_code_permissions, Permissions::RX);
        assert_eq!(report.presented_literal_permissions, Some(Permissions::READ));
    }
    eprintln!("TC185 protected regex passed");
}

#[test]
#[ignore = "TC185 exact CC2 lineage and both guest compilers on the expanded consumer"]
fn tc185_consumer_both_paths() {
    let start = Instant::now();
    let expected = input(order().len()-1);
    let source = fs::read(directory().join("consumer.i")).unwrap();
    let bundle = SourceBundle::new("/main.c",
        [SourceBundleMember::new("/main.c", source).unwrap()]).unwrap();
    let exec = DeveloperExecutionAuthority::provision();
    let auth = RebuildPublicationAuthority::provision();
    let lineage = crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(
        Some(&exec),
        include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),
        include_bytes!("../../../userspace/system/compiler/ankapp.c"),
        include_bytes!("../../../userspace/system/compiler/ankald.c"),
    ).unwrap();
    assert_eq!(lineage.aom_1, lineage.aom_2);
    assert_ne!(lineage.cc2_1_key.object, lineage.cc2_2_key.object);
    lineage.application_tools().unwrap();
    assert!(crate::anka64::cc2_fixed_point::linked_compilers_identical(&lineage.cc2_1, &lineage.cc2_2));
    eprintln!("TC185 exact fixed point AOM={} elapsed={:?}", lineage.aom_1.len(), start.elapsed());
    {
        let mut store = RebuildArtifactStore::new();
        let epoch = store.compile_module(store.epoch(), &lineage, &bundle,
            Some(&exec), Some(&auth)).unwrap();
        assert!(store.artifact_bytes(epoch).unwrap() == expected.as_slice(), "Stage3 consumer drift");
    }
    eprintln!("TC185 Stage3 matched {} bytes", expected.len());
    let producer = PreparedProducer::build(&lineage, &exec).unwrap();
    let mut service = RebuildService::new_with_prepared_producer(&lineage, &exec, &producer).unwrap();
    let run = service.kernel.fabric.compiler_run_config;
    let job = service.submit(&bundle, run.application_output_bytes as u64,
        run.compile_dispatches as u64, &exec, &auth).unwrap();
    let epoch = loop {
        if let Some(epoch) = service.poll(job, &exec, &auth).unwrap() { break epoch; }
    };
    let length = service.kernel.compiler_publication_receipt(epoch).unwrap().length;
    assert_eq!(length, expected.len() as u64);
    // The publication read API permits up to one page at a time.
    let mut actual = vec![0; expected.len()];
    let mut offset = 0;
    for chunk in actual.chunks_mut(crate::anka64::placement::PLACEMENT_PAGE_SIZE as usize) {
        service.kernel.read_compiler_publication(epoch, offset, chunk).unwrap();
        offset += chunk.len() as u64;
    }
    assert!(actual == expected, "ABI2 consumer drift");
    eprintln!("TC185 both paths matched consumer bytes={} elapsed={:?}", length, start.elapsed());
}
