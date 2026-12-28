//! TC163. Native diagnostics use these same ordered, LF-terminated inputs.
use super::compiler_cases::{self, Case, Outcome::*};
use crate::anka64::source_bundle::{
    HeaderBinding, PreprocessingPolicy, SourceBundle, SourceBundleMember,
};

const HEADERS: &[(&str, &[u8])] = &[
    ("stddef.h", include_bytes!("../../../userspace/include/stddef.h")),
    ("errno.h", include_bytes!("../../../userspace/include/errno.h")),
    ("limits.h", include_bytes!("../../../userspace/include/limits.h")),
    ("anka/locale_types.h", include_bytes!("../../../userspace/include/anka/locale_types.h")),
    ("ctype.h", include_bytes!("../../../userspace/include/ctype.h")),
    ("locale.h", include_bytes!("../../../userspace/include/locale.h")),
    ("wctype.h", include_bytes!("../../../userspace/include/wctype.h")),
    ("wchar.h", include_bytes!("../../../userspace/include/wchar.h")),
    ("langinfo.h", include_bytes!("../../../userspace/include/langinfo.h")),
    ("uchar.h", include_bytes!("../../../userspace/include/uchar.h")),
    ("string.h", include_bytes!("../../../userspace/include/string.h")),
    ("anka/gnulib-string.h", include_bytes!("../../../userspace/include/anka/gnulib-string.h")),
    ("stdint.h", include_bytes!("../../../userspace/include/stdint.h")),
];

pub(super) fn bundle(source: &[u8]) -> SourceBundle {
    let mut members = vec![SourceBundleMember::new("/main.c", source.to_vec()).unwrap()];
    let mut bindings = Vec::new();
    for &(name, data) in HEADERS {
        members.push(SourceBundleMember::new(name, data.to_vec()).unwrap());
    }
    for (requester, data) in std::iter::once(("/main.c", source)).chain(HEADERS.iter().copied()) {
        for line in std::str::from_utf8(data).unwrap().lines() {
            if let Some(name) = line.trim().strip_prefix("#include <").and_then(|s| s.strip_suffix('>')) {
                assert!(HEADERS.iter().any(|(header, _)| *header == name));
                let edge = HeaderBinding {
                    requester: requester.into(), delimiter: 60,
                    spelling: name.into(), target: name.into(),
                };
                if !bindings.contains(&edge) { bindings.push(edge); }
            }
        }
    }
    SourceBundle::authorized("/main.c", members, PreprocessingPolicy::from_environment().unwrap(),
        bindings, None).unwrap()
}

