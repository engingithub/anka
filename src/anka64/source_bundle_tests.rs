//! Phase 10.5 executable witnesses for explicit source bundles and the
//! include-only userspace preprocessor.

use std::fs;
use std::sync::OnceLock;

use super::aom::{AomModule, AOM_BINDING_IMPORT};
use super::ankald::run_ankald;
use super::dev_compiler::{
    bootstrap_development_ccb, bootstrap_extended_ccb,
    compile_c_to_aom_stage3, compile_c_with_ccb, compile_c_with_extended_ccb,
    CompiledCImage,
};
use super::source_bundle::{
    compile_source_bundle_to_aom_stage3, run_ankapp,
    AnkaPreprocessError, SourceBundle, SourceBundleCompileError, SourceBundleError,
    SourceBundleMember,
};

fn stage3_source() -> &'static [u8] {
    include_bytes!(concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/userspace/system/compiler/ankacc2_stage3.c"
    ))
}

fn ankapp_source() -> &'static [u8] {
    include_bytes!(concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/userspace/system/compiler/ankapp.c"
    ))
}

fn ankald_source() -> &'static [u8] {
    include_bytes!(concat!(
        env!("CARGO_MANIFEST_DIR"),
        "/userspace/system/compiler/ankald.c"
    ))
}

fn canonical_ccb() -> &'static Vec<u8> {
    static IMAGE: OnceLock<Vec<u8>> = OnceLock::new();
    IMAGE.get_or_init(|| {
        bootstrap_development_ccb().expect("Phase 10.5 must bootstrap canonical CC_B")
    })
}

fn extended_ccb() -> &'static Vec<u8> {
    static IMAGE: OnceLock<Vec<u8>> = OnceLock::new();
    IMAGE.get_or_init(|| {
        bootstrap_extended_ccb().expect("Phase 10.5 must bootstrap extended CC_B")
    })
}

fn stage3_image() -> &'static CompiledCImage {
    static IMAGE: OnceLock<CompiledCImage> = OnceLock::new();
    IMAGE.get_or_init(|| {
        compile_c_with_extended_ccb(extended_ccb(), stage3_source())
            .expect("extended CC_B must build the real Stage-3 AnkaCC2")
    })
}

fn ankapp_image() -> &'static CompiledCImage {
    static IMAGE: OnceLock<CompiledCImage> = OnceLock::new();
    IMAGE.get_or_init(|| {
        compile_c_with_ccb(canonical_ccb(), ankapp_source())
            .expect("canonical CC_B must compile the real userspace ankapp")
    })
}

fn ankald_image() -> &'static CompiledCImage {
    static IMAGE: OnceLock<CompiledCImage> = OnceLock::new();
    IMAGE.get_or_init(|| {
        compile_c_with_extended_ccb(extended_ccb(), ankald_source())
            .expect("extended CC_B must compile the real userspace ankald")
    })
}

fn member(name: &str, text: &str) -> SourceBundleMember {
    SourceBundleMember::new(name, text.as_bytes().to_vec()).unwrap()
}

fn simple_bundle() -> SourceBundle {
    SourceBundle::new(
        "/src/main.c",
        [
            member("/src/main.c", "#include \"/include/anka/add.h\"\nint main(){return addone(41);}\n"),
            member("/include/anka/add.h", "int addone(int x);\n"),
        ],
    ).unwrap()
}

#[test]
fn p105_source_bundle_is_exact_unique_and_order_independent() {
    let a = SourceBundle::new(
        "/src/main.c",
        [member("/src/main.c", "int main(){return 0;}"), member("/h", "int x();")],
    ).unwrap();
    let b = SourceBundle::new(
        "/src/main.c",
        [member("/h", "int x();"), member("/src/main.c", "int main(){return 0;}")],
    ).unwrap();
    assert_eq!(a, b);
    assert_eq!(a.get("/h").unwrap().bytes(), b"int x();");
    assert!(a.get("h").is_none(), "lookup is exact and has no path fallback");
}

