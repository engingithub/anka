//! TC168. Shared with the native pair checks.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("relations", Exit, &[b"int main(){int a[3];int *p=a;int *q=p+1;if(!(p<q&&p<=q&&q>p&&q>=p))return 1;if(q<p||q<=p||p>q||p>=q)return 2;return 42;}\n"]),
    ("equal position", Exit, &[b"int main(){int a[2];int *p=a;int *q=p;if(p<q||q>p)return 1;if(p<=q&&q>=p)return 42;return 2;}\n"]),
    ("one past", Exit, &[b"int main(){int a[2];int *p=a;int *q=a+2;return 41+(p<q);}\n"]),
    ("qualified byte", Exit, &[b"int main(){unsigned char a[4];const unsigned char *p=a;unsigned char *q=a+2;return 41+(p<q);}\n"]),
    ("same root", Exit, &[b"int main(){int x=42;int *p=&x;return 41+(p+1>p);}\n"]),
    ("same member", Exit, &[b"int main(){struct S{int a[3];int b;};struct S s;int *p=s.a;int *q=s.a+2;return 41+(p<q);}\n"]),
    ("short circuit", Exit, &[b"int main(){int *p=0;int x=1;if(x||p<p)return 42;return 0;}\n"]),
    ("one evaluation", Exit, &[b"int main(){int a[3];int *p=a;int *q=a+1;if(!(p++<q++))return 1;if(p==a+1&&q==a+2)return 42;return 2;}\n"]),
    ("equality independent", Exit, &[b"int main(){int a=1;int b=2;return 41+(&a!=&b);}\n"]),
    ("scalar unaffected", Exit, &[b"int main(){return 41+(1<2);}\n"]),
    ("heap", Exit, &[b"void *malloc(int n);void free(void *p);int main(){char *p=malloc(8);int ok=p<p+8;free(p);return 41+ok;}\n"]),
    ("function arguments", Exit, &[b"int before(int *a,int *b){return a<b;}int main(){int a[4];return 41+before(a,a+4);}\n"]),
    ("unrelated locals", Fault, &[b"int main(){int x=1;int y=2;return &x<&y;}\n"]),
    ("different members", Fault, &[b"int main(){struct S{int a[2];int b[2];};struct S s;return s.a<s.b;}\n"]),
    ("coincident endpoints", Fault, &[b"int main(){struct S{int a[2];int b[2];};struct S s;return s.a+2<=s.b;}\n"]),
    ("null", Fault, &[b"int main(){int *p=0;return p>=p;}\n"]),
    ("past end", Fault, &[b"int main(){int a[2];int *p=a;return p<p+3;}\n"]),
    ("before start", Fault, &[b"int main(){int a[2];int *p=a;return p-1<p;}\n"]),
    ("stale", Fault, &[b"void *malloc(int n);void free(void *p);int main(){char *p=malloc(8);free(p);return p<=p;}\n"]),
    ("heap roots", Fault, &[b"void *malloc(int n);int main(){char *p=malloc(8);char *q=malloc(8);return p<q;}\n"]),
    ("integer", CompileReject, &[b"int main(){int *p=0;return p<0;}\n"]),
    ("integer left", CompileReject, &[b"int main(){int *p=0;return 1>=p;}\n"]),
    ("void", CompileReject, &[b"int main(){void *p=0;return p<p;}\n"]),
    ("mixed void", CompileReject, &[b"int main(){int *p=0;void *q=0;return p<q;}\n"]),
    ("incompatible", CompileReject, &[b"int main(){int *p=0;char *q=0;return p<q;}\n"]),
    ("function", CompileReject, &[b"int main(){int (*p)(int)=0;return p<p;}\n"]),
    ("subtraction deferred", CompileReject, &[b"int main(){int a[2];int *p=a;return (p+1)-p;}\n"]),
];

#[test]
fn tc168_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC168 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc168_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC168", "tc168-abi2", CASES, bundle, true);
}
