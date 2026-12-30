//! TC177. Only finite entry paths are executed. Native checks also inspect
//! unconditional back edges in uncalled and standalone nonterminating loops.
use super::c32_tests::bundle;
use super::compiler_cases::{self, Case, Outcome::*};

#[rustfmt::skip]
const CASES: &[Case] = &[
    ("minimal", Exit, &[b"int main(){for(;;){return 42;}}\n"]),
    ("single", Exit, &[b"int main(){for(;;)return 42;}\n"]),
    ("conditional return", Exit, &[b"int main(){int x=0;for(;;){x++;if(x==4)return x+38;}}\n"]),
    ("initializer", Exit, &[b"int main(){int x;for(x=40;;){if(x==42)return x;x++;}}\n"]),
    ("step", Exit, &[b"int main(){for(int i=38;;i++){if(i==42)return i;}}\n"]),
    ("continue", Exit, &[b"int main(){for(int i=0;;i++){if(i<3)continue;return i+39;}}\n"]),
    ("switch break", Exit, &[b"int main(){int x=0;for(;;){switch(x){case 0:x=42;break;default:return x;}}}\n"]),
    ("switch continue", Exit, &[b"int main(){for(int i=0;;i++){switch(i){case 0:continue;default:break;}return i+41;}}\n"]),
    ("inner while", Exit, &[b"int main(){int i=0;for(;;){while(1){i++;break;}if(i==2)return i+40;}}\n"]),
    ("inner do", Exit, &[b"int main(){for(;;){do{break;}while(1);return 42;}}\n"]),
    ("inner for", Exit, &[b"int main(){for(;;){for(;;)break;return 42;}}\n"]),
    ("inner explicit test", Exit, &[b"int main(){for(;;){for(int i=0;i<2;i++){if(i==1)break;}return 42;}}\n"]),
    ("branch left", Exit, &[b"int f(int x){if(x)for(;;)return 42;else return 43;}int main(){return f(1);}\n"]),
    ("branch right", Exit, &[b"int f(int x){if(x)return 43;else for(;;)return 42;}int main(){return f(0);}\n"]),
    ("both branches", Exit, &[b"int main(){if(1)for(;;)return 42;else for(;;)return 2;}\n"]),
    ("compound", Exit, &[b"int main(){{{for(;;){return 42;}}}}\n"]),
    ("ordinary label", Exit, &[b"int main(){start:for(;;){return 42;}}\n"]),
    ("named fallback", Exit, &[b"int main(){goto done;for(;;)return 0;done:return 42;}\n"]),
    ("break fallback", Exit, &[b"int main(){int n=41;for(;;){n++;break;}return n;}\n"]),
    ("unused endless", Exit, &[b"int spin(){for(;;){}}int main(){return 42;}\n"]),
    ("unused continue", Exit, &[b"int spin(){for(;;)continue;}int main(){return 42;}\n"]),
    ("void fallback", Exit, &[b"void f(){for(;;)break;}int main(){f();return 42;}\n"]),
    ("return after switch", Exit, &[b"int main(){switch(1){case 1:for(;;)return 42;default:break;}return 0;}\n"]),
    ("scope activation", Exit, &[b"int main(){for(int i=0;;i++){int x=i+40;int *p=&x;if(i<2)continue;return *p;}}\n"]),
    ("callback traversal", Exit, &[b"struct N{int x;struct N *up;};int visit(struct N *n){return n->x;}int walk(struct N *root,int fn(struct N *)){struct N *node;for(node=root;;){do{int r=fn(node);if(r)return r;if(!node->up)return 1;node=node->up;}while(node->up);}}int main(){struct N a={42,0};struct N b={0,&a};return walk(&b,visit);}\n"]),
    ("cross module", Exit, &[b"int f(int x){for(;;){if(x>=42)return x;x++;}}\n", b"int f(int x);int main(){return f(40);}\n"]),
    ("abort arm", Exit, &[b"int main(){if(0)abort();else for(;;)return 42;}\n"]),
    ("abort inside", Abort, &[b"int main(){for(;;)abort();}\n"]),
    ("fault inside", Fault, &[b"int main(){int *p=0;for(;;){return *p;}}\n"]),
    ("retired local", Fault, &[b"int main(){int *p=0;for(int i=0;;i++){int x=42;if(i)return *p;p=&x;continue;}}\n"]),
    ("empty", CompileReject, &[b"int main(){}\n"]),
    ("own break", CompileReject, &[b"int main(){for(;;)break;}\n"]),
    ("conditional break", CompileReject, &[b"int main(){int i=1;for(;;){if(i)break;return 42;}}\n"]),
    ("nested block break", CompileReject, &[b"int main(){for(;;){{break;}}}\n"]),
    ("unreachable break", CompileReject, &[b"int main(){for(;;){return 42;break;}}\n"]),
    ("outer break", CompileReject, &[b"int main(){for(;;){for(;;)break;break;}}\n"]),
    ("after switch", CompileReject, &[b"int main(){for(;;){switch(1){case 1:break;}break;}}\n"]),
    ("explicit false", CompileReject, &[b"int main(){for(;0;)return 42;}\n"]),
    ("explicit true", CompileReject, &[b"int main(){for(;1;)return 42;}\n"]),
    ("runtime condition", CompileReject, &[b"int main(){int i=1;for(;i;)return 42;}\n"]),
    ("while unchanged", CompileReject, &[b"int main(){while(1)return 42;}\n"]),
    ("do unchanged", CompileReject, &[b"int main(){do{return 42;}while(0);}\n"]),
    ("bypass if", CompileReject, &[b"int main(){if(0)for(;;)return 42;}\n"]),
    ("open arm", CompileReject, &[b"int main(){if(1)for(;;)return 42;else {}}\n"]),
    ("switch bypass", CompileReject, &[b"int main(){switch(0){case 1:for(;;)return 42;}}\n"]),
    ("goto escape", CompileReject, &[b"int main(){for(;;){goto out;}out:;}\n"]),
    ("goto bypass", CompileReject, &[b"int main(){goto end;for(;;)return 42;end:;}\n"]),
    ("goto mixed", CompileReject, &[b"int main(){goto end;if(1)return 42;else for(;;)return 42;end:;}\n"]),
    ("missing label", CompileReject, &[b"int main(){for(;;)goto absent;}\n"]),
    ("bad return", CompileReject, &[b"int main(){for(;;)return;}\n"]),
    ("bad dead code", CompileReject, &[b"int main(){for(;;)return 42;break;}\n"]),
];

#[test]
fn tc177_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC177 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc177_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC177", "tc177-abi2", CASES, bundle, true);
}
