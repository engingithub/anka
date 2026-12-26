//! TC160. Shared by native diagnostics and the exact guest fixed-point gate.
use super::compiler_cases::{self, Case, Outcome::*};
use super::static_storage_tests::bundle;

const CASES: &[Case] = &[
    ("static cast precedence", Exit, &[
        b"int a[2];char *p=(char *)(a+1);char *q=(char *)a+1;int main(){p[0]=40;q[0]=2;char *b=(char *)a;return b[8]+b[1];}\n",
    ]),
    ("bounded field roundtrip", Exit, &[
        b"struct Packet{char before;char body[6];char after;};char *through(void *p){return (char *)(int *)p;}int main(){struct Packet a;a.before=9;a.after=8;char *p=through(a.body);p[5]=42;if((a.before!=9)|(a.after!=8)){return 0;}return a.body[5];}\n",
    ]),
    ("bounded field excludes neighbor", Fault, &[
        b"struct Packet{char before;char body[6];char after;};char *through(void *p){return (char *)(int *)p;}int main(){struct Packet a;a.after=8;char *p=through(a.body);p[6]=42;return a.after;}\n",
    ]),
    ("separate arguments retain position", Exit, &[
        b"char *pick(void *p,const void *q){return (char *)(int *)p;}int main(){char a[3];char b[8];a[0]=9;b[1]=8;char *p=pick(a+1,b);*p=42;if((a[0]!=9)|(b[1]!=8)){return 0;}return a[1];}\n",
    ]),
    ("second argument cannot extend first", Fault, &[
        b"char *pick(void *p,void *q){return (char *)(int *)p;}int main(){char a[3];char b[8];char *p=pick(a+1,b);p[2]=42;return 42;}\n",
    ]),
    ("second argument cannot thaw literal", Fault, &[
        b"char *pick(const void *p,void *q){return (char *)p;}int main(){char a[3];char *p=pick(\"abc\",a);p[0]=42;return 42;}\n",
    ]),
    ("implicit const loss", CompileReject, &[
        b"int main(){const char *p=\"a\";char *q=p;return 42;}\n",
    ]),
    ("integer cannot mint object", CompileReject, &[
        b"int main(){char *p=(char *)42;return 42;}\n",
    ]),
];

#[test]
fn tc160_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC160 exact fixed point, both guest compilers and protected execution"]
fn tc160_guest_fixed_point_and_both_compilers() {
    compiler_cases::run("TC160", "tc160-abi2", CASES, bundle);
}
