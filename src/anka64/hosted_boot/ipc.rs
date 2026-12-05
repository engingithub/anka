//! Private, bounded dialogue with Rust-embedded machine credential verifier.
use super::*;
use std::{io::{Read,Write},process::{Child,ChildStdin,ChildStdout,Command,Stdio},os::{fd::AsRawFd,unix::{process::CommandExt,fs::MetadataExt}},time::{Duration,Instant}};
const BOOTSTRAP:&str=r#"import sys,types
names=('preflight','hosted','login','common','runtime_policy','boot_worker')
if len(sys.argv)!=10: raise SystemExit(1)
for name,source in zip(names,sys.argv[1:7]):
 m=types.ModuleType(name);m.__file__='<embedded-'+name+'>';sys.modules[name]=m;exec(compile(source,m.__file__,'exec'),m.__dict__)
raise SystemExit(sys.modules['boot_worker'].main(*sys.argv[7:10]))
"#;
const SOURCES:[&str;6]=[
include_str!("../../../scripts/keycloak/preflight.py"),include_str!("../../../scripts/setup/hosted.py"),
include_str!("../../../scripts/setup/login.py"),include_str!("../../../scripts/enrollment_provider/common.py"),
include_str!("../../../scripts/enrollment_provider/runtime_policy.py"),
include_str!("../../../scripts/setup/boot_worker.py")];
pub(super) struct Pipe {child:Child,input:ChildStdin,output:ChildStdout,nonce:Id,sequence:u64,deadline:Instant,last:u64,poisoned:bool}
fn trusted_python()->Result<PathBuf,String>{
    let p=std::fs::canonicalize("/usr/bin/python3").map_err(err)?;
    for path in p.ancestors(){let m=std::fs::symlink_metadata(path).map_err(err)?;if m.uid()!=0 || m.mode()&0o022!=0 || m.file_type().is_symlink(){return Err("untrusted system Python".into())}}
    Ok(p)
}
fn nonblock(fd:i32)->Result<(),String>{unsafe{let v=libc::fcntl(fd,libc::F_GETFL);if v<0 || libc::fcntl(fd,libc::F_SETFL,v|libc::O_NONBLOCK)<0{return Err("pipe unavailable".into())}}Ok(())}
impl Drop for Pipe{fn drop(&mut self){unsafe{libc::kill(-(self.child.id()as i32),libc::SIGKILL);}let _=self.child.wait();}}
impl Pipe{
    pub(super) fn open(directory:&Path)->Result<(Self,Config),String>{
        let mut nonce=[0;32];std::fs::File::open("/dev/urandom").map_err(err)?.read_exact(&mut nonce).map_err(err)?;
        if nonce==[0;32]{return Err("random source unavailable".into())}
        let runtime=std::fs::canonicalize(std::env::current_exe().map_err(err)?).map_err(err)?;
        let mut cmd=Command::new(trusted_python()?);cmd.env_clear().env("PATH","/usr/bin:/bin:/usr/sbin:/sbin").arg("-I").arg("-B").arg("-c").arg(BOOTSTRAP);
        for source in SOURCES{cmd.arg(source);}cmd.arg(directory).arg(runtime).arg(hex(nonce));
        cmd.stdin(Stdio::piped()).stdout(Stdio::piped()).stderr(Stdio::null());
        unsafe{cmd.pre_exec(||{if libc::setpgid(0,0)<0{Err(std::io::Error::last_os_error())}else{Ok(())}});}
        let mut child=cmd.spawn().map_err(err)?;
        let input=child.stdin.take().ok_or("missing worker stdin")?;let output=child.stdout.take().ok_or("missing worker stdout")?;
        let mut p=Self{child,input,output,nonce,sequence:0,deadline:Instant::now()+Duration::from_secs(120),last:0,poisoned:false};
        nonblock(p.input.as_raw_fd())?;nonblock(p.output.as_raw_fd())?;
        let raw=p.receive(Instant::now()+Duration::from_secs(15))?;let c=Config::decode(&raw,nonce)?;p.last=c.observed;Ok((p,c))
    }
    fn check(&mut self,end:Instant)->Result<(),String>{
        if self.poisoned || Instant::now()>=end || Instant::now()>=self.deadline || crate::anka64::boot_readiness::hosted::cancelled(){return Err("boot worker deadline or cancellation".into())}
        if self.child.try_wait().map_err(err)?.is_some(){return Err("boot worker stopped".into())}Ok(())
    }
    fn read(&mut self,b:&mut[u8],end:Instant)->Result<(),String>{
        let mut n=0;while n<b.len(){self.check(end)?;match self.output.read(&mut b[n..]){
            Ok(0)=>return Err("boot worker EOF".into()),Ok(k)=>n+=k,
            Err(e)if matches!(e.kind(),std::io::ErrorKind::WouldBlock|std::io::ErrorKind::Interrupted)=>std::thread::sleep(Duration::from_millis(1)),Err(e)=>return Err(err(e)),}}
        Ok(())
    }
    fn receive(&mut self,end:Instant)->Result<Vec<u8>,String>{
        let mut h=[0;4];self.read(&mut h,end)?;let n=u32::from_le_bytes(h)as usize;
        if n==0 || n>16384{return Err("boot worker frame size".into())}
        let mut b=vec![0;n];self.read(&mut b,end)?;Ok(b)
    }
    pub(super) fn call(&mut self,op:u8)->Result<(u64,u64),String>{
        let result=self.exchange(op);if result.is_err(){self.poisoned=true;}result
    }
    fn exchange(&mut self,op:u8)->Result<(u64,u64),String>{
        self.sequence=self.sequence.checked_add(1).filter(|x|*x<=100000).ok_or("boot work exhausted")?;
        let mut q=vec![op];q.extend_from_slice(&self.sequence.to_le_bytes());q.extend_from_slice(&self.nonce);
        let mut frame=(q.len()as u32).to_le_bytes().to_vec();frame.extend_from_slice(&q);
        let end=Instant::now()+Duration::from_secs(6);let mut n=0;
        while n<frame.len(){self.check(end)?;match self.input.write(&frame[n..]){Ok(0)=>return Err("boot pipe write".into()),Ok(k)=>n+=k,Err(e)if matches!(e.kind(),std::io::ErrorKind::WouldBlock|std::io::ErrorKind::Interrupted)=>std::thread::sleep(Duration::from_millis(1)),Err(e)=>return Err(err(e)),}}
        let reply=self.receive(end)?;
        if reply.len()!=57 || reply[..41]!=q{return Err("boot pipe correlation".into())}
        let now=u64::from_le_bytes(reply[41..49].try_into().unwrap());let until=u64::from_le_bytes(reply[49..57].try_into().unwrap());
        let wall=wall()?;if now<self.last || now>wall || wall>=until || until>now.saturating_add(5){return Err("stale boot proof".into())}
        self.last=now;Ok((now,until))
    }
}
