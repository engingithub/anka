//! TC162. The laptop native gate consumes the same modules and target header.
use super::compiler_cases::{self, Case, Outcome::*};
use crate::anka64::source_bundle::{SourceBundle, SourceBundleMember};

fn bundle(source: &[u8]) -> SourceBundle {
    SourceBundle::new("/bin/resize.c", [
        SourceBundleMember::new("/bin/resize.c",source.to_vec()).unwrap(),
        SourceBundleMember::new("/include/stdlib.h",
            include_bytes!("../../../userspace/include/stdlib.h").to_vec()).unwrap(),
    ]).unwrap()
}

const CASES: &[Case] = &[
    ("null growth shrink and release", Exit, &[
        b"#include \"/include/stdlib.h\"\nint main(){char *p=realloc(0,3);if(p==0){return 1;}p[2]=42;char *q=realloc(p,4097);if(q==0){return 2;}if(q[4096]!=0){return 3;}char *r=realloc(q,3);if(r==0){return 4;}int n=r[2];free(r);return n;}\n",
    ]),
    ("zero keeps source", Exit, &[
        b"#include \"/include/stdlib.h\"\nint main(){char *p=malloc(8);p[1]=42;if(realloc(p,0)!=0){return 1;}if(realloc(0,0)!=0){return 2;}return p[1];}\n",
    ]),
    ("unsigned over transport preserves source", Exit, &[
        b"#include \"/include/stdlib.h\"\nint main(){char *p=malloc(16);p[0]=42;unsigned long n=18446744073709551615UL;if(realloc(p,n)!=0){return 1;}return p[0];}\n",
    ]),
    ("pointer survives size call and cross module return", Exit, &[
        b"#include \"/include/stdlib.h\"\nvoid *grow(void *p);int main(){char *p=malloc(2);p[1]=42;char *q=grow(p);return q[1];}\n",
        b"#include \"/include/stdlib.h\"\nunsigned long size(){return 16;}void *grow(void *p){return realloc(p,size());}\n",
    ]),
    ("regex typed element count", Exit, &[
        b"#include \"/include/stdlib.h\"\ntypedef unsigned long wint_t;int main(){wint_t *p=malloc(8);p[0]=40;unsigned long n=5;wint_t *q=(wint_t *)realloc(p,n*sizeof(wint_t));if(q==0){return 1;}q[4]=2;return q[0]+q[4];}\n",
    ]),
    ("authenticated interior cell", Exit, &[
        b"#include \"/include/stdlib.h\"\nint main(){char *s=malloc(4);s[2]=42;char **p=malloc(16);*p=s+2;char **q=realloc(p,32);return **q;}\n",
    ]),
    ("interior base refused", Exit, &[
        b"#include \"/include/stdlib.h\"\nint main(){char *p=malloc(4);p[0]=42;if(realloc(p+1,8)!=0){return 1;}return p[0];}\n",
    ]),
    ("old alias closed on equal size", Fault, &[
        b"#include \"/include/stdlib.h\"\nint main(){char *p=malloc(8);char *q=realloc(p,8);if(q==0){return 1;}return p[0];}\n",
    ]),
    ("padding outside replacement", Fault, &[
        b"#include \"/include/stdlib.h\"\nint main(){char *p=malloc(32);char *q=realloc(p,7);if(q==0){return 1;}return q[7];}\n",
    ]),
    ("self reference remains stale", Fault, &[
        b"#include \"/include/stdlib.h\"\nint main(){void **p=malloc(16);*p=p;void **q=realloc(p,32);if(q==0){return 1;}char *s=*q;return *s;}\n",
    ]),
    ("raw integer", CompileReject, &[
        b"int main(){void *q=realloc(123,8);return 42;}\n",
    ]),
    ("const loss", CompileReject, &[
        b"int main(){const char *p=0;void *q=realloc(p,8);return 42;}\n",
    ]),
    ("pointer count", CompileReject, &[
        b"int main(){char *p=0;void *q=realloc(p,p);return 42;}\n",
    ]),
    ("callback is not data", CompileReject, &[
        b"int f(int i){return i;}int main(){int (*p)(int)=f;void *q=realloc(p,8);return 42;}\n",
    ]),
    ("conflicting count type", CompileReject, &[
        b"void *realloc(void *p,int n);int main(){return 42;}\n",
    ]),
    ("cross module size mismatch", LinkReject, &[
        b"void *extend(void *p,unsigned long n);int main(){return extend(0,16)==0;}\n",
        b"void *extend(void *p,int n){return realloc(p,n);}\n",
    ]),
];

#[test]
fn tc162_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC162 compiler fixed point and both protected guest paths"]
fn tc162_guest_fixed_point_and_both_compilers() {
    compiler_cases::run("TC162", "tc162-abi2", CASES, bundle);
}
