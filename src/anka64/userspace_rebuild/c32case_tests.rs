//! TC164. Keep one inventory for the native adapters and the hosted guest.
//! The large case uses the actual wide-character tables with one provider.
use super::c32_tests::{bundle, check_publication_batch};
use super::compiler_cases::{self, Case, Outcome::*};

const CASES: &[Case] = &[
    ("missing upper", LinkReject, &[
        b"#include <uchar.h>\nint main(void){return c32toupper(97);}\n",
    ]),
    ("missing lower", LinkReject, &[
        b"#include <uchar.h>\nint main(void){return c32tolower(65);}\n",
    ]),
    ("wrong signedness", LinkReject, &[
        b"#include <uchar.h>\nint main(void){return c32toupper(97);}\n",
        b"int c32toupper(unsigned int wc){return 65;}\n",
    ]),
    ("wrong result", LinkReject, &[
        b"#include <uchar.h>\nint main(void){return c32tolower(65);}\n",
        b"unsigned int c32tolower(int wc){return 97;}\n",
    ]),
    ("duplicate upper", LinkReject, &[
        b"#include <uchar.h>\nint main(void){return c32toupper(97);}\n",
        b"int c32toupper(int wc){return wc;}\n",
        b"int c32toupper(int wc){return 65;}\n",
    ]),
    ("incompatible callback", CompileReject, &[
        b"#include <uchar.h>\nint bad(int a,int b){return a+b;}int main(void){c32_type_test_t f=bad;return f(65);}\n",
    ]),
    ("forged conversion", CompileReject, &[
        b"#include <uchar.h>\nc32_type_test_t forge(void){return (c32_type_test_t)1;}int main(void){return 42;}\n",
    ]),
    ("null conversion", Fault, &[
        b"#include <uchar.h>\nint apply(c32_type_test_t f){return f(65);}int main(void){return apply((c32_type_test_t)0);}\n",
    ]),
    ("live case mappings", Exit, &[
        include_bytes!("../../../userspace/bin/c32case_probe.c"),
        include_bytes!("../../../userspace/lib/c32_case.c"),
        include_bytes!("../../../userspace/lib/errno.c"),
        include_bytes!("../../../userspace/lib/ctype.c"),
        include_bytes!("../../../userspace/lib/locale.c"),
        include_bytes!("../../../userspace/lib/wctype.c"),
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
fn tc164_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC164 selected compiler storage and service profiles"]
fn tc164_batch_storage_preflight() {
    check_publication_batch(CASES);
}

#[test]
#[ignore = "TC164 exact compiler fixed point and both protected guest compilers"]
fn tc164_guest_fixed_point_and_both_compilers() {
    check_publication_batch(CASES);
    compiler_cases::run_cases("TC164", "tc164-abi2", CASES, bundle, true);
}
