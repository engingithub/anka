//! TC166 R1. Native diagnostics read the same LF-terminated module bytes.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("GNU null assignment", Exit, &[
        b"#include <wchar.h>\nint main(void){wchar_t wc=17;goto assign;assign:wc=L'\\0';if(wc!=0)return 1;return 42;}\n",
    ]),
    ("signed initializers", Exit, &[
        b"#include <wchar.h>\nwchar_t wide=L'\\x10ffff';int main(void){wint_t x=L'\\400';if(sizeof(wide)!=8||wide!=1114111||x!=256)return 1;if(L'\\0'-1>=0)return 2;return 42;}\n",
    ]),
    ("scalar switch", Exit, &[
        b"enum Color{Crab=L'\\U0001F980'};int main(){switch(Crab){case L'\xf0\x9f\xa6\x80':return 42;default:return 1;}}\n",
    ]),
    ("canonical literals", Exit, &[
        b"int main(){if(L'\xc2\xa2'!=162||L'\xe2\x82\xac'!=8364||L'\xf0\x9f\xa6\x80'!=129408)return 1;if(L'\\u0024'!=36||L'\\u0040'!=64||L'\\u0060'!=96)return 2;return 42;}\n",
    ]),
    ("numeric escapes", Exit, &[
        b"int main(){if(L'\\xd8000'!=884736||L'\\777'!=511||L'\\x00000000002a'!=42)return 1;return L'\\052';}\n",
    ]),
    ("preprocessing full width", Exit, &[
        b"#if L'\\400' == 256 && L'\\U0001F980' == 129408 && L'\\0' == 0\nint main(){return L'\\n'+32;}\n#else\nint main(){return 1;}\n#endif\n",
    ]),
    ("paste and rescan", Exit, &[
        b"#define W(c) L ## c\n#define STAR W('*')\nint main(){int Long=0;return Long+STAR;}\n",
    ]),
    ("line splice", Exit, &[
        b"int main(){return L\\\n'\\x2a';}\n",
    ]),
    ("signed direct call", Exit, &[
        b"int adjust(int x);int main(){return adjust(L'\\x10ffff');}\n",
        b"int adjust(int x){return x-1114069;}\n",
    ]),
    ("typed callback", Exit, &[
        b"typedef int (*Func)(int);int take(int x){return x-214;}int main(){Func f=take;return f(L'\\400');}\n",
    ]),
    ("ninth argument", Exit, &[
        b"int ninth(int a,int b,int c,int d,int e,int f,int g,int h,int i){return a+h+i-223;}int main(){return ninth(1,2,3,4,5,6,7,8,L'\\400');}\n",
    ]),
    ("surrogate", CompileReject, &[
        b"int main(){return L'\\xd800';}\n",
    ]),
    ("past maximum", CompileReject, &[
        b"int main(){return L'\\U00110000';}\n",
    ]),
    ("forbidden UCN", CompileReject, &[
        b"int main(){return L'\\u0000';}\n",
    ]),
    ("multiple characters", CompileReject, &[
        b"int main(){return L'ab';}\n",
    ]),
    ("duplicate case", CompileReject, &[
        b"int main(){switch(42){case L'*':return 42;case 42:return 1;}return 2;}\n",
    ]),
    ("no pointer authority", CompileReject, &[
        b"int main(){int *p=L'*';return 42;}\n",
    ]),
    ("wrong protected signature", LinkReject, &[
        b"int f(int x);int main(){return f(L'*');}\n",
        b"int f(unsigned int x){return 42;}\n",
    ]),
];

#[test]
fn tc166_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC166 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc166_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC166", "tc166-abi2", CASES, bundle, true);
}
