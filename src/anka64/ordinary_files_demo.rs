//! OF128-R1 host-side lab witness. No guest C execution, real credentials,
//! installed selection, enrollment provider or boot operation is involved.
use super::authority_persistence::{Error,Verdict,ordinary_file::{OrdinaryFileStore,Namespace,Caller,Limits,Evidence,Scope,READ,WRITE,LOOKUP,CREATE}};
use std::path::Path;
const NAME:&str="hello.txt";
const CONTENT:&[u8]=b"Hello from an ordinary Anka64 file.\n";
fn namespace()->Namespace {Namespace{anchor:128,installation:1,directory:1,policy:1,object:1}}
fn caller()->Caller {Caller{owner:1,incarnation:1}}
fn limits()->Limits {Limits{max_payload:65536,window:4096,owner_bytes:1048576,total_bytes:1048576,other_bytes:0,max_versions:32,work:1000}}
/// Explicit narrow synthetic authority. Only this lab command constructs it.
/// Production requires a separate trust-anchor adapter, not this verifier.
struct LabAuthority;
impl Evidence for LabAuthority {
    fn authorize(&mut self,s:Scope<'_>)->Verdict {
        if s.namespace==namespace() && s.caller==caller() && s.session!=0 && s.name==NAME
            && s.required_rights&!(READ|WRITE|LOOKUP|CREATE)==0 {Verdict::Valid} else {Verdict::Invalid}
    }
}
fn read_and_check(store:&mut OrdinaryFileStore,e:&mut LabAuthority)->Result<(),Error> {
    let h=store.open_file(NAME,READ,caller(),e)?;
    let mut out=[0u8;128];let r=store.read(&h,caller(),&mut out,128,e)?;
    if r.eof || &out[..r.bytes]!=CONTENT {return Err(Error::CorruptRecord)}
    let eof=store.read(&h,caller(),&mut out,128,e)?;
    if !eof.eof || eof.bytes!=0 {return Err(Error::CorruptRecord)}
    store.close(&h,caller())?;Ok(())
}
fn run(mode:&str,path:&Path)->Result<(),Error> {
    let mut e=LabAuthority;
    let mut store=if mode=="exercise" {
        OrdinaryFileStore::provision(path,namespace(),limits())?
    } else {OrdinaryFileStore::open_existing(path,namespace(),limits())?};
    if mode=="exercise" {
        store.create_file(NAME,1,caller(),&mut e)?;println!("PASS create empty ordinary file");
        let h=store.open_file(NAME,READ|WRITE,caller(),&mut e)?;
        store.write(&h,caller(),2,1,CONTENT,&mut e)?;println!("PASS write committed bytes");
        store.sync(&h,caller(),&mut e)?;
        store.close(&h,caller())?;println!("PASS close");
        read_and_check(&mut store,&mut e)?;println!("PASS reopen and read exact bytes, then EOF");
    } else {read_and_check(&mut store,&mut e)?;println!("PASS fresh-process reopen and read exact bytes, then EOF");}
    let result=store.outcome(2,caller(),&mut e)?;let usage=store.usage()?;
    if !result.committed || result.revision!=2 || result.length!=CONTENT.len() as u64 {return Err(Error::CorruptRecord)}
    println!("{{\"profile\":\"of128-r1-host-lab\",\"status\":\"passed\",\"mode\":\"{}\",\"anchor\":{},\"installation\":{},\"object\":{},\"generation\":{},\"revision\":{},\"bytes\":{},\"owner_charged\":{},\"guest_c\":false,\"lab_authority\":true}}",
        mode,result.identity.anchor,result.identity.installation,result.identity.object,result.identity.generation,result.revision,result.length,usage.owner);
    Ok(())
}
pub fn command(args:&[String])->i32 {
    if args.len()==1 && matches!(args[0].as_str(),"--help"|"-h") {
        println!("Usage: anka ordinary-files-demo exercise|read --directory PATH --lab-authority\nHost-side lab witness only. exercise requires a NEW private directory; read requires its existing durable record. No guest C or real trust-anchor integration.");return 0;
    }
    // Deliberately strict: no implicit path, production mode or authority fallback.
    if args.len()!=4 || !matches!(args[0].as_str(),"exercise"|"read") || args[1]!="--directory" || args[2].is_empty() || args[3]!="--lab-authority" {
        eprintln!("Expected exercise|read --directory PATH --lab-authority; see --help.");return 2;
    }
    match run(&args[0],Path::new(&args[2])) {Ok(())=>0,Err(e)=>{eprintln!("Ordinary-file witness refused ({e:?}). Preserve this directory; do not repeat an uncertain mutation.");1}}
}
