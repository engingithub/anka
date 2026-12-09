//! Explicit local lab; actual protected guest C creates and navigates the tree.
use super::{authority_persistence::{Error,Verdict,ordinary_file::{self,directories as dr,snapshots as fs129}},
    dev_runner::DeveloperExecutionAuthority,compiler_adapter::RebuildPublicationAuthority,
    source_bundle::{SourceBundle,SourceBundleMember},cc2_fixed_point::Cc2FixedPointWitness,
    userspace_rebuild::{rebuild_protected_application,RebuiltApplication},os::{ProcessResult,guest_directories::Binding}};
use std::{path::Path,io::{Read,Write}};
pub(crate) fn namespace()->ordinary_file::Namespace{ordinary_file::Namespace{anchor:132,installation:1,directory:1,object:1,policy:1}}
pub(crate) struct Lab;
impl dr::Evidence for Lab{
    fn authorize(&mut self,s:dr::Scope<'_>)->Verdict{
        if s.namespace==namespace() && s.session>0 && s.actor.caller.owner>0 && s.actor.caller.incarnation>0 && s.actor.executor>0 && s.actor.execution>0
            && s.directory>0 && s.rights&!dr::ALL==0{Verdict::Valid}else{Verdict::Invalid}
    }
    fn file(&mut self,s:fs129::Scope<'_>)->Verdict{
        if s.namespace.anchor==132 && s.namespace.installation==1 && s.namespace.policy==1 && s.namespace.directory==1 && s.namespace.object>1
            && s.name=="data" && s.session>0 && s.actor.caller.owner>0 && s.actor.caller.incarnation>0 && s.actor.executor>0 && s.actor.execution>0
            && s.rights&!(ordinary_file::READ|ordinary_file::WRITE|ordinary_file::CREATE|ordinary_file::LOOKUP)==0{Verdict::Valid}else{Verdict::Invalid}
    }
}
pub(crate) fn application(p:&Cc2FixedPointWitness,exec:&DeveloperExecutionAuthority,source:&[u8])->Result<RebuiltApplication,String>{
    let bundle=SourceBundle::new("/bin/directory.c",[
        SourceBundleMember::new("/bin/directory.c",source.to_vec()).map_err(|e|format!("{e:?}"))?,
        SourceBundleMember::new("/include/anka/file.h",include_bytes!("../../userspace/include/anka/file.h").to_vec()).map_err(|e|format!("{e:?}"))?,
        SourceBundleMember::new("/include/anka/directory.h",include_bytes!("../../userspace/include/anka/directory.h").to_vec()).map_err(|e|format!("{e:?}"))?,
        SourceBundleMember::new("/include/anka/file_tools.h",include_bytes!("../../userspace/include/anka/file_tools.h").to_vec()).map_err(|e|format!("{e:?}"))?,
        SourceBundleMember::new("/include/stdlib.h",include_bytes!("../../userspace/include/stdlib.h").to_vec()).map_err(|e|format!("{e:?}"))?,
    ]).map_err(|e|format!("{e:?}"))?;
    rebuild_protected_application(p,&bundle,Some(exec),Some(&RebuildPublicationAuthority::provision())).map_err(|e|format!("guest compile/link: {e:?}"))
}
pub(crate) fn run(mode:&str,path:&Path,profile:dr::Profile)->Result<(),String>{
    if mode=="inspect"{
        let s=dr::Store::open_existing(path,namespace(),profile).map_err(|e|format!("recovery: {e:?}"))?;
        let u=s.usage().map_err(|e|format!("usage: {e:?}"))?;
        println!("{{\"profile\":\"dr132-r1-lab\",\"nodes\":{},\"revision\":{},\"reserved_bytes\":{}}}",u.nodes,u.revision,u.reserved_bytes);return Ok(())
    }
    let exec=DeveloperExecutionAuthority::provision();let producer=super::guest_files_demo::producer(&exec)?;
    let source=match mode{"exercise"=>include_bytes!("../../userspace/bin/directory_lifecycle.c").as_slice(),"wc"=>include_bytes!("../../userspace/bin/wc.c").as_slice(),_=>include_bytes!("../../userspace/bin/cat.c").as_slice()};
    let mut app=application(&producer,&exec,source)?;
    let store=if mode=="exercise"{dr::Store::provision(path,namespace(),profile)}else{dr::Store::open_existing(path,namespace(),profile)}.map_err(|e|format!("namespace: {e:?}"))?;
    let supplied=if mode=="exercise"{Vec::new()}else{[b"left".as_slice(),b"right".as_slice(),b"note".as_slice()].into_iter().map(dr::Name::new).collect::<Result<Vec<_>,_>>().map_err(|e|format!("{e:?}"))?};
    let rights=if mode=="exercise"{dr::ALL}else{dr::LOOKUP};
    let file_rights=if mode=="exercise"{ordinary_file::READ|ordinary_file::WRITE}else{ordinary_file::READ};
    let binding=Binding::new(store,rights,file_rights,Box::new(Lab),supplied).map_err(|e|format!("binding: {e:?}"))?;
    let report=app.run_with_directories(Some(&exec),binding).map_err(|e|format!("guest: {e:?}"))?;
    std::io::stdout().write_all(&report.byte_output).map_err(|e|e.to_string())?;
    if report.child_result!=ProcessResult::Exited(0){return Err(format!("guest result: {:?}",report.child_result))}
    let expected=if mode=="wc"{b"1 7\n".as_slice()}else{b"Anka64\n".as_slice()};
    if report.byte_output!=expected{return Err(format!("unexpected output: {} bytes",report.byte_output.len()))}Ok(())
}
pub fn command(args:&[String])->i32{
    if args.len()==1 && matches!(args[0].as_str(),"-h"|"--help"){
        println!("Usage: anka directories-demo exercise|cat|wc|inspect --directory PATH --profile FILE --file-profile FILE --lab-authority\nexercise creates a NEW DR132 namespace through protected guest C. cat/wc resolve left/right/note under explicit lab grants. inspect reopens/reconciles the namespace without compiling. No existing single-file store migration.");return 0
    }
    if args.len()!=8 || !matches!(args[0].as_str(),"exercise"|"cat"|"wc"|"inspect") || args[1]!="--directory" || args[3]!="--profile" || args[5]!="--file-profile" || args[7]!="--lab-authority"{
        eprintln!("See directories-demo --help; explicit lab authority required.");return 2
    }
    let result=(||->Result<(),String>{
        let read=|p:&str|->Result<String,String>{let mut s=String::new();std::fs::File::open(p).map_err(|e|e.to_string())?.take(4097).read_to_string(&mut s).map_err(|e|e.to_string())?;Ok(s)};
        let file=fs129::Profile::parse(&read(&args[6])?).map_err(|e:Error|format!("file profile: {e:?}"))?;
        let profile=dr::Profile::parse(&read(&args[4])?,file).map_err(|e:Error|format!("directory profile: {e:?}"))?;
        run(&args[0],Path::new(&args[2]),profile)
    })();match result{Ok(())=>0,Err(e)=>{eprintln!("Directory witness refused: {e}. Preserve any uncertain store; do not retry a mutation.");1}}
}
#[cfg(test)] mod tests;
