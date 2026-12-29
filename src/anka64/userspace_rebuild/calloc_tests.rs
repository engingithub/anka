//! TC171. The laptop native gate consumes the same modules and target header.
use super::compiler_cases::{self, Case, Outcome::*};
use crate::anka64::source_bundle::{SourceBundle, SourceBundleMember};

fn bundle(source: &[u8]) -> SourceBundle {
    SourceBundle::new("/bin/calloc.c", [
        SourceBundleMember::new("/bin/calloc.c",source.to_vec()).unwrap(),
        SourceBundleMember::new("/include/stdlib.h",
            include_bytes!("../../../userspace/include/stdlib.h").to_vec()).unwrap(),
    ]).unwrap()
}

const CASES: &[Case] = &[
    ("odd product", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){char *p=calloc(3,5);if(p==0){return 1;}int i=0;while(i<15){if(p[i]!=0){return 2;}i++;}p[14]=42;int n=p[14];free(p);return n;}\n"]),
    ("typed", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){int *p=calloc(3,sizeof(int));if(p==0){return 1;}p[2]=42;return p[0]+p[1]+p[2];}\n"]),
    ("second page", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){char *p=calloc(3,1367);if(p==0){return 1;}if(p[4095]|p[4096]|p[4100]){return 2;}p[4100]=42;return p[4100];}\n"]),
    ("once", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){int i=2;int j=3;char *p=calloc(i++,j++);if(p==0){return 1;}p[5]=8;return i*10+j+p[5];}\n"]),
    ("null cells", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){int **p=calloc(2,sizeof(int *));if(p==0){return 1;}if(p[0]!=0||p[1]!=0){return 2;}int *q=calloc(1,sizeof(int));*q=42;p[1]=q;return *p[1];}\n"]),
    ("reuse", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){char *p=malloc(16);p[15]=1;free(p);char *q=calloc(4,4);return 42+q[15];}\n"]),
    ("distinct", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){char *p=calloc(2,5);char *q=calloc(2,5);p[9]=42;return p[9]+q[9];}\n"]),
    ("resize", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){char *p=calloc(3,7);p[20]=42;char *q=realloc(p,4097);int n=q[0]+q[20]+q[4096];free(q);return n;}\n"]),
    ("unevaluated", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){int i=1;int n=sizeof(calloc(i++,3));return n+i+25;}\n"]),
    ("short circuit", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){int i=1;if(0&&calloc(i++,3)!=0){return 1;}return i+41;}\n"]),
    ("prototype", Exit, &[b"typedef unsigned long size_t;extern void *calloc(size_t n,size_t s);int main(){char *p=calloc(1,2);return p[1]+42;}\n"]),
    ("zero count", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){void *p=calloc(0,3);if(p!=0){return 1;}free(p);return 42;}\n"]),
    ("zero size", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){void *p=calloc(4,0);if(p!=0){return 1;}free(p);return 42;}\n"]),
    ("both zero", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){void *p=calloc(0,0);if(p!=0){return 1;}free(p);return 42;}\n"]),
    ("negative count", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){void *p=calloc(-1,2);if(p!=0){return 1;}free(p);return 42;}\n"]),
    ("negative size", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){void *p=calloc(1,-1);if(p!=0){return 1;}free(p);return 42;}\n"]),
    ("transport", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){void *p=calloc(9223372036854775808UL,1);if(p!=0){return 1;}free(p);return 42;}\n"]),
    ("wrap small", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){void *p=calloc(9223372036854775809UL,2);if(p!=0){return 1;}free(p);return 42;}\n"]),
    ("wrap zero", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){void *p=calloc(4294967296UL,4294967296UL);if(p!=0){return 1;}free(p);return 42;}\n"]),
    ("max factors", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){void *p=calloc(18446744073709551615UL,18446744073709551615UL);if(p!=0){return 1;}free(p);return 42;}\n"]),
    ("quota", Exit, &[b"#include \"/include/stdlib.h\"\nint main(){void *p=calloc(9223372036854775807UL,1);if(p!=0){return 1;}free(p);return 42;}\n"]),
    ("padding", Fault, &[b"#include \"/include/stdlib.h\"\nint main(){char *p=calloc(3,5);if(p==0){return 1;}return p[15];}\n"]),
    ("below", Fault, &[b"#include \"/include/stdlib.h\"\nint main(){char *p=calloc(3,5);if(p==0){return 1;}return *(p-1);}\n"]),
    ("stale", Fault, &[b"#include \"/include/stdlib.h\"\nint main(){char *p=calloc(4,2);if(p==0){return 1;}free(p);return *p;}\n"]),
    ("null access", Fault, &[b"#include \"/include/stdlib.h\"\nint main(){char *p=calloc(0,2);return *p;}\n"]),
    ("count pointer", CompileReject, &[b"#include \"/include/stdlib.h\"\nint main(){int i=1;void *p=calloc(&i,2);return 42;}\n"]),
    ("size pointer", CompileReject, &[b"#include \"/include/stdlib.h\"\nint main(){int i=1;void *p=calloc(2,&i);return 42;}\n"]),
    ("missing", CompileReject, &[b"#include \"/include/stdlib.h\"\nint main(){int i=1;void *p=calloc(1);return 42;}\n"]),
    ("extra", CompileReject, &[b"#include \"/include/stdlib.h\"\nint main(){int i=1;void *p=calloc(1,2,3);return 42;}\n"]),
    ("conflict", CompileReject, &[b"#include \"/include/stdlib.h\"\nint main(){int i=1;void *p=calloc(i++,i++);return 42;}\n"]),
    ("return type", CompileReject, &[b"int calloc(unsigned long,unsigned long);int main(){return 42;}\n"]),
    ("count type", CompileReject, &[b"void *calloc(int,unsigned long);int main(){return 42;}\n"]),
    ("size type", CompileReject, &[b"void *calloc(unsigned long,int);int main(){return 42;}\n"]),
    ("variadic", CompileReject, &[b"void *calloc(unsigned long,unsigned long,...);int main(){return 42;}\n"]),
];

#[test]
fn tc171_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC171 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc171_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC171", "tc171-abi2", CASES, bundle, true);
}
