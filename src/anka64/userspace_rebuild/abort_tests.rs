//! TC175. The laptop native gate consumes the same modules and target header.
use super::compiler_cases::{self, Case, Outcome::*};
use crate::anka64::source_bundle::{SourceBundle, SourceBundleMember};

fn bundle(source: &[u8]) -> SourceBundle {
    SourceBundle::new("/bin/abort.c", [
        SourceBundleMember::new("/bin/abort.c",source.to_vec()).unwrap(),
        SourceBundleMember::new("/include/stdlib.h",
            include_bytes!("../../../userspace/include/stdlib.h").to_vec()).unwrap(),
    ]).unwrap()
}

const CASES: &[Case] = &[
    ("header", Abort, &[b"#include \"/include/stdlib.h\"\nint main(){abort();return 42;}\n"]),
    ("direct", Abort, &[b"int main(){abort();return 42;}\n"]),
    ("final statement", Abort, &[b"int main(){abort();}\n"]),
    ("final helper", Abort, &[b"int f(){abort();} int main(){return f();}\n"]),
    ("both branches", Abort, &[b"int main(){if(1)abort();else return 42;}\n"]),
    ("comma", Abort, &[b"int main(){return (abort(),42);}\n"]),
    ("comma skipped", Exit, &[b"int main(){return 1?42:(abort(),1);}\n"]),
    ("fallthrough", CompileReject, &[b"int main(){if(0)abort();}\n"]),
    ("prototype", Abort, &[b"void abort(void);int main(){abort();return 42;}\n"]),
    ("external", Abort, &[b"extern void abort(void);int main(){abort();return 42;}\n"]),
    ("empty declaration", Abort, &[b"void abort();int main(){abort();return 42;}\n"]),
    ("repeated", Abort, &[b"#include \"/include/stdlib.h\"\n#include \"/include/stdlib.h\"\nint main(){abort();return 42;}\n"]),
    ("discard", Abort, &[b"int main(){(void)abort();return 42;}\n"]),
    ("void function", Abort, &[b"void stop(void){abort();} int main(){stop();return 42;}\n"]),
    ("nested", Abort, &[b"int die(int x){if(x)abort();return 42;} int main(){return die(1);}\n"]),
    ("loop", Abort, &[b"int main(){int i=3;while(i){if(i==1)abort();i--;}return 42;}\n"]),
    ("switch", Abort, &[b"int main(){switch(3){case 3:abort();default:return 42;}}\n"]),
    ("heap", Abort, &[b"#include \"/include/stdlib.h\"\nint main(){int *p=malloc(8);if(!p)return 42;*p=42;abort();free(p);return 42;}\n"]),
    ("stack", Abort, &[b"void stop(int *p){*p=1;abort();} int main(){int x=42;stop(&x);return x;}\n"]),
    ("prior to fault", Abort, &[b"int main(){int *p=0;abort();return *p;}\n"]),
    ("cross module", Abort, &[b"void stop(void){abort();}\n", b"void stop(void);int main(){stop();return 42;}\n"]),
    ("untaken", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){if(0)abort();return 42;}\n"]),
    ("returned", Exit, &[b"int main(){return 42;abort();}\n"]),
    ("conditional", Exit, &[b"int f(int x){if(x)abort();return 42;} int main(){return f(0);}\n"]),
    ("no collision", Exit, &[b"int aborting(int x){return x+1;} int main(){return aborting(41);}\n"]),
    ("before abort", Fault, &[b"int main(){int *p=0;int x=*p;abort();return x;}\n"]),
    ("argument", CompileReject, &[b"int main(){abort(0);return 42;}\n"]),
    ("two arguments", CompileReject, &[b"int main(){abort(1,2);return 42;}\n"]),
    ("dead argument", CompileReject, &[b"int main(){if(0)abort(1);return 42;}\n"]),
    ("value", CompileReject, &[b"int main(){return abort();}\n"]),
    ("condition", CompileReject, &[b"int main(){if(abort())return 1;return 42;}\n"]),
    ("arithmetic", CompileReject, &[b"int main(){return 1+abort();}\n"]),
    ("address", CompileReject, &[b"int main(){&abort;return 42;}\n"]),
    ("bare", CompileReject, &[b"int main(){abort;return 42;}\n"]),
    ("sizeof", CompileReject, &[b"int main(){return sizeof(abort());}\n"]),
    ("parameter", CompileReject, &[b"void abort(int x);int main(){abort();return 42;}\n"]),
    ("result", CompileReject, &[b"int abort(void);int main(){abort();return 42;}\n"]),
    ("pointer", CompileReject, &[b"void *abort(void);int main(){abort();return 42;}\n"]),
    ("static", CompileReject, &[b"static void abort(void);int main(){abort();return 42;}\n"]),
    ("body", CompileReject, &[b"void abort(void){}int main(){abort();return 42;}\n"]),
    ("object", CompileReject, &[b"int abort;int main(){abort();return 42;}\n"]),
    ("constant", CompileReject, &[b"int x=abort();int main(){abort();return 42;}\n"]),
    ("mismatched name", CompileReject, &[b"void other abort(void);int main(){abort();return 42;}\n"]),
];

#[test]
fn tc175_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC175 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc175_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC175", "tc175-abi2", CASES, bundle, true);
}
