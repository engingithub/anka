//! Shared protected compiler acceptance for the userspace compiler suites.
use super::*;
use crate::anka64::compiler_adapter::producer::PreparedProducer;
use crate::anka64::os::{ProcessResult, compiler_retry::service::RebuildService};

#[derive(Clone, Copy, Debug, Eq, PartialEq)]
pub(super) enum Outcome { Exit, Abort, Fault, PreprocessReject(u64), CompileReject, LinkReject }
use self::Outcome::*;

pub(super) type Case = (&'static str, Outcome, &'static [&'static [u8]]);
pub(super) type Bundle = fn(&[u8]) -> SourceBundle;

pub(super) fn preflight(cases: &[Case], bundle: Bundle) {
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
    for &(_, _, modules) in cases {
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
        Abort => ProcessResult::Aborted,
        Fault => ProcessResult::ProtectionFault,
        _ => panic!("unexpected admission for {outcome:?}"),
    }
}

pub(super) fn run(suite: &str, debug_label: &'static str, cases: &[Case], bundle: Bundle) {
    run_cases(suite, debug_label, cases, bundle, false);
}

fn drain(service: &mut RebuildService) {
    let rounds = service.kernel.fabric.compiler_run_config.service_cleanup_rounds;
    for _ in 0..rounds {
        if !service.kernel.advance_heap_cleanup() { return; }
    }
    panic!("service cleanup exceeded configured rounds {rounds}");
}

pub(super) fn run_cases(suite: &str, debug_label: &'static str, cases: &[Case], bundle: Bundle,
                        reclaim_links: bool) {
    preflight(cases, bundle);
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
    assert_ne!(lineage.cc2_1_key.object, lineage.cc2_2_key.object);
    lineage.application_tools().expect("both fixed-point publications must still be sealed");
    assert!(crate::anka64::cc2_fixed_point::linked_compilers_identical(&lineage.cc2_1, &lineage.cc2_2));
    eprintln!("{suite} exact fixed point AOM={} image={} code={} lit={} entry={} elapsed={:?}",
        lineage.aom_1.len(), lineage.cc2_1.bytes.len(), lineage.cc2_1.code_size,
        lineage.cc2_1.lit_start, lineage.cc2_1.entry, started.elapsed());

    for &(label, outcome, sources) in cases {
        eprintln!("{suite} Stage-3 {label} elapsed={:?}", started.elapsed());
        let mut store = RebuildArtifactStore::new();
        let mut epochs = Vec::new();
        for &source in sources {
            let before = store.epoch();
            let result = store.compile_module(before, &lineage, &bundle(source), Some(&exec), Some(&auth));
            if let PreprocessReject(code) = outcome {
                assert!(matches!(&result,
                    Err(CompilerAdapterError::Preprocess(AnkaPreprocessError::PreprocessorRejected(n)))
                        if *n == code), "{label}: {result:?}");
                assert_eq!(store.epoch(), before);
                break;
            }
            if outcome == CompileReject {
                assert!(result.is_err(), "{label}");
                assert_eq!(store.epoch(), before);
                break;
            }
            epochs.push(result.unwrap());
        }
        if matches!(outcome, CompileReject | PreprocessReject(_)) { continue; }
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
    for &(label, outcome, sources) in cases {
        eprintln!("{suite} ABI-2 {label} elapsed={:?}", started.elapsed());
        let mut service = RebuildService::new_with_prepared_producer(&lineage, &exec, &producer).unwrap();
        let run = service.kernel.fabric.compiler_run_config;
        let mut epochs = Vec::new();
        for (index, &source) in sources.iter().enumerate() {
            if reclaim_links {
                eprintln!("{suite} ABI-2 {label} module {}/{} source_bytes={}",
                          index + 1, sources.len(), source.len());
                service.storage_counts("before submit").unwrap();
            }
            let before = service.kernel.compiler_publication_epoch();
            let submission = service.submit(&bundle(source), run.application_output_bytes as u64,
                run.compile_dispatches as u64, &exec, &auth);
            // Preprocessing runs synchronously, before a pollable job exists.
            if let PreprocessReject(code) = outcome {
                assert_eq!(submission.unwrap_err(), format!("Preprocess(PreprocessorRejected({code}))"), "{label}");
                assert_eq!(service.kernel.compiler_publication_epoch(), before);
                break;
            }
            let job = submission.unwrap_or_else(|e| panic!("{suite} {label} submit module {}/{}: {e:?}", index + 1, sources.len()));
            let mut debug = crate::anka64::execution_debug::ExecutionDebug::new(debug_label).unwrap();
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
        if !matches!(outcome, CompileReject | PreprocessReject(_)) {
            let before = service.kernel.compiler_publication_epoch();
            assert!(service.link(&[epochs[0], epochs[0]], &exec, &auth).is_err());
            assert_eq!(service.kernel.compiler_publication_epoch(), before);
            for _ in 0..(if epochs.len() > 1 { 2 } else { 1 }) {
                let before = service.kernel.compiler_publication_epoch();
                let baseline = if reclaim_links {
                    drain(&mut service);
                    Some(service.storage_counts("pre-link custody").unwrap())
                } else { None };
                let result = service.link(&epochs, &exec, &auth);
                if outcome == LinkReject {
                    assert!(result.is_err(), "{label}");
                    assert_eq!(service.kernel.compiler_publication_epoch(), before);
                } else {
                    let linked = result.unwrap();
                    if reclaim_links { service.storage_counts("linked custody").unwrap(); }
                    let reserved = service.kernel.fabric.scoped_pointers.total_reserved_bytes();
                    for _ in 0..2 {
                        let value = service.run(linked, &exec, |bytes| { assert!(bytes.is_empty()); Ok(()) }).unwrap();
                        assert_eq!(value, expected(outcome), "{label}");
                        assert_eq!(service.kernel.fabric.scoped_pointers.total_reserved_bytes(), reserved);
                    }
                    if reclaim_links {
                        service.kernel.discard_linked_compiler_publication(linked, Some(&auth)).unwrap();
                        assert!(service.kernel.linked_compiler_receipt(linked).is_err());
                        assert_eq!(service.kernel.compiler_publication_epoch(), linked);
                    }
                }
                if let Some(before_link) = baseline {
                    drain(&mut service);
                    assert_eq!(service.storage_counts("post-link custody").unwrap(), before_link, "{label}");
                    for &epoch in &epochs {
                        assert!(service.kernel.compiler_publication_receipt(epoch).is_some());
                    }
                }
                epochs.reverse();
            }
        }
        assert_eq!(service.storage_checkpoint(label).unwrap(), 0, "{label}");
    }
    eprintln!("{suite} both paths complete cases={} elapsed={:?}", cases.len(), started.elapsed());
}
