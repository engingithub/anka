//! TC179. Share the index callback cases with the native harness.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("zero", Exit, &[b"typedef long Idx;struct N{Idx idx;int sub;int flag;};int mark(void *extra,struct N *n){Idx idx=*(Idx *)extra;if(n->sub&&n->idx==idx)n->flag=1;return 0;}int visit(struct N *n,int fn(void *,struct N *),void *extra){return fn(extra,n);}int main(){struct N n={0,1,0};Idx subidx=0;visit(&n,mark,&subidx);return 42+(n.flag-1);}\n"]),
    ("match", Exit, &[b"typedef long Idx;struct N{Idx idx;int sub;int flag;};int mark(void *extra,struct N *n){Idx idx=*(Idx *)extra;if(n->sub&&n->idx==idx)n->flag=1;return 0;}int visit(struct N *n,int fn(void *,struct N *),void *extra){return fn(extra,n);}int main(){struct N n={42,1,0};Idx subidx=42;visit(&n,mark,&subidx);return 42+(n.flag-1);}\n"]),
    ("mismatch", Exit, &[b"typedef long Idx;struct N{Idx idx;int sub;int flag;};int mark(void *extra,struct N *n){Idx idx=*(Idx *)extra;if(n->sub&&n->idx==idx)n->flag=1;return 0;}int visit(struct N *n,int fn(void *,struct N *),void *extra){return fn(extra,n);}int main(){struct N n={43,1,0};Idx subidx=42;visit(&n,mark,&subidx);return 42+(n.flag-0);}\n"]),
    ("negative", Exit, &[b"typedef long Idx;struct N{Idx idx;int sub;int flag;};int mark(void *extra,struct N *n){Idx idx=*(Idx *)extra;if(n->sub&&n->idx==idx)n->flag=1;return 0;}int visit(struct N *n,int fn(void *,struct N *),void *extra){return fn(extra,n);}int main(){struct N n={-1,1,0};Idx subidx=-1;visit(&n,mark,&subidx);return 42+(n.flag-1);}\n"]),
    ("wide", Exit, &[b"typedef long Idx;struct N{Idx idx;int sub;int flag;};int mark(void *extra,struct N *n){Idx idx=*(Idx *)extra;if(n->sub&&n->idx==idx)n->flag=1;return 0;}int visit(struct N *n,int fn(void *,struct N *),void *extra){return fn(extra,n);}int main(){struct N n={4294967338L,1,0};Idx subidx=4294967338L;visit(&n,mark,&subidx);return 42+(n.flag-1);}\n"]),
    ("high bits", Exit, &[b"typedef long Idx;struct N{Idx idx;int sub;int flag;};int mark(void *extra,struct N *n){Idx idx=*(Idx *)extra;if(n->sub&&n->idx==idx)n->flag=1;return 0;}int visit(struct N *n,int fn(void *,struct N *),void *extra){return fn(extra,n);}int main(){struct N n={42,1,0};Idx subidx=4294967338L;visit(&n,mark,&subidx);return 42+(n.flag-0);}\n"]),
    ("not subexp", Exit, &[b"typedef long Idx;struct N{Idx idx;int sub;int flag;};int mark(void *extra,struct N *n){Idx idx=*(Idx *)extra;if(n->sub&&n->idx==idx)n->flag=1;return 0;}int visit(struct N *n,int fn(void *,struct N *),void *extra){return fn(extra,n);}int main(){struct N n={42,0,0};Idx subidx=42;visit(&n,mark,&subidx);return 42+(n.flag-0);}\n"]),
    ("preserve flag", Exit, &[b"typedef long Idx;struct N{Idx idx;int sub;int flag;};int mark(void *extra,struct N *n){Idx idx=*(Idx *)extra;if(n->sub&&n->idx==idx)n->flag=1;return 0;}int visit(struct N *n,int fn(void *,struct N *),void *extra){return fn(extra,n);}int main(){struct N n={3,1,1};Idx subidx=4;visit(&n,mark,&subidx);return 42+(n.flag-1);}\n"]),
    ("tree traversal", Exit, &[b"typedef long Idx;struct N{Idx idx;int flag;struct N *left;struct N *right;};int mark(void *extra,struct N *n){Idx idx=*(Idx*)extra;if(n->idx==idx)n->flag=1;return 0;}int post(struct N *n,int fn(void *,struct N *),void *extra){if(n->left)post(n->left,fn,extra);if(n->right)post(n->right,fn,extra);return fn(extra,n);}int main(){struct N a={42,0,0,0};struct N b={0,0,0,0};struct N root={42,0,&a,&b};Idx subidx=root.idx;post(&root,mark,&subidx);return 40+a.flag+root.flag-b.flag;}\n"]),
    ("snapshot", Exit, &[b"typedef long Idx;struct N{Idx idx;int sub;int flag;};int mark(void *extra,struct N *n){Idx idx=*(Idx *)extra;if(n->sub&&n->idx==idx)n->flag=1;return 0;}int visit(struct N *n,int fn(void *,struct N *),void *extra){return fn(extra,n);}int main(){struct N n={42,1,0};Idx subidx=n.idx;n.idx=43;visit(&n,mark,&subidx);return 42+n.flag;}\n"]),
    ("multiple visits", Exit, &[b"typedef long Idx;struct N{Idx idx;int sub;int flag;};int mark(void *extra,struct N *n){Idx idx=*(Idx *)extra;if(n->sub&&n->idx==idx)n->flag=1;return 0;}int visit(struct N *n,int fn(void *,struct N *),void *extra){return fn(extra,n);}int main(){struct N a={42,1,0};struct N b={43,1,0};Idx subidx=a.idx;visit(&b,mark,&subidx);visit(&a,mark,&subidx);return 41+a.flag-b.flag;}\n"]),
    ("nested invocation", Exit, &[b"typedef long Idx;struct N{Idx idx;int sub;int flag;};int mark(void *extra,struct N *n){Idx idx=*(Idx *)extra;if(n->sub&&n->idx==idx)n->flag=1;return 0;}int visit(struct N *n,int fn(void *,struct N *),void *extra){return fn(extra,n);}int inner(){struct N n={1,1,0};Idx i=1;visit(&n,mark,&i);return n.flag;}int outer(void *p,struct N *n){if(inner())mark(p,n);return 0;}int main(){struct N n={0,1,0};Idx i=0;visit(&n,outer,&i);return 41+n.flag;}\n"]),
    ("union index", Exit, &[b"typedef long Idx;union U{Idx idx;int x;};int load(void *p){return *(Idx*)p;}int main(){union U u;u.idx=42;Idx i=u.idx;return load(&i);}\n"]),
    ("cross module", Exit, &[b"typedef long Idx;int load(void *p){return *(Idx*)p;}\n", b"int load(void *p);int main(){long i=42;return load(&i);}\n"]),
    ("returned pointer", Exit, &[b"typedef long Idx;int load(void *p){return *(Idx*)p;}void *id(void *p){return p;}int main(){Idx i=42;return load(id(&i));}\n"]),
    ("recursive forwarding", Exit, &[b"typedef long Idx;int load(void *p){return *(Idx*)p;}int walk(void *p,int n){if(n)return walk(p,n-1);return load(p);}int main(){Idx i=42;return walk(&i,3);}\n"]),
    ("two simultaneous", Exit, &[b"typedef long Idx;int load(void *p){return *(Idx*)p;}int main(){Idx i=40;Idx j=2;void *p=&i;void *q=&j;return load(p)+load(q);}\n"]),
    ("local copy", Exit, &[b"typedef long Idx;int load(void *p){return *(Idx*)p;}int main(){Idx i=42;void *p=&i;Idx *q=p;Idx v=*q;i=0;return v;}\n"]),
    ("null", Fault, &[b"typedef long Idx;int load(void *p){return *(Idx*)p;}int main(){return load(0);}\n"]),
    ("one past", Fault, &[b"typedef long Idx;int load(void *p){return *(Idx*)p;}int main(){Idx i[1]={42};return load(i+1);}\n"]),
    ("retired", Fault, &[b"typedef long Idx;int load(void *p){return *(Idx*)p;}int main(){void *p=0;{Idx i=42;p=&i;}return load(p);}\n"]),
    ("expired frame", Fault, &[b"typedef long Idx;int load(void *p){return *(Idx*)p;}void *get(){Idx i=42;return &i;}int main(){return load(get());}\n"]),
    ("integer cast", CompileReject, &[b"int main(){long i=42;void *p=(void*)i;return 42;}\n"]),
    ("zero variable", CompileReject, &[b"int main(){long i=0;void *p=(void*)i;return 42;}\n"]),
    ("implicit integer", CompileReject, &[b"int main(){long i=42;void *p=i;return 42;}\n"]),
    ("pointer cast", CompileReject, &[b"int main(){long i=42;void *p=&i;return (long)p;}\n"]),
    ("unsigned cast", CompileReject, &[b"int main(){long i=42;void *p=&i;return (unsigned long)p;}\n"]),
    ("implicit pointer", CompileReject, &[b"int main(){long i=42;long x=&i;return x;}\n"]),
    ("void dereference", CompileReject, &[b"int main(){long i=42;void *p=&i;return *p;}\n"]),
    ("unknown uintptr", CompileReject, &[b"int main(){uintptr_t i=42;return i;}\n"]),
    ("forged alias", CompileReject, &[b"int main(){typedef unsigned long uintptr_t;uintptr_t i=42;void *p=(void*)i;return 42;}\n"]),
];

#[test]
fn tc179_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC179 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc179_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC179", "tc179-abi2", CASES, bundle, true);
}
