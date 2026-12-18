//! Exercise the actual CC_A entry and source transport before rebuilding CC_B.
use super::*;

#[test]
fn tc142_active_seed_arithmetic_and_exact_ccb_bootstrap() {
    // This is the preceding bootstrap edge, not CC_B compiling Stage-3. The
    // shared BT121 initializer contains division before CC_B exists.
    let config = CompilerRunConfig::from_environment().unwrap();
    let seed = cc::compile(&build_6b4_compiler_with_source_controls()).to_bytes();
    assert!(seed.len() <= LAYOUT_SRC as usize, "active seed overlaps its source window");
    let compile_seed = |source: &[u8]| {
        let limit = config.admit_bootstrap_source(source.len()).unwrap();
        run_compiler_with_config(&seed, true, source, bootstrap_compiler_output_size(),
            None, 0, false, BootstrapTables::compiler(), limit, config)
            .expect("active CC_A must compile the complete source").image
    };
    // Use the real bridge again to execute the emitted instructions and publish
    // a sentinel. This requires no application compiler or fixed-point rebuild.
    let source = br#"
int take(int n){*73736=*73736+1;return n;}
int main(){
int hi=((1<<62)-1)+(1<<62);int lo=1<<63;int q=0;int r=0;
*73736=0;q=take(84)/take(2);r=take(85)%take(43);
if((q!=42)|(r!=42)|(*73736!=4)){return 1;}
if((20/3*2!=12)|(20/3/2!=3)|(20%6/2!=1)|(20/(8/2)!=5)){return 2;}
if(((0-7)/3!=(0-2))|((0-7)%3!=(0-1))|(7/(0-3)!=(0-2))|(7%(0-3)!=1)){return 3;}
if((lo/1!=lo)|(lo%1!=0)|(lo/lo!=1)|(hi/lo!=0)|(hi%lo!=hi)){return 4;}
if((hi/((1<<30))!=((1<<33)-1))|(hi%((1<<30))!=((1<<30)-1))){return 5;}
*73728=42;*49224=8;return syscall(5,73728,0,0);
}
"#;
    let image = compile_seed(source);
    for opcode in [12, 13] {
        assert!(image.bytes.chunks_exact(4).any(|word|
            u32::from_le_bytes(word.try_into().unwrap()) >> 26 == opcode),
            "active seed must emit the checked CPU opcode {opcode}");
    }
    let output = compile_c_with_ccb(&image.bytes, b"probe").unwrap();
    assert_eq!(output.bytes, 42u64.to_le_bytes());
    for expression in ["7/0", "7%0", "(1<<63)/(0-1)", "(1<<63)%(0-1)"] {
        let source = format!("int main(){{*73728={expression};*49224=8;return syscall(5,73728,0,0);}}");
        let image = compile_seed(source.as_bytes());
        assert!(matches!(compile_c_with_ccb(&image.bytes, b"probe"),
            Err(DevelopmentCompileError::CompilerFault(_))), "{expression}");
    }
    // Compile every byte of today's generated CC_B with the actual seed. Then
    // execute that exact image, including its shared initializer and policy.
    let exact_source = extended_compiler_source();
    let ccb = compile_seed(exact_source.as_bytes());
    assert_eq!(ccb.lit_start, 0);
    let probe = compile_c_with_extended_ccb(&ccb.bytes, source).unwrap();
    assert_eq!(compile_c_with_ccb(&probe.bytes, b"probe").unwrap().bytes,
        42u64.to_le_bytes());
    eprintln!("TC142 active CC_A: checked arithmetic, faults and complete CC_B bootstrap passed; seed_bytes={} source_bytes={} ccb_bytes={}",
        seed.len(), exact_source.len(), ccb.bytes.len());
}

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
