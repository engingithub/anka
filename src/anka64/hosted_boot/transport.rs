//! Hosted loopback bridge. Every byte follows guest TCP frames and NIC DMA;
//! the server reads the settled AS110 file under current boot authorization.
use super::*;
use crate::anka64::{nic::NIC_MAX_FRAME_SIZE,os::{typed_socket::SocketCapacity,compiler_retry::{publication::consumer::{DownloadTransport,DownloadConnection},service::frame_port::tcp::outbound::{SelectPeer,wire::*}}}};
use store::transfer::{self as at,transport as ag,read::ReadRequest};
use std::{net::{TcpListener,TcpStream,SocketAddr,Shutdown},io::{self,Write},time::Instant};
const N:usize=NIC_MAX_FRAME_SIZE;
pub(super) fn binding(b:ap::protocol::client::Binding)->bool{b.connection!=0 && b.local==LOCAL.addr() && b.remote==STORAGE.addr()}
pub(super) struct FileProof{config:Arc<Config>,live:Arc<Mutex<Live>>,armed:Option<(SocketAddr,SocketAddr)>,channel:Option<u64>}
impl FileProof{fn current(&self)->bool{self.live.try_lock().ok().is_some_and(|mut p|p.consumed && p.current(false).is_ok())}}
impl store::Evidence for FileProof{
 fn authorize(&mut self,s:Scope)->Verdict{if s.action==store::Action::Read && s.manifest==self.config.target && s.caller==caller() && s.boot==self.config.serial && s.ticket!=0 && self.current(){Verdict::Valid}else{Verdict::Invalid}}
 fn inspect(&mut self,r:&mut dyn Read)->Result<Manifest,ap::Error>{if !self.current() || hash::reader(r,self.config.target.size).ok()!=Some(self.config.target_hash) || !self.current(){return Err(ap::Error::Authority)}Ok(self.config.target)}
}
impl at::TransferEvidence for FileProof{
 fn read_caller(&mut self,c:u64,r:&ReadRequest)->Result<Caller,ap::Error>{if self.channel==Some(c) && r.manifest==self.config.target && self.current(){Ok(caller())}else{Err(ap::Error::Authority)}}
}
impl ag::TransportEvidence for FileProof{
 fn bind_stream(&mut self,s:&TcpStream,c:u64)->Result<(),ap::Error>{let pair=(s.local_addr().map_err(|_|ap::Error::Authority)?,s.peer_addr().map_err(|_|ap::Error::Authority)?);
  if self.channel.is_some() || self.armed.take()!=Some(pair) || !self.current(){return Err(ap::Error::Authority)}self.channel=Some(c);Ok(())}
 fn live_channel(&mut self,c:u64)->Result<(),ap::Error>{if self.channel==Some(c) && self.current(){Ok(())}else{Err(ap::Error::Authority)}}
 fn retire_channel(&mut self,c:u64){if self.channel==Some(c){self.channel=None;}}
}
pub(super) fn service(store:store::ArtifactStore,config:Arc<Config>,live:Arc<Mutex<Live>>)->Result<ag::Service<FileProof>,String>{
 ag::Service::new(store,FileProof{config,live,armed:None,channel:None},ag::Config{slots:1,byte_limit:ag::CHARGE,work:100_000_000,ingress:4*1024*1024,timeout:Duration::from_secs(60)}).map_err(err)
}
pub(super) struct Factory<'a>{service:&'a ag::Service<FileProof>}
impl<'a>Factory<'a>{pub(super)fn new(service:&'a ag::Service<FileProof>)->Self{Self{service}}}
impl DownloadTransport for Factory<'_>{
 fn connect(&mut self,r:ReadRequest)->Result<DownloadConnection<'_>,String>{
  let listener=TcpListener::bind("127.0.0.1:0").map_err(err)?;listener.set_nonblocking(true).map_err(err)?;
  let client=TcpStream::connect_timeout(&listener.local_addr().map_err(err)?,Duration::from_secs(2)).map_err(err)?;
  let end=Instant::now()+Duration::from_secs(2);
  let stream=loop{match listener.accept(){Ok((s,_))=>break s,Err(e)if e.kind()==io::ErrorKind::WouldBlock && Instant::now()<end=>std::thread::sleep(Duration::from_millis(1)),Err(e)=>return Err(err(e))}};
  if stream.peer_addr().map_err(err)?!=client.local_addr().map_err(err)?{return Err("foreign loopback peer".into())}
  let pair=(stream.local_addr().map_err(err)?,stream.peer_addr().map_err(err)?);
  self.service.update(|p|p.armed=Some(pair)).map_err(err)?;
  client.set_nodelay(true).map_err(err)?;client.set_write_timeout(Some(Duration::from_secs(2))).map_err(err)?;
  let session=self.service.attach(stream).map_err(err)?;
  let peer=Peer{client,session,expected:at::read::encode_read(r).map_err(err)?,used:0,reply:[0;at::MAX_REPLY],len:0,sent:0,seq:900,ack:0,started:false,closing:false,fin:false};
  Ok(DownloadConnection{capacity:SocketCapacity::new(1024,1024).map_err(err)?,peer:Box::new(peer)})
 }
}
struct Peer<'a>{client:TcpStream,session:ag::Session<'a,FileProof>,expected:[u8;168],used:usize,reply:[u8;at::MAX_REPLY],len:usize,sent:usize,seq:u32,ack:u32,started:bool,closing:bool,fin:bool}
impl Peer<'_>{
 fn frame(&self,flags:u8,body:&[u8],out:&mut[u8;N])->usize{let b=make(STORAGE,LOCAL,Segment{seq:self.seq,ack:self.ack,flags,window:1024,body});out[..b.len()].copy_from_slice(&b);b.len()}
 fn next(&mut self,out:&mut[u8;N])->usize{if self.sent<self.len{let n=(self.len-self.sent).min(1024);let len=self.frame(ACK|PSH,&self.reply[self.sent..self.sent+n],out);self.sent+=n;self.seq=self.seq.wrapping_add(n as u32);len}else if !self.fin{let n=self.frame(ACK|FIN,&[],out);self.fin=true;self.seq=self.seq.wrapping_add(1);n}else{0}}
 fn finish(&mut self)->Result<(),String>{
  self.client.shutdown(Shutdown::Write).map_err(err)?;self.client.set_nonblocking(true).map_err(err)?;let end=Instant::now()+Duration::from_secs(6);let(mut done,mut eof)=(false,false);
  while Instant::now()<end{if !done{done=self.session.poll().map_err(err)?;}let mut b=[0;512];match self.client.read(&mut b){Ok(0)=>{eof=true;break},Ok(n)=>{if n>self.reply.len()-self.len{return Err("read reply excess".into())}self.reply[self.len..self.len+n].copy_from_slice(&b[..n]);self.len+=n},Err(e)if matches!(e.kind(),io::ErrorKind::WouldBlock|io::ErrorKind::Interrupted)=>(),Err(e)=>return Err(err(e))}std::thread::sleep(Duration::from_micros(100));}
  if !done || !eof{return Err("read reply missing FIN".into())}Ok(())
 }
}
impl SelectPeer for Peer<'_>{
 fn exchange(&mut self,frame:&[u8],out:&mut[u8;N])->Result<usize,String>{
  let s=parse(LOCAL,STORAGE,frame).ok_or("invalid boot download frame")?;
  if !self.started{if s.flags!=SYN || !s.body.is_empty(){return Err("expected SYN".into())}self.ack=s.seq.wrapping_add(1);self.started=true;let n=self.frame(SYN|ACK,&[],out);self.seq=self.seq.wrapping_add(1);return Ok(n)}
  if s.seq!=self.ack || s.ack!=self.seq{return Err("download TCP sequence".into())}
  if self.closing{return Ok(self.next(out))}if s.flags==ACK && s.body.is_empty(){return Ok(0)}
  if s.flags==(ACK|PSH){let end=self.used.checked_add(s.body.len()).ok_or("request overflow")?;if self.expected.get(self.used..end)!=Some(s.body){return Err("guest changed request".into())}self.client.write_all(s.body).map_err(err)?;self.session.poll().map_err(err)?;self.used=end;self.ack=self.ack.wrapping_add(s.body.len()as u32);return Ok(self.frame(ACK,&[],out))}
  if s.flags!=(ACK|FIN) || !s.body.is_empty() || self.used!=168{return Err("incomplete request FIN".into())}self.finish()?;self.ack=self.ack.wrapping_add(1);self.closing=true;Ok(self.next(out))
 }
}
impl Drop for Peer<'_>{fn drop(&mut self){self.reply.fill(0);let _=self.client.shutdown(Shutdown::Both);}}
