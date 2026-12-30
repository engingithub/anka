//! TC192. The native reference is comparison data only. Publish the exact
//! admitted guest link and exercise eight fresh application instances.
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
#[ignore = "run scripts/check-anka110-getenv-runtime.sh --probe"]
fn tc192_protected_getenv() {
    let dir = PathBuf::from(std::env::var_os("TC192_INPUTS").expect("TC192 fixture directory"));
    let order = fs::read_to_string(dir.join("order.txt")).unwrap();
    let names: Vec<_> = order.lines().collect();
    assert_eq!(names.len(), 3);
    assert_eq!(names[0], "getenv");
    assert_eq!(names.last().copied(), Some("getenv_probe"));
    let profile = ApplicationLinkProfile::Large;
    let config = DevelopmentRunConfig::from_environment().unwrap();
    let inputs: Vec<_> = names.iter().enumerate().map(|(i, name)| {
        let data = fs::read(dir.join(format!("{i}.aom"))).unwrap();
        ValidatedPointerModule::from_aom_with_limit(&data, profile.module_limit())
            .unwrap_or_else(|e| panic!("TC192 admission {name}: {e:?}"))
    }).collect();
    let reference = fs::read(dir.join("reference.bin")).unwrap();
    let code: usize = inputs.iter().map(|m| m.module().code.len()).sum();
    let program = ValidatedPointerProgram::from_image(
        &reference[..code], &reference[(code + 7) & !7..],
    ).unwrap().unwrap();
    let peak = program.frames.iter().map(|f| f.locals.len()).max().unwrap();
    let largest = program.frames.iter().map(|f| f.size).max().unwrap();
    let policy = crate::anka64::structures::StructureLimits::from_environment().unwrap();
    eprintln!("TC192 code={code} largest frame={largest} locals={peak} stack={}", config.child_stack_size);
    assert!(largest <= config.child_stack_size && peak <= policy.tracked_objects);
    assert!(peak + program.literals.len() + program.statics.objects.len() <= policy.application_live_locals);
    let linker = crate::anka64::ankald_tests::ankald_image();
    let mut output = ankald::run_application_ankald_for_publication(&linker.bytes, &inputs, profile)
        .expect("TC192 guest link");
    assert_eq!(output.link_profile, profile.wire());
    assert_eq!(output.image.code_size, code as u64);
    assert!(output.image.bytes == reference, "TC192 guest link differs from reference");
    let artifact = publish_linked_image(&mut output.fabric, &mut output.placement,
        "tc192-getenv", &output.image).unwrap();
    let mut registry = DevelopmentArtifactRegistry::new();
    registry.register_linked_application(&output.fabric, &artifact).unwrap();
    let authority = DeveloperExecutionAuthority::provision();
    let grant = dev_runner::DeveloperEnvironmentAuthority::provision();
    let input = dev_runner::DeveloperInputAuthority::provision();
    let mut image = b"HOME=/guest\0MODE=R\0NANO_NOCATCH=1\0NO_COLOR=\0SPELL=a=b\0TERM=ansi\0TMPDIR=/tmp\0XDG_CONFIG_HOME=/cfg\0XDG_DATA_HOME=/data\0\0".to_vec();
    use dev_runner::{DevelopmentRunError,run_accounted_c_application_with_environment as launch};
    assert!(matches!(launch(&registry, &authority, None, &mut output.fabric,
        &mut output.placement, config, &image, None),
        Err(DevelopmentRunError::DeveloperEnvironmentAuthorityRequired)));
    assert!(matches!(launch(&registry, &authority, Some(&grant), &mut output.fabric,
        &mut output.placement, config, b"A=x\0A=y\0\0", None),
        Err(DevelopmentRunError::InvalidEnvironment)));
    let full = vec![0; crate::anka64::os::application_run::INPUT_BYTES];
    assert!(matches!(launch(&registry, &authority, Some(&grant), &mut output.fabric,
        &mut output.placement, config, &image, Some((&input,&full))),
        Err(DevelopmentRunError::InputTooLarge)));
    for mode in [b'D', b'R', b'W', b'L', b'F', b'E', b'R', b'D'] {
        let report = match mode {
            b'D' => dev_runner::run_accounted_c_application(
                &registry, &authority, &mut output.fabric, &mut output.placement, config),
            b'E' => launch(&registry, &authority, Some(&grant), &mut output.fabric,
                &mut output.placement, config, b"\0", None),
            _ => {
                image[b"HOME=/guest\0MODE=".len()] = mode;
                launch(&registry, &authority, Some(&grant), &mut output.fabric,
                    &mut output.placement, config, &image, Some((&input, b"!")))
            }
        }.expect("TC192 protected launch");
        let expected = match mode {
            b'W' | b'L' | b'F' => ProcessResult::ProtectionFault,
            _ => ProcessResult::Exited(42),
        };
        let pass = char::from(mode);
        eprintln!("TC192 run={pass} result={:?} layout={:?}", report.child_result, report.child_layout);
        assert_eq!(report.child_result, expected, "see getenv_probe.c");
        assert!(report.byte_output.is_empty());
        assert_eq!(report.presented_code_permissions, Permissions::RX);
        assert_eq!(report.presented_literal_permissions, Some(Permissions::READ));
    }
    eprintln!("TC192 protected getenv passed");
}
