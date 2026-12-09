use super::*;
use crate::anka64::authority_persistence::{Verdict, ordinary_file::{Caller, WRITE,
    snapshots::{Actor, Action, Evidence, Scope}}};
use std::sync::atomic::{AtomicU64, Ordering};
struct Temp(std::path::PathBuf);
impl Temp {
    fn new() -> Self {
        static N: AtomicU64 = AtomicU64::new(1);
        Self(std::env::temp_dir().join(format!("anka-ft131-command-{}-{}", std::process::id(), N.fetch_add(1, Ordering::Relaxed))))
    }
}
impl Drop for Temp { fn drop(&mut self) { let _ = std::fs::remove_dir_all(&self.0); } }
fn profile() -> Profile {
    let mut p = Profile::parse(include_str!("../../../config/ordinary-file-snapshots.conf")).unwrap();
    p.versions = 32; p
}
fn seed(bytes: Option<&[u8]>) -> (Temp, Store) {
    let tmp = Temp::new();
    let mut store = Store::provision(&tmp.0, guest_files_demo::namespace(), profile()).unwrap();
    if let Some(bytes) = bytes {
        let actor = Actor { caller: Caller { owner: 99, incarnation: 1 }, executor: 99, execution: 1 };
        let mut lab = Lab;
        store.create_file("guest-note.txt", store.next_request().unwrap(), actor, &mut lab).unwrap();
        let h = store.open_file("guest-note.txt", READ | WRITE, actor, &mut lab).unwrap();
        for chunk in bytes.chunks(profile().window) {
            store.write(&h, actor, store.next_request().unwrap(), store.head_revision().unwrap(), chunk, &mut lab).unwrap();
        }
        store.close(&h, actor).unwrap();
    }
    (tmp, store)
}
struct ReadOnly { deny_after: Option<u64> }
impl Evidence for ReadOnly {
    fn authorize(&mut self, s: Scope<'_>) -> Verdict {
        if s.rights & !(READ | LOOKUP) != 0 || (s.action == Action::Read && self.deny_after.is_some_and(|n| s.offset >= n)) {
            Verdict::Invalid
        } else { Lab.authorize(s) }
    }
}
fn bind(store: Store, deny_after: Option<u64>) -> Binding {
    Binding::new(store, "guest-note.txt", READ | LOOKUP, Box::new(ReadOnly { deny_after })).unwrap()
}
#[test]
fn ft131_real_guest_tools_binary_eof_limits_and_revocation() {
    let exec = DeveloperExecutionAuthority::provision();
    let producer = guest_files_demo::producer(&exec).unwrap();
    let mut cat = application(&producer, &exec, "cat").unwrap();
    let mut wc = application(&producer, &exec, "wc").unwrap();
    // Actual guest preprocessing, compilation, linking, protected execution and
    // file syscalls. Host code seeds fixtures; it never implements either tool.
    for bytes in [vec![], b"a\r\n\0\xff\rxyz".to_vec(),
        (0..1025).map(|i| (i % 256) as u8).collect::<Vec<_>>()] {
        let (tmp, store) = seed(Some(&bytes));
        let report = cat.run_with_files(Some(&exec), bind(store, None)).unwrap();
        assert_eq!(report.child_result, ProcessResult::Exited(0), "cat: {report:?}");
        assert_eq!(report.byte_output, bytes);
        let store = Store::open_existing(&tmp.0, guest_files_demo::namespace(), profile()).unwrap();
        let report = wc.run_with_files(Some(&exec), bind(store, None)).unwrap();
        assert_eq!(report.child_result, ProcessResult::Exited(0), "wc: {report:?}");
        assert_eq!(report.byte_output, format!("{} {}\n", bytes.iter().filter(|&&b| b == 10).count(), bytes.len()).as_bytes());
    }
    // Revocation between chunks must stop reads. cat retains the disclosed
    // prefix; wc must not issue a successful partial-count report.
    for (app, expected) in [(&mut cat, vec![b'x'; 256]), (&mut wc, vec![])] {
        let (_tmp, store) = seed(Some(&vec![b'x'; 513]));
        let report = app.run_with_files(Some(&exec), bind(store, Some(256))).unwrap();
        assert_eq!(report.child_result, ProcessResult::Exited(3)); // read denied
        assert_eq!(report.byte_output, expected);
    }
    let (_tmp, store) = seed(None);
    let report = cat.run_with_files(Some(&exec), bind(store, None)).unwrap();
    assert_eq!(report.child_result, ProcessResult::Exited(1)); // open failed
    assert!(report.byte_output.is_empty());
    // Keep the existing runtime's atomic per-call / total output limit intact.
    let (_tmp, store) = seed(Some(&vec![b'x'; 65537]));
    let report = cat.run_with_files(Some(&exec), bind(store, None)).unwrap();
    assert_eq!(report.child_result, ProcessResult::Exited(4), "{report:?}");
    assert_eq!(report.byte_output, vec![b'x'; 65536]);
}
