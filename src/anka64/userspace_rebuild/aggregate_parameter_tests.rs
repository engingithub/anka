//! TC170. Shared with the native pair checks.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("private member", Exit, &[b"struct S{int x;};int f(struct S s){s.x=40;return s.x;}int main(){struct S s={2};int n=f(s);return n+s.x;}\n"]),
    ("distinct addresses", Exit, &[b"struct S{int x;};int f(struct S s,struct S *p){return 41+(&s!=p);}int main(){struct S s={42};return f(s,&s);}\n"]),
    ("same source twice", Exit, &[b"struct S{int x;};int f(struct S a,struct S b){a.x=40;return a.x+b.x;}int main(){struct S s={2};return f(s,s);}\n"]),
    ("snapshot before mutation", Exit, &[b"struct S{int x;};int set(struct S *p){p->x=1;return 2;}int f(struct S a,int y){return a.x+y;}int main(){struct S s={40};return f(s,set(&s));}\n"]),
    ("pointer leaf", Exit, &[b"struct S{int *p;};int f(struct S s){*s.p=42;s.p=0;return 0;}int main(){int x=1;struct S s={&x};f(s);return *s.p;}\n"]),
    ("null leaf", Exit, &[b"struct S{int *p;};int f(struct S s){return 41+(s.p==0);}int main(){struct S s={0};return f(s);}\n"]),
    ("nested array", Exit, &[b"struct S{int a[2];};struct T{struct S s;};int f(struct T t){t.s.a[1]=40;return t.s.a[1];}int main(){struct T t={{{1,2}}};int v=f(t);return v+t.s.a[1];}\n"]),
    ("array subobject", Exit, &[b"struct S{int x;};int f(struct S s){return s.x;}int main(){struct S a[2]={{1},{42}};int i=1;int r=f(a[i++]);if(i!=2)return 1;return r;}\n"]),
    ("const input", Exit, &[b"struct S{int x;};int f(const struct S s){return s.x;}int main(){struct S s={42};return f(s);}\n"]),
    ("union guard", Exit, &[b"union U{int x;int *p;};int f(union U u){int n=*u.p;u.x=0;return n;}int main(){int x=21;union U u;u.p=&x;int n=f(u);return n+*u.p;}\n"]),
    ("regex token", Exit, &[b"typedef struct{union{int *p;int n;} v;int kind;} Token;int add(int *p,Token t){t.kind=1;return t.v.n+*p;}int main(){int k=2;Token t;t.v.n=40;t.kind=0;return add(&k,t);}\n"]),
    ("function pointer", Exit, &[b"struct S{int x;};int f(struct S s){return s.x;}int main(){int (*fp)(struct S)=f;struct S s={42};return fp(s);}\n"]),
    ("register boundary", Exit, &[b"struct S{int x;};int f(int a,int b,int c,int d,int e,struct S s){return s.x+e;}int main(){struct S s={40};return f(1,1,1,1,2,s);}\n"]),
    ("packet", Exit, &[b"struct S{int *p;};int f(int a,int b,int c,int d,int e,int g,int h,struct S s,int z){return *s.p+z;}int main(){int x=40;struct S s={&x};return f(1,1,1,1,1,1,1,s,2);}\n"]),
    ("repeat", Exit, &[b"struct S{int x;};int f(struct S s){return s.x;}int main(){int i=0;int n=0;struct S s={0};while(i<3){s.x=13+i;n+=f(s);i++;}return n;}\n"]),
    ("recursive", Exit, &[b"struct S{int x;};int f(struct S s,int n){if(n==0)return s.x;s.x++;return f(s,n-1);}int main(){struct S s={40};return f(s,2);}\n"]),
    ("fixed before ellipsis", Exit, &[b"struct S{int x;};int f(struct S s,...){return s.x;}int main(){struct S s={42};return f(s,7);}\n"]),
    ("cross module", Exit, &[b"struct S{int x;};int f(struct S s){return s.x;}\n", b"struct S{int x;};int f(struct S);int main(){struct S s={42};return f(s);}\n"]),
    ("escaped member", Fault, &[b"struct S{int x;};int *f(struct S s){return &s.x;}int main(){struct S s={42};int *p=f(s);return *p;}\n"]),
    ("partial", Fault, &[b"struct S{int x;int y;};int f(struct S s){return s.x;}int main(){struct S s;s.x=42;return f(s);}\n"]),
    ("inactive union", Fault, &[b"union U{int x;int *p;};int f(union U u){return *u.p;}int main(){union U u={42};return f(u);}\n"]),
    ("stale leaf", Fault, &[b"void *malloc(int n);void free(void *p);struct S{int *p;};int f(struct S s){return *s.p;}int main(){int *p=malloc(8);struct S s={p};free(p);return f(s);}\n"]),
    ("different tags", CompileReject, &[b"struct S{int x;};struct T{int x;};int f(struct S s){return s.x;}int main(){struct T t={42};return f(t);}\n"]),
    ("borrow as value", CompileReject, &[b"struct S{int x;};int f(struct S s){return s.x;}int main(){struct S s={42};return f(&s);}\n"]),
    ("value as borrow", CompileReject, &[b"struct S{int x;};int f(struct S *s){return s->x;}int main(){struct S s={42};return f(s);}\n"]),
    ("incomplete", CompileReject, &[b"struct S;int f(struct S s){return 0;}int main(){return 42;}\n"]),
    ("variadic tail", CompileReject, &[b"struct S{int x;};int f(int n,...){return n;}int main(){struct S s={42};return f(1,s);}\n"]),
    ("return record", CompileReject, &[b"struct S{int x;};struct S f(struct S s){return s;}int main(){return 42;}\n"]),
    ("different member", LinkReject, &[b"struct S{int y;};int f(struct S s){return s.y;}\n", b"struct S{int x;};int f(struct S);int main(){struct S s={42};return f(s);}\n"]),
    ("value vs pointer", LinkReject, &[b"struct S{int x;};int f(struct S *s){return s->x;}\n", b"struct S{int x;};int f(struct S);int main(){struct S s={42};return f(s);}\n"]),
    ("bit fields", Exit, &[b"struct S{unsigned int a:4;unsigned int b:4;};int f(struct S s){s.a=1;return s.a+s.b;}int main(){struct S s={3,4};int n=f(s);return 34+n+s.a;}\n"]),
    ("short circuit", Exit, &[b"struct S{int x;};int f(struct S s){return s.x;}int main(){struct S s;int n=1;if(n||f(s))return 42;return 0;}\n"]),
    ("pointer subview", Exit, &[b"struct S{int a[2];};int f(struct S s){return s.a[1];}int main(){struct S s={{0,42}};struct S *p=&s;return f(*p);}\n"]),
    ("callback return", CompileReject, &[b"struct S{int x;};int main(){struct S (*fp)(int)=0;return 42;}\n"]),
];

#[test]
fn tc170_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC170 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc170_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC170", "tc170-abi2", CASES, bundle, true);
}
