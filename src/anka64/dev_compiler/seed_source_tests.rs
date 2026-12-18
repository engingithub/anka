//! Exercise the actual CC_A entry and source transport before rebuilding CC_B.
use super::*;

#[test]
fn tc142_active_seed_arithmetic_and_exact_ccb_bootstrap() {
    // This is the preceding bootstrap edge, not CC_B compiling Stage-3. The
    // shared BT121 initializer contains division before CC_B exists.
    let config = CompilerRunConfig::from_environment().unwrap();
    let seed = cc::compile(&build_6b4_compiler_with_source_controls()).to_bytes();
    assert!(seed.len() <= config.bootstrap_output_bytes, "active seed exceeds selected image budget");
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
    assert!(seed.len() <= config.bootstrap_output_bytes);
    if seed.len() <= LAYOUT_SRC as usize {
        assert_eq!(layout.child_code, 0);
    } else {
        assert_eq!(layout.child_code, layout.parent_code);
        assert!(layout.child_code >= layout.tables_base + BootstrapTables::compiler().capacity());
    }
    assert!(layout.child_code + seed.len() as u64 <= layout.child_stack);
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
        mapped_backing={backing} source_base={:#x} seed_code={} seed_base={:#x}",
        source.len(), config.bootstrap_source_bytes, layout.source_base, seed.len(), layout.child_code);
}

// Audit the real AST, not the C-hosted approximation of the later producers.
// Collect all width/depth/arity failures before attempting code generation.
fn seed_encoding_errors(program: &cc::Program) -> Vec<String> {
    use crate::anka64::isa::fits_imm18;
    fn visit_expr(expr: &cc::Expr, function: &str, errors: &mut Vec<String>) {
        use cc::Expr::*;
        match expr {
            IntLit(value) if !crate::anka64::isa::fits_imm18(*value) =>
                errors.push(format!("{function}: literal {value} exceeds IMM18")),
            BinOp(_, a, b) | DerefAssign(a, b) => {
                visit_expr(a, function, errors);
                visit_expr(b, function, errors);
            }
            Deref(value) | Assign(_, value) => visit_expr(value, function, errors),
            Call(name, args) => {
                if args.len() > 4 { errors.push(format!("{function}: {name} has more than four arguments")); }
                for arg in args { visit_expr(arg, function, errors); }
            }
            Syscall(_, args) => {
                if args.len() > 5 { errors.push(format!("{function}: syscall has more than five arguments")); }
                for arg in args { visit_expr(arg, function, errors); }
            }
            IntLit(_) | Var(_) | AddrOf(_) | Sysret(_) => {}
        }
    }
    fn statements(body: &[cc::Stmt], function: &str, errors: &mut Vec<String>) {
        use cc::Stmt::*;
        for statement in body {
            let root = match statement {
                Return(value) | Expr(value) | VarDecl(_, _, Some(value)) => Some(value),
                If(condition, yes, no) => {
                    statements(yes, function, errors);
                    statements(no, function, errors);
                    Some(condition)
                }
                While(condition, body) => { statements(body, function, errors); Some(condition) }
                VarDecl(_, _, None) | Trap(_) => None,
            };
            if let Some(root) = root {
                let depth = cc::scratch_regs(root);
                if depth > cc::SCRATCH_REGS {
                    errors.push(format!("{function}: scratch depth {depth} exceeds {}", cc::SCRATCH_REGS));
                }
                visit_expr(root, function, errors);
            }
        }
    }
    let mut errors = Vec::new();
    for function in &program.functions {
        if function.params.len() > 4 {
            errors.push(format!("{}: more than four parameters", function.name));
        }
        let frame = ((function.params.len() + function.locals.len()) * 8) as i64;
        if !fits_imm18(frame) || !fits_imm18(-frame) {
            errors.push(format!("{}: frame {frame} exceeds IMM18", function.name));
        }
        statements(&function.body, &function.name, &mut errors);
    }
    errors
}

#[test]
fn tc143_active_seed_encoding_preflight() {
    use crate::anka64::{cc::{Expr, Stmt, BinOp}, isa::{OFF22_MIN, OFF22_MAX}};
    let program = build_6b4_compiler_with_source_controls();
    let errors = seed_encoding_errors(&program);
    assert!(errors.is_empty(), "active seed encoding errors:\n{}", errors.join("\n"));
    let seed = cc::compile(&program).to_bytes();
    let selected = CompilerRunConfig::from_environment().unwrap();
    assert!(seed.len() <= selected.bootstrap_output_bytes);
    // Prove that the audit catches both endpoints, even if the first bad
    // literal would have stopped code generation, and a separate depth fault.
    let mut hostile = program.clone();
    hostile.functions[0].body.push(Stmt::Expr(Expr::IntLit(OFF22_MIN as i64)));
    hostile.functions[0].body.push(Stmt::Expr(Expr::IntLit(OFF22_MAX as i64)));
    let mut deep = Expr::IntLit(0);
    for _ in 0..cc::SCRATCH_REGS {
        deep = Expr::BinOp(BinOp::Or, Box::new(Expr::IntLit(0)), Box::new(deep));
    }
    hostile.functions[0].body.push(Stmt::Expr(deep));
    let failures = seed_encoding_errors(&hostile);
    assert_eq!(failures.len(), 3, "{failures:?}");
    assert!(failures.iter().any(|e| e.contains(&OFF22_MIN.to_string())));
    assert!(failures.iter().any(|e| e.contains(&OFF22_MAX.to_string())));
    assert!(failures.iter().any(|e| e.contains("scratch depth")));
    eprintln!("TC143 seed preflight: functions={} code_bytes={} selected_image_limit={} literals=IMM18 scratch_limit={}",
        program.functions.len(), seed.len(), selected.bootstrap_output_bytes, cc::SCRATCH_REGS);
}

