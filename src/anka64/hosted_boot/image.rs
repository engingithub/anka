//! Explicit offline image build. Never called by boot or enrollment.
use super::*;
use crate::anka64::{cc2_fixed_point,compiler_adapter::RebuildPublicationAuthority,dev_runner::DeveloperExecutionAuthority,
 source_bundle::{SourceBundle,SourceBundleMember},os::compiler_retry::{service::RebuildService,publication::{CompilerPublicationReceipt,consumer::{CompilerStoragePolicy,PersistentDependency,PersistentLinkIdentity,LinkedCompilerReceipt}}}};
use std::{fs,io::Write,os::unix::fs::{DirBuilderExt,OpenOptionsExt},time::Instant};
struct Export{directory:PathBuf,artifact:u64,manifest:Option<Manifest>,dependency:Option<(PersistentDependency,Id)>}
impl CompilerStoragePolicy for Export{
 fn bind_link(&mut self,r:&LinkedCompilerReceipt<'_>,c:Caller)->Result<PersistentLinkIdentity,ap::Error>{
  if c!=caller() || r.dependencies.len()!=1 || r.image.bytes.is_empty(){return Err(ap::Error::Authority)}
  Ok(PersistentLinkIdentity{anchor:1,installation:1,artifact:self.artifact,generation:1,image:self.artifact+1,metadata:self.artifact+2,dependencies:self.artifact+3,provenance:self.artifact+4})
 }
 fn bind_module(&mut self,r:&CompilerPublicationReceipt<'_>,b:&[u8],i:usize)->Result<PersistentDependency,ap::Error>{
  if i!=0 || r.length!=b.len()as u64 || self.dependency.is_some(){return Err(ap::Error::Authority)}
  let d=PersistentDependency{anchor:1,installation:1,artifact:self.artifact+5,generation:1,provenance:self.artifact+6};
  let hash=hash::bytes(b).map_err(|_|ap::Error::Authority)?;
  let mut f=fs::OpenOptions::new().write(true).create_new(true).mode(0o600).open(self.directory.join("module.aom")).map_err(|_|ap::Error::BackendUnavailable)?;
  f.write_all(b).and_then(|_|f.sync_all()).map_err(|_|ap::Error::BackendUnavailable)?;self.dependency=Some((d,hash));Ok(d)
 }
 fn current_binding(&mut self,m:Manifest,d:&[PersistentDependency])->Verdict{
  let Some((dep,hash))=self.dependency else{return Verdict::Invalid};
  if d!=[dep] || m.anchor!=1 || m.installation!=1 || m.artifact!=self.artifact || self.manifest.is_some_and(|old|old!=m){return Verdict::Invalid}
  let valid=fs::read(self.directory.join("module.aom")).ok().and_then(|b|hash::bytes(&b).ok())==Some(hash);
  if valid{self.manifest=Some(m);Verdict::Valid}else{Verdict::Invalid}
 }
 fn authorize(&mut self,s:Scope)->Verdict{if self.manifest==Some(s.manifest) && s.caller==caller(){Verdict::Valid}else{Verdict::Invalid}}
}
fn compile(s:&mut RebuildService,source:&[u8],exec:&DeveloperExecutionAuthority,auth:&RebuildPublicationAuthority)->Result<u64,String>{
 let bundle=SourceBundle::new("main.c",[SourceBundleMember::new("main.c",source.to_vec()).map_err(err)?]).map_err(err)?;
 let job=s.submit(&bundle,0x40000,1_000_000_000,exec,auth)?;let start=Instant::now();let mut last=start;
 let module=loop{if start.elapsed()>Duration::from_secs(300){return Err("offline compiler deadline".into())}if let Some(epoch)=s.poll(job,exec,auth)?{break epoch}if last.elapsed()>Duration::from_secs(5){eprintln!("Boot image compilation: {}s",start.elapsed().as_secs());last=Instant::now();}};
 s.link(&[module],exec,auth)
}
fn manifest(m:Manifest)->String{format!("{{\"anchor\":{},\"installation\":{},\"artifact\":{},\"generation\":{},\"role\":{},\"profile\":{},\"size\":{},\"image\":{},\"metadata\":{},\"dependencies\":{},\"provenance\":{}}}",m.anchor,m.installation,m.artifact,m.generation,m.role,m.profile,m.size,m.image,m.metadata,m.dependencies,m.provenance)}
fn build(path:&Path)->Result<(),String>{
 fs::DirBuilder::new().mode(0o700).create(path).map_err(err)?;
 let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
 let lineage=cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),include_bytes!("../../../userspace/system/compiler/ankacc2_stage3.c"),include_bytes!("../../../userspace/system/compiler/ankapp.c"),include_bytes!("../../../userspace/system/compiler/ankald.c")).map_err(err)?;
 let mut compiler=RebuildService::new(&lineage,&exec)?;
 // The initial guest deliberately exercises a multi-range download before exit.
 let source=format!("int main(){{int value=0;{}return value-54;}}\n","value=value+1;".repeat(96));
 let mut entries=Vec::new();
 for(name,bytes,artifact)in [("bootstrap",include_bytes!("../../../userspace/bin/storage_download.c").as_slice(),100),("target",source.as_bytes(),200)]{
  let epoch=compile(&mut compiler,bytes,&exec,&auth)?;
  let dir=path.join(name);let mut backend=store::ArtifactStore::create(&dir,1,1,1,limits(),store::Selection{revision:1,artifact:0,generation:0}).map_err(err)?;
  let mut policy=Export{directory:dir.clone(),artifact,manifest:None,dependency:None};
  compiler.kernel.persist_linked_compiler_publication(epoch,&mut backend,caller(),1,1,&mut policy).map_err(err)?;drop(backend);
  let m=policy.manifest.ok_or("missing exported manifest")?;let b=fs::read(dir.join("artifact.bytes")).map_err(err)?;
  store::retrieval::StoredEnvelope::decode(&b,m).map_err(err)?;let h=hex(hash::bytes(&b)?);let dh=hex(policy.dependency.ok_or("missing module")?.1);
  entries.push(format!("\"{name}\":{{\"manifest\":{},\"sha256\":\"{h}\",\"module_sha256\":\"{dh}\"}}",manifest(m)));
 }
 drop(compiler);drop(lineage);
 let data=format!("{{\"schema\":1,\"profile\":\"anka-cc2-boot-images-v1\",\"expected_exit\":42,{}}}",entries.join(","));
 let mut f=fs::OpenOptions::new().write(true).create_new(true).mode(0o600).open(path.join("images.json")).map_err(err)?;f.write_all(data.as_bytes()).and_then(|_|f.sync_all()).map_err(err)?;fs::File::open(path).map_err(err)?.sync_all().map_err(err)?;Ok(())
}
pub(super) fn command(args:&[String])->i32{
 if args==["--help"]{println!("Usage: anka boot-image --directory NEW_DIRECTORY\nOffline CC2 compilation and durable export of a download bootstrap and initial exit-42 guest. No enrollment, authority grant or boot.");return 0}
 if args.len()!=2 || args[0]!="--directory"{eprintln!("Image arguments rejected.");return 1}
 match build(Path::new(&args[1])){Ok(())=>{println!("Precompiled boot images retained. Install and authorize them explicitly before boot.");0},Err(e)=>{eprintln!("Offline image preparation failed: {e}. Preserve partial output; choose a new directory for a fresh build.");1}}
}