const CASES: &[Case] = &[
    ("null automatic and static", Exit, &[
        b"#include <uchar.h>\nc32_type_test_t empty=(c32_type_test_t)0;int main(void){c32_type_test_t f=(c32_type_test_t)0;if(empty!=0||f!=0){return 1;}return 42;}\n",
    ]),
    ("record and array callback transport", Exit, &[
        b"#include <uchar.h>\nint inc(int x){return x+1;}struct Pair{int a;c32_type_test_t fn;int b;};struct Box{int prefix;struct Pair item;};int main(void){struct Box x;struct Box y;x.item.a=7;x.item.b=8;x.item.fn=inc;y.prefix=9;y.item=x.item;c32_type_test_t a[2];a[1]=y.item.fn;if(y.item.a!=7||y.item.b!=8||y.prefix!=9)return 1;return c32_apply_type_test(41,a[1]);}\n",
        include_bytes!("../../../userspace/lib/c32_apply.c"),
    ]),
    ("null is not callable", Fault, &[
        b"#include <uchar.h>\nint main(void){return c32_apply_type_test(1,(c32_type_test_t)0);}\n",
        include_bytes!("../../../userspace/lib/c32_apply.c"),
    ]),
    ("stale name view", Fault, &[
        b"int __anka_c32_name(const char *name);void *malloc(int n);void free(void *p);int main(){char *s=malloc(8);s[0]=0;free(s);return __anka_c32_name(s);}\n",
        include_bytes!("../../../userspace/lib/c32_name.c"),
    ]),
    ("code cell is not text", Fault, &[
        b"#include <uchar.h>\nint __anka_c32_name(const char *name);struct Holder{c32_type_test_t fn;};int inc(int x){return x+1;}int main(){struct Holder h;h.fn=inc;void *p=&h;const char *q=p;return __anka_c32_name(q);}\n",
        include_bytes!("../../../userspace/lib/c32_name.c"),
    ]),
    ("name lacks terminator", Fault, &[
        b"int __anka_c32_name(const char *name);int main(){char s[5]={97,108,112,104,97};return __anka_c32_name(s);}\n",
        include_bytes!("../../../userspace/lib/c32_name.c"),
    ]),
    ("callback argument once", Exit, &[
        b"#include <uchar.h>\nint count;int inc(int n){return n+1;}c32_type_test_t choose(void){count=count+1;return inc;}int main(void){int v=c32_apply_type_test(41,choose());if(count!=1)return 1;return v;}\n",
        include_bytes!("../../../userspace/lib/c32_apply.c"),
    ]),
    ("integer", CompileReject, &[
        b"#include <uchar.h>\nint bad(int x,int y){return x+y;}c32_type_test_t convert(void *p){return (c32_type_test_t)1;}int main(){return 42;}\n",
    ]),
    ("computed zero", CompileReject, &[
        b"#include <uchar.h>\nint bad(int x,int y){return x+y;}c32_type_test_t convert(void *p){return (c32_type_test_t)(1>2);}int main(){return 42;}\n",
    ]),
    ("bool false", CompileReject, &[
        b"#include <uchar.h>\nint bad(int x,int y){return x+y;}c32_type_test_t convert(void *p){return (c32_type_test_t)false;}int main(){return 42;}\n",
    ]),
    ("object pointer", CompileReject, &[
        b"#include <uchar.h>\nint bad(int x,int y){return x+y;}c32_type_test_t convert(void *p){return (c32_type_test_t)p;}int main(){return 42;}\n",
    ]),
    ("retyped code", CompileReject, &[
        b"#include <uchar.h>\nint bad(int x,int y){return x+y;}c32_type_test_t convert(void *p){return (c32_type_test_t)bad;}int main(){return 42;}\n",
    ]),
    ("static computed zero", CompileReject, &[
        b"#include <uchar.h>\nc32_type_test_t bad=(c32_type_test_t)(2-2);int main(){return 42;}\n",
    ]),
    ("incompatible signature", CompileReject, &[
        b"#include <uchar.h>\nint wrong(int a,int b){return a+b;}int main(void){return c32_apply_type_test(1,wrong);}\n",
    ]),
    ("no provider", LinkReject, &[
        b"#include <uchar.h>\nint main(void){return c32isalpha(65);}\n",
    ]),
    ("incompatible predicate provider", LinkReject, &[
        b"#include <uchar.h>\nint main(void){return c32isalpha(65);}\n",
        b"int c32isalpha(unsigned int x){return 1;}\n",
    ]),
    ("gnulib string extension", Exit, &[
        b"#include <anka/gnulib-string.h>\nint main(void){char s[6]={97,108,112,104,97,0};if(!streq(s,\"alpha\"))return 1;if(streq(s,\"Alpha\")||streq(s,\"alph\")||streq(s,\"alphax\"))return 2;return 42;}\n",
        include_bytes!("../../../userspace/lib/string.c"),
    ]),
    ("active state member", Exit, &[
        b"#include <uchar.h>\nstruct State{int prefix;mbstate_t cur_state;};int initial(struct State *pstr){return mbsinit(&pstr->cur_state);}int main(void){struct State s={0};s.prefix=4;if(!initial(&s))return 1;s.cur_state.profile[3]=1;if(initial(&s)||s.prefix!=4)return 2;return 42;}\n",
        include_bytes!("../../../userspace/lib/multibyte.c"),
        include_bytes!("../../../userspace/lib/locale.c"),
        include_bytes!("../../../userspace/lib/errno.c"),
    ]),
    ("all classifiers and live locale", Exit, &[
        include_bytes!("../../../userspace/bin/c32_probe.c"),
        include_bytes!("../../../userspace/lib/c32_lookup.c"),
        include_bytes!("../../../userspace/lib/c32_name.c"),
        include_bytes!("../../../userspace/lib/c32_apply.c"),
        include_bytes!("../../../userspace/lib/c32_class.c"),
        include_bytes!("../../../userspace/lib/errno.c"),
        include_bytes!("../../../userspace/lib/ctype.c"),
        include_bytes!("../../../userspace/lib/locale.c"),
        include_bytes!("../../../userspace/lib/wctype.c"),
        include_bytes!("../../../userspace/lib/multibyte.c"),
        include_bytes!("../../../userspace/lib/unicode/alnum.c"),
        include_bytes!("../../../userspace/lib/unicode/alpha.c"),
        include_bytes!("../../../userspace/lib/unicode/blank.c"),
        include_bytes!("../../../userspace/lib/unicode/cntrl.c"),
        include_bytes!("../../../userspace/lib/unicode/digit.c"),
        include_bytes!("../../../userspace/lib/unicode/graph.c"),
        include_bytes!("../../../userspace/lib/unicode/lower.c"),
        include_bytes!("../../../userspace/lib/unicode/print.c"),
        include_bytes!("../../../userspace/lib/unicode/punct.c"),
        include_bytes!("../../../userspace/lib/unicode/space.c"),
        include_bytes!("../../../userspace/lib/unicode/tolower.c"),
        include_bytes!("../../../userspace/lib/unicode/toupper.c"),
        include_bytes!("../../../userspace/lib/unicode/upper.c"),
        include_bytes!("../../../userspace/lib/unicode/width.c"),
        include_bytes!("../../../userspace/lib/unicode/width2.c"),
        include_bytes!("../../../userspace/lib/unicode/xdigit.c"),
    ]),
];

