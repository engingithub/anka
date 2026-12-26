//! TC157. The native preflight reads these same LF-terminated source members.
use super::compiler_cases::{self, Outcome, Outcome::*};
use super::structures_tests::bundle;

const CASES: &[(&str, Outcome, &[&[u8]])] = &[
    ("dynarray marker", Exit, &[
        b"typedef unsigned long size_t; static inline size_t __dynarray_error_marker (void) {return -1;} int main(void){return __dynarray_error_marker()==(size_t)-1?42:1;}\n",
    ]),
    ("private identity and state", Exit, &[
        b"typedef int (*F)(void); static inline int tick(void){static int n=19;n=n+1;return n;} F left(void){return tick;}\n",
        b"typedef int (*F)(void); static inline int tick(void){static int n=19;n=n+1;return n;} F right(void){return tick;}\n",
        b"typedef int (*F)(void); F left(void); F right(void); int main(void){F a=left();F b=right();if(a==b)return 1;if(a!=left())return 2;if(a()!=20)return 3;if(b()!=20)return 4;int x=a();return x+b();}\n",
    ]),
    ("provider before and after", Exit, &[
        b"typedef int (*F)(int);inline int f(int x);int early(void){return f(10);}inline int f(int x){return 1;}F saved=f;F peer(void);int main(void){extern int f(int);if(saved!=peer())return 3;if(saved!=f)return 4;int n=early();return n+saved(10)+f(19);}\n",
        b"typedef int (*F)(int);inline int f(int x){return 2;}F peer(void){return &f;}\n",
        b"inline int f(int x){return x+1;}extern int f(int);\n",
    ]),
    ("late ordinary promotes restricted body", Exit, &[
        b"static int base=40;inline int next(void){static int n=2;return base+n;}int next(void);int main(void){return next();}\n",
    ]),
    ("unused declarations", Exit, &[
        b"inline int f(int x){return x;}\n",
        b"inline int f(int x){static const int k=1;return x+k;}int main(void){extern int f(int);return 42;}\n",
    ]),
    ("shadowed direct call", Exit, &[
        b"static inline int f(int x){return 0;}static int g(int x){return x*2;}int main(void){int (*f)(int)=g;return f(21);}\n",
    ]),
    ("typed variadic packet", Exit, &[
        b"extern inline int add(int n,...){void *ap;__anka_va_start(ap,n);int x=__anka_va_arg(ap,int);int y=__anka_va_arg(ap,int);__anka_va_end(ap);return x+y;}\n",
        b"inline int add(int n,...){return 0;}int main(void){unsigned char c=20;short s=22;return add(2,c,s);}\n",
    ]),
    ("null indirect call", Fault, &[
        b"static inline int invoke(int (*p)(int)){return p(21);}int main(void){int (*p)(int)=0;return invoke(p);}\n",
    ]),
    ("internal reference", CompileReject, &[
        b"static int secret(void){return 42;}inline int reveal(void){return secret();}int main(void){return 42;}\n",
    ]),
    ("missing provider", LinkReject, &[
        b"inline int f(void){return 42;}int main(void){extern int f(void);return f();}\n",
    ]),
    ("private cannot supply an import", LinkReject, &[
        b"static inline int f(void){return 42;}\n",
        b"int main(void){int f(void);return f();}\n",
    ]),
    ("two providers", LinkReject, &[
        b"extern inline int f(void){return 42;}\n",
        b"int f(void);inline int f(void){return 42;}int main(void){return 42;}\n",
    ]),
    ("unused type conflict", LinkReject, &[
        b"inline int f(int x){return x;}\n",
        b"inline int f(char x){return x;}int main(void){return 42;}\n",
    ]),
];

#[test]
fn tc157_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC157 two compiler generations, both protected producers and guest linker"]
fn tc157_guest_fixed_point_and_both_compilers() {
    compiler_cases::run("TC157", "tc157-abi2", CASES, bundle);
}
