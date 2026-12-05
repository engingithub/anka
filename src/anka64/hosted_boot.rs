//! HB117 hosted boot: enrolled machine -> independent attempt -> real guest.
//! Numeric artifact handles are local namespace coordinates. External identity,
//! selected content and attempt bindings remain complete SHA-256/256-bit values.
use crate::anka64::{authority_persistence::{self as ap,boot::{Id,Context,Access,Request,State,Enrollment},artifact::{self as store,Manifest,Caller,Evidence,Scope},Verdict,DurableRecord},
    os::compiler_retry::publication::consumer::{stored_restart::{self as rr,Authority,RestartGuest,RestartEvidence,BootIdentity,BootAuthorization},stored_launch::{self as launch,LaunchScope,authority as execute},DownloadConfig},
    dev_runner::{DeveloperInputAuthority,DevelopmentRunConfig},os::{ProcessResult,compiler_retry::service::frame_port::DeveloperFrameAuthority}};
use std::{path::{Path,PathBuf},sync::{Arc,Mutex},time::{Duration,SystemTime,UNIX_EPOCH},io::{Read,Seek,SeekFrom}};
mod hash;mod ipc;mod image;mod transport;
fn err(e:impl std::fmt::Debug)->String{format!("{e:?}")}
fn wall()->Result<u64,String>{SystemTime::now().duration_since(UNIX_EPOCH).map(|x|x.as_secs()).map_err(err)}
fn hex(id:Id)->String{id.iter().map(|x|format!("{x:02x}")).collect()}
fn caller()->Caller{Caller{owner:1,incarnation:1}}
fn limits()->store::Limits{store::Limits{max_payload:2*1024*1024,window:4096,owner_bytes:4*1024*1024,total_bytes:8*1024*1024,other_bytes:4096,work:20000}}
#[derive(Clone,Debug)]
struct Config{root:Id,installation:Id,person:Id,credential:Id,policy:Id,runtime:Id,target_hash:Id,bootstrap_hash:Id,attempt:Id,incarnation:Id,service:Id,
    version:u64,serial:u64,observed:u64,until:u64,enrollment_revision:u64,bootstrap:Manifest,target:Manifest,bootstrap_path:PathBuf,target_path:PathBuf}