#[test]
fn tc143_seed_patch_guards_execute_at_zero_and_relocated() {
    use crate::anka64::{core::{Anka64Core, StepResult},
        state::AgentId, isa::{Asm64, Cond, SP, OFF22_MIN, OFF22_MAX},
        guest_compiler::WS_ERROR};
    let seed = build_6b4_compiler_with_source_controls();
    let lo = OFF22_MIN as i64;
    let hi = OFF22_MAX as i64;
    // (patch position, target, written prefix, admitted). Sparse virtual
    // mappings exercise both OFF22 endpoints without an 8-MiB test allocation.
    let cases: [(i64, i64, i64, bool); 12] = [
        (4, 4, 8, true), (4, 4 + 4*hi, 8, true),
        (4 - 4*lo, 4, 8 - 4*lo, true),
        (4, 4 + 4*(hi+1), 8, false),
        (4 - 4*(lo-1), 4, 8 - 4*(lo-1), false),
        (4, 4, 7, false), (4, 4, 3, false), (4, 4, -1, false),
        (2, 4, 8, false), (4, 6, 8, false),
        (-4, 4, 8, false), (4, -4, 8, false),
    ];
    for name in ["patch_call", "patch_branch"] {
        let mut function = seed.functions.iter().find(|f| f.name == name).unwrap().clone();
        function.name = "main".into();
        let code = cc::compile(&cc::Program { functions: vec![function] }).to_bytes();
        assert!(code.len() <= 4096);
        for code_base in [0, 0x200000] {
            for &(site, target, written, admitted) in &cases {
                let mut fabric = Fabric::new(0x10000);
                let text = fabric.alloc_object("patch-test-code", 4096, ObjectKind::Memory);
                let ws = fabric.alloc_object("patch-test-workspace", 4096, ObjectKind::Memory);
                let out = fabric.alloc_object("patch-test-output", 4096, ObjectKind::Memory);
                let stack = fabric.alloc_object("patch-test-stack", 4096, ObjectKind::Memory);
                for (object, physical) in [(text, 0), (ws, 0x1000), (out, 0x2000), (stack, 0x3000)] {
                    fabric.place_object(object, physical);
                }
                fabric.write_physical(0, &code);
                fabric.write_physical(0x1000 + (WS_OUT_POS - LAYOUT_WS) as u64,
                    &written.to_le_bytes());
                let mut expected = vec![0xa5; 4096];
                fabric.write_physical(0x2000, &expected);
                assert!(fabric.seal_object(text));
                let domain = fabric.create_domain();
                fabric.grant(domain, text, 0, 4096, Permissions::RX);
                for object in [ws, out, stack] { fabric.grant(domain, object, 0, 4096, Permissions::RW); }
                let mut core = Anka64Core::new(AgentId(0), domain);
                core.address_map.add(code_base, 4096, text);
                core.address_map.add(LAYOUT_WS as u64, 4096, ws);
                let output_base = (LAYOUT_OUT as u64 + site.max(0) as u64) & !4095;
                core.address_map.add(output_base, 4096, out);
                core.address_map.add(0x4000, 4096, stack);
                core.pc = code_base;
                core.r[SP as usize] = 0x5000;
                core.r[0] = site as u64;
                if name == "patch_call" { core.r[1] = target as u64; }
                else { core.r[1] = Cond::Ne as u64; core.r[2] = target as u64; }
                let result = core.run(&mut fabric, 10000);
                assert!(matches!(result, StepResult::Halted),
                    "{name} base={code_base:#x} site={site} target={target}: {result:?}");
                let error = u64::from_le_bytes(fabric.read_physical(
                    0x1000 + (WS_ERROR - LAYOUT_WS) as u64, 8).try_into().unwrap());
                assert_eq!(error, if admitted { 0 } else { 1 }, "{name} site={site} target={target}");
                if admitted {
                    let delta = (target/4 - site/4) as i32;
                    let mut instruction = Asm64::new();
                    if name == "patch_call" { instruction.call(delta); }
                    else { instruction.bcc(Cond::Ne, delta); }
                    let offset = (LAYOUT_OUT as u64 + site as u64 - output_base) as usize;
                    expected[offset..offset+4].copy_from_slice(&instruction.to_bytes());
                }
                assert_eq!(fabric.read_physical(0x2000, 4096), expected.as_slice(),
                    "{name} site={site} target={target}: only an admitted four-byte slot may change");
            }
        }
    }
}

#[test]
fn tc143_seed_image_policy_refuses_before_execution() {
    let config = CompilerRunConfig { bootstrap_output_bytes: 4096, ..CompilerRunConfig::default() };
    let result = run_compiler_with_config(&vec![0xff; 4097], true, b"probe", OUTPUT_SIZE as u64,
        None, 0, false, BootstrapTables::compiler(), config.bootstrap_source_bytes as u64, config);
    assert!(matches!(result, Err(DevelopmentCompileError::CompilerImageTooLarge)));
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
