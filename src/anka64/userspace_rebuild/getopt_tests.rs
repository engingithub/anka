//! TC188. The native reference is comparison data only. Publish the exact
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
#[ignore = "run scripts/check-anka110-getopt-runtime.sh --probe"]
fn tc188_protected_getopt() {
    let dir = PathBuf::from(std::env::var_os("TC188_INPUTS").expect("TC188 fixture directory"));
    let order = fs::read_to_string(dir.join("order.txt")).unwrap();
    let names: Vec<_> = order.lines().collect();
    assert_eq!(names.len(), 2);
    assert_eq!(names[0], "getopt");
    assert_eq!(names.last().copied(), Some("getopt_probe"));
    let profile = ApplicationLinkProfile::Large;
    let config = DevelopmentRunConfig::from_environment().unwrap();
    let inputs: Vec<_> = names.iter().enumerate().map(|(i, name)| {
        let data = fs::read(dir.join(format!("{i}.aom"))).unwrap();
        ValidatedPointerModule::from_aom_with_limit(&data, profile.module_limit())
            .unwrap_or_else(|e| panic!("TC188 admission {name}: {e:?}"))
    }).collect();
    let reference = fs::read(dir.join("reference.bin")).unwrap();
    let code: usize = inputs.iter().map(|m| m.module().code.len()).sum();
    let program = ValidatedPointerProgram::from_image(
        &reference[..code], &reference[(code + 7) & !7..],
    ).unwrap().unwrap();
    let peak = program.frames.iter().map(|f| f.locals.len()).max().unwrap();
    let largest = program.frames.iter().map(|f| f.size).max().unwrap();
    let policy = crate::anka64::structures::StructureLimits::from_environment().unwrap();
    eprintln!("TC188 code={code} largest frame={largest} locals={peak} stack={}", config.child_stack_size);
    assert!(largest <= config.child_stack_size && peak <= policy.tracked_objects);
    assert!(peak + program.literals.len() + program.statics.objects.len() <= policy.application_live_locals);
    let linker = crate::anka64::ankald_tests::ankald_image();
    let mut output = ankald::run_application_ankald_for_publication(&linker.bytes, &inputs, profile)
        .expect("TC188 guest link");
    assert_eq!(output.link_profile, profile.wire());
    assert_eq!(output.image.code_size, code as u64);
    assert!(output.image.bytes == reference, "TC188 guest link differs from reference");
    let artifact = publish_linked_image(&mut output.fabric, &mut output.placement,
        "tc188-getopt", &output.image).unwrap();
    let mut registry = DevelopmentArtifactRegistry::new();
    registry.register_linked_application(&output.fabric, &artifact).unwrap();
    let authority = DeveloperExecutionAuthority::provision();
    let grant = dev_runner::DeveloperInputAuthority::provision();
    let valid = b"nano\0+12,4\0note\0-vB\0--tabsize\x008\0--backupdir=tmp\0-r-3\0--whitespacedisplay\0--modernbindings\0-\0--\0-x\0";
    assert!(matches!(dev_runner::run_accounted_c_application_with_input(
        &registry, &authority, None, &mut output.fabric, &mut output.placement, config, valid,
    ), Err(dev_runner::DevelopmentRunError::DeveloperInputAuthorityRequired)));
    for (pass, bytes, exit) in [
        (1, valid.as_slice(), 42),
        (2, &valid[..valid.len()-1], 2),
        (3, valid.as_slice(), 42),
    ] {
        let report = dev_runner::run_accounted_c_application_with_input(
            &registry, &authority, Some(&grant), &mut output.fabric, &mut output.placement,
            config, bytes,
        ).expect("TC188 protected launch");
        eprintln!("TC188 run={pass} result={:?} layout={:?}", report.child_result, report.child_layout);
        assert_eq!(report.child_result, ProcessResult::Exited(exit), "see getopt_probe.c");
        assert!(report.byte_output.is_empty());
        assert_eq!(report.presented_code_permissions, Permissions::RX);
        assert_eq!(report.presented_literal_permissions, Some(Permissions::READ));
    }
    eprintln!("TC188 protected getopt passed");
}

// The fixed-point run uses a separate input-free consumer because the
// rebuild service's ordinary launch does not grant process input.
fn getopt_bundle(source: &[u8]) -> SourceBundle {
    use crate::anka64::source_bundle::{HeaderBinding, PreprocessingPolicy, SourceBundleMember};
    let mut members = vec![SourceBundleMember::new("/main.c", source.to_vec()).unwrap()];
    let mut bindings = Vec::new();
    for (name, bytes) in [
        ("getopt.h", include_bytes!("../../../userspace/include/getopt.h").as_slice()),
        ("anka/argv.h", include_bytes!("../../../userspace/include/anka/argv.h").as_slice()),
    ] {
        members.push(SourceBundleMember::new(name, bytes.to_vec()).unwrap());
        bindings.push(HeaderBinding {
            requester: "/main.c".into(), delimiter: 60,
            spelling: name.into(), target: name.into(),
        });
    }
    SourceBundle::authorized("/main.c", members, PreprocessingPolicy::from_environment().unwrap(),
                             bindings, None).unwrap()
}

#[test]
#[ignore = "TC188 exact fixed point and both guest compilers"]
fn tc188_guest_getopt() {
    const CASES: &[super::compiler_cases::Case] = &[
        ("nano option scan", super::compiler_cases::Outcome::Exit, &[
            include_bytes!("../../../userspace/lib/getopt.c"),
            include_bytes!("../../../scripts/fixtures/getopt/rebuild.c"),
        ]),
    ];
    super::compiler_cases::run_cases("TC188", "tc188-abi2", CASES, getopt_bundle, true);
}
