//! TC157. The native preflight reads these same LF-terminated source members.
use super::*;
use super::structures_tests::bundle;
use crate::anka64::compiler_adapter::producer::PreparedProducer;
use crate::anka64::os::{ProcessResult, compiler_retry::service::RebuildService};

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
enum Outcome { Exit, Fault, CompileReject, LinkReject }
use self::Outcome::*;

const CASES: &[(&str, Outcome, &[&[u8]])] = &[
    ("dynarray marker", Exit, &[
        b"typedef unsigned long size_t; static inline size_t __dynarray_error_marker (void) {return -1;} int main(void){return __dynarray_error_marker()==(size_t)-1?42:1;}\n",
    ]),
    ("private identity and state", Exit, &[
        b"typedef int (*F)(void); static inline int tick(void){static int n=19;n=n+1;return n;} F left(void){return tick;}\n",
        b"typedef int (*F)(void); static inline int tick(void){static int n=19;n=n+1;return n;} F right(void){return tick;}\n",
        b"typedef int (*F)(void); F left(void); F right(void); int main(void){F a=left();F b=right();if(a==b)return 1;if(a!=left())return 2;if(a()!=20)return 3;if(b()!=20)return 4;int x=a();return x+b();}\n",
    ]),
    ("provider before and after", Exit, &[
        b"typedef int (*F)(int);inline int f(int x);int early(void){return f(10);}inline int f(int x){return 1;}F saved=f;F peer(void);int main(void){extern int f(int);if(saved!=peer())return 3;if(saved!=f)return 4;int n=early();return n+saved(10)+f(19);}\n",
        b"typedef int (*F)(int);inline int f(int x){return 2;}F peer(void){return &f;}\n",
        b"inline int f(int x){return x+1;}extern int f(int);\n",
    ]),
    ("late ordinary promotes restricted body", Exit, &[
        b"static int base=40;inline int next(void){static int n=2;return base+n;}int next(void);int main(void){return next();}\n",
    ]),
    ("unused declarations", Exit, &[
        b"inline int f(int x){return x;}\n",
        b"inline int f(int x){static const int k=1;return x+k;}int main(void){extern int f(int);return 42;}\n",
    ]),
    ("shadowed direct call", Exit, &[
        b"static inline int f(int x){return 0;}static int g(int x){return x*2;}int main(void){int (*f)(int)=g;return f(21);}\n",
    ]),
    ("typed variadic packet", Exit, &[
        b"extern inline int add(int n,...){void *ap;__anka_va_start(ap,n);int x=__anka_va_arg(ap,int);int y=__anka_va_arg(ap,int);__anka_va_end(ap);return x+y;}\n",
        b"inline int add(int n,...){return 0;}int main(void){unsigned char c=20;short s=22;return add(2,c,s);}\n",
    ]),
    ("null indirect call", Fault, &[
        b"static inline int invoke(int (*p)(int)){return p(21);}int main(void){int (*p)(int)=0;return invoke(p);}\n",
    ]),
    ("internal reference", CompileReject, &[
        b"static int secret(void){return 42;}inline int reveal(void){return secret();}int main(void){return 42;}\n",
    ]),
    ("missing provider", LinkReject, &[
        b"inline int f(void){return 42;}int main(void){extern int f(void);return f();}\n",
    ]),
    ("private cannot supply an import", LinkReject, &[
        b"static inline int f(void){return 42;}\n",
        b"int main(void){int f(void);return f();}\n",
    ]),
    ("two providers", LinkReject, &[
        b"extern inline int f(void){return 42;}\n",
        b"int f(void);inline int f(void){return 42;}int main(void){return 42;}\n",
    ]),
    ("unused type conflict", LinkReject, &[
        b"inline int f(int x){return x;}\n",
        b"inline int f(char x){return x;}int main(void){return 42;}\n",
    ]),
];

#[test]
fn tc157_storage_preflight() {
    let (mut registry, _, mut storage) = RebuildService::selected_profiles().unwrap();
    if std::env::var_os("ANKA_COMPILER_STORAGE_CONFIG").is_none() {
        storage = crate::anka64::os::compiler_retry::storage_profile::CompilerStorageProfile::parse(
            include_str!("../../../config/compiler-storage-large.conf"),
        ).unwrap();
        let limits = registry.limits();
        registry = crate::anka64::os::compiler_retry::registry_config::CompilerRegistryConfig::new(
            limits.slots, limits.scopes, storage.global_bytes(),
        ).unwrap();
    }
    let mut inputs = Vec::new();
    for &(_, _, modules) in CASES {
        for &source in modules {
            assert!(source.ends_with(b"\n"));
            inputs.push(bundle(source));
        }
    }
    crate::anka64::os::compiler_retry::service::storage_checks::preflight(
        registry, storage, &inputs,
    ).unwrap();
}

fn expected(outcome: Outcome) -> ProcessResult {
    match outcome {
        Exit => ProcessResult::Exited(42),
        Fault => ProcessResult::ProtectionFault,
        _ => panic!("unexpected admission for {outcome:?}"),
    }
}

