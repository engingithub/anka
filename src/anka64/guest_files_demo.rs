//! Actual protected C execution over an explicitly provisioned host-local FS129
//! store. Synthetic lab authority is opt-in; no installed boot state is used.
use super::{authority_persistence::{Error,Verdict,ordinary_file::{Namespace,READ,WRITE,LOOKUP,CREATE,
    snapshots::{Profile,Store,Evidence,Scope}}},dev_runner::DeveloperExecutionAuthority,
    compiler_adapter::RebuildPublicationAuthority,source_bundle::{SourceBundle,SourceBundleMember},
    cc2_fixed_point::{witness_cc2_fixed_point,Cc2FixedPointWitness},userspace_rebuild::{rebuild_protected_application,RebuiltApplication},
    os::{ProcessResult,guest_files::Binding}};
use std::{path::Path,io::{Read,Write}};
pub(crate) fn namespace()->Namespace {Namespace{anchor:130,installation:1,directory:1,policy:1,object:1}}
pub(crate) struct Lab;
impl Evidence for Lab {fn authorize(&mut self,s:Scope<'_>)->Verdict {
    if s.namespace==namespace() && s.name=="guest-note.txt" && s.session!=0
        && s.actor.caller.owner!=0 && s.actor.caller.incarnation!=0
        && s.actor.executor!=0 && s.actor.execution!=0 && s.rights&!(READ|WRITE|LOOKUP|CREATE)==0 {
        Verdict::Valid
    }else{Verdict::Invalid}
}}
pub(crate) fn producer(exec:&DeveloperExecutionAuthority)->Result<Cc2FixedPointWitness,String> {
    witness_cc2_fixed_point(Some(exec),include_bytes!("../../userspace/system/compiler/ankacc2_stage3.c"),
        include_bytes!("../../userspace/system/compiler/ankapp.c"),include_bytes!("../../userspace/system/compiler/ankald.c"))
        .map_err(|e|format!("compiler: {e:?}"))
}
pub(crate) fn application(p:&Cc2FixedPointWitness,exec:&DeveloperExecutionAuthority,source:&[u8])->Result<RebuiltApplication,String> {
    let bundle=SourceBundle::new("/bin/file.c",[
        SourceBundleMember::new("/bin/file.c",source.to_vec()).map_err(|e|format!("{e:?}"))?,
        SourceBundleMember::new("/include/anka/file.h",include_bytes!("../../userspace/include/anka/file.h").to_vec()).map_err(|e|format!("{e:?}"))?,
        SourceBundleMember::new("/include/anka/file_tools.h",include_bytes!("../../userspace/include/anka/file_tools.h").to_vec()).map_err(|e|format!("{e:?}"))?,
        SourceBundleMember::new("/include/stdlib.h",include_bytes!("../../userspace/include/stdlib.h").to_vec()).map_err(|e|format!("{e:?}"))?,
    ]).map_err(|e|format!("{e:?}"))?;
    let publication=RebuildPublicationAuthority::provision();
    rebuild_protected_application(p,&bundle,Some(exec),Some(&publication)).map_err(|e|format!("guest compile/link: {e:?}"))
}
fn run(mode:&str,path:&Path,profile:Profile)->Result<(),String> {
    let tool=matches!(mode,"cat"|"wc");
    if tool && profile.window<256 {return Err("file tools need window >=256".into())}
    if profile.window<16 || profile.versions<2 {return Err("witness needs window >=16 and versions >=2".into())}
    let exec=DeveloperExecutionAuthority::provision();
    let p=producer(&exec)?;
    let source=match mode {
        "exercise"=>include_bytes!("../../userspace/bin/file_lifecycle.c").as_slice(),
        "cat"=>include_bytes!("../../userspace/bin/cat.c").as_slice(),
        "wc"=>include_bytes!("../../userspace/bin/wc.c").as_slice(),
        _=>include_bytes!("../../userspace/bin/file_readback.c").as_slice(),
    };
    // Compilation precedes store creation. The guest, not this command, creates
    // the named file and performs all lifecycle operations.
    let mut app=application(&p,&exec,source)?;
    let store=if mode=="exercise" {Store::provision(path,namespace(),profile)}
        else {Store::open_existing(path,namespace(),profile)}.map_err(|e|format!("store: {e:?}"))?;
    let rights=if mode=="exercise" {READ|WRITE|LOOKUP|CREATE}else{READ|LOOKUP};
    let binding=Binding::new(store,"guest-note.txt",rights,Box::new(Lab)).map_err(|e|format!("binding: {e:?}"))?;
    let report=app.run_with_files(Some(&exec),binding).map_err(|e|format!("guest execution: {e:?}"))?;
    if tool {
        // Preserve exact binary output, including an accepted prefix on failure.
        // Status and diagnostics belong on stderr, never in the tool data.
        let stdout=std::io::stdout();let mut out=stdout.lock();
        out.write_all(&report.byte_output).and_then(|_|out.flush()).map_err(|e|format!("output: {e}"))?;
        if report.child_result!=ProcessResult::Exited(0) {return Err(format!("{mode}: {:?}",report.child_result))}
        return Ok(())
    }
    if report.child_result!=ProcessResult::Exited(0) || report.byte_output!=b"Anka64\n" {
        return Err(format!("guest result {:?}; output length {}",report.child_result,report.byte_output.len()))
    }
    println!("PASS protected guest {}",if mode=="exercise" {"create -> write -> close -> reopen -> read"}else{"fresh-process read of retained bytes"});
    println!("{{\"profile\":\"gf130-r1-guest-lab\",\"status\":\"passed\",\"mode\":\"{mode}\",\"guest_c\":true,\"lab_authority\":true,\"bytes\":7}}");Ok(())
}
pub fn command(args:&[String])->i32 {
    if args.len()==1 && matches!(args[0].as_str(),"--help"|"-h") {
        println!("Usage: anka guest-files-demo exercise|read|cat|wc --directory PATH --profile FILE --lab-authority\nCompiles guest C using the guest compiler. exercise provisions a NEW FS129 store; the guest creates the file. read reopens with the exact profile. cat/wc reopen guest-note.txt with READ|LOOKUP and emit only guest bytes. Tools need window >=256; cat capture is bounded at 65536 bytes. Synthetic local authority only; no automatic retry.");return 0
    }
    if args.len()!=6 || !matches!(args[0].as_str(),"exercise"|"read"|"cat"|"wc") || args[1]!="--directory" || args[2].is_empty()
        || args[3]!="--profile" || args[4].is_empty() || args[5]!="--lab-authority" {eprintln!("See guest-files-demo --help; explicit lab authority required.");return 2}
    let result=(||->Result<(),String>{let mut text=String::new();std::fs::File::open(&args[4]).map_err(|e|e.to_string())?
        .take(4097).read_to_string(&mut text).map_err(|e|e.to_string())?;
        let profile=Profile::parse(&text).map_err(|e:Error|format!("profile: {e:?}"))?;
        run(&args[0],Path::new(&args[2]),profile)})();
    match result {Ok(())=>0,Err(e)=>{eprintln!("Guest file witness refused: {e}. Preserve state; do not retry an uncertain mutation.");1}}
}
#[cfg(test)] mod tests;

#[cfg(test)] mod file_tools_tests;
