//! TC178. The audit fragment is available only via an explicit include.
use super::compiler_cases::{self, Case, Outcome::*};
use crate::anka64::source_bundle::{
    HeaderBinding, PreprocessingPolicy, SourceBundle, SourceBundleMember,
};

const HEADERS: &[(&str, &[u8])] = &[
    ("config.h", include_bytes!("../../../config/gnulib-fallthrough.h")),
];

fn bundle(source: &[u8]) -> SourceBundle {
    let mut members = vec![SourceBundleMember::new("/main.c", source.to_vec()).unwrap()];
    let mut bindings = Vec::new();
    for &(name, data) in HEADERS {
        members.push(SourceBundleMember::new(name, data.to_vec()).unwrap());
    }
    for (requester, data) in std::iter::once(("/main.c", source)).chain(HEADERS.iter().copied()) {
        for line in std::str::from_utf8(data).unwrap().lines() {
            if let Some(name) = line.trim().strip_prefix("#include <").and_then(|s| s.strip_suffix('>')) {
                assert!(HEADERS.iter().any(|(header, _)| *header == name));
                let edge = HeaderBinding {
                    requester: requester.into(), delimiter: 60,
                    spelling: name.into(), target: name.into(),
                };
                if !bindings.contains(&edge) { bindings.push(edge); }
            }
        }
    }
    SourceBundle::authorized("/main.c", members, PreprocessingPolicy::from_environment().unwrap(),
        bindings, None).unwrap()
}

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("case", Exit, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){int x=1;switch(x){case 1:x=40;FALLTHROUGH;case 2:x+=2;break;default:return 1;}return x;}\n"]),
    ("default", Exit, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){int x=0;switch(x){case 0:x=41;FALLTHROUGH;default:x++;}return x;}\n"]),
    ("direct dispatch", Exit, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){int x=40;switch(2){case 1:x=0;FALLTHROUGH;case 2:x+=2;}return x;}\n"]),
    ("break", Exit, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){int x=42;switch(1){case 1:break;case 2:FALLTHROUGH;default:x=0;}return x;}\n"]),
    ("chain", Exit, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){int x=0;switch(x){case 0:x=40;FALLTHROUGH;case 1:x++;FALLTHROUGH;default:x++;}return x;}\n"]),
    ("nested", Exit, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){int x=0;switch(x){case 0:switch(x){case 0:x=40;FALLTHROUGH;default:x++;}FALLTHROUGH;default:x++;}return x;}\n"]),
    ("continue", Exit, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){int x=40;for(int i=0;i<2;i++){switch(i){case 0:x++;FALLTHROUGH;default:continue;}x=0;}return x+1;}\n"]),
    ("protected pointer", Exit, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){int x=41;int *p=&x;switch(1){case 1:FALLTHROUGH;default:*p=*p+1;}return x;}\n"]),
    ("void statement", Exit, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){FALLTHROUGH;return 42;}\n"]),
    ("comma", Exit, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){return (FALLTHROUGH,42);}\n"]),
    ("discard twice", Exit, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){(void)FALLTHROUGH;return 42;}\n"]),
    ("both arms", Exit, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){1?FALLTHROUGH:FALLTHROUGH;return 42;}\n"]),
    ("direct macro", Exit, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){_GL_ATTRIBUTE_FALLTHROUGH;return 42;}\n"]),
    ("explicit zero", Exit, &[b"int main(){((void)0);return 42;}\n"]),
    ("ordinary name", Exit, &[b"int main(){int FALLTHROUGH=42;return FALLTHROUGH;}\n"]),
    ("private name", Exit, &[b"int main(){int _GL_ATTRIBUTE_FALLTHROUGH=42;return _GL_ATTRIBUTE_FALLTHROUGH;}\n"]),
    ("existing definition", Exit, &[b"#define _GL_ATTRIBUTE_FALLTHROUGH 42\n#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){return FALLTHROUGH;}\n"]),
    ("late binding", Exit, &[b"#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\n#include <config.h>\nint main(){FALLTHROUGH;return 42;}\n"]),
    ("include twice", Exit, &[b"#include <config.h>\n#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){FALLTHROUGH;return 42;}\n"]),
    ("two aliases", Exit, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\n#define F FALLTHROUGH\nint main(){F;return 42;}\n"]),
    ("local undef", Exit, &[b"#include <config.h>\n#undef _GL_ATTRIBUTE_FALLTHROUGH\n#ifdef _GL_ATTRIBUTE_FALLTHROUGH\n#error leaked\n#endif\nint main(){return 42;}\n"]),
    ("protected fault", Fault, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){int *p=0;switch(1){case 1:FALLTHROUGH;default:return *p;}return 0;}\n"]),
    ("abnormal exit", Abort, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){switch(1){case 1:FALLTHROUGH;default:abort();}return 0;}\n"]),
    ("translation unit isolation", Exit, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint f(){FALLTHROUGH;return 42;}\n", b"int f();int main(){int _GL_ATTRIBUTE_FALLTHROUGH=0;return f()+_GL_ATTRIBUTE_FALLTHROUGH;}\n"]),
    ("return value", CompileReject, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){return FALLTHROUGH;}\n"]),
    ("condition", CompileReject, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){if(FALLTHROUGH)return 1;return 42;}\n"]),
    ("initializer", CompileReject, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){int x=FALLTHROUGH;return x;}\n"]),
    ("address", CompileReject, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){&FALLTHROUGH;return 42;}\n"]),
    ("size", CompileReject, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){return sizeof(FALLTHROUGH);}\n"]),
    ("arithmetic", CompileReject, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){return FALLTHROUGH+42;}\n"]),
    ("missing return", CompileReject, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){FALLTHROUGH;}\n"]),
    ("unknown attribute", CompileReject, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){_GL_ATTRIBUTE_OTHER;return 42;}\n"]),
    ("absent", CompileReject, &[b"#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\nint main(){FALLTHROUGH;return 42;}\n"]),
    ("no alias", CompileReject, &[b"#include <config.h>\nint main(){FALLTHROUGH;return 42;}\n"]),
    ("undefined", CompileReject, &[b"#include <config.h>\n#define FALLTHROUGH _GL_ATTRIBUTE_FALLTHROUGH\n#undef _GL_ATTRIBUTE_FALLTHROUGH\nint main(){FALLTHROUGH;return 42;}\n"]),
];

#[test]
fn tc178_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC178 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc178_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC178", "tc178-abi2", CASES, bundle, true);
}
