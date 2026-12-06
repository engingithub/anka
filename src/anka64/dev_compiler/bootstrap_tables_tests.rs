//! BT121 real guest construction/boundary tests. Run on the developer laptop.
use super::*;
use std::sync::OnceLock;

fn ccb() -> &'static Vec<u8> {
    static IMAGE:OnceLock<Vec<u8>>=OnceLock::new();
    IMAGE.get_or_init(||bootstrap_extended_ccb().unwrap())
}
fn stage3() -> &'static CompiledCImage {
    static IMAGE:OnceLock<CompiledCImage>=OnceLock::new();
    IMAGE.get_or_init(||compile_c_with_extended_ccb(ccb(),include_bytes!(
        "../../../userspace/system/compiler/ankacc2_stage3.c")).unwrap())
}
fn source(count:usize) -> String {
    let mut s=String::from("int main(){return 42;}");
    for n in 1..count {s.push_str(&format!("int f{n}(){{return {n};}}"));}
    s
}
fn tables(f:u64,x:u64)->BootstrapTables {
    BootstrapTables::new(f,x,bootstrap_tables::TABLE_LIMIT).unwrap()
}
#[test]
fn bt121_real_compilers_cross_64_and_explicit_reservation_boundaries() {
    assert!(stage3().function_count>64,"new compiler must actually exceed old table");
    for compiler in [ccb().as_slice(),stage3().bytes.as_slice()] {
        for n in [63,64,65,127,128] {
            let image=compile_c_with_bootstrap_tables(compiler,source(n).as_bytes(),tables(128,1024)).unwrap();
            assert_eq!(image.function_count,n as u64);
            assert_eq!(image.process_slots_observed,2);
        }
        assert_eq!(compile_c_with_bootstrap_tables(compiler,source(129).as_bytes(),tables(128,1024)),
            Err(DevelopmentCompileError::CompilerRejected(28)));
        let accepted=compile_c_with_bootstrap_tables(compiler,source(129).as_bytes(),tables(256,1024)).unwrap();
        assert_eq!(accepted.function_count,129);
        let a=compile_c_with_bootstrap_tables(compiler,source(65).as_bytes(),tables(65,128)).unwrap();
        let b=compile_c_with_bootstrap_tables(compiler,source(65).as_bytes(),tables(256,1024)).unwrap();
        assert_eq!(a.bytes,b.bytes,"capacity must not change emitted program bytes");
        assert_eq!(compile_c_with_bootstrap_tables(compiler,
            b"int main(){return 1;}int main(){return 2;}",tables(128,1024)),
            Err(DevelopmentCompileError::CompilerRejected(5)));
    }
}
#[test]
fn bt121_forward_calls_have_independent_finite_capacity() {
    for (compiler,text) in [(ccb().as_slice(),b"int main(){return later()+later();}int later(){return 21;}".as_slice()),
        (stage3().bytes.as_slice(),b"int later();int main(){return later()+later();}int later(){return 21;}".as_slice())] {
        assert_eq!(compile_c_with_bootstrap_tables(compiler,text,tables(128,1)),
            Err(DevelopmentCompileError::CompilerRejected(28)));
        let a=compile_c_with_bootstrap_tables(compiler,text,tables(128,2)).unwrap();
        let b=compile_c_with_bootstrap_tables(compiler,text,tables(256,1024)).unwrap();
        assert_eq!(a.bytes,b.bytes);
    }
}
#[test]
fn bt121_table_transport_is_disjoint_and_header_is_read_only() {
    use crate::anka64::isa::{Asm64,R0,R1,R2,R3};
    for header in [false,true] {
        let mut code=Asm64::new();
        code.movi(R1,TABLE_CONTROL as i32);code.ld(R2,R1,0);
        code.movi(R3,42);
        code.st(R3,R2,if header {0}else{128});
        code.movi(R1,LAYOUT_OUT as i32);code.st(R3,R1,0);
        code.movi(R1,WS_OUT_POS as i32);code.movi(R2,8);code.st(R2,R1,0);
        code.movi(R0,5);code.movi(R1,LAYOUT_OUT as i32);code.movi(R2,0);code.movi(R3,0);code.trap(0);
        code.movi(R0,0);code.movi(R1,0);code.trap(0);
        let result=compile_c_with_bootstrap_tables(&code.to_bytes(),b"probe",tables(128,1024));
        if header {assert!(result.is_err(),"child cannot write descriptor");}
        else {assert_eq!(result.unwrap().bytes,42u64.to_le_bytes());}
    }
    for source_size in [SOURCE_SIZE as u64,0x10000] {
        let p=tables(4096,4096);
        let layout=compiler_virtual_layout_with_tables(200000,false,0x100000,source_size,p).unwrap();
        assert!(layout.tables_base>=LAYOUT_OUT as u64+0x100000);
        assert!(layout.tables_base+p.capacity()<=layout.child_code);
        assert!(layout.tables_base+p.capacity()<=layout.parent_code);
    }
}
