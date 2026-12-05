use super::*;
fn python(source:&str)->Command {
    let mut c=Command::new("/usr/bin/python3");c.arg("-I").arg("-c").arg(source);c
}
const HELPER:&str=r#"
import os,struct,sys
r=sys.stdin.buffer;w=sys.stdout.buffer
def take(n):
 b=b''
 while len(b)<n:
  p=r.read(n-len(b))
  if not p:raise SystemExit(2)
  b+=p
 return b
def get():return take(struct.unpack('<I',take(4))[0])
def put(b):w.write(struct.pack('<I',len(b))+b);w.flush()
assert get()==b'request'
"#;
#[test]
fn su113_duplex_round_trip_and_exact_eof() {
    let src=format!("{HELPER}\nput(b'proposal');assert get()==b'ack'\nput(b'recheck');assert get()==b'closed'\nassert r.read(1)==b''\n");
    let src=src+"put(b'final')\n";
    let mut step=0;
    let out=capture_dialogue(python(&src),b"request",Instant::now()+Duration::from_secs(3),|raw| {
        step+=1;match step {
            1 if raw==b"proposal"=>Ok(Some((b"ack".to_vec(),false))),
            2 if raw==b"recheck"=>Ok(Some((b"closed".to_vec(),true))),
            3 if raw==b"final"=>Ok(None),_=>Err(()),
        }
    }).unwrap();assert_eq!(out,b"final");assert_eq!(step,3);
}
#[test]
fn su113_duplex_fragmentation_does_not_dispatch_partial_frames() {
    let src=format!("{HELPER}\nimport time\nfor x in struct.pack('<I',5)+b'final':\n os.write(1,bytes([x]));time.sleep(.002)\nassert r.read(1)==b''\n");
    let mut calls=0;
    let out=capture_dialogue(python(&src),b"request",Instant::now()+Duration::from_secs(3),|raw| {
        calls+=1;assert_eq!(raw,b"final");Ok(None)
    }).unwrap();assert_eq!(out,b"final");assert_eq!(calls,1);
}
#[test]
fn su113_duplex_oversize_zero_truncation_and_tail_fail_closed() {
    for ending in ["w.write(struct.pack('<I',16385));w.flush()", "w.write(bytes(4));w.flush()",
        "w.write(struct.pack('<I',10)+b'short');w.flush()", "put(b'final');w.write(b'tail');w.flush()"] {
        let src=format!("{HELPER}\n{ending}\n");
        assert!(capture_dialogue(python(&src),b"request",Instant::now()+Duration::from_secs(3),|_|Ok(None)).is_err());
    }
}
#[test]
fn su113_duplex_failure_exit_cannot_be_a_successful_report() {
    let src=format!("{HELPER}\nput(b'final');raise SystemExit(7)\n");
    assert!(capture_dialogue(python(&src),b"request",Instant::now()+Duration::from_secs(3),|_|Ok(None)).is_err());
}
#[test]
fn su113_duplex_callback_failure_stops_worker_without_retry() {
    let src=format!("{HELPER}\nput(b'proposal');get()\n");let mut calls=0;
    assert!(capture_dialogue(python(&src),b"request",Instant::now()+Duration::from_secs(3),|_| {
        calls+=1;Err(())
    }).is_err());assert_eq!(calls,1);
}
#[test]
fn su113_duplex_deadline_kills_descendants_holding_pipe() {
    let src=format!("{HELPER}\nimport subprocess,time\nsubprocess.Popen([sys.executable,'-c','import time;time.sleep(60)'])\nput(b'final');time.sleep(60)\n");
    let start=Instant::now();
    assert!(capture_dialogue(python(&src),b"request",start+Duration::from_millis(300),|_|Ok(None)).is_err());
    assert!(start.elapsed()<Duration::from_secs(3));
}
