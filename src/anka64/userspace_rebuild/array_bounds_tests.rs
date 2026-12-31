//! TC197. The native and two guest compiler paths share the same inputs.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("nano", Exit, &[include_bytes!("../../../scripts/fixtures/array-bounds/probe.c")]),
    ("local", Exit, &[b"int main(){char a[7];int b[sizeof(a)/sizeof(a[0])];b[6]=42;return b[6];}\n"]),
    ("unevaluated", Exit, &[b"int main(){int i=0;int a[4];char b[sizeof(a)/sizeof(a[i++])];return sizeof(b)+38+i;}\n"]),
    ("matrix", Exit, &[b"int main(){int a[3][2];char b[sizeof(a)/sizeof(a[0])];return sizeof(b)+39;}\n"]),
    ("global", Exit, &[b"extern unsigned a[4];char b[sizeof(a)/sizeof(a[0])+1];int main(){return sizeof(b)+37;}\n"]),
    ("shadow", Exit, &[b"extern int a[5];int main(){int a[3];char b[sizeof(a)/sizeof(a[0])];return sizeof(b)+39;}\n"]),
    ("single", Exit, &[b"int main(){char a[1];char b[sizeof(a)];return sizeof(b)+41;}\n"]),
    ("literal", Exit, &[b"int main(){char b[sizeof(123)+sizeof(1+2)];return sizeof(b)+26;}\n"]),
    ("outside", Fault, &[b"int main(){int a[4];int b[sizeof(a)/sizeof(a[0])];int i=4;b[i]=42;return 0;}\n"]),
    ("incomplete", CompileReject, &[b"extern int a[];int main(){int b[sizeof(a)];return 42;}\n"]),
    ("missing", CompileReject, &[b"int main(){int b[sizeof(missing)];return 42;}\n"]),
    ("runtime", CompileReject, &[b"int main(){int a[2];int i=1;int b[sizeof(a)+i];return 42;}\n"]),
    ("division", CompileReject, &[b"int main(){char a[5];int b[sizeof(a)/0];return 42;}\n"]),
    ("zero", CompileReject, &[b"int main(){char a[5];int b[sizeof(a)-5];return 42;}\n"]),
    ("scalar index", CompileReject, &[b"int main(){int a;int b[sizeof(a[0])];return 42;}\n"]),
    ("bitfield", CompileReject, &[b"struct S{unsigned v:3;};int main(){struct S s;int b[sizeof(s.v)];return 42;}\n"]),
    ("anonymous", Exit, &[b"int main(){char a[sizeof(struct {int x; char y;})];return sizeof(a)+26;}\n"]),
    ("verify", Exit, &[b"int main(){char a[sizeof(struct {unsigned int ok:(2>1)?1:-1;})];return sizeof(a)+34;}\n"]),
    ("nested", Exit, &[b"int main(){char a[sizeof(struct {struct {char y;} a; int z;})];return sizeof(a)+26;}\n"]),
    ("rollback", Exit, &[b"int main(){char a[sizeof(struct {int x;})+sizeof(struct {char y;})];return sizeof(a)+33;}\n"]),
    ("bad width", CompileReject, &[b"int main(){char a[sizeof(struct {unsigned int v:-1;})];return 42;}\n"]),
    ("bad division", CompileReject, &[b"int main(){char a[sizeof(struct {unsigned int v:1/0;})];return 42;}\n"]),
    ("duplicate", CompileReject, &[b"int main(){char a[sizeof(struct {int x;int x;})];return 42;}\n"]),
    ("tag definition", CompileReject, &[b"int main(){char a[sizeof(struct A {int x;})];return 42;}\n"]),
    ("named operand", CompileReject, &[b"int main(){char a[sizeof(struct {int x;} a)];return 42;}\n"]),
];

#[test]
fn tc197_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC197 exact CC2 fixed point and both guest paths"]
fn tc197_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC197", "tc197-abi2", CASES, bundle, true);
}

#[test]
#[ignore = "run scripts/check-anka110-array-bounds-runtime.sh --probe"]
fn tc197_protected_bounds() {
    use super::*;
    use crate::anka64::{
        ankald::{self, ApplicationLinkProfile},
        dev_runner::{self, DevelopmentRunConfig},
        os::ProcessResult,
        pointer_frames::ValidatedPointerModule,
        state::Permissions,
    };
    use std::{fs, path::PathBuf};

    let dir = PathBuf::from(std::env::var_os("TC197_INPUTS").expect("TC197 fixture directory"));
    let profile = ApplicationLinkProfile::Large;
    let config = DevelopmentRunConfig::from_environment().unwrap();
    let linker = crate::anka64::ankald_tests::ankald_image();
    let authority = DeveloperExecutionAuthority::provision();
    for (name, expected) in [
        ("nano", ProcessResult::Exited(42)),
        ("outside", ProcessResult::ProtectionFault),
    ] {
        let data = fs::read(dir.join(format!("{name}.aom"))).unwrap();
        let input = ValidatedPointerModule::from_aom_with_limit(&data, profile.module_limit()).unwrap();
        let reference = fs::read(dir.join(format!("{name}.bin"))).unwrap();
        let mut output = ankald::run_application_ankald_for_publication(&linker.bytes, &[input], profile)
            .expect("TC197 guest link");
        assert_eq!(output.link_profile, profile.wire());
        assert!(output.image.bytes == reference, "TC197 guest link differs from reference");
        let artifact = publish_linked_image(&mut output.fabric, &mut output.placement,
            name, &output.image).unwrap();
        let mut registry = DevelopmentArtifactRegistry::new();
        registry.register_linked_application(&output.fabric, &artifact).unwrap();
        for run in 1..=2 {
            let report = dev_runner::run_accounted_c_application(
                &registry, &authority, &mut output.fabric, &mut output.placement, config,
            ).expect("TC197 protected launch");
            eprintln!("TC197 {name} run={run} result={:?}", report.child_result);
            assert_eq!(report.child_result, expected, "{name}");
            assert!(report.byte_output.is_empty());
            assert_eq!(report.presented_code_permissions, Permissions::RX);
            assert_eq!(report.presented_literal_permissions, Some(Permissions::READ));
        }
    }
    eprintln!("TC197 protected bounds passed");
}
