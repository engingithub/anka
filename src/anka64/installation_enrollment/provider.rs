//! EP110 acceptance-only supervised provider adapter. Never constructs Approval,
//! Checkpoint, a boot grant, or production enrollment authority from JSON.
use super::types::{Digest, Record, ZERO};
use crate::anka64::boot_readiness::hosted::{capture, Signals};
use std::io::Read;
use std::os::unix::ffi::OsStrExt;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::time::{Duration, Instant};

const PAYLOAD: usize = 296;
const BOOTSTRAP: &str = include_str!("../../../scripts/enrollment_provider/bootstrap.py");
const SOURCES: [&str; 7] = [
    include_str!("../../../scripts/enrollment_provider/common.py"),
    include_str!("../../../scripts/enrollment_provider/client.py"),
    include_str!("../../../scripts/boot/enrollment.py"),
    include_str!("../../../scripts/boot/readiness.py"),
    include_str!("../../../scripts/keycloak/preflight.py"),
    include_str!("../../../scripts/enrollment_provider/verifier.py"),
    include_str!("../../../scripts/enrollment_provider/integration.py"),
];
struct Options { manifest: PathBuf, pin: Digest, python: PathBuf }
impl Options {
    fn parse(args: &[String]) -> Option<Self> {
        if args.len()!=6 || args[0]!="--manifest" || args[2]!="--manifest-sha256" || args[4]!="--python" {return None;}
        let manifest=PathBuf::from(&args[1]);let python=PathBuf::from(&args[5]);
        if !manifest.is_absolute() || !python.is_absolute() || args[1].len()>4096 || args[5].len()>4096 {return None;}
        if args[3].len()!=64 || !args[3].bytes().all(|b|b.is_ascii_digit()||(b'a'..=b'f').contains(&b)) {return None;}
        let mut pin=ZERO;
        for (i,out) in pin.iter_mut().enumerate(){*out=u8::from_str_radix(&args[3][i*2..i*2+2],16).ok()?;}
        if pin==ZERO {return None;}
        Some(Self {manifest,pin,python})
    }
}
fn request(o:&Options,runtime:&Path,nonce:Digest)->Result<Vec<u8>,()> {
    if nonce==ZERO {return Err(());}
    let mut q=b"EP110Q2\0".to_vec();q.extend(nonce);q.extend(o.pin);
    for p in [o.manifest.as_path(),runtime] {
        let bytes=p.as_os_str().as_bytes();
        if !p.is_absolute() || bytes.is_empty() || bytes.len()>4096 || bytes.contains(&0) {return Err(());}
        q.extend((bytes.len() as u32).to_le_bytes());q.extend(bytes);
    }
    if q.len()>10000 {return Err(());} Ok(q)
}
#[derive(Debug, PartialEq, Eq)]
struct Evidence { status:u64, serial:u64, version:u64, record:Option<Record> }
fn decode(q:&[u8],raw:&[u8])->Result<Evidence,()> {
    if raw.len()!=8+q.len()+PAYLOAD || &raw[..8]!=b"EP110R2\0" || &raw[8..8+q.len()]!=q {return Err(());}
    let p=&raw[8+q.len()..];
    let word=|at:usize|u64::from_le_bytes(p[at..at+8].try_into().unwrap());
    let d=|at:usize|->Digest{p[at..at+32].try_into().unwrap()};
    let (status,serial,version)=(word(0),word(8),word(16));
    if status>3 {return Err(());}
    if status==0 {
        return if p[8..].iter().all(|b|*b==0){Ok(Evidence{status,serial,version,record:None})}else{Err(())};
    }
    if serial==0 || version==0 {return Err(());}
    let record=if status==1 {
        let r=Record {revision:word(24),platform:word(32),installation:d(40),root:d(72),issuer:d(104),
            trust:d(136),credential:d(168),policy:d(200),bundle:d(232),person:d(264)};
        if !r.valid() || r.platform!=1 {return Err(());} Some(r)
    } else {
        if p[24..].iter().any(|b|*b!=0) {return Err(());} None
    };
    Ok(Evidence {status,serial,version,record})
}
fn hex(source:&str)->String {
    use std::fmt::Write;
    let mut value=String::with_capacity(source.len()*2);
    for b in source.as_bytes(){write!(&mut value,"{b:02x}").unwrap();} value
}
fn run(o:Options)->Result<Evidence,()> {
    let _signals=Signals::install()?;
    let deadline=Instant::now()+Duration::from_secs(30);
    let runtime=std::env::current_exe().and_then(|p|p.canonicalize()).map_err(|_|())?;
    let mut nonce=ZERO;
    std::fs::File::open("/dev/urandom").and_then(|mut f|f.read_exact(&mut nonce)).map_err(|_|())?;
    let q=request(&o,&runtime,nonce)?;
    let mut command=Command::new(o.python);
    command.env_clear().env("PATH","/usr/bin:/bin:/usr/sbin:/sbin").env("OPENSSL_CONF","/dev/null")
        .arg("-I").arg("-B").arg("-c").arg(BOOTSTRAP).arg("run");
    // Each source is a separate argv item below the platform per-argument bound.
    // The complete command contains trusted code only, never credential contents.
    for source in SOURCES {command.arg(hex(source));}
    let raw=capture(command,&q,8+q.len()+PAYLOAD,deadline)?;
    if Instant::now()>=deadline{return Err(());}
    decode(&q,&raw)
}
pub(super) fn command(args:&[String])->i32 {
    if args.len()==1 && args[0]=="--help" {
        println!("Usage: anka enrollment-provider-lab --manifest ABSOLUTE_PRIVATE_JSON --manifest-sha256 TRUSTED_SHA256 --python ABSOLUTE_PYTHON\n\
            Acceptance-only loopback EP110 record publication or read-only reconciliation.\n\
            May change the selected disposable provider store and write a private intent journal.\n\
            No production registration, local installation, independent-retention claim or boot permission.");
        return 0;
    }
    let value=Options::parse(args).and_then(|o|run(o).ok());
    let (status,serial,version,revision)=match value {
        Some(e)=>(e.status,e.serial,e.version,e.record.as_ref().map_or(0,|r|r.revision)),
        None=>(0,0,0,0),
    };
    let label=match status{1=>"committed",2=>"uncommitted",3=>"unknown",_=>"rejected_or_unknown"};
    println!("{{\"schema\":1,\"status\":\"{label}\",\"serial\":{serial},\"version\":{version},\"revision\":{revision},\"lab_only\":true,\"independent_retention\":false,\"production_registered\":false,\"boot_authorized\":false,\"attempt_consumed\":false,\"live_admission\":false}}");
    if matches!(status,1|2|3){0}else{1}
}

