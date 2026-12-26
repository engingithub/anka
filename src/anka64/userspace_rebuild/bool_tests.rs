//! TC158. Native diagnostics consume the same complete LF-terminated sources.
use super::compiler_cases::{self, Case, Outcome::*};
use crate::anka64::source_bundle::{HeaderBinding, PreprocessingPolicy, SourceBundle, SourceBundleMember};

fn bundle(source: &[u8]) -> SourceBundle {
    let mut members = vec![SourceBundleMember::new("/main.c", source.to_vec()).unwrap()];
    let mut bindings = Vec::new();
    if source.starts_with(b"#include <stdbool.h>") {
        let header = include_bytes!("../../../userspace/include/stdbool.h");
        members.push(SourceBundleMember::new("stdbool.h", header.to_vec()).unwrap());
        bindings.push(HeaderBinding {
            requester: "/main.c".into(), delimiter: 60,
            spelling: "stdbool.h".into(), target: "stdbool.h".into(),
        });
    }
    SourceBundle::authorized("/main.c", members, PreprocessingPolicy::from_environment().unwrap(),
        bindings, None).unwrap()
}

const CASES: &[Case] = &[
    ("C23 header and conditional inclusion", Exit, &[
        b"#include <stdbool.h>\n#include <stdbool.h>\n#define JOIN(a,b) a##b\n#if !true || false || !JOIN(tr,ue) || defined(true) || defined(false) || defined(bool) || __bool_true_false_are_defined != 1\n#error boolean header\n#endif\nint main(void){bool b=true;return 41+b;}\n",
    ]),
    ("dynarray predicate", Exit, &[
        b"typedef unsigned long size_t;struct dynarray_header{size_t used;size_t allocated;void *array;};static inline size_t __dynarray_error_marker(void){return -1;}static inline bool __dynarray_error(struct dynarray_header *list){return list->allocated==__dynarray_error_marker();}int main(void){struct dynarray_header h={0,0,0};if(__dynarray_error(&h))return 1;h.allocated=__dynarray_error_marker();return 41+__dynarray_error(&h);}\n",
    ]),
    ("constant expressions and promotions", Exit, &[
        b"static const bool flag=256;static int width=sizeof(true);int main(void){bool a[true+1]={true,false};if(sizeof(bool)!=1||sizeof(false)!=1||width!=1||sizeof(+true)!=sizeof(int))return 1;switch(a[0]){case false:return 2;case true:return 40+flag+a[0]+a[1];}return 3;}\n",
    ]),
    ("canonical storage and bit fields", Exit, &[
        b"struct S{bool x:1;_Bool y:1;};int main(void){struct S s={true,false};volatile bool b=256;s.y=256;s.x=false;if(s.x||!s.y||!b)return 1;b=0;if(b)return 2;return 41+(bool)(1UL<<63);}\n",
    ]),
    ("short circuit and identifiers", Exit, &[
        b"int main(void){int true2=41;bool falsehood=true;int x=0;if(false && ++x)return 1;if(true || ++x)return true2+falsehood+x;return 2;}\n",
    ]),
    ("mixed spelling direct and indirect", Exit, &[
        b"_Bool flip(_Bool b){return !b;}\n",
        b"bool flip(bool);typedef bool (*F)(bool);int main(void){F p=flip;if(!flip(false)||p(true))return 1;return 41+p(false);}\n",
    ]),
    ("pointer truth and typed null", Exit, &[
        b"bool truth(int *p){return p;}int main(void){int x=42;int *p=false;bool b=p;if(b||p!=false||false!=p)return 1;p=&x;b=p;if(!b||!truth(p+1)||truth(false))return 2;bool (*f)(int *)=truth;if(!(bool)f||!f(p))return 3;f=false;if((bool)f)return 4;return *p;}\n",
    ]),
    ("tagged pair before Boolean lanes and spill", Exit, &[
        b"int f(int a,int b,int c,int d,int *p,bool e,bool g,bool h){return a+b+c+d+*p+e+g+h;}int main(void){int x=30;return f(1,2,3,4,&x,true,false,256);}\n",
    ]),
    ("promoted variadic tail", Exit, &[
        b"int readflag(bool b,...){void *ap;__anka_va_start(ap,b);int x=__anka_va_arg(ap,int);int y=__anka_va_arg(ap,int);__anka_va_end(ap);return 40+b+x+y;}int main(void){return readflag(256,true,false);}\n",
    ]),
    ("noncanonical byte", Fault, &[
        b"int main(void){bool b=true;void *v=&b;unsigned char *p=v;*p=2;return b;}\n",
    ]),
    ("null callback", Fault, &[
        b"int main(void){bool (*f)(bool)=false;return f(true);}\n",
    ]),
    ("TC127 folded comparison in pointer assignment", CompileReject, &[
        b"int main(){int *p=0;p=1>2;return 0;}\n",
    ]),
    ("nonconstant zero", CompileReject, &[
        b"int main(void){bool b=false;int *p=b;return 42;}\n",
    ]),
    ("literal address", CompileReject, &[
        b"int main(void){bool *p=&true;return 42;}\n",
    ]),
    ("unpromoted va_arg", CompileReject, &[
        b"int f(int n,...){void *ap;__anka_va_start(ap,n);return __anka_va_arg(ap,bool);}int main(void){return f(1,true);}\n",
    ]),
    ("incompatible return", LinkReject, &[
        b"int f(bool x){return x;}\n",
        b"bool f(bool);int main(void){return 41+f(true);}\n",
    ]),
    ("incompatible fixed argument", LinkReject, &[
        b"bool f(unsigned char x){return x;}\n",
        b"bool f(bool);int main(void){return 41+f(true);}\n",
    ]),
];

#[test]
fn tc158_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC158 exact compiler fixed point, protected producers and guest linker"]
fn tc158_guest_fixed_point_and_both_compilers() {
    compiler_cases::run("TC158", "tc158-abi2", CASES, bundle);
}
