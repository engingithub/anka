//! TC184 linked MO resources. Each case runs with fresh application state.
use super::compiler_cases::{self, Case, Outcome::*};
use crate::anka64::source_bundle::{
    HeaderBinding, PreprocessingPolicy, SourceBundle, SourceBundleMember,
};

const HEADERS: &[(&str, &[u8])] = &[
    ("libintl.h", include_bytes!("../../../userspace/include/libintl.h")),
    ("anka/messages.h", include_bytes!("../../../userspace/include/anka/messages.h")),
    ("locale.h", include_bytes!("../../../userspace/include/locale.h")),
    ("anka/locale_types.h", include_bytes!("../../../userspace/include/anka/locale_types.h")),
    ("langinfo.h", include_bytes!("../../../userspace/include/langinfo.h")),
    ("errno.h", include_bytes!("../../../userspace/include/errno.h")),
    ("stddef.h", include_bytes!("../../../userspace/include/stddef.h")),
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

const RUNTIME: &[u8] = include_bytes!("../../../userspace/lib/gettext.c");
const CATALOGS: &[u8] = include_bytes!("../../../scripts/fixtures/gettext/catalogs.c");
const LOCALE: &[u8] = include_bytes!("../../../userspace/lib/locale.c");
const ERRNO: &[u8] = include_bytes!("../../../userspace/lib/errno.c");
const APP: &[u8] = include_bytes!("../../../scripts/fixtures/gettext/consumer.c");

const CASES: &[Case] = &[
    ("translations", Exit, &[APP, RUNTIME, CATALOGS, LOCALE, ERRNO]),
    ("locale selection", Exit, &[
        include_bytes!("../../../scripts/fixtures/gettext/selection.c"),
        RUNTIME, CATALOGS, LOCALE, ERRNO,
    ]),
    ("read-only translation", Fault, &[
        include_bytes!("../../../scripts/fixtures/gettext/readonly.c"),
        RUNTIME, CATALOGS, LOCALE, ERRNO,
    ]),
    ("unterminated plural", Fault, &[
        include_bytes!("../../../scripts/fixtures/gettext/unterminated.c"),
        RUNTIME, CATALOGS, ERRNO,
    ]),
    ("expired original", Fault, &[
        include_bytes!("../../../scripts/fixtures/gettext/expired.c"),
        RUNTIME, CATALOGS, ERRNO,
    ]),
    ("missing catalog module", LinkReject, &[APP, RUNTIME, LOCALE, ERRNO]),
    ("missing provider", LinkReject, &[APP, CATALOGS, LOCALE, ERRNO]),
];

#[test]
fn tc184_storage_preflight() {
    compiler_cases::preflight(CASES, bundle);
}

#[test]
#[ignore = "TC184 exact CC2 fixed point, protected rebuild and both compiler paths"]
fn tc184_guest_fixed_point_and_both_compilers() {
    compiler_cases::run_cases("TC184", "tc184-abi2", CASES, bundle, true);
}