#[test]
fn p105_duplicate_name_empty_bundle_and_missing_root_are_rejected() {
    assert_eq!(
        SourceBundle::new("/a", Vec::<SourceBundleMember>::new()),
        Err(SourceBundleError::EmptyBundle),
    );
    assert_eq!(
        SourceBundle::new("/missing", [member("/a", "x")]),
        Err(SourceBundleError::RootNotFound("/missing".to_string())),
    );
    assert_eq!(
        SourceBundle::new("/a", [member("/a", "x"), member("/a", "y")]),
        Err(SourceBundleError::DuplicateLogicalName("/a".to_string())),
    );
}

#[test]
fn p105_host_path_is_consumed_but_not_source_identity() {
    let path = std::env::temp_dir().join(format!("anka105-source-{}.h", std::process::id()));
    fs::write(&path, b"int answer();\n").unwrap();
    let from_host = SourceBundleMember::from_host_file("/include/answer.h", &path).unwrap();
    fs::remove_file(&path).unwrap();
    let from_bytes = SourceBundleMember::new("/include/answer.h", b"int answer();\n".to_vec()).unwrap();
    assert_eq!(from_host, from_bytes,
        "host pathname is not retained in source identity");
}

#[test]
fn p105_ccb_builds_real_userspace_ankapp() {
    let image = ankapp_image();
    assert!(image.code_size > 0);
    assert_eq!(image.lit_start, 0, "bootstrap ankapp remains code-only");
    assert_eq!(image.bytes.len() as u64, image.code_size);
    assert_eq!(image.process_slots_observed, 2,
        "building ankapp remains compile-only");
}

#[test]
fn p105_include_expansion_runs_inside_anka_and_is_deterministic() {
    let bundle = simple_bundle();
    let before = bundle.clone();
    let first = run_ankapp(&ankapp_image().bytes, &bundle).unwrap();
    let second = run_ankapp(&ankapp_image().bytes, &bundle).unwrap();
    assert_eq!(first, second);
    assert_eq!(first.process_slots_observed, 1,
        "ankapp is the only runtime process and never executes source output");
    assert_eq!(bundle, before, "preprocessing may not mutate bundle bytes");
    let text = std::str::from_utf8(&first.bytes).unwrap();
    assert!(!text.contains("#include"));
    assert!(text.contains("int addone(int x);"));
    assert!(text.contains("int main(){return addone(41);}"));
}

#[test]
fn p105_missing_include_has_no_ambient_fallback() {
    let bundle = SourceBundle::new(
        "/src/main.c",
        [member("/src/main.c", "#include \"/not/in/bundle.h\"\nint main(){return 0;}\n")],
    ).unwrap();
    assert_eq!(
        run_ankapp(&ankapp_image().bytes, &bundle),
        Err(AnkaPreprocessError::PreprocessorRejected(2)),
    );
}

#[test]
fn p105_active_include_cycle_is_rejected() {
    let bundle = SourceBundle::new(
        "/a.h",
        [
            member("/a.h", "#include \"/b.h\"\n"),
            member("/b.h", "#include \"/a.h\"\n"),
        ],
    ).unwrap();
    assert_eq!(
        run_ankapp(&ankapp_image().bytes, &bundle),
        Err(AnkaPreprocessError::PreprocessorRejected(4)),
    );
}

#[test]
fn p105_include_depth_bound_is_enforced() {
    let mut members = Vec::new();
    for i in 0..33 {
        let name = format!("/h{i}");
        let text = if i == 32 {
            "int answer();\n".to_string()
        } else {
            format!("#include \"/h{}\"\n", i + 1)
        };
        members.push(SourceBundleMember::new(name, text.into_bytes()).unwrap());
    }
    let bundle = SourceBundle::new("/h0", members).unwrap();
    assert_eq!(
        run_ankapp(&ankapp_image().bytes, &bundle),
        Err(AnkaPreprocessError::PreprocessorRejected(5)),
    );
}

#[test]
fn p105_macros_and_conditionals_remain_unearned() {
    let define = SourceBundle::new(
        "/main.c",
        [member("/main.c", "#define X 1\nint main(){return X;}\n")],
    ).unwrap();
    assert_eq!(
        run_ankapp(&ankapp_image().bytes, &define),
        Err(AnkaPreprocessError::PreprocessorRejected(6)),
    );

    let conditional = SourceBundle::new(
        "/main.c",
        [member("/main.c", "#ifdef X\nint main(){return 1;}\n#endif\n")],
    ).unwrap();
    assert_eq!(
        run_ankapp(&ankapp_image().bytes, &conditional),
        Err(AnkaPreprocessError::PreprocessorRejected(6)),
    );
}


