use super::*;
fn options()->Options {Options {candidate:PathBuf::from("/private/candidate.json"),pin:[9;32],python:PathBuf::from("/usr/bin/python3")}}
fn good(q:&[u8])->Vec<u8> {
    let mut out=b"IE110R1\0".to_vec();out.extend(q);
    for w in [1u64,0,25,30,5,16384,1,0,1024] {out.extend(w.to_le_bytes());}
    for d in [1u8,2,3,4,17,9,5] {out.extend([d;32]);}
    out.extend([0;272]);out.extend(1u64.to_le_bytes());out.extend(1u64.to_le_bytes());
    for d in [1u8,2,3,6,7,8,9,10] {out.extend([d;32]);}out
}
#[test]
fn ie110_hosted_exact_reply_rejects_every_truncation_tail_and_echo_damage() {
    let o=options();let q=request(&o,Path::new("/trusted/anka"),None,ZERO).unwrap();let r=good(&q);
    assert!(decode(&q,&r,o.pin).unwrap().is_some());
    for end in 0..r.len() {assert!(decode(&q,&r[..end],o.pin).is_err());}
    let mut tail=r.clone();tail.push(0);assert!(decode(&q,&tail,o.pin).is_err());
    for at in 0..q.len()+8 {let mut bad=r.clone();bad[at]^=1;assert!(decode(&q,&bad,o.pin).is_err());}
}
#[test]
fn ie110_hosted_changed_snapshot_intent_budget_and_profile_are_not_equivalent() {
    let o=options();let q=request(&o,Path::new("/trusted/anka"),None,ZERO).unwrap();let raw=good(&q);
    let base=decode(&q,&raw,o.pin).unwrap().unwrap();
    for at in [16usize,24,32,40,64,72,104,136,168,200,232,264,568,584,616,648,680,712,744,776,808] {
        let mut r=raw.clone();r[8+q.len()+at]^=1;
        if let Ok(Some(changed))=decode(&q,&r,o.pin) {assert!(!matching(&base,&changed),"offset {at}");}
    }
}
#[test]
fn ie110_hosted_unknown_codes_and_malformed_negative_payload_reject() {
    let o=options();let q=request(&o,Path::new("/trusted/anka"),None,ZERO).unwrap();let raw=good(&q);
    for (outcome,reason) in [(3u64,0u64),(1,3),(2,0),(2,8),(0,1)] {
        let mut r=raw.clone();let at=8+q.len();r[at..at+8].copy_from_slice(&outcome.to_le_bytes());r[at+8..at+16].copy_from_slice(&reason.to_le_bytes());
        assert!(decode(&q,&r,o.pin).is_err());
    }
    let mut denied=b"IE110R1\0".to_vec();denied.extend(&q);denied.extend(0u64.to_le_bytes());denied.extend(1u64.to_le_bytes());denied.extend([0;PAYLOAD-16]);
    assert_eq!(decode(&q,&denied,o.pin),Ok(None));
}
#[test]
fn ie110_hosted_arguments_and_request_bind_all_private_correlation() {
    let args=vec!["--candidate".into(),"/private/candidate".into(),"--candidate-sha256".into(),"11".repeat(32),"--python".into(),"/usr/bin/python3".into()];
    assert!(Options::parse(&args).is_some());
    for end in 0..args.len(){assert!(Options::parse(&args[..end]).is_none());}
    let mut more=args.clone();more.push("private-do-not-echo".into());assert!(Options::parse(&more).is_none());
    let b=Binding {session:[6;32],owner:local_handle(1),incarnation:local_handle(2),query:local_handle(3),installation:[1;32],platform:1};
    let q=request(&options(),Path::new("/private/anka with spaces"),Some(&b),[8;32]).unwrap();
    assert_eq!(&q[40..72],&[6;32]);assert_eq!(&q[72..104],&[9;32]);assert_eq!(&q[104..136],&[8;32]);
    assert!(q.ends_with(b"/private/anka with spaces"));
}
#[test]
fn ie110_hosted_spawn_failures_spend_original_worker_budget() {
    let mut o=options();o.python=PathBuf::from("/missing-ie110-python");let mut w=Worker::new();
    let q=request(&o,Path::new("/trusted/anka"),None,ZERO).unwrap();
    for expected in [1,0] {assert!(w.call(&o,&q,Instant::now()+Duration::from_secs(1)).is_err());assert_eq!(w.remaining,expected);}
    assert!(w.call(&o,&q,Instant::now()+Duration::from_secs(1)).is_err());assert_eq!(w.remaining,0);
}
#[test]
fn ie110_hosted_shared_supervisor_requires_eof_and_success() {
    for source in ["import sys;sys.stdin.buffer.read();sys.stdout.buffer.write(b'x'*4);sys.exit(1)",
                   "import sys;sys.stdin.buffer.read();sys.stdout.buffer.write(b'x'*5)",
                   "import time;time.sleep(30)"] {
        let mut c=Command::new("python3");c.arg("-I").arg("-c").arg(source);
        assert!(capture(c,b"request",4,Instant::now()+Duration::from_millis(300)).is_err());
    }
}
