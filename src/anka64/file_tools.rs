//! FT131 protected guest cat/wc. Host code selects a read-only GF130 binding;
//! all reads, counting, formatting and output happen in the compiled guest.
use super::{authority_persistence::ordinary_file::{READ, LOOKUP, snapshots::{Profile, Store}},
    compiler_adapter::RebuildPublicationAuthority, dev_runner::DeveloperExecutionAuthority,
    cc2_fixed_point::Cc2FixedPointWitness, guest_files_demo::{self, Lab},
    source_bundle::{SourceBundle, SourceBundleMember},
    userspace_rebuild::{rebuild_protected_application, RebuiltApplication},
    os::{ProcessResult, guest_files::Binding}};
use std::{io::{Read, Write}, path::Path};

pub(crate) fn application(p: &Cc2FixedPointWitness, exec: &DeveloperExecutionAuthority,
    mode: &str) -> Result<RebuiltApplication, String> {
    let source = match mode {
        "cat" => include_bytes!("../../userspace/bin/cat.c").as_slice(),
        "wc" => include_bytes!("../../userspace/bin/wc.c").as_slice(),
        _ => return Err("expected cat or wc".into()),
    };
    let members = [
        ("/bin/tool.c", source),
        ("/include/anka/file_tools.h", include_bytes!("../../userspace/include/anka/file_tools.h").as_slice()),
        ("/include/anka/file.h", include_bytes!("../../userspace/include/anka/file.h").as_slice()),
        ("/include/stdlib.h", include_bytes!("../../userspace/include/stdlib.h").as_slice()),
    ].into_iter().map(|(name, bytes)| SourceBundleMember::new(name, bytes.to_vec()))
        .collect::<Result<Vec<_>, _>>().map_err(|e| format!("bundle: {e:?}"))?;
    let bundle = SourceBundle::new("/bin/tool.c", members).map_err(|e| format!("bundle: {e:?}"))?;
    let publication = RebuildPublicationAuthority::provision();
    rebuild_protected_application(p, &bundle, Some(exec), Some(&publication))
        .map_err(|e| format!("guest compile/link: {e:?}"))
}
fn run(mode: &str, path: &Path, profile: Profile) -> Result<(), String> {
    if profile.window < 256 { return Err("FT131 requires a file window of at least 256 bytes".into()); }
    let exec = DeveloperExecutionAuthority::provision();
    let producer = guest_files_demo::producer(&exec)?;
    let mut app = application(&producer, &exec, mode)?;
    let store = Store::open_existing(path, guest_files_demo::namespace(), profile)
        .map_err(|e| format!("store: {e:?}"))?;
    let binding = Binding::new(store, "guest-note.txt", READ | LOOKUP, Box::new(Lab))
        .map_err(|e| format!("binding: {e:?}"))?;
    let report = app.run_with_files(Some(&exec), binding)
        .map_err(|e| format!("guest execution: {e:?}"))?;
    // Preserve acknowledged output even on a later guest failure. No banners or
    // diagnostics enter the byte stream, and no failed output is replayed.
    let mut stdout = std::io::stdout().lock();
    stdout.write_all(&report.byte_output).and_then(|_| stdout.flush())
        .map_err(|e| format!("output: {e}"))?;
    if report.child_result != ProcessResult::Exited(0) {
        return Err(format!("guest result {:?}", report.child_result));
    }
    Ok(())
}
pub fn command(args: &[String]) -> i32 {
    if args.len() == 1 && matches!(args[0].as_str(), "--help" | "-h") {
        println!("Usage: anka file-tools cat|wc --directory PATH --profile FILE --lab-authority\nRuns protected guest C on the existing GF130 guest-note.txt snapshot. READ-only lab delegation; no file creation or host pathname access by the guest. cat emits exact bytes; wc emits newline and byte counts. Window >=256; input ceiling 1 MiB; existing 65536-byte output ceiling remains. Diagnostics go to stderr.");
        return 0;
    }
    if args.len() != 6 || !matches!(args[0].as_str(), "cat" | "wc")
        || args[1] != "--directory" || args[2].is_empty() || args[3] != "--profile"
        || args[4].is_empty() || args[5] != "--lab-authority" {
        eprintln!("See file-tools --help; explicit lab authority required."); return 2;
    }
    let result = (|| {
        let mut text = String::new();
        std::fs::File::open(&args[4]).map_err(|e| e.to_string())?
            .take(4097).read_to_string(&mut text).map_err(|e| e.to_string())?;
        let profile = Profile::parse(&text).map_err(|e| format!("profile: {e:?}"))?;
        run(&args[0], Path::new(&args[2]), profile)
    })();
    match result { Ok(()) => 0, Err(e) => { eprintln!("File tool failed: {e}"); 1 } }
}
#[cfg(test)] mod tests;