#[cfg(test)]
mod tests {
    use super::*;
    fn fixture()->(Vec<u8>,Vec<u8>) {
        let q=b"private bound request".to_vec();let mut p=vec![0;PAYLOAD];
        for (at,value) in [(0,1u64),(8,7),(16,9),(24,4),(32,1)]{p[at..at+8].copy_from_slice(&value.to_le_bytes());}
        p[40..].fill(42);let mut r=b"EP110R2\0".to_vec();r.extend(&q);r.extend(p);(q,r)
    }
    #[test] fn ep110_supervised_reply_complete_record() {
        let(q,r)=fixture();let e=decode(&q,&r).unwrap();assert_eq!((e.status,e.serial,e.version),(1,7,9));assert_eq!(e.record.unwrap().revision,4);
    }
    #[test] fn ep110_supervised_every_truncation_and_tail() {
        let(q,r)=fixture();for n in 0..r.len(){assert!(decode(&q,&r[..n]).is_err());}
        let mut tail=r;tail.push(0);assert!(decode(&q,&tail).is_err());
    }
    #[test] fn ep110_supervised_echo_and_reserved_status() {
        let(q,mut r)=fixture();r[8]^=1;assert!(decode(&q,&r).is_err());r[8]^=1;r[8+q.len()]=4;assert!(decode(&q,&r).is_err());
    }
    #[test] fn ep110_supervised_denial_cannot_carry_a_record() {
        let(q,mut r)=fixture();r[8+q.len()]=0;assert!(decode(&q,&r).is_err());r[8+q.len()..].fill(0);assert_eq!(decode(&q,&r).unwrap().status,0);
    }
    #[test] fn ep110_supervised_query_outcomes_require_zero_record() {
        let(q,r)=fixture();for status in [2,3]{let mut raw=r.clone();raw[8+q.len()]=status;assert!(decode(&q,&raw).is_err());raw[8+q.len()+24..].fill(0);assert_eq!(decode(&q,&raw).unwrap().status,u64::from(status));}
    }
    #[test] fn ep110_supervised_zero_and_native_records_rejected() {
        let(q,r)=fixture();for at in [8,16,24,32,40,72,104,136,168,200,232,264]{let mut raw=r.clone();let n=if at<40{8}else{32};raw[8+q.len()+at..8+q.len()+at+n].fill(0);assert!(decode(&q,&raw).is_err());}
        let mut raw=r;raw[8+q.len()+32]=2;assert!(decode(&q,&raw).is_err());
    }
    #[test] fn ep110_supervised_options_and_request_bounds() {
        let args=vec!["--manifest".into(),"/private/candidate".into(),"--manifest-sha256".into(),"11".repeat(32),"--python".into(),"/usr/bin/python3".into()];
        let o=Options::parse(&args).unwrap();assert!(request(&o,Path::new("/runtime"),[1;32]).is_ok());assert!(request(&o,Path::new("/runtime"),ZERO).is_err());
        let mut bad=args.clone();bad[3]="00".repeat(32);assert!(Options::parse(&bad).is_none());bad=args;bad.push("--enrolled".into());assert!(Options::parse(&bad).is_none());
    }
    #[test] fn ep110_supervised_embedded_sources_fit_argument_bounds() {
        assert!(SOURCES.iter().all(|s|s.len()*2<120000));assert!(SOURCES.iter().map(|s|s.len()*2).sum::<usize>()+BOOTSTRAP.len()<240000);
    }
}
