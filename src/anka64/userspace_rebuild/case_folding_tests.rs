//! TC183. Share the case folding cases with the native harness.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("verify", Exit, &[b"extern int (*guard(void))[!!sizeof(struct {unsigned int flag:(4<=127)?1:-1;})];static unsigned short int const t[]={181,305,383};extern int (*guard2(void))[!!sizeof(struct {unsigned int flag:(1+1+__anka_countof(t)<=5)?1:-1;})];int main(){return 39+__anka_countof(t);}\n"]),
    ("minimal", Exit, &[b"extern int (*f(void))[1];int main(){return 42;}\n"]),
    ("declaration list", Exit, &[b"extern int (*a(void))[1],(*b(int x))[3],c(int);int main(){return 42;}\n"]),
    ("same signature", Exit, &[b"int (*f(int))[2];int (*f(int v))[1+1];int main(){return 42;}\n"]),
    ("object control", Exit, &[b"int (*p)[2];int *g(void);int main(){return 42;}\n"]),
    ("ordinary callback", Exit, &[b"int inc(int x){return x+1;}int (*cb)(int)=inc;int main(){return cb(41);}\n"]),
    ("conditional bound", Exit, &[b"enum{N=2};int (*f(void))[N==2?2:0];int main(){return 42;}\n"]),
    ("separate checks", Exit, &[b"extern int (*foo(void))[!!sizeof(struct {unsigned int flag:(1)?1:-1;})];extern int (*bar(void))[!!sizeof(struct {unsigned int flag:(2)?1:-1;})];extern int (*baz(void))[!!sizeof(struct {unsigned int flag:(3)?1:-1;})];int main(){return 42;}\n"]),
    ("function after", Exit, &[b"extern int (*f(int x,int y))[2];int g(int x){return x+2;}int main(){return g(40);}\n"]),
    ("row read", Exit, &[b"int (*row(int (*p)[2]))[2]{return p;}int main(){int a[1][2]={{40,2}};return row(a)[0][0]+row(a)[0][1];}\n"]),
    ("row write", Exit, &[b"int (*row(int (*p)[2]))[2];int (*row(int (*p)[2]))[2]{return p;}int main(){int a[1][2]={{0,2}};row(a)[0][0]=40;return a[0][0]+a[0][1];}\n"]),
    ("cross module", Exit, &[b"int (*row(int (*p)[2]))[2];int main(){int a[1][2]={{40,2}};return row(a)[0][0]+row(a)[0][1];}\n", b"int (*row(int (*p)[2]))[2]{return p;}\n"]),
    ("bounds", Fault, &[b"int (*row(int (*p)[2]))[2]{return p;}int main(){int a[1][2]={{40,2}};return row(a)[1][0];}\n"]),
    ("null", Fault, &[b"int (*row(int (*p)[2]))[2]{return p;}int main(){return row(0)[0][0];}\n"]),
    ("expired", Fault, &[b"int (*row(int (*p)[2]))[2]{return p;}int main(){int (*p)[2]=0;{int a[1][2]={{42,1}};p=row(a);}return p[0][0];}\n"]),
    ("wrong link width", LinkReject, &[b"int (*row(int (*p)[2]))[2];int main(){int a[1][2]={{40,2}};return row(a)[0][0]+row(a)[0][1];}\n", b"int (*row(int (*p)[2]))[3]{return 0;}\n"]),
    ("missing provider", LinkReject, &[b"int (*row(int (*p)[2]))[2];int main(){int a[1][2]={{40,2}};return row(a)[0][0]+row(a)[0][1];}\n"]),
    ("false width", CompileReject, &[b"extern int (*guard(void))[!!sizeof(struct {unsigned int flag:(4>127)?1:-1;})];int main(){return 42;}\n"]),
    ("table overflow", CompileReject, &[b"static unsigned short int const t[]={181,305,383};extern int (*guard(void))[!!sizeof(struct {unsigned int flag:(1+1+__anka_countof(t)<=4)?1:-1;})];int main(){return 42;}\n"]),
    ("negative extent", CompileReject, &[b"int (*f(void))[-1];int main(){return 42;}\n"]),
    ("zero extent", CompileReject, &[b"int (*f(void))[0];int main(){return 42;}\n"]),
    ("incomplete", CompileReject, &[b"int (*f(void))[];int main(){return 42;}\n"]),
    ("missing close", CompileReject, &[b"int (*f(void)[1];int main(){return 42;}\n"]),
    ("bad parameter", CompileReject, &[b"int (*f(int,))[2];int main(){return 42;}\n"]),
    ("nonconstant", CompileReject, &[b"int x;int (*f(void))[x];int main(){return 42;}\n"]),
    ("different width", CompileReject, &[b"int (*f(void))[2];int (*f(void))[3];int main(){return 42;}\n"]),
    ("different argument", CompileReject, &[b"int (*f(int))[2];int (*f(int *))[2];int main(){return 42;}\n"]),
    ("wrong return", CompileReject, &[b"int (*f(int *p))[2]{return p;}int main(){return 42;}\n"]),
    ("wrong pointer", CompileReject, &[b"int (*f(void))[2]{return 1;}int main(){return 42;}\n"]),
];

#[test]
fn tc183_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC183 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc183_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC183", "tc183-abi2", CASES, bundle, true);
}