struct Cursor<'a>{raw:&'a[u8],pos:usize}
impl<'a>Cursor<'a>{fn take(&mut self,n:usize)->Result<&'a[u8],String>{let end=self.pos.checked_add(n).ok_or("frame overflow")?;let b=self.raw.get(self.pos..end).ok_or("truncated boot frame")?;self.pos=end;Ok(b)}
fn word(&mut self)->Result<u64,String>{Ok(u64::from_le_bytes(self.take(8)?.try_into().unwrap()))}
fn id(&mut self)->Result<Id,String>{let id:Id=self.take(32)?.try_into().unwrap();if id==[0;32]{return Err("zero identity".into())}Ok(id)}
fn manifest(&mut self)->Result<Manifest,String>{let m=Manifest{anchor:self.word()?,installation:self.word()?,artifact:self.word()?,generation:self.word()?,role:self.word()?,profile:self.word()?,size:self.word()?,image:self.word()?,metadata:self.word()?,dependencies:self.word()?,provenance:self.word()?};if !m.valid() || m.role!=2 || !matches!(m.profile,1|2) || m.dependencies==0 || m.size>2*1024*1024{return Err("boot manifest".into())}Ok(m)}
fn path(&mut self)->Result<PathBuf,String>{let n=u32::from_le_bytes(self.take(4)?.try_into().unwrap())as usize;if n==0 || n>4096{return Err("boot path size".into())}let p=PathBuf::from(std::str::from_utf8(self.take(n)?).map_err(err)?);if !p.is_absolute() || p.components().any(|c|matches!(c,std::path::Component::ParentDir)){return Err("boot path".into())}Ok(p)}}
impl Config{
fn decode(raw:&[u8],nonce:Id)->Result<Self,String>{
 let mut c=Cursor{raw,pos:0};if c.take(8)?!=b"HB117B1\0"{return Err("boot protocol".into())}
 let v=Self{root:c.id()?,installation:c.id()?,person:c.id()?,credential:c.id()?,policy:c.id()?,runtime:c.id()?,target_hash:c.id()?,bootstrap_hash:c.id()?,attempt:c.id()?,incarnation:c.id()?,service:c.id()?,version:c.word()?,serial:c.word()?,observed:c.word()?,until:c.word()?,enrollment_revision:c.word()?,bootstrap:c.manifest()?,target:c.manifest()?,bootstrap_path:c.path()?,target_path:c.path()?};
 let now=wall()?;if c.pos!=raw.len() || v.attempt!=nonce || v.version==0 || v.serial==0 || v.enrollment_revision==0 || v.observed>now || now>=v.until || v.until>v.observed.saturating_add(120) || (v.bootstrap.anchor,v.bootstrap.installation)!=(v.target.anchor,v.target.installation){return Err("boot scope".into())}Ok(v)
}
fn request(&self)->Request{Request{anchor:self.root,installation:self.installation,policy:self.policy,caller:self.credential,incarnation:self.incarnation,operation:ap::Operation::ReserveBoot,sequence:self.serial,expected:self.serial-1,argument:self.target_hash,attempt:self.attempt}}
fn matches(&self,b:BootIdentity)->bool{b.anchor==self.root && b.installation==self.installation && b.policy==self.policy && b.head==self.serial && b.selected==self.target_hash && b.boot==self.serial && b.attempt==self.attempt && b.caller==self.credential && b.incarnation==self.incarnation && b.person==self.person && b.bootstrap==self.bootstrap && b.realm!=0}
}
/// This is a view of the independently committed provider reservation. It does
/// not implement writes or purport to be a separate durable authority.
struct ReservedRecord{config:Arc<Config>}
impl DurableRecord<Id> for ReservedRecord{
 fn load(&mut self,a:Id,i:Id)->Result<State,ap::Error>{let c=&self.config;if a!=c.root || i!=c.installation{return Err(ap::Error::Authority)}Ok(State{revision:c.serial,value:c.target_hash,boot:c.serial,last:Some(c.request())})}
 fn commit(&mut self,_:Id,_:Id,_:&State,_:&State)->Result<(),ap::Error>{Err(ap::Error::Authority)}
}
struct Live{pipe:ipc::Pipe,consumed:bool}
impl Live{fn current(&mut self,force:bool)->Result<(u64,u64),String>{
 let result=self.pipe.call(if !self.consumed{1}else if force{4}else{3});
 if let Err(reason)=&result{let detail:String=reason.chars().take(512).collect();eprintln!("Hosted boot authority observation refused ({detail:?}).");}
 result
}}
#[derive(Clone)]struct Proof{config:Arc<Config>,live:Arc<Mutex<Live>>,active:Option<BootIdentity>,admission:Option<(u64,u64,std::time::Instant)>}
impl Proof{
 fn current(&self,force:bool)->Option<(u64,u64)>{self.live.try_lock().ok()?.current(force).ok()}
 fn content(&self,e:store::retrieval::StoredEnvelope<'_>,bootstrap:bool)->bool{let c=&self.config;e.manifest()==if bootstrap{c.bootstrap}else{c.target} && hash::bytes(e.encoded()).ok()==Some(if bootstrap{c.bootstrap_hash}else{c.target_hash})}
 fn boot_current(&self,b:BootIdentity)->bool{self.active==Some(b) && self.config.matches(b) && self.current(false).is_some()}
}
impl RestartEvidence for Proof{
 fn reservation(&mut self,r:Request)->Option<(Context,Access)>{let c=&self.config;if r!=c.request(){return None}let(now,until)=self.current(false)?;Some((Context{anchor:c.root,installation:c.installation,policy:c.policy,challenge:c.attempt,now,selected:true},Access{anchor:c.root,installation:c.installation,policy:c.policy,caller:c.credential,incarnation:c.incarnation,operation:ap::Operation::ReserveBoot,first:now,until,authentic:Verdict::Valid,status:Verdict::Valid}))}
 fn boot(&mut self,r:Request,h:&State,realm:u64)->Option<BootAuthorization>{let(c,a)=self.reservation(r)?;let v=&self.config;if h.revision!=v.serial || h.boot!=v.serial || h.value!=v.target_hash || h.last!=Some(r){return None}Some(BootAuthorization{context:c,access:a,enrollment:Enrollment{anchor:v.root,installation:v.installation,person:v.person,revision:v.enrollment_revision,enrolled:true},evidence:ap::BootEvidence{head:h.revision,boot:h.boot,freshness:Verdict::Valid,artifact:Verdict::Valid},realm,selected:h.value,bootstrap:v.bootstrap})}
 fn bootstrap_access(&mut self,b:BootIdentity,s:Scope)->Verdict{if self.config.matches(b) && s.manifest==self.config.bootstrap && s.caller==caller() && s.action==store::Action::Read && s.boot==self.config.serial && s.ticket!=0 && self.current(false).is_some(){Verdict::Valid}else{Verdict::Invalid}}
 fn inspect_bootstrap(&mut self,b:BootIdentity,input:&mut dyn Read)->Result<Manifest,ap::Error>{if !self.config.matches(b) || self.current(false).is_none() || hash::reader(input,self.config.bootstrap.size).ok()!=Some(self.config.bootstrap_hash){return Err(ap::Error::Authority)}Ok(self.config.bootstrap)}
 fn bootstrap(&mut self,b:BootIdentity,e:store::retrieval::StoredEnvelope<'_>)->Verdict{if self.config.matches(b) && self.content(e,true) && self.current(false).is_some(){Verdict::Valid}else{Verdict::Invalid}}
 fn consume_boot(&mut self,b:BootIdentity)->Verdict{if !self.config.matches(b){return Verdict::Invalid}let Ok(mut live)=self.live.try_lock()else{return Verdict::Invalid};if live.consumed || live.pipe.call(2).is_err(){return Verdict::Invalid}live.consumed=true;self.active=Some(b);Verdict::Valid}
 fn current_boot(&mut self,b:BootIdentity)->Verdict{if self.boot_current(b){Verdict::Valid}else{Verdict::Invalid}}
 fn service(&mut self,b:BootIdentity)->Option<Id>{if self.boot_current(b){Some(self.config.service)}else{None}}
 fn read(&mut self,b:BootIdentity,service:Id,binding:ap::protocol::client::Binding,r:store::transfer::read::ReadRequest)->Verdict{if self.boot_current(b) && service==self.config.service && r.manifest==self.config.target && transport::binding(binding){Verdict::Valid}else{Verdict::Invalid}}
 fn reply(&mut self,b:BootIdentity,service:Id,binding:ap::protocol::client::Binding,r:store::transfer::read::ReadRequest,bytes:&[u8])->Verdict{
  if self.read(b,service,binding,r)!=Verdict::Valid || bytes.len()!=200+r.count as usize || r.count>4096{return Verdict::Invalid}
  let result=(||{let mut f=std::fs::File::open(self.config.target_path.join("artifact.bytes")).map_err(err)?;f.seek(SeekFrom::Start(r.offset)).map_err(err)?;let mut v=[0;4096];f.read_exact(&mut v[..r.count as usize]).map_err(err)?;Ok::<_,String>(bytes[200..]==v[..r.count as usize])})();if result==Ok(true) && self.boot_current(b){Verdict::Valid}else{Verdict::Invalid}
 }
 fn downloaded(&mut self,b:BootIdentity,service:Id,e:store::retrieval::StoredEnvelope<'_>)->Verdict{if self.boot_current(b) && service==self.config.service && self.content(e,false){Verdict::Valid}else{Verdict::Invalid}}
 // Obtain one bounded observation for the next evidence construction. The
 // launch commit calls now again after all provider work, forcing a new check.
 fn now(&mut self)->Option<u64>{let (now,until)=self.current(true)?;self.admission=Some((now,until,std::time::Instant::now()));Some(now)}
 fn execute(&mut self,b:BootIdentity,s:LaunchScope,now:u64)->Option<execute::ExecuteEvidence>{
  if !self.boot_current(b) || s.manifest!=self.config.target || s.id.boot!=b.realm{return None}let(observed,until,at)=self.admission.take()?;if observed!=now || at.elapsed()>=Duration::from_millis(250) || wall().ok()? >= until{return None}let c=&self.config;
  Some(execute::ExecuteEvidence{context:execute::Context{anchor:c.root,installation:c.installation,epoch:c.version,challenge:s.id.serial,now,selected:true},
   identity:execute::Identity{issuer:c.root,subject:c.credential,kind:3,audience:c.installation,epoch:c.version,challenge:s.id.serial,first:now,until,authentic:Verdict::Valid,possession:Verdict::Valid,status:Verdict::Valid},
   enrollment:execute::Enrollment{anchor:c.root,installation:c.installation,enrolled:true},
   grant:execute::Grant{issuer:c.root,subject:c.credential,kind:3,installation:c.installation,epoch:c.version,purpose:3,resource:s.manifest.artifact,generation:s.manifest.generation,resource_kind:3,offset:0,length:0,rights:0,first:now,until,authentic:Verdict::Valid,status:Verdict::Valid},owner:s.owner,boot:s.id.boot,owner_binding:Verdict::Valid,storage_anchor:s.manifest.anchor,storage_installation:s.manifest.installation})
 }
}
fn run(directory:&Path)->Result<ProcessResult,String>{
 let _signals=crate::anka64::boot_readiness::hosted::Signals::install().map_err(|_|"signal supervisor unavailable")?;
 let (pipe,c)=ipc::Pipe::open(directory).map_err(|e|format!("worker/reservation: {e}"))?;let c=Arc::new(c);let live=Arc::new(Mutex::new(Live{pipe,consumed:false}));
 let proof=Proof{config:c.clone(),live:live.clone(),active:None,admission:None};let authority=Arc::new(Mutex::new(Authority::new(proof)));
 let mut record=ReservedRecord{config:c.clone()};let m=c.bootstrap;
 let mut bootstrap=store::ArtifactStore::open_readonly(&c.bootstrap_path,m.anchor,m.installation,c.serial,limits()).map_err(|e|format!("bootstrap store: {e:?}"))?;
 let retrieval=store::retrieval::RetrievalLimits{max_bytes:2*1024*1024,work:100_000_000,timeout:Duration::from_secs(120)};
 let mut guest=RestartGuest::open(&mut record,c.request(),&mut bootstrap,m,caller(),retrieval,authority).map_err(|e|format!("bootstrap admission: {e}"))?;
 let m=c.target;let backend=store::ArtifactStore::open_readonly(&c.target_path,m.anchor,m.installation,c.serial,limits()).map_err(|e|format!("target store: {e:?}"))?;
 let service=transport::service(backend,c.clone(),live)?;let mut transport=transport::Factory::new(&service);
 let input=DeveloperInputAuthority::provision();let net=DeveloperFrameAuthority::provision();let revision=guest.launch_revision();
 let report=guest.download_and_launch(m,&input,&net,&mut transport,DownloadConfig{limits:retrieval,window:4096,retries:0,run:DevelopmentRunConfig::default()},revision,DevelopmentRunConfig::default())?;
 let result=report.execution().child_result.clone();eprintln!("HB117: consumed independent boot attempt; precompiled bootstrap downloaded selected image through typed socket/NIC/TCP/file; guest result {result:?}");Ok(result)
}
pub(crate) fn command(args:&[String])->i32{
 if args==["--help"]{println!("Usage: anka boot --directory INSTALLATION\nUses root-installed boot selection and enrolled machine mTLS credential; no browser login.\nRuns the selected precompiled guest in a fresh supervised Kernel. No automatic retry after uncertain consumption.");return 0}
 if args.len()!=2 || args[0]!="--directory"{eprintln!("Boot arguments rejected. Use anka boot --help.");return 1}
 let directory=PathBuf::from(&args[1]);let directory=if directory.is_absolute(){directory}else{match std::env::current_dir(){Ok(p)=>p.join(directory),Err(_)=>return 1}};
 match run(&directory){Ok(ProcessResult::Exited(code))=>{println!("Hosted boot completed; selected guest exited with {code}.");0},Ok(_)=>{eprintln!("Hosted guest did not complete normally.");1},Err(reason)=>{let detail:String=reason.chars().take(512).collect();eprintln!("Hosted boot stopped ({detail:?}). Preserve installation and provider state; an uncertain attempt must not be retried. No success is inferred from a saved receipt.");1}}
}
pub(crate) fn image_command(args:&[String])->i32{image::command(args)}

#[cfg(test)]mod tests{
 use super::*;
 fn packet(nonce:Id)->Vec<u8>{let mut raw=b"HB117B1\0".to_vec();for i in 0..11{raw.extend(if i==8{nonce}else{[i as u8+1;32]});}let now=wall().unwrap();for n in [1,1,now,now+100,1]{raw.extend(n.to_le_bytes());}for _ in 0..2{for n in [1u64,1,100,1,2,1,5000,101,102,103,104]{raw.extend(n.to_le_bytes());}}for p in [b"/root/bootstrap".as_slice(),b"/root/target".as_slice()]{raw.extend((p.len()as u32).to_le_bytes());raw.extend(p);}raw}
 #[test]fn hb117_boot_worker_frame_every_truncation_tail_and_nonce(){let raw=packet([77;32]);assert!(Config::decode(&raw,[77;32]).is_ok());for n in 0..raw.len(){assert!(Config::decode(&raw[..n],[77;32]).is_err());}let mut tail=raw.clone();tail.push(0);assert!(Config::decode(&tail,[77;32]).is_err());assert!(Config::decode(&raw,[78;32]).is_err());}
 #[test]fn hb117_boot_request_preserves_every_external_identity(){let c=Config::decode(&packet([77;32]),[77;32]).unwrap();let r=c.request();assert_eq!(r.anchor,c.root);assert_eq!(r.installation,c.installation);assert_eq!(r.policy,c.policy);assert_eq!(r.caller,c.credential);assert_eq!(r.incarnation,c.incarnation);assert_eq!(r.argument,c.target_hash);assert_eq!(r.attempt,c.attempt);}
 #[test]fn hb117_boot_frame_zero_identity_or_expired_window_denied(){for i in 0..11{let mut r=packet([77;32]);r[8+i*32..40+i*32].fill(0);assert!(Config::decode(&r,[77;32]).is_err());}let mut r=packet([77;32]);r[384..392].copy_from_slice(&wall().unwrap().to_le_bytes());assert!(Config::decode(&r,[77;32]).is_err());}
}
