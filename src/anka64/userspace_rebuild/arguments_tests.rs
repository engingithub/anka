//! TC213. The native reference is comparison data only. Publish the exact
//! admitted guest link and exercise fresh application instances.
use super::*;
use crate::anka64::{
    ankald::{self, ApplicationLinkProfile},
    dev_runner::{self, DevelopmentRunConfig},
    os::ProcessResult,
    pointer_frames::{ValidatedPointerModule, ValidatedPointerProgram},
    state::Permissions,
};
use std::{fs, path::PathBuf};

#[test]
#[ignore = "run scripts/check-anka110-arguments-runtime.sh --probe"]
fn tc213_protected_arguments() {
    let dir = PathBuf::from(std::env::var_os("TC213_INPUTS").expect("TC213 fixture directory"));
    let order = fs::read_to_string(dir.join("order.txt")).unwrap();
    let names: Vec<_> = order.lines().collect();
    assert_eq!(names.len(), 3);
    assert_eq!(names[0], "getopt");
    assert_eq!(names[1], "arguments_probe");
    let profile = ApplicationLinkProfile::Large;
    let config = DevelopmentRunConfig::from_environment().unwrap();
    let inputs: Vec<_> = names.iter().enumerate().map(|(i, name)| {
        let data = fs::read(dir.join(format!("{i}.aom"))).unwrap();
        ValidatedPointerModule::from_aom_with_limit(&data, profile.module_limit())
            .unwrap_or_else(|e| panic!("TC213 admission {name}: {e:?}"))
    }).collect();
    let reference = fs::read(dir.join("reference.bin")).unwrap();
    let code: usize = inputs.iter().map(|m| m.module().code.len()).sum();
    let program = ValidatedPointerProgram::from_image(
        &reference[..code], &reference[(code + 7) & !7..],
    ).unwrap().unwrap();
    let peak = program.frames.iter().map(|f| f.locals.len()).max().unwrap();
    let largest = program.frames.iter().map(|f| f.size).max().unwrap();
    let policy = crate::anka64::structures::StructureLimits::from_environment().unwrap();
    eprintln!("TC213 code={code} largest frame={largest} locals={peak} stack={}", config.child_stack_size);
    assert!(largest <= config.child_stack_size && peak <= policy.tracked_objects);
    assert!(peak + program.literals.len() + program.statics.objects.len() <= policy.application_live_locals);
    let linker = crate::anka64::ankald_tests::ankald_image();
    let mut output = ankald::run_application_ankald_for_publication(&linker.bytes, &inputs, profile)
        .expect("TC213 guest link");
    assert_eq!(output.link_profile, profile.wire());
    assert_eq!(output.image.code_size, code as u64);
    assert!(output.image.bytes == reference, "TC213 guest link differs from reference");
    let artifact = publish_linked_image(&mut output.fabric, &mut output.placement,
        "tc213-arguments", &output.image).unwrap();
    let mut registry = DevelopmentArtifactRegistry::new();
    registry.register_linked_application(&output.fabric, &artifact).unwrap();
    let authority = DeveloperExecutionAuthority::provision();
    let input = dev_runner::DeveloperInputAuthority::provision();
    assert_eq!(names[2], "arguments");
    let full: &[&[u8]] = &[b"nano", b"file", b"-T8", b"", b"\xff"];
    for mode in *b"DXPPD" {
        let (grant, expected) = match mode {
            b'X' => (Some(dev_runner::ArgumentAuthority::provision(&[b"x"], 1, 2).unwrap()), 37),
            b'P' => (Some(dev_runner::ArgumentAuthority::provision(full, 5, 17).unwrap()), 42),
            _ => (None, 125),
        };
        // A plausible stdin image cannot stand in for a grant.
        let stdin: Option<(&dev_runner::DeveloperInputAuthority, &[u8])> = match mode {
            b'X' => None,
            b'P' => Some((&input, b"!")),
            _ => Some((&input, b"x\0")),
        };
        let report = dev_runner::run_accounted_c_application_with_arguments(
            &registry, &authority, &mut output.fabric, &mut output.placement,
            config, stdin, None, None, grant,
        ).expect("TC213 protected launch");
        eprintln!("TC213 run={} result={:?} layout={:?}", char::from(mode), report.child_result, report.child_layout);
        assert_eq!(report.child_result, ProcessResult::Exited(expected), "see arguments_probe.c");
        assert!(report.byte_output.is_empty());
        assert_eq!(report.presented_code_permissions, Permissions::RX);
        assert_eq!(report.presented_literal_permissions, Some(Permissions::READ));
    }
    eprintln!("TC213 protected arguments passed");
}
