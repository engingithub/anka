//! TC176. Both guest compilers build the real shared byte conversion provider.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("NUL", Exit, &[
        b"#include <wchar.h>\nint main(void){if(btowc(0)==0)return 42;return 1;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("ASCII", Exit, &[
        b"#include <wchar.h>\nint main(void){if(btowc(65)==65)return 42;return 1;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("DEL", Exit, &[
        b"#include <wchar.h>\nint main(void){if(btowc(127)==127)return 42;return 1;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("continuation", Exit, &[
        b"#include <wchar.h>\nint main(void){if(btowc(128)==WEOF)return 42;return 1;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("two byte lead", Exit, &[
        b"#include <wchar.h>\nint main(void){if(btowc(194)==WEOF)return 42;return 1;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("three byte lead", Exit, &[
        b"#include <wchar.h>\nint main(void){if(btowc(224)==WEOF)return 42;return 1;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("four byte lead", Exit, &[
        b"#include <wchar.h>\nint main(void){if(btowc(244)==WEOF)return 42;return 1;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("last byte", Exit, &[
        b"#include <wchar.h>\nint main(void){if(btowc(255)==WEOF)return 42;return 1;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("EOF", Exit, &[
        b"#include <wchar.h>\nint main(void){if(btowc(-1)==WEOF)return 42;return 1;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("negative", Exit, &[
        b"#include <wchar.h>\nint main(void){if(btowc(-2)==WEOF)return 42;return 1;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("wide positive", Exit, &[
        b"#include <wchar.h>\nint main(void){if(btowc(321)==WEOF)return 42;return 1;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("wide negative", Exit, &[
        b"#include <wchar.h>\nint main(void){if(btowc(-256)==WEOF)return 42;return 1;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("high bits", Exit, &[
        b"#include <wchar.h>\nint main(void){if(btowc(4294967361L)==WEOF)return 42;return 1;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("type", Exit, &[
        b"#include <wchar.h>\nint main(void){if(sizeof(btowc(0))==sizeof(wint_t)&&btowc(-1)<0)return 42;return 1;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("header order", Exit, &[
        b"#include <wchar.h>\n#include <uchar.h>\n#include <uchar.h>\n#include <wchar.h>\nint main(void){if(btowc(97)==btoc32(97)&&btoc32(255)==WEOF)return 42;return 1;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("gnu usage", Exit, &[
        b"#include <uchar.h>\nint main(void){if(btoc32(0)==0&&btoc32(-1)==WEOF&&btoc32(256)==WEOF)return 42;return 1;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("once", Exit, &[
        b"#include <uchar.h>\nint main(){int x=40;int y=btowc(x++);if(x!=41||y!=40)return 1;return btoc32(++x);}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("addresses", Exit, &[
        b"#include <uchar.h>\nint main(){wint_t (*f)(int)=btowc;wint_t (*g)(int)=btoc32;if(f(255)!=WEOF)return 1;return g(f(42));}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("short circuit", Exit, &[
        b"#include <uchar.h>\nint main(){int *p=0;if(0&&btowc(*p))return 1;return 42;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("argument fault", Fault, &[
        b"#include <wchar.h>\nint main(){int *p=0;btowc(*p);return 42;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("all bytes", Exit, &[
        b"#include <uchar.h>\nint main(){int c=0;while(c<256){int want=c;if(c>127)want=WEOF;if(btowc(c)!=want||btoc32(c)!=want)return 1;c++;}return 42;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("C all bytes", Exit, &[
        b"#include <uchar.h>\n#include <locale.h>\nint main(){if(!setlocale(LC_CTYPE,\"C\"))return 2;int c=0;while(c<256){int want=c;if(c>127)want=WEOF;if(btowc(c)!=want||btoc32(c)!=want)return 1;c++;}return 42;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
        include_bytes!("../../../userspace/lib/locale.c"),
        include_bytes!("../../../userspace/lib/errno.c"),
    ]),
    ("POSIX all bytes", Exit, &[
        b"#include <uchar.h>\n#include <locale.h>\nint main(){if(!setlocale(LC_CTYPE,\"POSIX\"))return 2;int c=0;while(c<256){int want=c;if(c>127)want=WEOF;if(btowc(c)!=want||btoc32(c)!=want)return 1;c++;}return 42;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
        include_bytes!("../../../userspace/lib/locale.c"),
        include_bytes!("../../../userspace/lib/errno.c"),
    ]),
    ("C.UTF-8 all bytes", Exit, &[
        b"#include <uchar.h>\n#include <locale.h>\nint main(){if(!setlocale(LC_CTYPE,\"C.UTF-8\"))return 2;int c=0;while(c<256){int want=c;if(c>127)want=WEOF;if(btowc(c)!=want||btoc32(c)!=want)return 1;c++;}return 42;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
        include_bytes!("../../../userspace/lib/locale.c"),
        include_bytes!("../../../userspace/lib/errno.c"),
    ]),
    ("errno", Exit, &[
        b"#include <uchar.h>\n#include <errno.h>\nint main(){errno=EDOM;if(btowc(128)!=WEOF||btoc32(42)!=42)return 1;if(errno!=EDOM)return 2;return 42;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
        include_bytes!("../../../userspace/lib/errno.c"),
    ]),
    ("pending decoder", Exit, &[
        b"#include <uchar.h>\n#include <locale.h>\nint main(){wchar_t wc=0;if(!setlocale(LC_CTYPE,\"C.UTF-8\"))return 1;if(mbrtowc(&wc,\"\\302\",1,0)!=(size_t)-2)return 2;if(btowc(162)!=WEOF||btoc32(194)!=WEOF)return 3;if(mbrtowc(&wc,\"\\242\",1,0)!=1||wc!=162)return 4;return 42;}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
        include_bytes!("../../../userspace/lib/multibyte.c"),
        include_bytes!("../../../userspace/lib/locale.c"),
        include_bytes!("../../../userspace/lib/errno.c"),
    ]),
    ("missing argument", CompileReject, &[
        b"#include <uchar.h>\nint main(){int x=1;return btowc();}\n",
    ]),
    ("extra argument", CompileReject, &[
        b"#include <uchar.h>\nint main(){int x=1;return btowc(1,2);}\n",
    ]),
    ("pointer", CompileReject, &[
        b"#include <uchar.h>\nint main(){int x=1;return btowc(&x);}\n",
    ]),
    ("bad c32", CompileReject, &[
        b"#include <uchar.h>\nint main(){int x=1;return btoc32(&x);}\n",
    ]),
    ("void argument", CompileReject, &[
        b"#include <uchar.h>\nint main(){int x=1;return btowc((void)x);}\n",
    ]),
    ("missing provider", LinkReject, &[
        b"#include <wchar.h>\nint main(){return btowc(42);}\n",
    ]),
    ("missing c32", LinkReject, &[
        b"#include <uchar.h>\nint main(){return btoc32(42);}\n",
    ]),
    ("wrong result", LinkReject, &[
        b"unsigned int btowc(int c);int main(){return btowc(42);}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("wrong parameter", LinkReject, &[
        b"int btoc32(unsigned int c);int main(){return btoc32(42);}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
    ("duplicate", LinkReject, &[
        b"int btowc(int x){return x;}int main(){return btowc(42);}\n",
        include_bytes!("../../../userspace/lib/btowc.c"),
    ]),
];

#[test]
fn tc176_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC176 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc176_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC176", "tc176-abi2", CASES, bundle, true);
}
