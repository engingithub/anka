//! TC167. Shared with the native pair checks.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("scalar", Exit, &[b"int main(){int x=42;(void)x;(void)42;(void)(x+1);return x;}\n"]),
    ("postfix", Exit, &[b"int main(){int x=41;(void)x++;return x;}\n"]),
    ("protected pointer", Exit, &[b"int main(){int x=42;int *p=&x;(void)p;(void)*p;return *p;}\n"]),
    ("calls", Exit, &[b"int f(int *p){return (*p)++;} void g(int *p){(*p)++;} int main(){int x=40;(void)f(&x);(void)g(&x);return x;}\n"]),
    ("comma", Exit, &[b"int main(){int x=41;return ((void)(void)x++,x);}\n"]),
    ("branches", Exit, &[b"int main(){int x=41;int b=1;b?(void)x++:(void)x--;return x;}\n"]),
    ("short circuit", Exit, &[b"int main(){int x=42;(void)(0&&x++);return x;}\n"]),
    ("assignment", Exit, &[b"int main(){int x=0;(void)(x=42);return x;}\n"]),
    ("pointer cast", Exit, &[b"int main(){int x=42;void *p=(void *)&x;(void)p;return *(int *)p;}\n"]),
    ("invalid bool read", Fault, &[b"int main(){bool b=true;void *v=&b;unsigned char *p=v;*p=2;(void)b;return 42;}\n"]),
    ("null callback", Fault, &[b"int main(){int (*f)(int)=0;(void)f(42);return 42;}\n"]),
    ("mixed arms", CompileReject, &[b"int main(){int x=42;x?(void)x:1;return x;}\n"]),
    ("return", CompileReject, &[b"int main(){return (void)42;}\n"]),
    ("condition", CompileReject, &[b"int main(){if((void)1)return 1;return 42;}\n"]),
    ("precedence", CompileReject, &[b"int main(){(void)1+2;return 42;}\n"]),
    ("address", CompileReject, &[b"int main(){int x=42;&((void)x);return x;}\n"]),
    ("size", CompileReject, &[b"int main(){return sizeof((void)42);}\n"]),
    ("initializer", CompileReject, &[b"int main(){int x=(void)42;return x;}\n"]),
    ("invalid operand", CompileReject, &[b"int main(){(void)(*42);return 42;}\n"]),
    ("argument", CompileReject, &[b"int f(int x){return x;} int main(){return f((void)42);}\n"]),
];

#[test]
fn tc167_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC167 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc167_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC167", "tc167-abi2", CASES, bundle, true);
}
