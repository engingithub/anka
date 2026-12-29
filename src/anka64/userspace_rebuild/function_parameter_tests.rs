//! TC172. Shared with the native pair checks.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("direct", Exit, &[b"int f(int g(int)){return g(42);}int id(int x){return x;}int main(){return f(id);}\n"]),
    ("explicit", Exit, &[b"int f(int (*g)(int)){return g(42);}int id(int x){return x;}int main(){return f(id);}\n"]),
    ("grouped", Exit, &[b"int f(int (g(int))){return g(42);}int id(int x){return x;}int main(){return f(id);}\n"]),
    ("grouped name", Exit, &[b"int f(int (g)(int)){return g(42);}int id(int x){return x;}int main(){return f(id);}\n"]),
    ("nested groups", Exit, &[b"int f(int ((g(int x)))){return g(42);}int id(int x){return x;}int main(){return f(id);}\n"]),
    ("named inner", Exit, &[b"int f(int g(int arg)){return g(42);}int id(int x){return x;}int main(){return f(id);}\n"]),
    ("abstract", Exit, &[b"int f(int (int));int f(int (*g)(int)){return g(42);}int id(int x){return x;}int main(){return f(id);}\n"]),
    ("abstract pointer", Exit, &[b"int f(int (*)(int));int f(int (*g)(int)){return g(42);}int id(int x){return x;}int main(){return f(id);}\n"]),
    ("prototype group", Exit, &[b"int f(int (h(int)));int f(int (*g)(int)){return g(42);}int id(int x){return x;}int main(){return f(id);}\n"]),
    ("redundant", Exit, &[b"int f(int x(int));int f(int (*g)(int)){return g(42);}int id(int x){return x;}int main(){return f(id);}\n"]),
    ("no arguments", Exit, &[b"int f(int g(void)){return g();}int n(void){return 42;}int main(){return f(n);}\n"]),
    ("empty list", Exit, &[b"int f(int g()){return g();}int n(){return 42;}int main(){return f(n);}\n"]),
    ("void result", Exit, &[b"void set(int *x){*x=42;}int f(void (fn(int *))){int x=0;fn(&x);return x;}int main(){return f(set);}\n"]),
    ("pointer result", Exit, &[b"int *id(int *x){return x;}int f(int *g(int *)){int x=42;return *g(&x);}int main(){return f(id);}\n"]),
    ("reassign", Exit, &[b"int id(int x){return x;}int f(int g(int)){g=id;return g(42);}int main(){return f(0);}\n"]),
    ("size", Exit, &[b"int f(int g(int)){return sizeof(g)+26;}int id(int x){return x;}int main(){return f(id);}\n"]),
    ("forward", Exit, &[b"int id(int x){return x;}int f(int g(int)){return g(42);}int h(int (q(int))){return f(q);}int main(){return h(id);}\n"]),
    ("nested", Exit, &[b"int id(int x){return x;}int f(int g(int)){return g(42);}int h(int q(int g(int))){return q(id);}int main(){return h(f);}\n"]),
    ("spill", Exit, &[b"int id(int x){return x;}int f(int a,int b,int c,int d,int e,int h,int i,int g(int),int j){return g(a+i+j);}int main(){return f(40,0,0,0,0,0,1,id,1);}\n"]),
    ("variadic", Exit, &[b"int v(int n,...){return n;}int f(int g(int,...)){return g(42,2);}int main(){return f(v);}\n"]),
    ("typedef", Exit, &[b"typedef int I;I f(I (fn(I))){return fn(42);}int id(int x){return x;}int main(){return f(id);}\n"]),
    ("gnu tree", Exit, &[b"typedef int E;typedef struct T{int n;} T;E walk(T *t,E (fn(void *,T *)),void *ctx){return fn(ctx,t);}E visit(void *p,T *t){int *x=p;return *x+t->n;}int main(){T t={2};int x=40;return walk(&t,visit,&x);}\n"]),
    ("array parameter", Exit, &[b"int first(int *x){return *x;}int f(int g(int a[])){int x[1]={42};return g(x);}int main(){return f(first);}\n"]),
    ("null callback", Fault, &[b"int f(int g(int)){return g(42);}int main(){return f(0);}\n"]),
    ("cross module", Exit, &[b"int f(int (int));int id(int x){return x;}int main(){return f(id);}\n", b"int f(int g(int)){return g(42);}\n"]),
    ("mixed cross module", Exit, &[b"int f(int h(int));int id(int x){return x;}int main(){return f(id);}\n", b"int f(int (*g)(int)){return g(42);}\n"]),
    ("wrong result", CompileReject, &[b"int f(void g(int)){return 42;}int id(int x){return x;}int main(){return f(id);}\n"]),
    ("wrong argument", CompileReject, &[b"int f(int g(int *)){return 42;}int id(int x){return x;}int main(){return f(id);}\n"]),
    ("wrong count", CompileReject, &[b"int f(int g(int,int)){return 42;}int id(int x){return x;}int main(){return f(id);}\n"]),
    ("wrong varargs", CompileReject, &[b"int f(int g(int,...)){return 42;}int id(int x){return x;}int main(){return f(id);}\n"]),
    ("wrong kind", CompileReject, &[b"int f(int *g){return 42;}int id(int x){return x;}int main(){return f(id);}\n"]),
    ("trailing comma", CompileReject, &[b"int f(int g(int,));int main(){return 42;}\n"]),
    ("void object", CompileReject, &[b"int f(int g(void x));int main(){return 42;}\n"]),
    ("ellipsis", CompileReject, &[b"int f(int g(...));int main(){return 42;}\n"]),
    ("function result", CompileReject, &[b"int f(int g(int)(int));int main(){return 42;}\n"]),
    ("array result", CompileReject, &[b"int f(int g(int)[2]);int main(){return 42;}\n"]),
    ("array of functions", CompileReject, &[b"int f(int g[2](int));int main(){return 42;}\n"]),
    ("malformed group", CompileReject, &[b"int f(int (g(int));int main(){return 42;}\n"]),
    ("redeclared", CompileReject, &[b"int f(int g(int));int f(int (*g)(int *)){return 42;}int main(){return 42;}\n"]),
    ("forged", CompileReject, &[b"int f(int g(int)){return g(42);}int main(){return f(42);}\n"]),
    ("data address", CompileReject, &[b"int f(int g(int)){return g(42);}int main(){int x=42;return f(&x);}\n"]),
    ("link argument", LinkReject, &[b"int f(int g(int));int id(int x){return x;}int main(){return f(id);}\n", b"int f(int g(int *)){return 42;}\n"]),
    ("link result", LinkReject, &[b"int f(int g(int));int id(int x){return x;}int main(){return f(id);}\n", b"int f(void g(int)){return 42;}\n"]),
    ("link arity", LinkReject, &[b"int f(int g(int));int id(int x){return x;}int main(){return f(id);}\n", b"int f(int g(int,int)){return 42;}\n"]),
    ("link kind", LinkReject, &[b"int f(int g(int));int id(int x){return x;}int main(){return f(id);}\n", b"int f(int *g){return 42;}\n"]),
];

#[test]
fn tc172_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC172 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc172_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC172", "tc172-abi2", CASES, bundle, true);
}
