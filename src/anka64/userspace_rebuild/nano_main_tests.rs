//! TC198. Admit a relocatable main object with unresolved imports.
//! Native bytes serve only as a comparison for two independent guest paths.
use super::*;
use crate::anka64::{
    compiler_adapter::producer::PreparedProducer,
    execution_debug::ExecutionDebug,
    os::compiler_retry::service::{RebuildService, storage_checks},
    pointer_frames::ValidatedPointerModule,
    source_bundle::SourceBundleMember,
};
use std::{fs, path::PathBuf, time::Instant};

fn inputs() -> (SourceBundle, Vec<u8>) {
    let dir = PathBuf::from(std::env::var_os("TC198_INPUTS").expect("use the TC198 runner"));
    let source = fs::read(dir.join("nano.i")).unwrap();
    let expected = fs::read(dir.join("nano.aom")).unwrap();
    let bundle = SourceBundle::new("/main.c",
        [SourceBundleMember::new("/main.c", source).unwrap()]).unwrap();
    (bundle, expected)
}

#[test]
#[ignore = "TC198 protected module admission and service quota preflight"]
fn tc198_nano_admission() {
    let (bundle, expected) = inputs();
    let (registry, _, storage) = RebuildService::selected_profiles().unwrap();
    storage_checks::preflight(registry, storage, &[bundle]).unwrap();
    let module = ValidatedPointerModule::from_aom(&expected).expect("nano.c protected admission");
    let aom = module.module();
    let main = aom.symbol("main").unwrap();
    assert!(main.is_export() && main.parameter_types.as_slice() == [1, 2002]);
    assert!(module.frames().iter().any(|f| f.entry == main.value));
    assert!(aom.symbol("regcomp").unwrap().is_import());
    assert!(aom.symbol("process_a_keystroke").unwrap().is_export());
    assert!(!aom.relocations.is_empty());
    assert!(ValidatedPointerModule::from_aom_with_limit(&expected, expected.len() as u64 - 1).is_err());
    eprintln!("TC198 protected module admitted frames={} imports={} relocations={}",
        module.frames().len(), aom.symbols.iter().filter(|s| s.is_import()).count(),
        aom.relocations.len());
}

#[test]
#[ignore = "TC198 fixed point and complete ported nano.c from the expanded source"]
fn tc198_nano_both_paths() {
    let start = Instant::now();
    let (bundle, expected) = inputs();
    let exec = DeveloperExecutionAuthority::provision();
    let auth = RebuildPublicationAuthority::provision();
    let lineage = crate::anka64::cc2_fixed_point::witness_cc2_fixed_point(
        Some(&exec),
        include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),
        include_bytes!("../../../userspace/system/compiler/ankapp.c"),
        include_bytes!("../../../userspace/system/compiler/ankald.c"),
    ).unwrap();
    assert_eq!(lineage.aom_1, lineage.aom_2);
    assert_ne!(lineage.cc2_1_key.object, lineage.cc2_2_key.object);
    lineage.application_tools().unwrap();
    assert!(crate::anka64::cc2_fixed_point::linked_compilers_identical(&lineage.cc2_1, &lineage.cc2_2));
    eprintln!("TC198 exact fixed point AOM={} elapsed={:?}", lineage.aom_1.len(), start.elapsed());
    {
        let mut store = RebuildArtifactStore::new();
        let epoch = store.compile_module(store.epoch(), &lineage, &bundle,
            Some(&exec), Some(&auth)).unwrap();
        assert!(store.artifact_bytes(epoch).unwrap() == expected.as_slice(), "Stage3 nano.c drift");
    }
    eprintln!("TC198 Stage3 matched {} bytes", expected.len());
    let producer = PreparedProducer::build(&lineage, &exec).unwrap();
    let mut service = RebuildService::new_with_prepared_producer(&lineage, &exec, &producer).unwrap();
    let run = service.kernel.fabric.compiler_run_config;
    let job = service.submit(&bundle, run.application_output_bytes as u64,
        run.compile_dispatches as u64, &exec, &auth).unwrap();
    let mut debug = ExecutionDebug::new("tc198-abi2").unwrap();
    let mut polls = 0;
    let epoch = loop {
        if let Some(epoch) = service.poll(job, &exec, &auth).unwrap() { break epoch; }
        polls += 1;
        debug.check(&service.kernel, polls, || service.diagnostic_progress(job)).unwrap();
    };
    let length = service.kernel.compiler_publication_receipt(epoch).unwrap().length;
    assert_eq!(length, expected.len() as u64);
    // The publication read API permits up to one page at a time.
    let mut actual = vec![0; expected.len()];
    let mut offset = 0;
    for chunk in actual.chunks_mut(crate::anka64::placement::PLACEMENT_PAGE_SIZE as usize) {
        service.kernel.read_compiler_publication(epoch, offset, chunk).unwrap();
        offset += chunk.len() as u64;
    }
    assert!(actual == expected, "ABI2 nano.c drift");
    eprintln!("TC198 both paths matched nano.c bytes={} elapsed={:?}", length, start.elapsed());
}
