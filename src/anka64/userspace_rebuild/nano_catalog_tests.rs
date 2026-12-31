//! TC196. The native reference is comparison data only. Publish the exact
//! admitted guest link and exercise five fresh application instances.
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
#[ignore = "run scripts/check-anka110-nano-catalog-runtime.sh --probe"]
fn tc196_protected_nano_catalog() {
    let dir = PathBuf::from(std::env::var_os("TC196_INPUTS").expect("TC196 fixture directory"));
    let order = fs::read_to_string(dir.join("order.txt")).unwrap();
    let names: Vec<_> = order.lines().collect();
    assert_eq!(names, vec!["probe", "gettext", "catalogs", "locale", "errno"]);
    let profile = ApplicationLinkProfile::Large;
    let config = DevelopmentRunConfig::from_environment().unwrap();
    let inputs: Vec<_> = names.iter().enumerate().map(|(i, name)| {
        let data = fs::read(dir.join(format!("{i}.aom"))).unwrap();
        ValidatedPointerModule::from_aom_with_limit(&data, profile.module_limit())
            .unwrap_or_else(|e| panic!("TC196 admission {name}: {e:?}"))
    }).collect();
    let reference = fs::read(dir.join("reference.bin")).unwrap();
    let code: usize = inputs.iter().map(|m| m.module().code.len()).sum();
    let program = ValidatedPointerProgram::from_image(
        &reference[..code], &reference[(code + 7) & !7..],
    ).unwrap().unwrap();
    let peak = program.frames.iter().map(|f| f.locals.len()).max().unwrap();
    let largest = program.frames.iter().map(|f| f.size).max().unwrap();
    let policy = crate::anka64::structures::StructureLimits::from_environment().unwrap();
    eprintln!("TC196 code={code} largest frame={largest} locals={peak} stack={}", config.child_stack_size);
    assert!(largest <= config.child_stack_size && peak <= policy.tracked_objects);
    assert!(peak + program.literals.len() + program.statics.objects.len() <= policy.application_live_locals);
    let linker = crate::anka64::ankald_tests::ankald_image();
    let mut output = ankald::run_application_ankald_for_publication(&linker.bytes, &inputs, profile)
        .expect("TC196 guest link");
    assert_eq!(output.link_profile, profile.wire());
    assert_eq!(output.image.code_size, code as u64);
    assert!(output.image.bytes == reference, "TC196 guest link differs from reference");
    let artifact = publish_linked_image(&mut output.fabric, &mut output.placement,
        "tc196-nano_catalog", &output.image).unwrap();
    let mut registry = DevelopmentArtifactRegistry::new();
    registry.register_linked_application(&output.fabric, &artifact).unwrap();
    let authority = DeveloperExecutionAuthority::provision();
    let grant = dev_runner::DeveloperInputAuthority::provision();
    // After successful lookups, reject writes to hits and roots and an unterminated input.
    for (mode, expected) in [
        (b'R', ProcessResult::Exited(42)),
        (b'W', ProcessResult::ProtectionFault),
        (b'D', ProcessResult::ProtectionFault),
        (b'U', ProcessResult::ProtectionFault),
        (b'R', ProcessResult::Exited(42)),
    ] {
        let report = dev_runner::run_accounted_c_application_with_input(
            &registry, &authority, Some(&grant), &mut output.fabric, &mut output.placement,
            config, &[mode],
        ).expect("TC196 protected launch");
        let pass = char::from(mode);
        eprintln!("TC196 run={pass} result={:?} layout={:?}", report.child_result, report.child_layout);
        assert_eq!(report.child_result, expected, "see scripts/fixtures/nano-catalog/probe.c");
        assert!(report.byte_output.is_empty());
        assert_eq!(report.presented_code_permissions, Permissions::RX);
        assert_eq!(report.presented_literal_permissions, Some(Permissions::READ));
    }
    eprintln!("TC196 protected nano_catalog passed");
}

#[test]
#[ignore = "TC196 exact CC2 fixed point and both guest compilation paths"]
fn tc196_guest_nano_catalog() {
    use super::compiler_cases::{self, Case, Outcome::Exit};
    use std::sync::OnceLock;
    // Freeze generated resources once for both passes of the shared static case harness.
    static GENERATED: OnceLock<(Vec<u8>, Vec<u8>)> = OnceLock::new();
    static MODULES: OnceLock<[&'static [u8]; 5]> = OnceLock::new();
    let dir = PathBuf::from(std::env::var_os("TC196_INPUTS").expect("TC196 fixture directory"));
    let inputs = GENERATED.get_or_init(|| (
        fs::read(dir.join("probe.c")).unwrap(),
        fs::read(dir.join("catalogs.c")).unwrap(),
    ));
    let modules = MODULES.get_or_init(|| [
        &inputs.0[..],
        include_bytes!("../../../userspace/lib/gettext.c"),
        &inputs.1[..],
        include_bytes!("../../../userspace/lib/locale.c"),
        include_bytes!("../../../userspace/lib/errno.c"),
    ]);
    let cases: &[Case] = &[("nano linked GNU MO", Exit, modules)];
    compiler_cases::run_cases("TC196", "tc196-abi2", cases, super::gettext_tests::bundle, true);
}
