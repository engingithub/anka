//! Exercise the actual CC_A entry and source transport before rebuilding CC_B.
use super::*;

#[test]
fn pp136_bootstrap_selected_source_preflight() {
    let config = CompilerRunConfig::from_environment().expect("invalid ANKA_COMPILER_RUN_CONFIG");
    let source = extended_compiler_source();
    config.admit_bootstrap_source(source.len()).expect("selected CC_A source capacity");
    let seed = cc::compile(&build_6b4_compiler_with_source_controls()).to_bytes();
    let backing = compiler_source_backing_size(source.len()).unwrap();
    let layout = compiler_virtual_layout_with_tables(seed.len(), true,
        bootstrap_compiler_output_size(), backing, BootstrapTables::compiler()).unwrap();
    assert_eq!(layout.child_code, 0);
    assert!(seed.len() <= LAYOUT_SRC as usize);
    assert!(source.len() as u64 + 8 <= backing);
    assert!(layout.source_base + backing <= layout.tables_base);
    assert!(layout.tables_base < layout.parent_code);
    assert!(layout.tables_base < layout.child_stack);
    if backing > SOURCE_SIZE as u64 {
        assert!(layout.source_base >= LAYOUT_OUT as u64 + bootstrap_compiler_output_size());
    } else {
        assert_eq!(layout.source_base, LAYOUT_SRC as u64);
    }
    eprintln!("PP136 bootstrap preflight: source_payload={} envelope=8 selected_ceiling={} \
        mapped_backing={backing} source_base={:#x} seed_code={}",
        source.len(), config.bootstrap_source_bytes, layout.source_base, seed.len());
}

#[test]
fn pp136_bootstrap_source_controls_execute_across_old_windows() {
    let seed = cc::compile(&build_6b4_compiler_with_source_controls()).to_bytes();
    let program = b"int main(){return 42;}";
    let config = CompilerRunConfig { bootstrap_source_bytes: 131072, ..CompilerRunConfig::default() };
    let mut baseline = None;
    // Fixed window, its exact edge, first relocated byte, and beyond the later
    // 64-KiB transport ceiling. Whitespace forces the real scanner to reach the
    // complete program at the end; all variants must emit identical code.
    for length in [program.len(), SOURCE_SIZE as usize - 8, SOURCE_SIZE as usize - 7, 65537] {
        let mut source = vec![b' '; length - program.len()];
        source.extend_from_slice(program);
        let limit = config.admit_bootstrap_source(source.len()).unwrap();
        let image = run_compiler_with_config(&seed, true, &source,
            bootstrap_compiler_output_size(), None, 0, false, BootstrapTables::compiler(),
            limit, config).unwrap_or_else(|e| panic!("CC_A payload={length}: {e:?}")).image;
        assert_eq!(image.function_count, 1);
        assert_eq!(image.lit_start, 0);
        assert_eq!(image.process_slots_observed, 2);
        if let Some(ref expected) = baseline { assert_eq!(&image.bytes, expected); }
        else { baseline = Some(image.bytes); }
        eprintln!("PP136 CC_A source transport passed: payload={length}");
    }
}

#[test]
fn pp136_bootstrap_small_selected_ceiling_refuses_before_guest_execution() {
    let source = extended_compiler_source();
    let config = CompilerRunConfig { bootstrap_source_bytes: source.len() + 7,
        ..CompilerRunConfig::default() };
    // The invalid instruction image must never execute: admission is first.
    let result = run_compiler_with_config(&[0xff; 8], true, source.as_bytes(),
        bootstrap_compiler_output_size(), None, 0, false, BootstrapTables::compiler(),
        config.bootstrap_source_bytes as u64, config);
    match result.err().expect("one-byte-short source policy must refuse") {
        DevelopmentCompileError::InvalidRunConfig(detail) => {
            assert!(detail.contains(&format!("requires {} bytes", source.len()+8)), "{detail}");
            assert!(detail.contains("bootstrap_source_bytes="), "{detail}");
        }
        e => panic!("expected source admission refusal before executing the invalid image: {e:?}"),
    }
    assert!(compiler_source_backing_size(usize::MAX).is_err());
}
