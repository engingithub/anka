//! TC169. Shared with the native pair checks.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("forward", Exit, &[b"int main(){int a[2];int *p=a;return 41+((p+1)-p);}\n"]),
    ("negative", Exit, &[b"int main(){int a[3];int *p=a;int *q=a+3;long n=p-q;if(n>=0)return 1;return 45+n;}\n"]),
    ("equal", Exit, &[b"int main(){int a;int *p=&a;return 42+(p-p);}\n"]),
    ("qualified byte", Exit, &[b"int main(){unsigned char a[4];const unsigned char *p=a;unsigned char *q=a+4;return 38+(q-p);}\n"]),
    ("short stride", Exit, &[b"int main(){short a[5];short *p=a;return 37+((p+5)-p);}\n"]),
    ("pointer stride", Exit, &[b"int main(){int *a[3];int **p=a;return 39+((p+3)-p);}\n"]),
    ("aggregate stride", Exit, &[b"int main(){struct S{int x;int y;int z;};struct S a[3];struct S *p=a;return 40+((p+2)-p);}\n"]),
    ("same member", Exit, &[b"int main(){struct S{int a[3];int b;};struct S s;int *p=s.a;int *q=s.a+3;return 39+(q-p);}\n"]),
    ("short circuit", Exit, &[b"int main(){int *p=0;int x=1;if(x||p-p)return 42;return 1;}\n"]),
    ("once", Exit, &[b"int main(){int a[4];int *p=a;int *q=a+2;long d=q++-p++;if(p==a+1&&q==a+3)return 40+d;return 1;}\n"]),
    ("heap", Exit, &[b"void *malloc(int n);void free(void *p);int main(){char *p=malloc(8);long n=(p+8)-p;free(p);return 34+n;}\n"]),
    ("arguments", Exit, &[b"long diff(int *x,int *y){return x-y;}int main(){int a[4];return 38+diff(a+4,a);}\n"]),
    ("regex shape", Exit, &[b"int main(){char a[10];char *raw=a;char *p=raw+3;int len=10;long n=raw+len-p;return 35+n;}\n"]),
    ("pointer minus integer", Exit, &[b"int main(){int a[3];int *p=a+3;return 40+((p-1)-a);}\n"]),
    ("nested", Exit, &[b"int main(){int a[4];int *p=a;int *q=p+2;return 38+((q-p)-(p-q));}\n"]),
    ("different roots", Fault, &[b"int main(){int x;int y;return &x-&y;}\n"]),
    ("coincident endpoints", Fault, &[b"int main(){struct S{int a[2];int b[2];};struct S s;return (s.a+2)-s.b;}\n"]),
    ("null", Fault, &[b"int main(){int *p=0;return p-p;}\n"]),
    ("past end", Fault, &[b"int main(){int a[2];int *p=a;return (p+3)-p;}\n"]),
    ("before start", Fault, &[b"int main(){int a[2];int *p=a;return (p-1)-p;}\n"]),
    ("stale", Fault, &[b"void *malloc(int n);void free(void *p);int main(){char *p=malloc(8);free(p);return p-p;}\n"]),
    ("fractional", Fault, &[b"int main(){char a[16];char *p=a;return (int *)(p+1)-(int *)p;}\n"]),
    ("integer left", CompileReject, &[b"int main(){int *p=0;return 1-p;}\n"]),
    ("void", CompileReject, &[b"int main(){void *p=0;return p-p;}\n"]),
    ("mixed void", CompileReject, &[b"int main(){void *p=0;int *q=0;return p-q;}\n"]),
    ("incompatible", CompileReject, &[b"int main(){int *p=0;char *q=0;return p-q;}\n"]),
    ("same width incompatible", CompileReject, &[b"int main(){int *p=0;unsigned int *q=0;return p-q;}\n"]),
    ("function", CompileReject, &[b"int main(){int (*p)(int)=0;return p-p;}\n"]),
    ("add pointers", CompileReject, &[b"int main(){int *p=0;return p+p;}\n"]),
];

#[test]
fn tc169_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC169 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc169_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC169", "tc169-abi2", CASES, bundle, true);
}
