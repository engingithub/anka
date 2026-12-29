//! TC165 R1.1. The native adapter reads these same LF-terminated module bytes.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

const CASES: &[Case] = &[
    ("GNU entry", Exit, &[
        b"int main(){int idx=0;int flag=1;if(flag){while(flag){int fast=7;idx=fast;goto offsets_needed;idx=1;break;}}else for(idx=99;idx<1;idx++){int wc;const char *p;offsets_needed:wc=idx;p=\"A\";if(wc!=7||p[0]!=65)return 1;continue;}return idx+34;}\n",
    ]),
    ("ordinary fallthrough", Exit, &[
        b"int main(){int i=0;int n=0;if(i){goto inside;}else for(i=40;i<42;i++){int x=1;inside:n=n+x;}return i+n-2;}\n",
    ]),
    ("retained alias and backward initialization", Exit, &[
        b"int main(){int n=0;{int x=40;int *p=&x;again:int y=++n;if(y<2)goto again;x=x+y;return *p;}return 0;}\n",
    ]),
    ("sibling scopes", Exit, &[
        b"int main(){int v=0;{int x=40;v=x;goto in;int late=0;}{int x=9;in:x=v+2;goto done;done:v=x;}return v;}\n",
    ]),
    ("nested entry and break", Exit, &[
        b"int main(){int r=40;goto hit;for(int i=9;i<0;i++){int a=0;{int b=0;hit:i=1;a=1;b=i+a;r=r+b;break;}}return r;}\n",
    ]),
    ("backward into conditional", Exit, &[
        b"int main(){int x=40;if(0){join:x=x+2;return x;}goto join;return 0;}\n",
    ]),
    ("macro and namespace", Exit, &[
        b"#define GO(x) goto x\n#define LABEL(x) x:\ntypedef int T;int main(){T goto_count=42;GO(T);return 0;LABEL(T) other: return goto_count;}\n",
    ]),
    ("two modules", Exit, &[
        b"int add(int x);int main(){int x=40;goto x;x:return add(x);}\n",
        b"int add(int x){if(x==40)goto x;return 0;x:return x+2;}\n",
    ]),
    ("many origins and trailing label", Exit, &[
        b"int main(){int n=0;{if(n)goto end;{int a=42;n=a;goto end;}n=0;end:}return n;}\n",
    ]),
    ("switch entry", Exit, &[
        b"int main(){int n=40;goto inside;switch(n){case 1:inside:n=n+2;break;default:return 0;}return n;}\n",
    ]),
    ("stale after departure", Fault, &[
        b"int main(){int *p=0;{int x=42;p=&x;goto out;}out:return *p;}\n",
    ]),
    ("stale on reentry", Fault, &[
        b"int main(){int n=0;int *p=0;next:{int x=42;if(n==0){p=&x;n=1;goto next;}return *p;}return 0;}\n",
    ]),
    ("skipped scalar", Fault, &[
        b"int main(){goto read_x;{int x=42;read_x:return x;}return 0;}\n",
    ]),
    ("skipped pointer", Fault, &[
        b"int main(){int x=42;goto read_p;{int *p=&x;read_p:return *p;}return 0;}\n",
    ]),
    ("duplicate dead label", CompileReject, &[
        b"int main(){return 42;again:again:return 0;}\n",
    ]),
    ("unreachable unresolved jump", CompileReject, &[
        b"int main(){if(0)goto absent;return 42;}\n",
    ]),
    ("foreign label", CompileReject, &[
        b"int other(){out:return 42;}int main(){goto out;return 0;}\n",
    ]),
    ("computed goto", CompileReject, &[
        b"int main(){int x=0;goto *x;return 42;}\n",
    ]),
    ("label cannot satisfy import", LinkReject, &[
        b"int done(int x);int main(){goto done;done:return done(42);}\n",
    ]),
    ("wrong protected signature", LinkReject, &[
        b"int f(int x);int main(){goto L;L:return f(42);}\n",
        b"int f(unsigned int x){return 42;}\n",
    ]),
];

#[test]
fn tc165_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC165 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc165_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC165", "tc165-abi2", CASES, bundle, true);
}
