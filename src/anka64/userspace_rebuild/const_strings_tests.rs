//! TC159. The Python diagnostic consumes these exact LF-terminated modules.
//! Only guest execution can establish the authority and fault outcomes.
use super::compiler_cases::{self, Case, Outcome::*};
use super::strings_tests::{CASE_HEADER, HEADER, LIBRARY};
use crate::anka64::source_bundle::{
    HeaderBinding, PreprocessingPolicy, SourceBundle, SourceBundleMember,
};

fn bundle(source: &[u8]) -> SourceBundle {
    let mut members = vec![SourceBundleMember::new("/main.c", source.to_vec()).unwrap()];
    let mut bindings = Vec::new();
    let mut bind = |requester: &str, delimiter, name: &str| {
        bindings.push(HeaderBinding {
            requester: requester.into(), delimiter, spelling: name.into(), target: name.into(),
        });
    };
    if source.starts_with(b"#include \"string.c\"") {
        members.push(SourceBundleMember::new("string.c", LIBRARY.to_vec()).unwrap());
        bind("/main.c", 34, "string.c");
    }
    if source.starts_with(b"#include <") {
        for (name, bytes) in [("string.h", HEADER), ("strings.h", CASE_HEADER)] {
            members.push(SourceBundleMember::new(name, bytes.to_vec()).unwrap());
            bind("/main.c", 60, name);
            bind(name, 60, "stddef.h");
        }
        members.push(SourceBundleMember::new("stddef.h",
            include_bytes!("../../../userspace/include/stddef.h").to_vec()).unwrap());
        bind("/main.c", 60, "stddef.h");
    }
    SourceBundle::authorized("/main.c", members, PreprocessingPolicy::from_environment().unwrap(),
        bindings, None).unwrap()
}