#[test]
fn tc163_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

// The ordinary preflight exercises each input in isolation. Also model the
// simultaneous obligations for the single largest link before paying for
// bootstrap. All byte counts below are regression witnesses, never policy.
fn check_batch() {
    check_publication_batch(CASES);
}

// Both suites link the TC142 wide-character implementation and its tables.
// Use the actual bundle count for the selected suite.
pub(super) fn check_publication_batch(cases: &[Case]) {
    use crate::anka64::os::compiler_retry::service::storage_checks;
    const MIB: u64 = 1 << 20;
    let sources = cases.iter().max_by_key(|case| case.2.len()).unwrap().2;
    let inputs: Vec<_> = sources.iter().map(|s| bundle(s)).collect();
    // 20261227-120334-fQH1bs. Boot was 70 MiB and the custodian retained
    // 401461248 bytes after 17 modules. The realm charges its own boot.
    let pending = u64::try_from(inputs.len()).unwrap().checked_sub(17).unwrap();
    let retained = (401_461_248u64 - 70 * MIB)
        .checked_add(pending.checked_mul(16 * MIB).unwrap()).unwrap();
    // 1,039,728 AOM bytes across 26 modules at 32x staging, plus the linker,
    // descriptors and image. Model one live link at a time. Execution covers
    // the 96 MiB machine, 32x a 2 MiB image and trace/report headroom.
    storage_checks::preflight_publication_batch(&inputs, retained, 64 * MIB, 176 * MIB)
        .expect("C32 batch preflight failed before bootstrap. Check the selected service and storage profiles");
}

#[test]
#[ignore = "TC163 selected multi-module service profile, no guest execution"]
fn tc163_batch_storage_preflight() {
    check_batch();
}

#[test]
#[ignore = "TC163 exact fixed point, actual C32 providers and both protected guest compilers"]
fn tc163_guest_fixed_point_and_both_compilers() {
    check_batch();
    compiler_cases::run_cases("TC163", "tc163-abi2", CASES, bundle, true);
}
