//! TC174. Shared with the native pair checks.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("bare", Exit, &[b"unsigned long n=sizeof \"Success\";int main(){return n+34;}\n"]),
    ("parentheses", Exit, &[b"unsigned long n=sizeof(\"Success\");int main(){return n+34;}\n"]),
    ("grouped", Exit, &[b"unsigned long n=sizeof (((\"Success\")));int main(){return n+34;}\n"]),
    ("adjacent", Exit, &[b"unsigned long n=sizeof \"Suc\" \"cess\";int main(){return n+34;}\n"]),
    ("comment", Exit, &[b"unsigned long n=sizeof ( \"Suc\" /* split */ \"cess\" );int main(){return n+34;}\n"]),
    ("empty", Exit, &[b"unsigned long n=sizeof \"\";int main(){return n+41;}\n"]),
    ("two empty", Exit, &[b"unsigned long n=sizeof \"\" \"\";int main(){return n+41;}\n"]),
    ("embedded", Exit, &[b"unsigned long n=sizeof \"a\\0b\";int main(){return n+38;}\n"]),
    ("octal", Exit, &[b"unsigned long n=sizeof \"\\101\\102\";int main(){return n+39;}\n"]),
    ("hex boundary", Exit, &[b"unsigned long n=sizeof \"\\x41\" \"b\";int main(){return n+39;}\n"]),
    ("unicode", Exit, &[b"unsigned long n=sizeof \"\\u03a9\";int main(){return n+39;}\n"]),
    ("escaped quote", Exit, &[b"unsigned long n=sizeof (\"a\\\"b\");int main(){return n+38;}\n"]),
    ("trailing null", Exit, &[b"unsigned long n=sizeof \"a\\0\";int main(){return n+39;}\n"]),
    ("grouped addition", Exit, &[b"unsigned long n=(sizeof(\"ab\")+sizeof \"c\")*2;int main(){return n+32;}\n"]),
    ("precedence", Exit, &[b"unsigned long n=2+sizeof \"ab\"*3;int main(){return n+31;}\n"]),
    ("unsigned", Exit, &[b"unsigned long n=sizeof \"\" < -1;int main(){return n+41;}\n"]),
    ("ternary", Exit, &[b"unsigned long n=1?sizeof \"ab\":sizeof \"\";int main(){return n+39;}\n"]),
    ("short circuit", Exit, &[b"unsigned long n=0 && sizeof \"ignored\";int main(){return n+42;}\n"]),
    ("nested", Exit, &[b"unsigned long n=sizeof(sizeof \"x\");int main(){return n+34;}\n"]),
    ("unary nested", Exit, &[b"unsigned long n=sizeof sizeof \"x\";int main(){return n+34;}\n"]),
    ("type fallback", Exit, &[b"unsigned long n=sizeof(int);int main(){return n+34;}\n"]),
    ("integer fallback", Exit, &[b"unsigned long n=sizeof(1+2);int main(){return n+34;}\n"]),
    ("gnu offsets", Exit, &[b"static const unsigned long offsets[]={0,(0+sizeof \"Success\"),(0+sizeof \"Success\"+sizeof \"No match\")};int main(){return offsets[1]+offsets[2]+17;}\n"]),
    ("enum", Exit, &[b"enum N{A=sizeof \"abc\",B=A+sizeof(\"xyz\")};int main(){return B+34;}\n"]),
    ("global bound", Exit, &[b"char x[sizeof \"abc\"];int main(){return sizeof(x)+38;}\n"]),
    ("local bound", Exit, &[b"int main(){char a[sizeof(\"abc\")];a[3]=42;return a[3];}\n"]),
    ("member bound", Exit, &[b"struct S{char a[sizeof \"ab\"];};int main(){struct S s={{\"*\"}};return s.a[0];}\n"]),
    ("bit field", Exit, &[b"struct S{unsigned int n:sizeof \"12345\";};int main(){struct S s={42};return s.n;}\n"]),
    ("designated", Exit, &[b"int a[5]={[sizeof \"ab\"]=42};int main(){return a[3];}\n"]),
    ("case label", Exit, &[b"int main(){switch(3){case sizeof \"xy\":return 42;default:return 1;}}\n"]),
    ("static local", Exit, &[b"int main(){static int k=sizeof \"xy\";return k+39;}\n"]),
    ("ordinary", Exit, &[b"int main(){return sizeof \"abc\"+38;}\n"]),
    ("ordinary subscript", Exit, &[b"int main(){return sizeof(\"xyz\"[1])+41;}\n"]),
    ("mixed literal", Exit, &[b"char *p=\"*\";int n=sizeof \"x\";int main(){return p[0]+n-2;}\n"]),
    ("cross module", Exit, &[b"char x[sizeof \"abc\"]={\"*\"};\n", b"extern char x[4];int main(){return x[0];}\n"]),
    ("past bound", Fault, &[b"int main(){char a[sizeof \"xy\"]={\"xy\"};return a[3];}\n"]),
    ("bare literal", CompileReject, &[b"int n=\"abc\";int main(){return 42;}\n"]),
    ("cast literal", CompileReject, &[b"int n=(int)\"abc\";int main(){return 42;}\n"]),
    ("unclosed", CompileReject, &[b"int n=sizeof (\"a\";int main(){return 42;}\n"]),
    ("extra close", CompileReject, &[b"int n=sizeof \"a\");int main(){return 42;}\n"]),
    ("bad escape", CompileReject, &[b"int n=sizeof \"\\q\";int main(){return 42;}\n"]),
    ("bad hex", CompileReject, &[b"int n=sizeof \"\\x\";int main(){return 42;}\n"]),
    ("wide", CompileReject, &[b"int n=sizeof L\"x\";int main(){return 42;}\n"]),
    ("prefixed", CompileReject, &[b"int n=sizeof u8\"x\";int main(){return 42;}\n"]),
    ("missing", CompileReject, &[b"int n=sizeof;int main(){return 42;}\n"]),
    ("empty group", CompileReject, &[b"int n=sizeof ();int main(){return 42;}\n"]),
    ("unterminated", PreprocessReject(9), &[b"int n=sizeof \"abc;int main(){return 42;}\n"]),
    ("duplicate case", CompileReject, &[b"int main(){switch(2){case sizeof \"x\":return 0;case 2:return 42;}}\n"]),
    ("link mismatch", LinkReject, &[b"char x[sizeof \"abc\"]={\"*\"};\n", b"extern char x[3];int main(){return x[0];}\n"]),
];

#[test]
fn tc174_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC174 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc174_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC174", "tc174-abi2", CASES, bundle, true);
}
