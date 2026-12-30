//! TC194. The native and two guest compiler paths share the same inputs.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("nano", Exit, &[include_bytes!("../../../scripts/fixtures/callable-conditional/probe.c")]),
    ("zero", Exit, &[b"int f(int x){return x;} int main(){int (*p)(int)=1?f:0;return p(42);}\n"]),
    ("reverse zero", Exit, &[b"int f(int x){return x;} int main(){int (*p)(int)=0?0:f;return p(42);}\n"]),
    ("argument", Exit, &[b"typedef int (*F)(int);int use(F f){return f(42);}int id(int x){return x;}int main(){return use(1?id:((void*)0));}\n"]),
    ("cross module", Exit, &[b"int left(int x){return x+1;}int right(int x){return x-1;}\n", b"int left(int);int right(int);int run(int a){int (*p)(int)=a?left:right;return p(21);}int main(){return run(1)+run(0);}\n"]),
    ("null call", Fault, &[b"int f(int x){return x;}int main(){int (*p)(int)=0?f:((void*)0);return p(42);}\n"]),
    ("wrong result", CompileReject, &[b"int f(int x){return x;}void g(int x){}int main(){int (*p)(int)=1?f:g;return 42;}\n"]),
    ("wrong argument", CompileReject, &[b"int f(int x){return x;}int g(int *x){return *x;}int main(){int (*p)(int)=1?f:g;return 42;}\n"]),
    ("wrong arity", CompileReject, &[b"int f(int x){return x;}int g(void){return 0;}int main(){int (*p)(int)=0?f:g;return 42;}\n"]),
    ("variable void", CompileReject, &[b"void f(void){}int main(){void *p=0;void *q=1?f:p;return 42;}\n"]),
    ("reverse void", CompileReject, &[b"void f(void){}int main(){void *p=0;void *q=0?p:f;return 42;}\n"]),
    ("object", CompileReject, &[b"void f(void){}int main(){int x=0;void (*p)(void)=1?f:&x;return 42;}\n"]),
    ("cast object", CompileReject, &[b"void f(void){}int main(){int x=0;void *p=0?(void*)&x:f;return 42;}\n"]),
    ("nonzero", CompileReject, &[b"void f(void){}int main(){void (*p)(void)=1?f:1;return 42;}\n"]),
    ("runtime zero", CompileReject, &[b"void f(void){}int main(){int z=0;void (*p)(void)=1?f:z;return 42;}\n"]),
    ("wrong destination", CompileReject, &[b"int f(int x){return x;}int main(){void (*p)(void)=1?f:((void*)0);return 42;}\n"]),
];

#[test]
fn tc194_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC194 exact CC2 fixed point and both guest paths"]
fn tc194_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC194", "tc194-abi2", CASES, bundle, true);
}

#[test]
#[ignore = "run scripts/check-anka110-callable-conditional-runtime.sh --probe"]
fn tc194_protected_conditional() {
    use super::*;
    use crate::anka64::{
        ankald::{self, ApplicationLinkProfile},
        dev_runner::{self, DevelopmentRunConfig},
        os::ProcessResult,
        pointer_frames::ValidatedPointerModule,
        state::Permissions,
    };
    use std::{fs, path::PathBuf};

    let dir = PathBuf::from(std::env::var_os("TC194_INPUTS").expect("TC194 fixture directory"));
    let profile = ApplicationLinkProfile::Large;
    let config = DevelopmentRunConfig::from_environment().unwrap();
    let linker = crate::anka64::ankald_tests::ankald_image();
    let authority = DeveloperExecutionAuthority::provision();
    for (name, expected) in [
        ("nano", ProcessResult::Exited(42)),
        ("null", ProcessResult::ProtectionFault),
    ] {
        let data = fs::read(dir.join(format!("{name}.aom"))).unwrap();
        let input = ValidatedPointerModule::from_aom_with_limit(&data, profile.module_limit()).unwrap();
        let reference = fs::read(dir.join(format!("{name}.bin"))).unwrap();
        let mut output = ankald::run_application_ankald_for_publication(&linker.bytes, &[input], profile)
            .expect("TC194 guest link");
        assert_eq!(output.link_profile, profile.wire());
        assert!(output.image.bytes == reference, "TC194 guest link differs from reference");
        let artifact = publish_linked_image(&mut output.fabric, &mut output.placement,
            name, &output.image).unwrap();
        let mut registry = DevelopmentArtifactRegistry::new();
        registry.register_linked_application(&output.fabric, &artifact).unwrap();
        for run in 1..=2 {
            let report = dev_runner::run_accounted_c_application(
                &registry, &authority, &mut output.fabric, &mut output.placement, config,
            ).expect("TC194 protected launch");
            eprintln!("TC194 {name} run={run} result={:?}", report.child_result);
            assert_eq!(report.child_result, expected, "{name}");
            assert!(report.byte_output.is_empty());
            assert_eq!(report.presented_code_permissions, Permissions::RX);
            assert_eq!(report.presented_literal_permissions, Some(Permissions::READ));
        }
    }
    eprintln!("TC194 protected conditional passed");
}
