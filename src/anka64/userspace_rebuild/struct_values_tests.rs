//! TC182. Share the struct value cases with the native harness.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("snapshot", Exit, &[b"struct R{int *p;int n;};int main(){int x=40;struct R r={&x,1};r=(struct R){.n=r.n+1,.p=r.p};return *r.p+r.n;}\n"]),
    ("positional", Exit, &[b"struct R{int *p;int n;};int main(){struct R r;r=(struct R){0,42};if(r.p)return 1;return r.n;}\n"]),
    ("omitted pointer", Exit, &[b"struct R{int *p;int n;};int main(){int x=3;struct R r={&x,1};r=(struct R){.n=42};if(r.p)return 1;return r.n;}\n"]),
    ("omitted scalar", Exit, &[b"struct R{int *p;int n;};int main(){int x=42;struct R r=(struct R){&x};return *r.p+r.n;}\n"]),
    ("member", Exit, &[b"struct R{int *p;int n;};int main(){return (struct R){0,42}.n;}\n"]),
    ("identity", Exit, &[b"struct R{int *p;int n;};int main(){int x=1;struct R r=(struct R){&x,2};*r.p=40;return x+r.n;}\n"]),
    ("typedef", Exit, &[b"struct R{int *p;int n;};typedef struct R R;int main(){R r=(R){.n=42,};return r.n;}\n"]),
    ("reuse", Exit, &[b"struct R{int *p;int n;};int main(){int i=0;struct R r={0,39};while(i<3){r=(struct R){0,r.n+1};i++;}return r.n;}\n"]),
    ("heap", Exit, &[b"struct R{int *p;int n;};int main(){struct R *r=malloc(sizeof(struct R));int x=40;*r=(struct R){&x,2};int n=*r->p+r->n;free(r);return n;}\n"]),
    ("module", Exit, &[b"struct R{int *p;int n;};int f(struct R r);int main(){int x=40;return f((struct R){&x,2});}\n", b"struct R{int *p;int n;};int f(struct R r){return *r.p+r.n;}\n"]),
    ("GNU shape", Exit, &[b"struct R{void *array;unsigned long length;};int main(){int x=42;struct R r;struct R *p=&r;*p=(struct R){.array=&x,.length=1};int *q=r.array;return *q+r.length-1;}\n"]),
    ("short circuit", Exit, &[b"struct R{int *p;int n;};int main(){int x=41;if(0&&(struct R){0,x++}.n)return 1;return x+1;}\n"]),
    ("side effect", Exit, &[b"struct R{int *p;int n;};int main(){int x=40;struct R r=(struct R){0,x++};return r.n+x-39;}\n"]),
    ("bounds", Fault, &[b"struct R{int *p;int n;};int main(){int a[1]={42};struct R r=(struct R){a+1,0};return *r.p;}\n"]),
    ("expired", Fault, &[b"struct R{int *p;int n;};int main(){struct R r;{int x=42;r=(struct R){&x,1};}return *r.p;}\n"]),
    ("freed", Fault, &[b"struct R{int *p;int n;};int main(){int *p=malloc(sizeof(int));*p=42;struct R r=(struct R){p,1};free(p);return *r.p;}\n"]),
    ("null destination", Fault, &[b"struct R{int *p;int n;};int main(){struct R *p=0;*p=(struct R){0,42};return 42;}\n"]),
    ("integer pointer", CompileReject, &[b"struct R{int *p;int n;};int main(){struct R r=(struct R){1,42};return 42;}\n"]),
    ("discard const", CompileReject, &[b"struct R{int *p;int n;};int main(){const int x=42;struct R r=(struct R){&x,0};return 42;}\n"]),
    ("address", CompileReject, &[b"struct R{int *p;int n;};int main(){struct R *p=&(struct R){0,42};return 42;}\n"]),
    ("field address", CompileReject, &[b"struct R{int *p;int n;};int main(){int *p=&(struct R){0,42}.n;return 42;}\n"]),
    ("unknown", CompileReject, &[b"struct R{int *p;int n;};int main(){struct R r=(struct R){.z=42};return 42;}\n"]),
    ("excess", CompileReject, &[b"struct R{int *p;int n;};int main(){struct R r=(struct R){0,42,3};return 42;}\n"]),
    ("mismatch", CompileReject, &[b"struct R{int *p;int n;};int main(){struct S{int *p;int n;};struct S a=(struct R){0,42};return 42;}\n"]),
    ("array field", CompileReject, &[b"struct R{int *p;int n;};int main(){struct S{int n[2];};struct S a=(struct S){{40,2}};return 42;}\n"]),
    ("union", CompileReject, &[b"struct R{int *p;int n;};int main(){union U{int n;int x;};union U a=(union U){42};return 42;}\n"]),
    ("nested", CompileReject, &[b"struct R{int *p;int n;};int main(){struct S{struct R r;};struct S a=(struct S){{0,42}};return 42;}\n"]),
    ("scalar", CompileReject, &[b"struct R{int *p;int n;};int main(){int a=(int){42};return 42;}\n"]),
];

#[test]
fn tc182_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC182 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc182_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC182", "tc182-abi2", CASES, bundle, true);
}