#[test]
fn p105_malformed_angle_include_is_rejected_without_search_semantics() {
    let bundle = SourceBundle::new(
        "/main.c",
        [member("/main.c", "#include </include/anka/add.h>\nint main(){return 0;}\n")],
    ).unwrap();
    assert_eq!(
        run_ankapp(&ankapp_image().bytes, &bundle),
        Err(AnkaPreprocessError::PreprocessorRejected(8)),
    );
}

#[test]
fn p105_effective_source_bound_is_enforced_before_stage3() {
    let payload = vec![b'x'; super::guest_compiler::SOURCE_SIZE as usize - 8];
    let bundle = SourceBundle::new(
        "/main.c",
        [
            member("/main.c", "#include \"/huge.h\"\n"),
            SourceBundleMember::new("/huge.h", payload).unwrap(),
        ],
    ).unwrap();
    assert_eq!(
        run_ankapp(&ankapp_image().bytes, &bundle),
        Err(AnkaPreprocessError::PreprocessorRejected(7)),
    );
}

#[test]
fn p105_failed_preprocessing_never_enters_stage3() {
    let bundle = SourceBundle::new(
        "/main.c",
        [member("/main.c", "#include \"/missing.h\"\nint main(){return 0;}\n")],
    ).unwrap();
    assert_eq!(
        compile_source_bundle_to_aom_stage3(&ankapp_image().bytes, &stage3_image().bytes, &bundle),
        Err(SourceBundleCompileError::Preprocess(
            AnkaPreprocessError::PreprocessorRejected(2)
        )),
    );
}

#[test]
fn p105_bundle_preprocesses_to_one_stage3_translation_unit_and_links() {
    let caller = compile_source_bundle_to_aom_stage3(
        &ankapp_image().bytes,
        &stage3_image().bytes,
        &simple_bundle(),
    ).expect("complete include expansion must admit Stage-3 compilation");
    let caller_aom = AomModule::parse(&caller.bytes).unwrap();
    assert_eq!(caller_aom.symbol("addone").unwrap().binding, AOM_BINDING_IMPORT,
        "included header remains declaration text in the same translation unit");

    let callee = compile_c_to_aom_stage3(
        &stage3_image().bytes,
        b"int addone(int x){return x+1;}",
    ).unwrap();
    let linked = run_ankald(
        &ankald_image().bytes,
        &[&caller.bytes, &callee.bytes],
        "main",
    ).expect("10.5 effective source must feed the existing 10.3/10.4 pipeline");
    assert!(linked.code_size > 0);
    assert_eq!(linked.process_slots_observed, 1);
}

// TC120: these execute checked-in C inside Anka; native scanner checks alone
// cannot establish bootstrap compatibility, AOM equivalence or publication.
#[test]
fn tc120_stage3_comments_preserve_aom_and_reject_token_joining() {
    use super::dev_compiler::DevelopmentCompileError;
    let plain = b"int main(){int x=40;return x+2;}";
    let comments = b"/* lead */int/**/main(){int/**/x=40;// line\r\nreturn x/**/+/**/2;}/* tail */";
    let expected = compile_c_to_aom_stage3(&stage3_image().bytes, plain).unwrap();
    let actual = compile_c_to_aom_stage3(&stage3_image().bytes, comments).unwrap();
    assert_eq!(actual.bytes, expected.bytes);
    for source in [b"int main(){return 4/**/2;}".as_slice(),
        b"in/**/t main(){return 42;}", b"int main(){return 42;}/"] {
        assert!(compile_c_to_aom_stage3(&stage3_image().bytes, source).is_err());
    }
    for source in [b"int main(){return 42;}/*/".as_slice(),
        b"int main(){return 42;}/**", b"//x\\\ny", b"/*\0*/"] {
        assert_eq!(compile_c_to_aom_stage3(&stage3_image().bytes, source),
            Err(DevelopmentCompileError::CompilerRejected(27)));
    }
}

