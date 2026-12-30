//! TC173. Shared with the native pair checks.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("local inferred", Exit, &[b"int main(){char s[]={\"*\"};return s[0]+s[1]+sizeof(s)-2;}\n"]),
    ("local empty", Exit, &[b"int main(){char s[]={\"\"};return s[0]+sizeof(s)+41;}\n"]),
    ("local exact", Exit, &[b"int main(){char s[2]={\"(*\"};return s[1];}\n"]),
    ("local padding", Exit, &[b"int main(){char s[9]={\"*\",};return s[0]+s[1]+s[8];}\n"]),
    ("local joined", Exit, &[b"int main(){char s[]={\"A\" \"\\0\" \"*\",};return sizeof(s)+s[1]+s[2]+s[3]-4;}\n"]),
    ("local qualified", Exit, &[b"int main(){const char s[]={\"*\"};return s[0];}\n"]),
    ("local signed", Exit, &[b"int main(){signed char s[]={ \"!\" \"*\" };return s[1];}\n"]),
    ("local unsigned", Exit, &[b"int main(){unsigned char s[]={\"\\377\"};return s[0]-213;}\n"]),
    ("local rows", Exit, &[b"int main(){char s[][3]={{\"!\"},{\"*\",}};return sizeof(s)+s[1][0]+s[1][2]-6;}\n"]),
    ("local designated", Exit, &[b"int main(){char s[2][3]={[1]={\"*\"}};return s[1][0]+s[0][0];}\n"]),
    ("local record", Exit, &[b"int main(){struct R{char s[4];int n;};struct R r={.s={\"*\"},.n=2};return r.s[0]+r.s[3]+r.n-2;}\n"]),
    ("local numeric", Exit, &[b"int main(){char s[]={40,2,0};return s[0]+s[1];}\n"]),
    ("local pointer list", Exit, &[b"int main(){char *s[]={\"!\",\"*\"};return s[1][0];}\n"]),
    ("global inferred", Exit, &[b"char s[]={\"*\"};int main(){return s[0]+s[1]+sizeof(s)-2;}\n"]),
    ("global empty", Exit, &[b"char s[]={\"\"};int main(){return s[0]+sizeof(s)+41;}\n"]),
    ("global exact", Exit, &[b"char s[2]={\"(*\"};int main(){return s[1];}\n"]),
    ("global padding", Exit, &[b"char s[9]={\"*\",};int main(){return s[0]+s[1]+s[8];}\n"]),
    ("global joined", Exit, &[b"char s[]={\"A\" \"\\0\" \"*\",};int main(){return sizeof(s)+s[1]+s[2]+s[3]-4;}\n"]),
    ("global qualified", Exit, &[b"const char s[]={\"*\"};int main(){return s[0];}\n"]),
    ("global signed", Exit, &[b"signed char s[]={ \"!\" \"*\" };int main(){return s[1];}\n"]),
    ("global unsigned", Exit, &[b"unsigned char s[]={\"\\377\"};int main(){return s[0]-213;}\n"]),
    ("global rows", Exit, &[b"char s[][3]={{\"!\"},{\"*\",}};int main(){return sizeof(s)+s[1][0]+s[1][2]-6;}\n"]),
    ("global designated", Exit, &[b"char s[2][3]={[1]={\"*\"}};int main(){return s[1][0]+s[0][0];}\n"]),
    ("global record", Exit, &[b"struct R{char s[4];int n;};struct R r={.s={\"*\"},.n=2};int main(){return r.s[0]+r.s[3]+r.n-2;}\n"]),
    ("global numeric", Exit, &[b"char s[]={40,2,0};int main(){return s[0]+s[1];}\n"]),
    ("global pointer list", Exit, &[b"char *s[]={\"!\",\"*\"};int main(){return s[1][0];}\n"]),
    ("gnu message", Exit, &[b"static const char msg[]={\"Success\" \"\\0\" \"No match\" \"\\0\" \"*\"};int main(){return msg[7]+msg[16]+msg[17]+msg[18];}\n"]),
    ("static local", Exit, &[b"int main(){static char s[]={\"!\"};s[0]=42;return s[0];}\n"]),
    ("multiple", Exit, &[b"int main(){char a[]={\"(\"},b[]={\"!\"};return a[0]+sizeof(b);}\n"]),
    ("literal subscript", Exit, &[b"int main(){char s[]={\"*\"[0],0};return s[0];}\n"]),
    ("plain", Exit, &[b"int main(){char s[]=\"*\";return s[0];}\n"]),
    ("cross module", Exit, &[b"char s[]={\"*\"};\n", b"extern char s[2];int main(){return s[0]+s[1];}\n"]),
    ("local past", Fault, &[b"int main(){char s[1]={\"*\"};return s[1];}\n"]),
    ("global past", Fault, &[b"char s[1]={\"*\"};int main(){return s[1];}\n"]),
    ("local short", CompileReject, &[b"int main(){char s[1]={\"xx\"};return 42;}\n"]),
    ("global short", CompileReject, &[b"char s[1]={\"xx\"};int main(){return 42;}\n"]),
    ("local extra", CompileReject, &[b"int main(){char s[]={\"x\",\"y\"};return 42;}\n"]),
    ("global extra", CompileReject, &[b"char s[]={\"x\",\"y\"};int main(){return 42;}\n"]),
    ("local scalar tail", CompileReject, &[b"int main(){char s[5]={\"x\",0};return 42;}\n"]),
    ("global scalar tail", CompileReject, &[b"char s[5]={\"x\",0};int main(){return 42;}\n"]),
    ("local wrong type", CompileReject, &[b"int main(){int s[3]={\"ab\"};return 42;}\n"]),
    ("global wrong type", CompileReject, &[b"int s[3]={\"ab\"};int main(){return 42;}\n"]),
    ("local missing close", CompileReject, &[b"int main(){char s[]={\"ab\";return 42;}\n"]),
    ("global missing close", CompileReject, &[b"char s[]={\"ab\";int main(){return 42;}\n"]),
    ("const write", CompileReject, &[b"int main(){const char s[]={\"!\"};s[0]=42;return 42;}\n"]),
    ("link bound", LinkReject, &[b"char s[]={\"*\"};\n", b"extern char s[3];int main(){return s[0];}\n"]),
];

#[test]
fn tc173_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC173 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc173_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC173", "tc173-abi2", CASES, bundle, true);
}
