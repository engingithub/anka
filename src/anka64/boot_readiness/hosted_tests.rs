use super::*;
fn options() -> Options {
    Options { manifest: PathBuf::from("/private/manifest.json"), pin: [9;32], python: PathBuf::from("/usr/bin/python3") }
}
fn good_reply(raw: &[u8]) -> Vec<u8> {
    let mut out = b"BR110R1\0".to_vec(); out.extend(raw);
    for word in [1u64, 0, 25, 30, 5, 16384, 1] { out.extend(word.to_le_bytes()); }
    out.extend([1;32]); out.extend([2;32]); out.extend([3;32]);
    for i in 0..12 { out.extend([i + 4;32]); }
    out
}
fn python(source: &str) -> Command {
    let mut c = Command::new("python3"); c.arg("-I").arg("-c").arg(source); c
}
#[test]
fn br110_hosted_exact_frame_every_truncation_tail_and_echo_change() {
    let opts = options();
    let raw = request(&opts, Path::new("/trusted/anka"), [0;32], 0, [0;5]).unwrap();
    let good = good_reply(&raw);
    assert!(decode(&raw, &good, opts.pin).is_ok());
    for end in 0..good.len() { assert!(decode(&raw, &good[..end], opts.pin).is_err()); }
    let mut tail = good.clone(); tail.push(0); assert!(decode(&raw, &tail, opts.pin).is_err());
    for i in 0..raw.len()+8 {
        let mut changed = good.clone(); changed[i] ^= 1;
        assert!(decode(&raw, &changed, opts.pin).is_err());
    }
    for code in [3u64, u64::MAX] {
        let mut bad = good.clone(); bad[raw.len()+8..raw.len()+16].copy_from_slice(&code.to_le_bytes());
        assert!(decode(&raw, &bad, opts.pin).is_err());
    }
}
#[test]
fn br110_hosted_full_digest_budget_and_snapshot_substitution_denies() {
    let opts = options(); let raw = request(&opts, Path::new("/trusted/anka"), [0;32], 0, [0;5]).unwrap();
    let good = good_reply(&raw); let baseline = decode(&raw, &good, opts.pin).unwrap();
    for at in [16usize, 24, 32, 40, 48, 56, 87, 88, 119, 120, 151, 152, 535] {
        let mut changed = good.clone(); changed[8+raw.len()+at] ^= 1;
        let parsed = decode(&raw, &changed, opts.pin).unwrap();
        assert!(!matching(&parsed, &baseline), "offset {at}");
    }
}
#[test]
fn br110_hosted_arguments_strict_and_private_values_not_reported() {
    let args = vec!["--manifest".into(), "/private/m".into(), "--manifest-sha256".into(),
        "11".repeat(32), "--python".into(), "/usr/bin/python3".into()];
    assert!(Options::parse(&args).is_some());
    for end in 0..args.len() { assert!(Options::parse(&args[..end]).is_none()); }
    let mut tail = args.clone(); tail.push("private-secret".into()); assert!(Options::parse(&tail).is_none());
    for index in [1, 3, 5] {
        let mut bad = args.clone(); bad[index] = "relative-or-secret".into();
        assert!(Options::parse(&bad).is_none());
    }
    let report = Report::denied("arguments_or_platform");
    assert_eq!(report.rows[10], "unsupported_supplier");
}
#[test]
fn br110_hosted_worker_exact_eof_nonzero_exit_and_oversize() {
    let input = vec![7; 9000];
    let c = python("import sys; b=sys.stdin.buffer.read(); sys.stdout.buffer.write(bytes([len(b)//1000])*80)");
    assert_eq!(capture(c, &input, 80, Instant::now()+Duration::from_secs(5)), Ok(vec![9;80]));
    for code in ["import sys;sys.stdin.buffer.read();sys.stdout.buffer.write(b'x'*81)",
                 "import sys;sys.stdin.buffer.read();sys.stdout.buffer.write(b'x'*79)",
                 "import sys;sys.stdin.buffer.read();sys.stdout.buffer.write(b'x'*80);sys.exit(1)"] {
        assert!(capture(python(code), &input, 80, Instant::now()+Duration::from_secs(5)).is_err());
    }
}
#[test]
fn br110_hosted_stalled_input_and_descendant_eof_obey_original_deadline() {
    for code in ["import time;time.sleep(30)",
                 "import os,sys,time\nsys.stdin.buffer.read()\nif os.fork()==0: time.sleep(30);os._exit(0)\nsys.stdout.buffer.write(b'x'*80);sys.stdout.flush();os._exit(0)"] {
        assert!(capture(python(code), &vec![0;9000], 80, Instant::now()+Duration::from_millis(300)).is_err());
    }
}
#[test]
fn br110_hosted_outer_worker_budget_is_not_refilled_after_spawn_failure() {
    let mut w = Worker::new(); let mut opts = options(); opts.python = PathBuf::from("/must-not-exist-br110");
    let raw = request(&opts, Path::new("/trusted/anka"), [0;32], 0, [0;5]).unwrap();
    for remaining in (0..26).rev() {
        assert!(w.call(&opts, &raw, Instant::now()+Duration::from_secs(1)).is_err());
        assert_eq!(w.remaining, remaining);
    }
    assert!(w.call(&opts, &raw, Instant::now()+Duration::from_secs(1)).is_err());
    assert_eq!(w.remaining, 0);
}
#[test]
fn br110_hosted_expired_or_oversized_requests_never_spawn() {
    assert!(capture(Command::new("/must-not-run"), &[], 1, Instant::now()).is_err());
    assert!(capture(Command::new("/must-not-run"), &vec![0;REQUEST_LIMIT+1], 1,
        Instant::now()+Duration::from_secs(1)).is_err());
    assert!(capture(Command::new("/must-not-run"), &[], 65537,
        Instant::now()+Duration::from_secs(1)).is_err());
}
#[test]
fn br110_hosted_request_binds_paths_digest_and_all_owner_correlation() {
    let opts = options(); let raw = request(&opts, Path::new("/trusted/anka with spaces"), [8;32], 2,
        [1,2,3,4,5]).unwrap();
    assert_eq!(&raw[..8], b"BR110Q1\0");
    for (i, value) in [2u64,1,2,3,4,5].iter().enumerate() {
        assert_eq!(&raw[8+i*8..16+i*8], &value.to_le_bytes());
    }
    assert_eq!(&raw[56..88], &[9;32]); assert_eq!(&raw[88..120], &[8;32]);
    assert!(raw.ends_with(b"/trusted/anka with spaces"));
}
