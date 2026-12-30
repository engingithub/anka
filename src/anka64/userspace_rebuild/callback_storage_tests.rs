//! TC180. Share the callback storage cases with the native harness.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("grow", Exit, &[b"typedef int (*W)(long);int inc(long x){return x+1;}struct S{W *cells;};int main(){struct S s;s.cells=0;long n=1;W *p=(W *)realloc(s.cells,n*sizeof(W));if(p==(void *)0)return 1;s.cells=p;s.cells[0]=inc;n=3;W *q=(W *)realloc(s.cells,n*sizeof(W));if(q==(void *)0)return 2;s.cells=q;s.cells[2]=inc;int r=s.cells[0](39)+s.cells[2](1);free(q);return r;}\n"]),
    ("roundtrip", Exit, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){W f=inc;void *p=&f;W *q=p;return (*q)(41);}\n"]),
    ("arguments", Exit, &[b"typedef int (*W)(long);int inc(long x){return x+1;}void *pass(void *p){return p;}int main(){W f=inc;W *p=pass(&f);return (*p)(41);}\n"]),
    ("return", Exit, &[b"typedef int (*W)(long);int inc(long x){return x+1;}W *back(void *p){return p;}int main(){W f=inc;W *p=back(&f);return (*p)(41);}\n"]),
    ("qualified", Exit, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){W f=inc;const void *p=&f;const W *q=p;return (*q)(41);}\n"]),
    ("null both ways", Exit, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){W *p=0;void *v=p;if(v!=p)return 1;if(p==(void*)0)return 42;return 2;}\n"]),
    ("deeper", Exit, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){W f=inc;W *p=&f;void *v=&p;W **q=v;return (**q)(41);}\n"]),
    ("shrink", Exit, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){W *p=malloc(48);p[0]=inc;W *q=realloc(p,sizeof(W));return q[0](41);}\n"]),
    ("failed resize", Exit, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){W *p=malloc(16);*p=inc;if(realloc(p,0)!=0)return 1;return (*p)(41);}\n"]),
    ("interior refusal", Exit, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){W *p=malloc(32);p[1]=inc;if(realloc(p+1,64)!=0)return 1;return p[1](41);}\n"]),
    ("stale", Fault, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){W *p=malloc(16);*p=inc;W *q=realloc(p,32);if(!q)return 1;return (*p)(41);}\n"]),
    ("out of bounds", Fault, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){W *p=malloc(32);p[1]=inc;W *q=realloc(p,16);if(!q)return 1;q[1]=inc;return 42;}\n"]),
    ("expired", Fault, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){void *v=0;{W f=inc;v=&f;}W *p=v;return (*p)(41);}\n"]),
    ("null cell", Fault, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){void *v=0;W *q=v;return (*q)(41);}\n"]),
    ("code as void", CompileReject, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){W f=inc;void *p=f;return 42;}\n"]),
    ("void as code", CompileReject, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){void *p=0;W f=p;return 42;}\n"]),
    ("code resize", CompileReject, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){W f=inc;void *p=realloc(f,32);return 42;}\n"]),
    ("code cast", CompileReject, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){W f=inc;void *p=(void*)f;return 42;}\n"]),
    ("drop const", CompileReject, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){const W *p=0;void *v=p;return 42;}\n"]),
    ("drop void const", CompileReject, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){const void *v=0;W *p=v;return 42;}\n"]),
    ("qualified resize", CompileReject, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){const W *p=0;void *v=realloc(p,32);return 42;}\n"]),
    ("wrong indirection", CompileReject, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){W *p=0;void **q=p;return 42;}\n"]),
    ("wrong signature", CompileReject, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){W *p=0;int (**q)(int,int)=p;return 42;}\n"]),
    ("integer as cell", CompileReject, &[b"typedef int (*W)(long);int inc(long x){return x+1;}int main(){long n=1;W *p=n;return 42;}\n"]),
];

#[test]
fn tc180_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC180 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc180_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC180", "tc180-abi2", CASES, bundle, true);
}
