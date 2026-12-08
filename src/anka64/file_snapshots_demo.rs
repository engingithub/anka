//! FS129-R1 deterministic host-client interleaving and fresh-process witness.
//! Explicit synthetic lab authority; no guest API, Keycloak or installed state.
use super::authority_persistence::{Error,Verdict,ordinary_file::{Namespace,Caller,READ,WRITE,LOOKUP,CREATE,snapshots::{Store,Profile,Actor,Evidence,Scope}}};
use std::{path::Path,io::Read};
fn namespace()->Namespace{Namespace{anchor:129,installation:1,directory:1,policy:1,object:1}}
fn actor(n:u64)->Actor{Actor{caller:Caller{owner:n,incarnation:1},executor:n,execution:1}}
struct Lab;
impl Evidence for Lab{fn authorize(&mut self,s:Scope<'_>)->Verdict{
    if s.namespace==namespace() && (1..=3).contains(&s.actor.caller.owner) && s.actor==actor(s.actor.caller.owner)
        && s.session!=0 && s.name=="note.txt" && s.rights&!(READ|WRITE|LOOKUP|CREATE)==0 {Verdict::Valid}else{Verdict::Invalid}
}}
fn profile(path:&Path)->Result<Profile,Error>{
    let mut text=String::new();std::fs::File::open(path).map_err(|_|Error::InvalidRequest)?.take(4097).read_to_string(&mut text).map_err(|_|Error::InvalidRequest)?;
    Profile::parse(&text)
}
fn run(mode:&str,path:&Path,p:Profile)->Result<(),Error>{
    let mut e=Lab;
    // These are witness requirements; smaller valid profiles remain supported by the service.
    if p.handles<3 || p.operations<2 || p.versions<2 || p.window<6 {return Err(Error::Capacity)}
    let mut s=if mode=="exercise"{Store::provision(path,namespace(),p)?}else{Store::open_existing(path,namespace(),p)?};
    if mode=="exercise"{
        s.create_file("note.txt",1,actor(1),&mut e)?;
        let writer=s.open_file("note.txt",READ|WRITE,actor(1),&mut e)?;
        s.write(&writer,actor(1),2,1,b"abcdef",&mut e)?;s.seek(&writer,actor(1),0,&mut e)?;s.reclaim(1)?;
        let reader=s.open_file("note.txt",READ,actor(2),&mut e)?;let mut old=[0;6];
        let mut ticket=s.begin_read(&reader,actor(2),&mut old,6,None,&mut e)?;
        s.close(&reader,actor(2))?;println!("PASS close retains admitted snapshot read");
        s.write(&writer,actor(1),3,2,b"NEW",&mut e)?;println!("PASS writer publishes new version");
        if s.reclaim(2)!=Err(Error::Conflict){return Err(Error::CorruptRecord)}println!("PASS pinned old version cannot be reclaimed");
        let fresh=s.open_file("note.txt",READ,actor(3),&mut e)?;let mut new=[0;6];
        s.read(&fresh,actor(3),&mut new,6,None,&mut e)?;if &new!=b"NEWdef"{return Err(Error::CorruptRecord)}println!("PASS later open reads new version");
        s.finish_read(&mut ticket,actor(2),&mut e)?;drop(ticket);if &old!=b"abcdef"{return Err(Error::CorruptRecord)}println!("PASS admitted reader completes from old version after close");
        let before=s.usage()?;s.reclaim(2)?;let after=s.usage()?;
        if after.versions!=1 || before.owner<=after.owner || before.owner-after.owner!=before.global-after.global{return Err(Error::CorruptRecord)}
        println!("PASS final pin release permits durable deletion and exact refund");
        s.close(&writer,actor(1))?;s.close(&fresh,actor(3))?;
    }else{
        let h=s.open_file("note.txt",READ,actor(3),&mut e)?;let mut b=[0;6];s.read(&h,actor(3),&mut b,6,None,&mut e)?;
        if &b!=b"NEWdef"{return Err(Error::CorruptRecord)}s.close(&h,actor(3))?;println!("PASS fresh process reads retained published version");
    }
    let outcome=s.outcome(3,actor(1),&mut e)?;let u=s.usage()?;
    if !outcome.committed || outcome.revision!=3 || outcome.length!=6 || u.versions!=1{return Err(Error::CorruptRecord)}
    println!("{{\"profile\":\"fs129-r1-host-lab\",\"status\":\"passed\",\"mode\":\"{}\",\"revision\":{},\"bytes\":{},\"versions\":{},\"owner_charged\":{},\"work_remaining\":{},\"handles_capacity\":{},\"operations_capacity\":{},\"versions_capacity\":{},\"guest_c\":false,\"lab_authority\":true}}",mode,outcome.revision,outcome.length,u.versions,u.owner,u.remaining_work,p.handles,p.operations,p.versions);
    Ok(())
}
pub fn command(args:&[String])->i32{
    if args.len()==1 && matches!(args[0].as_str(),"--help"|"-h"){
        println!("Usage: anka file-snapshots-demo exercise|read --directory PATH --profile FILE --lab-authority\nHost Rust clients and synthetic authority only. exercise exclusively provisions a NEW directory; read reopens an existing FS129 store with its exact profile. No automatic migration or retry.");return 0;
    }
    if args.len()!=6 || !matches!(args[0].as_str(),"exercise"|"read") || args[1]!="--directory" || args[2].is_empty() || args[3]!="--profile" || args[4].is_empty() || args[5]!="--lab-authority"{
        eprintln!("Expected exercise|read --directory PATH --profile FILE --lab-authority; see --help.");return 2;
    }
    let result=profile(Path::new(&args[4])).and_then(|p|run(&args[0],Path::new(&args[2]),p));
    match result{Ok(())=>0,Err(e)=>{eprintln!("Snapshot-file witness refused ({e:?}). Preserve state; do not retry an uncertain mutation.");1}}
}