const CASES: &[Case] = &[
    ("gettext length and unsigned bounded scan", Exit, &[
        b"#include \"string.c\"\n",
        b"#include <string.h>\n#include <strings.h>\n#include <string.h>\nsize_t length(const char *msgctxt){size_t msgctxt_len=strlen(msgctxt)+1;return msgctxt_len;}int main(void){const char *s=\"AbC\";size_t n=-1;if(length(s)!=4||strnlen(s,n)!=3||strncmp(s,s,n)!=0||strncasecmp(s,\"abc\",n)!=0)return 1;if(strspn(s,\"Ab\")!=2||strcspn(s,\"C\")!=2)return 2;return 42;}\n",
    ]),
    ("forwarded hit miss and mutable neighbor preservation", Exit, &[
        b"#include \"string.c\"\n",
        b"#include <string.h>\nconst char *lookup(const char *p,size_t n){return memchr(p,98,n);}int main(void){char b[5]=\"abca\";const char *s=b;const char *p=lookup(s,2);if(lookup(s,0)!=NULL||lookup(s,1)!=NULL||p!=b+1)return 1;char *q=strchr(b,98);if(q==0)return 2;*q=42;if(b[0]!=97||b[2]!=99||*p!=42)return 3;if(strrchr(s,97)!=s+3||strstr(s,\"ca\")!=s+2||strpbrk(s,\"z\")!=NULL)return 4;return *p;}\n",
    ]),
    ("actual function type and single evaluation", Exit, &[
        b"#include \"string.c\"\n",
        b"#include <strings.h>\n#include <string.h>\nint main(void){char b[4]=\"abc\";char *p=b;const char *s=b;char *(*f)(const char *,int)=strchr;char *q=(strchr)(s,98);if(q!=f(s,98)||strcasestr(s,\"B\")!=q)return 1;if(strchr(p++,98)!=q||p!=b+1)return 2;*q=42;return b[1];}\n",
    ]),
    ("runtime byte count checks and one past", Exit, &[
        b"#include \"string.c\"\n",
        b"#include <string.h>\nvoid *copy(void *d,const void *s,size_t n){return memcpy(d,s,n);}int main(void){char d[5]=\"1234\";const char *s=\"xyz\";size_t n=strlen(s);if(copy(d+5,s,0)!=d+5||copy(d+1,s,n)!=d+1)return 1;if(d[0]!=49||d[4]!=0||memcmp(d+1,s,n)!=0)return 2;if(memccpy(d+2,s,122,n)!=d+5)return 3;if(memccpy(d,s,81,1)!=NULL)return 4;return 42;}\n",
    ]),
    ("Cranelift runtime prefix 0 through 8", Exit, &[
        b"#include \"string.c\"\n",
        b"#include <string.h>\nint main(void){char d[10]=\"!........!\";const char *s=\"ABCDEFGH\";size_t n=0;while(n<=8){if(memcpy(d+1,s,n)!=d+1)return 1;if(d[0]!=33||d[9]!=33)return 2;size_t i=0;while(i<8){if(i<n){if(d[1+i]!=s[i])return 3;}else{if(d[1+i]!=46)return 4;}i=i+1;}n=n+1;}return 42;}\n",
    ]),
    ("copy exceeds source remainder", Fault, &[
        b"#include \"string.c\"\n",
        b"#include <string.h>\nint main(void){char s[8]=\"abcdefgh\";char d[8];size_t n=sizeof(d);memcpy(d,s+1,n);return 1;}\n",
    ]),
    ("copy exceeds destination remainder", Fault, &[
        b"#include \"string.c\"\n",
        b"#include <string.h>\nint main(void){char s[8]=\"abcdefgh\";char d[8];size_t n=sizeof(s);memcpy(d+1,s,n);return 1;}\n",
    ]),
    ("Cranelift required mutable word argument", Exit, &[
        b"int replaceword(int *p,int v){int old=*p;*p=v;return old;}\n",
        b"int replaceword(int *p,int v);int viaword(int a,int b){int x=a;int old=replaceword(&x,b);return old^x;}int main(void){int x=17;int old=replaceword(&x,42);if(old!=17||x!=42)return 1;return viaword(32,10);}\n",
    ]),
    ("literal authority through real symbol", Fault, &[
        b"#include \"string.c\"\n",
        b"#include <string.h>\nint main(void){const char *s=\"abc\";char *p=(strchr)(s,98);*p=42;return 1;}\n",
    ]),
    ("stale returned alias", Fault, &[
        b"#include \"string.c\"\n",
        b"#include <string.h>\nvoid free(void *p);int main(void){char *p=strdup(\"abc\");const char *s=p;const char *q=strstr(s,\"bc\");free(p);return *q;}\n",
    ]),
    ("runtime copy refuses tagged source", Fault, &[
        b"#include \"string.c\"\n",
        b"#include <string.h>\nint main(void){char *p=\"abc\";char d[16];size_t n=sizeof(p);memcpy(d,&p,n);return 1;}\n",
    ]),
    ("unsigned count cannot wrap into transport", Fault, &[
        b"#include \"string.c\"\n",
        b"#include <string.h>\nint main(void){char d[2];size_t n=-1;memset_explicit(d,42,n);return 1;}\n",
    ]),
    ("const search result", CompileReject, &[
        b"#include <string.h>\nint main(void){const char *p=\"x\";char *q=strchr(p,120);return 0;}\n",
    ]),
    ("const destination", CompileReject, &[
        b"#include <string.h>\nint main(void){const char *p=\"x\";memmove(p,p,0);return 0;}\n",
    ]),
    ("nested qualifier mismatch", CompileReject, &[
        b"#include <string.h>\nint main(void){char s[2]=\"a\";const char *state=0;strtok_r(s,\",\",&state);return 0;}\n",
    ]),
    ("volatile source", CompileReject, &[
        b"#include <string.h>\nint main(void){volatile char *p=0;return strlen(p);}\n",
    ]),
    ("stale signed result", LinkReject, &[
        b"int strlen(const char *s){return 1;}\n",
        b"#include <string.h>\nint main(void){return strlen(\"x\");}\n",
    ]),
    ("stale mutable source", LinkReject, &[
        b"unsigned long strlen(char *s){return 1;}\n",
        b"#include <string.h>\nint main(void){return strlen(\"x\");}\n",
    ]),
    ("signed count on old caller", LinkReject, &[
        b"int strncmp(const char *a,const char *b,int n);int main(void){return strncmp(\"a\",\"b\",1);}\n",
        b"int strncmp(const char *a,const char *b,unsigned long n){return 42;}\n",
    ]),
];

#[test]
fn tc159_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC159 exact compiler fixed point, protected guest builds, link orders and execution"]
fn tc159_guest_fixed_point_and_both_compilers() {
    compiler_cases::run("TC159", "tc159-abi2", CASES, bundle);
}
