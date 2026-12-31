//! TC212. The native reference is comparison data only. Publish the exact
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
#[ignore = "run scripts/check-anka110-curscr-runtime.sh --probe"]
fn tc212_protected_curscr() {
    let dir = PathBuf::from(std::env::var_os("TC212_INPUTS").expect("TC212 fixture directory"));
    let order = fs::read_to_string(dir.join("order.txt")).unwrap();
    let names: Vec<_> = order.lines().collect();
    assert_eq!(names.len(), 28);
    assert_eq!(names[0], "curses");
    assert_eq!(names.last().copied(), Some("curscr_probe"));
    let profile = ApplicationLinkProfile::Large;
    let config = DevelopmentRunConfig::from_environment().unwrap();
    let inputs: Vec<_> = names.iter().enumerate().map(|(i, name)| {
        let data = fs::read(dir.join(format!("{i}.aom"))).unwrap();
        ValidatedPointerModule::from_aom_with_limit(&data, profile.module_limit())
            .unwrap_or_else(|e| panic!("TC212 admission {name}: {e:?}"))
    }).collect();
    let reference = fs::read(dir.join("reference.bin")).unwrap();
    let code: usize = inputs.iter().map(|m| m.module().code.len()).sum();
    let program = ValidatedPointerProgram::from_image(
        &reference[..code], &reference[(code + 7) & !7..],
    ).unwrap().unwrap();
    let peak = program.frames.iter().map(|f| f.locals.len()).max().unwrap();
    let largest = program.frames.iter().map(|f| f.size).max().unwrap();
    let policy = crate::anka64::structures::StructureLimits::from_environment().unwrap();
    eprintln!("TC212 code={code} largest frame={largest} locals={peak} stack={}", config.child_stack_size);
    assert!(largest <= config.child_stack_size && peak <= policy.tracked_objects);
    assert!(peak + program.literals.len() + program.statics.objects.len() <= policy.application_live_locals);
    let linker = crate::anka64::ankald_tests::ankald_image();
    let mut output = ankald::run_application_ankald_for_publication(&linker.bytes, &inputs, profile)
        .expect("TC212 guest link");
    assert_eq!(output.link_profile, profile.wire());
    assert_eq!(output.image.code_size, code as u64);
    assert!(output.image.bytes == reference, "TC212 guest link differs from reference");
    let artifact = publish_linked_image(&mut output.fabric, &mut output.placement,
        "tc212-curscr", &output.image).unwrap();
    let mut registry = DevelopmentArtifactRegistry::new();
    registry.register_linked_application(&output.fabric, &artifact).unwrap();
    let authority = DeveloperExecutionAuthority::provision();
    let input = dev_runner::DeveloperInputAuthority::provision();
    for mode in *b"LDGPPD" {
        let (writer, viewer) = match mode {
            b'G' | b'P' => {
                let cols = if mode == b'P' { 5 } else { 4 };
                let (tx, rx) = dev_runner::ScreenAuthority::provision(2, cols, 1, 60).unwrap();
                (Some(tx), Some(rx))
            }
            _ => (None, None),
        };
        let report = dev_runner::run_accounted_c_application_with_screen(
            &registry, &authority, Some(&input), &mut output.fabric, &mut output.placement,
            config, &[mode], None, writer,
        ).expect("TC212 protected launch");
        let pass = char::from(mode);
        if let Some(rx) = viewer {
            if mode == b'P' {
                rx.inspect(|f| {
                    assert_eq!((f.rows, f.cols, f.sequence), (2, 5, 4));
                    assert_eq!(f.cursor, (0, 3));
                    assert!(f.forced);
                    let style = 1 + 8 + 4 * 2048;
                    assert_eq!(f.cell(0,0).unwrap(), &[66,style,0]);
                    assert_eq!(f.cell(0,1).unwrap(), &[30028,style,769]);
                    assert_eq!(f.cell(0,2).unwrap(), &[0,style,0]);
                    assert!(f.cell(2,0).is_none());
                }).expect("missing frame");
            } else {
                assert!(rx.inspect(|_| ()).is_none());
            }
        }
        eprintln!("TC212 run={pass} result={:?} layout={:?}", report.child_result, report.child_layout);
        assert_eq!(report.child_result, ProcessResult::Exited(42), "see curscr_probe.c");
        assert!(report.byte_output.is_empty());
        assert_eq!(report.presented_code_permissions, Permissions::RX);
        assert_eq!(report.presented_literal_permissions, Some(Permissions::READ));
    }
    eprintln!("TC212 protected curscr passed");
}
