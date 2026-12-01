use super::{Report, owner::Owner, types::*};
use crate::anka64::boot_readiness::hosted::{capture,Signals};
use std::io::Read;
use std::os::unix::ffi::OsStrExt;
use std::path::{Path,PathBuf};
use std::process::Command;
use std::time::{Duration,Instant,SystemTime,UNIX_EPOCH};
const PAYLOAD: usize = 840;
const WORKER: &str = include_str!("../../../scripts/boot/enrollment.py");
const READINESS: &str = include_str!("../../../scripts/boot/readiness.py");
const PREFLIGHT: &str = include_str!("../../../scripts/keycloak/preflight.py");
pub(super) struct Options { candidate: PathBuf, pin: Digest, python: PathBuf }
impl Options {
    pub fn parse(args: &[String]) -> Option<Self> {
        if args.len()!=6 || args[0]!="--candidate" || args[2]!="--candidate-sha256" || args[4]!="--python" { return None; }
        let candidate=PathBuf::from(&args[1]); let python=PathBuf::from(&args[5]);
        if !candidate.is_absolute() || !python.is_absolute() || args[1].len()>4096 || args[5].len()>4096 { return None; }
        let b=args[3].as_bytes();
        if b.len()!=64 || !b.iter().all(|v| v.is_ascii_digit() || (b'a'..=b'f').contains(v)) { return None; }
        let mut pin=ZERO;
        for (i,v) in pin.iter_mut().enumerate() { *v=u8::from_str_radix(&args[3][2*i..2*i+2],16).ok()?; }
        if pin==ZERO { return None; }
        Some(Self {candidate,pin,python})
    }
}
fn sample(start:Instant) -> Result<Now,()> {
    let wall=SystemTime::now().duration_since(UNIX_EPOCH).map_err(|_| ())?.as_secs();
    if wall==0 { return Err(()); }
    Ok(Now {tick:start.elapsed().as_secs(),wall})
}
fn request(o:&Options,runtime:&Path,b:Option<&Binding>,binding:Digest)->Result<Vec<u8>,()> {
    let mut raw=b"IE110Q1\0".to_vec();
    let words=b.map(|x| [1,x.owner,x.incarnation,x.query]).unwrap_or([0;4]);
    for n in words {raw.extend(n.to_le_bytes());}
    raw.extend(b.map(|x| x.session).unwrap_or(ZERO)); raw.extend(o.pin);raw.extend(binding);
    for path in [o.candidate.as_path(),runtime] {
        let bytes=path.as_os_str().as_bytes();
        if bytes.is_empty() || bytes.len()>4096 {return Err(());}
        raw.extend((bytes.len() as u32).to_le_bytes());raw.extend(bytes);
    }
    if raw.len()>10000 {return Err(());} Ok(raw)
}
#[derive(Clone,Debug,PartialEq,Eq)]
struct Observation { outcome:u64,reason:u64,work:u64,seconds:u64,size:u64,config:Config,intent:Intent,binding:Digest }
fn decode(q:&[u8],raw:&[u8],pin:Digest)->Result<Option<Observation>,()> {
    if raw.len()!=8+q.len()+PAYLOAD || &raw[..8]!=b"IE110R1\0" || &raw[8..8+q.len()]!=q {return Err(());}
    let p=&raw[8+q.len()..];
    let word=|at:usize| u64::from_le_bytes(p[at..at+8].try_into().unwrap());
    let d=|at:usize| -> Digest {p[at..at+32].try_into().unwrap()};
    let (outcome,reason)=(word(0),word(8));
    if outcome==0 {return if reason==1 && p[16..].iter().all(|b| *b==0) {Ok(None)} else {Err(())};}
    if !matches!((outcome,reason),(1,0)|(2,3)|(2,7)) || d(232)!=pin || d(264)==ZERO || word(56)>1 {return Err(());}
    let record=|at:usize| Record {revision:word(at),platform:word(at+8),installation:d(at+16),root:d(at+48),
        issuer:d(at+80),trust:d(at+112),credential:d(at+144),policy:d(at+176),bundle:d(at+208),person:d(at+240)};
    let baseline=if word(56)==1 {Some(record(296))} else {
        if p[296..568].iter().any(|v| *v!=0) {return Err(());} None
    };
    let op=match word(48) {1=>Operation::Enroll,2=>Operation::RotateCredential,3=>Operation::RotateTrust,4=>Operation::RecoverCredential,_=>return Err(())};
    let config=Config {installation:d(72),bootstrap:d(104),issuer:d(136),platform:1,provider:d(168),snapshot:d(264),age:word(32),bytes:word(40)};
    let intent=Intent {operation:op,transaction:d(200),provider:d(168),baseline,candidate:record(568)};
    if !intent.valid(&config) || !(1..=5).contains(&config.age) || !(25..=4096).contains(&word(16)) ||
        !(1..=300).contains(&word(24)) || word(64)==0 || word(64)>16384 || word(64)>config.bytes || raw.len() as u64>config.bytes {return Err(());}
    Ok(Some(Observation {outcome,reason,work:word(16),seconds:word(24),size:word(64),config,intent,binding:d(264)}))
}
struct Worker { source:String, remaining:u64 }
impl Worker {
    fn new()->Self {
        use std::fmt::Write;
        let hex=|src:&str| {let mut s=String::new();for b in src.as_bytes(){write!(&mut s,"{b:02x}").unwrap();}s};
        Self {source:format!("{WORKER}\nraise SystemExit(main(bytes.fromhex('{}'),bytes.fromhex('{}')))\n",hex(READINESS),hex(PREFLIGHT)),remaining:2}
    }
    fn call(&mut self,o:&Options,q:&[u8],deadline:Instant)->Result<Option<Observation>,()> {
        self.remaining=self.remaining.checked_sub(1).ok_or(())?;
        let mut command=Command::new(&o.python);
        command.env_clear().env("PATH","/usr/bin:/bin").env("OPENSSL_CONF","/dev/null")
            .arg("-I").arg("-c").arg(&self.source);
        let reply=capture(command,q,8+q.len()+PAYLOAD,deadline)?;
        decode(q,&reply,o.pin)
    }
}
fn matching(a:&Observation,b:&Observation)->bool {
    a.config==b.config && a.intent==b.intent && a.binding==b.binding && a.work==b.work && a.seconds==b.seconds && a.size==b.size
}
pub(super) fn run(o:Options)->Report {
    let mut report=Report::denied("candidate_or_worker_rejected");
    let Ok(_signals)=Signals::install() else {return Report::denied("busy_or_signal_setup");};
    let start=Instant::now();
    let Ok(runtime)=std::env::current_exe().and_then(|p|p.canonicalize()) else {return report;};
    let mut session=ZERO;
    if std::fs::File::open("/dev/urandom").and_then(|mut f|f.read_exact(&mut session)).is_err() || session==ZERO {return report;}
    let mut worker=Worker::new();
    let Ok(q)=request(&o,&runtime,None,ZERO) else {return report;};
    let Ok(Some(base))=worker.call(&o,&q,start+Duration::from_secs(10)) else {return report;};
    if base.outcome!=1 {return report;}
    let Ok(now)=sample(start) else {return report;};
    let Ok(mut owner)=Owner::new(base.config.clone(),base.intent.clone(),session,base.work,base.seconds,now,base.size) else {return report;};
    let result=(|| -> Result<Observation,()> {
        let b=owner.reserve_probe(&base.config,sample(start)?)?;
        let q=request(&o,&runtime,Some(&b),base.binding)?;
        let deadline=(start+Duration::from_secs(base.seconds)).min(Instant::now()+Duration::from_secs(base.config.age));
        let value=worker.call(&o,&q,deadline)?.ok_or(())?;
        let now=sample(start)?;
        if !matching(&value,&base) || now.tick>=owner.view().deadline || now.tick<owner.view().last.tick || now.wall<owner.view().last.wall {return Err(());}
        Ok(value)
    })();
    // Observations can never instantiate Approval/Checkpoint. Missing production
    // providers force prepare denial and a fenced owner, even for real identity.
    let end=sample(start).unwrap_or(owner.view().last);
    let _=owner.prepare(&base.config,None,end);
    report.remaining=owner.view().work;
    if let Ok(value)=result {
        if value.outcome==2 && matches!(value.reason,3|7) {
            report.candidate=true;report.identity=value.reason==3;
            report.reason=if value.reason==3 {"production_suppliers_unavailable"} else {"identity_supplier_unavailable"};
        }
    }
    report
}
#[cfg(test)]
#[path="hosted_tests.rs"] mod tests;
