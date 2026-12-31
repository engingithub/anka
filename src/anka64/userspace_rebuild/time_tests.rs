//! TC211. The native reference is comparison data only. Publish the exact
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
#[ignore = "run scripts/check-anka110-time-runtime.sh --probe"]
fn tc211_protected_time() {
    let dir = PathBuf::from(std::env::var_os("TC211_INPUTS").expect("TC211 fixture directory"));
    let order = fs::read_to_string(dir.join("order.txt")).unwrap();
    let names: Vec<_> = order.lines().collect();
    assert_eq!(names.len(), 3);
    assert_eq!(names[0], "time");
    assert_eq!(names.last().copied(), Some("time_probe"));
    let profile = ApplicationLinkProfile::Large;
    let config = DevelopmentRunConfig::from_environment().unwrap();
    let inputs: Vec<_> = names.iter().enumerate().map(|(i, name)| {
        let data = fs::read(dir.join(format!("{i}.aom"))).unwrap();
        ValidatedPointerModule::from_aom_with_limit(&data, profile.module_limit())
            .unwrap_or_else(|e| panic!("TC211 admission {name}: {e:?}"))
    }).collect();
    let reference = fs::read(dir.join("reference.bin")).unwrap();
    let code: usize = inputs.iter().map(|m| m.module().code.len()).sum();
    let program = ValidatedPointerProgram::from_image(
        &reference[..code], &reference[(code + 7) & !7..],
    ).unwrap().unwrap();
    let peak = program.frames.iter().map(|f| f.locals.len()).max().unwrap();
    let largest = program.frames.iter().map(|f| f.size).max().unwrap();
    let policy = crate::anka64::structures::StructureLimits::from_environment().unwrap();
    eprintln!("TC211 code={code} largest frame={largest} locals={peak} stack={}", config.child_stack_size);
    assert!(largest <= config.child_stack_size && peak <= policy.tracked_objects);
    assert!(peak + program.literals.len() + program.statics.objects.len() <= policy.application_live_locals);
    let linker = crate::anka64::ankald_tests::ankald_image();
    let mut output = ankald::run_application_ankald_for_publication(&linker.bytes, &inputs, profile)
        .expect("TC211 guest link");
    assert_eq!(output.link_profile, profile.wire());
    assert_eq!(output.image.code_size, code as u64);
    assert!(output.image.bytes == reference, "TC211 guest link differs from reference");
    let artifact = publish_linked_image(&mut output.fabric, &mut output.placement,
        "tc211-time", &output.image).unwrap();
    let mut registry = DevelopmentArtifactRegistry::new();
    registry.register_linked_application(&output.fabric, &artifact).unwrap();
    let authority = DeveloperExecutionAuthority::provision();
    use dev_runner::ClockAuthority;
    let grant = dev_runner::DeveloperInputAuthority::provision();
    let mut replay = None;
    for mode in *b"DZVOMHVD" {
        let clock = match mode {
            b'D' => None,
            b'Z' => Some(ClockAuthority::virtual_wall(0, u64::MAX).unwrap()),
            b'V' => Some(ClockAuthority::virtual_wall(2_147_483_648, 1).unwrap()),
            b'O' => Some(ClockAuthority::virtual_wall(i64::MAX, 1).unwrap()),
            b'H' => Some(ClockAuthority::host_wall()),
            b'M' => None,
            _ => unreachable!(),
        };
        let report = dev_runner::run_accounted_c_application_with_clock(
            &registry, &authority, Some(&grant), &mut output.fabric, &mut output.placement,
            config, &[mode], clock,
        ).expect("TC211 protected launch");
        let pass = char::from(mode);
        eprintln!("TC211 run={pass} result={:?} layout={:?}", report.child_result, report.child_layout);
        let expected = if mode == b'M' { ProcessResult::ProtectionFault } else { ProcessResult::Exited(42) };
        assert_eq!(report.child_result, expected, "see time_probe.c");
        if mode == b'V' {
            assert_eq!(report.byte_output.len(), 16);
            if let Some(prior) = &replay {
                assert_eq!(prior, &report.byte_output);
            } else {
                replay = Some(report.byte_output.clone());
            }
        } else {
            assert!(report.byte_output.is_empty());
        }
        assert_eq!(report.presented_code_permissions, Permissions::RX);
        assert_eq!(report.presented_literal_permissions, Some(Permissions::READ));
    }
    eprintln!("TC211 protected time passed");
}
