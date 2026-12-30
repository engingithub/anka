//! TC195. One linked marker, checked separately from typed expansion calls.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("dispatch", Exit, &[include_bytes!("../../../userspace/lib/nano_command.c"), include_bytes!("../../../scripts/fixtures/command-identity/bind.c"), include_bytes!("../../../scripts/fixtures/command-identity/probe.c")]),
    ("accidental", Abort, &[include_bytes!("../../../userspace/lib/nano_command.c"), include_bytes!("../../../scripts/fixtures/command-identity/accidental.c")]),
    ("missing", LinkReject, &[include_bytes!("../../../scripts/fixtures/command-identity/accidental.c")]),
    ("null", Fault, &[b"typedef void (*F)(void);int main(void){F f=(F)0;f();return 1;}\n"]),
    ("cast store", CompileReject, &[b"typedef void (*F)(void);void implant(const char *s){}int main(void){F f=(F)implant;return 42;}\n"]),
    ("cast compare", CompileReject, &[b"typedef void (*F)(void);void implant(const char *s){}int main(void){F f=0;if(f==(F)implant)return 1;return 42;}\n"]),
    ("implicit store", CompileReject, &[b"typedef void (*F)(void);void implant(const char *s){}int main(void){F f=implant;return 42;}\n"]),
    ("implicit compare", CompileReject, &[b"typedef void (*F)(void);void implant(const char *s){}int main(void){F f=0;if(f==implant)return 1;return 42;}\n"]),
    ("wrong marker type", CompileReject, &[b"void marker(void){}int main(void){void (*p)(const char *)=marker;return 42;}\n"]),
    ("integer", CompileReject, &[b"typedef void (*F)(void);int main(void){F f=(F)1;return 42;}\n"]),
    ("object", CompileReject, &[b"typedef void (*F)(void);int main(void){void *p=0;F f=p;return 42;}\n"]),
    ("erasure", CompileReject, &[b"void marker(void){}int main(void){void *p=marker;return 42;}\n"]),
];

#[test]
fn tc195_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC195 exact CC2 fixed point and both guest paths"]
fn tc195_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC195", "tc195-abi2", CASES, bundle, true);
}

#[test]
#[ignore = "run scripts/check-anka110-command-identity-runtime.sh --probe"]
fn tc195_protected_identity() {
    use super::*;
    use crate::anka64::{
        ankald::{self, ApplicationLinkProfile},
        dev_runner::{self, DevelopmentRunConfig},
        os::ProcessResult,
        pointer_frames::ValidatedPointerModule,
        state::Permissions,
    };
    use std::{fs, path::PathBuf};

    let dir = PathBuf::from(std::env::var_os("TC195_INPUTS").expect("TC195 fixture directory"));
    let profile = ApplicationLinkProfile::Large;
    let config = DevelopmentRunConfig::from_environment().unwrap();
    let linker = crate::anka64::ankald_tests::ankald_image();
    let authority = DeveloperExecutionAuthority::provision();
    for (name, count, expected) in [
        ("dispatch", 3, ProcessResult::Exited(42)),
        ("accidental", 2, ProcessResult::Aborted),
        ("null", 1, ProcessResult::ProtectionFault),
    ] {
        let inputs: Vec<_> = (0..count).map(|i| {
            let data = fs::read(dir.join(format!("{name}-{i}.aom"))).unwrap();
            ValidatedPointerModule::from_aom_with_limit(&data, profile.module_limit()).unwrap()
        }).collect();
        let reference = fs::read(dir.join(format!("{name}.bin"))).unwrap();
        let mut output = ankald::run_application_ankald_for_publication(&linker.bytes, &inputs, profile)
            .expect("TC195 guest link");
        assert_eq!(output.link_profile, profile.wire());
        assert!(output.image.bytes == reference, "TC195 guest link differs from reference");
        let artifact = publish_linked_image(&mut output.fabric, &mut output.placement,
            name, &output.image).unwrap();
        let mut registry = DevelopmentArtifactRegistry::new();
        registry.register_linked_application(&output.fabric, &artifact).unwrap();
        for run in 1..=2 {
            let report = dev_runner::run_accounted_c_application(
                &registry, &authority, &mut output.fabric, &mut output.placement, config,
            ).expect("TC195 protected launch");
            eprintln!("TC195 {name} run={run} result={:?}", report.child_result);
            assert_eq!(report.child_result, expected, "{name}");
            assert!(report.byte_output.is_empty());
            assert_eq!(report.presented_code_permissions, Permissions::RX);
            assert_eq!(report.presented_literal_permissions, Some(Permissions::READ));
        }
    }
    eprintln!("TC195 protected identity passed");
}