#[test]
fn tc120_preprocessor_masks_comments_and_preserves_literals_and_positions() {
    let source = "int/**/x;/*abc\r\ndef*/\n//tail";
    let bundle = SourceBundle::new("/main.c", [member("/main.c", source)]).unwrap();
    let before = bundle.clone();
    let result = run_ankapp(&ankapp_image().bytes, &bundle).unwrap();
    assert_eq!(result.bytes, b"int    x;     \r\n     \n      ");
    assert_eq!(result.bytes.len(), source.len());
    assert_eq!(bundle, before);
    // Preprocessor shielding is independent of the compiler's literal grammar.
    let literal = "\"http://host/*path*/\" '\\'' \"escaped\\\"//text\"";
    let bundle = SourceBundle::new("/main.c", [member("/main.c", literal)]).unwrap();
    assert_eq!(run_ankapp(&ankapp_image().bytes, &bundle).unwrap().bytes, literal.as_bytes());
}

#[test]
fn tc120_preprocessor_shields_directives_and_expands_commented_include() {
    let bundle = SourceBundle::new("/main.c", [
        member("/main.c", "/*\n#include \"/missing.h\"\n*/\n/* lead */ # /* gap */ include /* gap */ \"/h\" /* tail\n#include \"/missing.h\"\n*/int main(){return 42;}"),
        member("/h", "int helper(); // header EOF"),
    ]).unwrap();
    let before = bundle.clone();
    let result = run_ankapp(&ankapp_image().bytes, &bundle).unwrap();
    let text = std::str::from_utf8(&result.bytes).unwrap();
    assert!(text.contains("int helper();"));
    assert!(text.ends_with("int main(){return 42;}"));
    assert!(!text.contains("include"));
    assert_eq!(bundle, before);
    let module = compile_source_bundle_to_aom_stage3(
        &ankapp_image().bytes, &stage3_image().bytes, &bundle).unwrap();
    AomModule::parse(&module.bytes).unwrap();
    // Include operands are exact header names, not escaped string values.
    let opaque = SourceBundle::new("/main.c", [
        member("/main.c", "#include \"/a\\\"\n"),
        member("/a\\", "int helper();"),
    ]).unwrap();
    assert_eq!(run_ankapp(&ankapp_image().bytes, &opaque).unwrap().bytes,
        b"int helper();\n");
}

#[test]
fn tc120_preprocessor_malformed_comment_cannot_publish_or_cross_members() {
    for source in ["/*/", "/**", "//x\\\ny", "x\\\r\ny", "\"unclosed", "/*\0*/"] {
        let bundle = SourceBundle::new("/main.c", [member("/main.c", source)]).unwrap();
        assert_eq!(run_ankapp(&ankapp_image().bytes, &bundle),
            Err(AnkaPreprocessError::PreprocessorRejected(9)));
        assert!(matches!(compile_source_bundle_to_aom_stage3(
            &ankapp_image().bytes, &stage3_image().bytes, &bundle),
            Err(SourceBundleCompileError::Preprocess(AnkaPreprocessError::PreprocessorRejected(9)))));
    }
    let bundle = SourceBundle::new("/main.c", [
        member("/main.c", "#include \"/h\"\n*/int main(){return 42;}"),
        member("/h", "/*"),
    ]).unwrap();
    assert_eq!(run_ankapp(&ankapp_image().bytes, &bundle),
        Err(AnkaPreprocessError::PreprocessorRejected(9)));
}

// TC122: actual guest Stage-3 produces AOM; skipped RHS remains mandatory source.
#[test]
fn tc122_stage3_logical_tokens_precedence_and_rejections() {
    let plain=b"int main(){return 1||0&&2;}";
    let commented=b"int main(){return 1/**/||/**/0&&2;}";
    let a=compile_c_to_aom_stage3(&stage3_image().bytes,plain).unwrap();
    let b=compile_c_to_aom_stage3(&stage3_image().bytes,commented).unwrap();
    assert_eq!(a.bytes,b.bytes);
    AomModule::parse(&a.bytes).unwrap();
    for source in [b"int main(){return 0&&;}".as_slice(),
        b"int main(){return 1||missing();}",b"int main(){return 1| |2;}",
        b"int main(){return 1&/**/&2;}",
        b"void nothing();int main(){return 0&&nothing();}void nothing(){return;}"] {
        assert!(compile_c_to_aom_stage3(&stage3_image().bytes,source).is_err());
    }
}