#[test]
#[ignore = "TC157 two compiler generations, both protected producers and guest linker"]
fn tc157_guest_fixed_point_and_both_compilers() {
    tc157_storage_preflight();
    let exec = DeveloperExecutionAuthority::provision();
    let auth = RebuildPublicationAuthority::provision();
    let started = std::time::Instant::now();
    let lineage = crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(
        Some(&exec),
        include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),
        include_bytes!("../../../userspace/system/compiler/ankapp.c"),
        include_bytes!("../../../userspace/system/compiler/ankald.c"),
    ).unwrap();
    assert_eq!(lineage.aom_1, lineage.aom_2);
    assert!(crate::anka64::cc2_fixed_point::linked_compilers_identical(&lineage.cc2_1, &lineage.cc2_2));
    eprintln!("TC157 exact fixed point AOM={} image={} code={} lit={} entry={} elapsed={:?}",
        lineage.aom_1.len(), lineage.cc2_1.bytes.len(), lineage.cc2_1.code_size,
        lineage.cc2_1.lit_start, lineage.cc2_1.entry, started.elapsed());

    for &(label, outcome, sources) in CASES {
        eprintln!("TC157 Stage-3 {label} elapsed={:?}", started.elapsed());
        let mut store = RebuildArtifactStore::new();
        let mut epochs = Vec::new();
        for &source in sources {
            let before = store.epoch();
            let result = store.compile_module(before, &lineage, &bundle(source), Some(&exec), Some(&auth));
            if outcome == CompileReject {
                assert!(result.is_err(), "{label}");
                assert_eq!(store.epoch(), before);
                break;
            }
            epochs.push(result.unwrap());
        }
        if outcome == CompileReject { continue; }
        assert!(store.freeze_modules(&[epochs[0], epochs[0]]).is_err());
        for _ in 0..(if epochs.len() > 1 { 2 } else { 1 }) {
            let before = store.epoch();
            let request = store.freeze_modules(&epochs).unwrap();
            let result = store.link_modules(&request, Some(&exec), Some(&auth));
            if outcome == LinkReject {
                assert!(result.is_err(), "{label}");
                assert_eq!(store.epoch(), before);
            } else {
                let receipt = store.linked_receipt(result.unwrap()).unwrap().clone();
                let report = store.run_linked_c_application(&receipt, Some(&exec)).unwrap();
                assert_eq!(report.child_result, expected(outcome), "{label}");
                assert!(report.byte_output.is_empty());
            }
            epochs.reverse();
        }
    }
    let producer = PreparedProducer::build(&lineage, &exec).unwrap();
    for &(label, outcome, sources) in CASES {
        eprintln!("TC157 ABI-2 {label} elapsed={:?}", started.elapsed());
        let mut service = RebuildService::new_with_prepared_producer(&lineage, &exec, &producer).unwrap();
        let run = service.kernel.fabric.compiler_run_config;
        let mut epochs = Vec::new();
        for &source in sources {
            let before = service.kernel.compiler_publication_epoch();
            let job = service.submit(&bundle(source), run.application_output_bytes as u64,
                run.compile_dispatches as u64, &exec, &auth).unwrap();
            let mut debug = crate::anka64::execution_debug::ExecutionDebug::new("tc157-abi2").unwrap();
            let mut polls = 0;
            let result = loop {
                match service.poll(job, &exec, &auth) {
                    Ok(None) => {
                        polls += 1;
                        debug.check(&service.kernel, polls,
                            || format!("{label} {}", service.diagnostic_progress(job))).unwrap();
                    }
                    Ok(Some(id)) => break Ok(id),
                    Err(error) => break Err(error),
                }
            };
            if outcome == CompileReject {
                assert!(result.is_err(), "{label}");
                assert_eq!(service.kernel.compiler_publication_epoch(), before);
                break;
            }
            epochs.push(result.unwrap());
        }
        if outcome != CompileReject {
            let before = service.kernel.compiler_publication_epoch();
            assert!(service.link(&[epochs[0], epochs[0]], &exec, &auth).is_err());
            assert_eq!(service.kernel.compiler_publication_epoch(), before);
            for _ in 0..(if epochs.len() > 1 { 2 } else { 1 }) {
                let before = service.kernel.compiler_publication_epoch();
                let result = service.link(&epochs, &exec, &auth);
                if outcome == LinkReject {
                    assert!(result.is_err(), "{label}");
                    assert_eq!(service.kernel.compiler_publication_epoch(), before);
                } else {
                    let linked = result.unwrap();
                    let reserved = service.kernel.fabric.scoped_pointers.total_reserved_bytes();
                    for _ in 0..2 {
                        let value = service.run(linked, &exec, |bytes| { assert!(bytes.is_empty()); Ok(()) }).unwrap();
                        assert_eq!(value, expected(outcome), "{label}");
                        assert_eq!(service.kernel.fabric.scoped_pointers.total_reserved_bytes(), reserved);
                    }
                }
                epochs.reverse();
            }
        }
        assert_eq!(service.storage_checkpoint(label).unwrap(), 0, "{label}");
    }
    eprintln!("TC157 both paths complete cases={} elapsed={:?}", CASES.len(), started.elapsed());
}
