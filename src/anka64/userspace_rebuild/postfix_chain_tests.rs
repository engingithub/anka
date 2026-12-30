//! TC181. Share the postfix chain cases with the native harness.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("walk", Exit, &[b"struct N{int more;int n;};int main(){struct N a[2]={{1,40},{0,2}};struct N *p=a;int n=0;do{n+=p->n;}while(p++->more);if(p!=a+2)return 1;return n;}\n"]),
    ("comma", Exit, &[b"struct N{int more;int n;};int main(){struct N a[2]={{1,40},{0,2}};struct N *p=a;int i=0;do{}while(i++,p++->more);return 40+i;}\n"]),
    ("old value", Exit, &[b"struct N{int more;int n;};int main(){struct N a[2]={{1,40},{0,2}};struct N *p=a;int v=p++->n;return v+p->n;}\n"]),
    ("decrement", Exit, &[b"struct N{int more;int n;};int main(){struct N a[2]={{1,40},{0,2}};struct N *p=a;p++;int v=p--->n;return v+p->n;}\n"]),
    ("index", Exit, &[b"struct N{int more;int n;};int main(){struct N a[2]={{1,40},{0,2}};struct N *p=a;int v=p++[0].n;return v+p[0].n;}\n"]),
    ("subscript decrement", Exit, &[b"struct N{int more;int n;};int main(){struct N a[2]={{1,40},{0,2}};struct N *p=a;p++;int v=p--[0].n;return v+p->n;}\n"]),
    ("assign old", Exit, &[b"struct N{int more;int n;};int main(){struct N a[2]={{1,40},{0,2}};struct N *p=a;p++->n=41;return a[0].n+p->n-1;}\n"]),
    ("two updates", Exit, &[b"struct N{int more;int n;};int main(){struct N a[2]={{1,40},{0,2}};struct N *p=a;int v=p++->n++;return v+a[0].n-39;}\n"]),
    ("updated subscript", Exit, &[b"struct N{int more;int n;};int main(){int a[2]={40,2};int *p=a;int n=p++[0]++;return a[0]+n-39;}\n"]),
    ("nested", Exit, &[b"struct N{int more;int n;};struct S{struct N *p;};int main(){struct N a[2]={{1,40},{0,2}};struct S s;s.p=a;int v=s.p++->n;return v+s.p->n;}\n"]),
    ("callback", Exit, &[b"int add(int n){return n+1;}struct F{int (*fn)(int);};int main(){struct F a[1]={{add}};struct F *p=a;return p++->fn(41);}\n"]),
    ("bitfield", Exit, &[b"struct N{unsigned int more:1;};int main(){struct N a[1]={{1}};struct N *p=a;return 41+p++->more;}\n"]),
    ("unevaluated", Exit, &[b"struct N{int more;int n;};int main(){struct N a[2]={{1,40},{0,2}};struct N *p=a;unsigned long n=sizeof(p++->n);if(p!=a)return 1;return 34+n;}\n"]),
    ("short circuit", Exit, &[b"struct N{int more;int n;};int main(){struct N a[2]={{1,40},{0,2}};struct N *p=a;if(0&&p++->more)return 1;return p->n+2;}\n"]),
    ("heap", Exit, &[b"struct N{int more;int n;};int main(){struct N *p=malloc(2*sizeof(struct N));struct N *base=p;p->n=40;p[1].n=2;int n=p++->n;n+=p->n;free(base);return n;}\n"]),
    ("qualified initializer", Exit, &[b"struct C{const int *const dfa;};int main(){int x=42;const int *d=&x;struct C c={.dfa=d};return *c.dfa;}\n"]),
    ("qualified array", Exit, &[b"struct N{int more;int n;};int main(){int x=40;int y=2;int *const a[2]={&x,&y};return *a[0]+*a[1];}\n"]),
    ("qualified copy", Exit, &[b"struct P{int *const v[2];};int main(){int x=40;int y=2;struct P a={{&x,&y}};struct P b=a;return *b.v[0]+*b.v[1];}\n"]),
    ("qualified parameter", Exit, &[b"struct P{int *const p;};int f(struct P a){return *a.p;}int main(){int x=42;struct P a={&x};return f(a);}\n"]),
    ("pointer to const", Exit, &[b"struct N{int more;int n;};int main(){struct N a[2]={{1,40},{0,2}};struct N *p=a;const struct N *q=p;int v=q++->n;return v+q->n;}\n"]),
    ("one past read", Fault, &[b"struct N{int more;int n;};int main(){struct N a[2]={{1,40},{0,2}};struct N *p=a;p=a+2;return p--->n;}\n"]),
    ("underflow", Fault, &[b"struct N{int more;int n;};int main(){struct N a[2]={{1,40},{0,2}};struct N *p=a;return p--->n;}\n"]),
    ("expired", Fault, &[b"struct N{int more;int n;};int main(){struct N *p=0;{struct N a={1,42};p=&a;}return p++->n;}\n"]),
    ("freed", Fault, &[b"struct N{int more;int n;};int main(){struct N *p=malloc(sizeof(struct N));p->n=42;free(p);return p++->n;}\n"]),
    ("null", Fault, &[b"struct N{int more;int n;};int main(){struct N *p=0;return p++->n;}\n"]),
    ("repeated update", CompileReject, &[b"struct N{int more;int n;};int main(){struct N a[2]={{1,40},{0,2}};struct N *p=a;p++++;return 42;}\n"]),
    ("scalar member", CompileReject, &[b"struct N{int more;int n;};int main(){int x=0;x++->n;return 42;}\n"]),
    ("const pointer", CompileReject, &[b"struct N{int more;int n;};int main(){struct N a[2]={{1,40},{0,2}};struct N *p=a;struct N *const q=p;q++->n;return 42;}\n"]),
    ("const field", CompileReject, &[b"struct N{int more;int n;};int main(){struct N a[2]={{1,40},{0,2}};struct N *p=a;const struct N *q=p;q++->n=7;return 42;}\n"]),
    ("conflict", CompileReject, &[b"struct N{int more;int n;};int main(){struct N a[2]={{1,40},{0,2}};struct N *p=a;int v=p++->n+p->n;return 42;}\n"]),
];

#[test]
fn tc181_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC181 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc181_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC181", "tc181-abi2", CASES, bundle, true);
}
