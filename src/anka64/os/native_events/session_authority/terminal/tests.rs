use super::*;
use crate::anka64::os::{ProcessResult,SYS_NATIVE_EVENT};
use crate::anka64::guest_compiler::{install_trap_handler,seal_code_object};
use crate::anka64::pointer_frames::{ValidatedPointerProgram,FrameManifest};
use super::super::super::super::{Fabric,Anka64Core,AgentId,AgentKind,CoreId,Asm64,R0,R1,R2,R3,R4,R5,R8,R9};
const WHOLE:u64=ADMIT|REMOVE|CLOSE|DELEGATE|REVOKE|COLLECT;
const MEMBER:u64=ATTACH|BIND|RECEIVE|DELEGATE|REVOKE|COLLECT;
const ROUTE:u64=EMIT|DETACH|DELEGATE|REVOKE|COLLECT;

fn machine()->Kernel{
    let mut k=Kernel::new(Fabric::new(0x400000));
    k.configure_native_events(super::super::super::Policy::selected().unwrap()).unwrap();
    k.configure_session_authority(Policy::selected().unwrap()).unwrap();
    k
}
fn spawn(k:&mut Kernel)->ProcessKey{
    let domain=k.fabric.create_domain();
    let agent=AgentId(k.next_agent);k.next_agent+=1;
    k.fabric.register_agent(agent,AgentKind::Cpu(CoreId(0)),domain);
    k.spawn(Anka64Core::new(agent,domain))
}
fn actor(k:&mut Kernel,key:ProcessKey)->Actor{
    let subject=k.sm_new_subject().unwrap();k.sm_register_actor(subject,key).unwrap()
}
struct Fixture{
    k:Kernel,source:Actor,receiver:Actor,s:Id,root:Id,src:Id,dst:Id,
    member_grant:Id,receive:Id,route:Route,emit:Id,bindings:[Id;3],adapter:TerminalAdapter,
}
fn setup(mut k:Kernel,receiver_key:ProcessKey)->Fixture{
    let source_key=spawn(&mut k);
    let source=actor(&mut k,source_key);let receiver=actor(&mut k,receiver_key);
    let (s,root)=k.sm_create_session(source,WHOLE).unwrap();
    let src=k.sm_admit_member(source,s,root,source.subject()).unwrap();
    let dst=k.sm_admit_member(source,s,root,receiver.subject()).unwrap();
    let member_grant=k.sm_issue_root(source,source,Scope::Member(s,src),MEMBER).unwrap();
    let receive=k.sm_issue_root(source,receiver,Scope::Member(s,dst),MEMBER).unwrap();
    let transport=k.sm_provision_transport(source,s,src,source).unwrap();
    let route=k.sm_attach(source,s,src,member_grant,transport).unwrap();
    let emit=k.sm_issue_root(source,source,Scope::Route(route),ROUTE).unwrap();
    let bindings=[GEOMETRY,ATTENTION,INPUT_BYTE].map(|kind|
        k.sm_bind(source,s,src,member_grant,dst,receiver,receive,kind,Delivery::CurrentOnly).unwrap());
    let adapter=TerminalAdapter::admit(&mut k,route,emit,receiver,dst,receive,bindings).unwrap();
    Fixture{k,source,receiver,s,root,src,dst,member_grant,receive,route,emit,bindings,adapter}
}
fn fixture()->Fixture{let mut k=machine();let p=spawn(&mut k);setup(k,p)}
fn begin(f:&mut Fixture,armed:bool)->ReadTicket{
    let b=f.adapter.guest_binding();
    f.k.native_post(f.receiver.process(),b.request,if armed{1}else{0}).unwrap();
    f.adapter.accept_request(&mut f.k).unwrap().unwrap()
}
fn result(f:&mut Fixture)->(u64,u64){
    let b=f.adapter.guest_binding();
    let o=f.k.native_peek(f.receiver.process(),b.result).unwrap().1.unwrap();
    let r=f.k.native_take(f.receiver.process(),b.result,o.sequence).unwrap();
    (r.value>>32,r.value&0xffff_ffff)
}
#[test]
fn sa148_terminal_latest_exact_route_and_receive_only(){
    let mut f=fixture();let b=f.adapter.guest_binding();
    assert_eq!(f.k.native_post(f.receiver.process(),b.geometry,999),Err(Error::Denied));
    assert_eq!(f.k.native_peek(f.source.process(),b.geometry),Err(Error::Denied));
    f.adapter.geometry(&mut f.k,f.route,80).unwrap();
    f.adapter.geometry(&mut f.k,f.route,120).unwrap();
    let o=f.k.native_peek(f.receiver.process(),b.geometry).unwrap().1.unwrap();
    assert_eq!(o.value,120);assert_eq!(o.sequence,2);assert_eq!(o.source,f.source.process());
    assert_eq!(f.k.native_take(f.receiver.process(),b.geometry,1),Err(Error::Stale));
    assert_eq!(f.k.native_take(f.receiver.process(),b.geometry,2).unwrap().value,120);
    assert_eq!(f.adapter.attention(&mut f.k,f.route,None),Ok(false));
    let a=f.k.native_peek(f.receiver.process(),b.attention).unwrap().1.unwrap();
    assert_eq!(a.source,f.source.process());
    assert_eq!(f.k.native_take(f.receiver.process(),b.attention,a.sequence).unwrap(),a);
    assert!(f.k.native_peek(f.receiver.process(),b.wake).unwrap().1.is_some());
}
#[test]
fn sa148_terminal_detach_reattach_and_revocation_exact(){
    let mut f=fixture();let b=f.adapter.guest_binding();
    f.adapter.geometry(&mut f.k,f.route,80).unwrap();
    assert_eq!(f.k.sm_transport_lost(f.route,TransportLoss::ReceiveEof),Ok(false));
    assert_eq!(f.k.native_peek(f.receiver.process(),b.geometry).unwrap().1.unwrap().value,80);
    assert_eq!(f.k.sm_transport_lost(f.route,TransportLoss::WholeLink),Ok(true));
    // Even before the host service sees the detach, the native observation
    // itself is denied by the underlying exact SM projection.
    assert!(f.k.native_peek(f.receiver.process(),b.geometry).is_err());
    assert!(f.k.native_take(f.receiver.process(),b.geometry,1).is_err());
    f.adapter.service_cut(&mut f.k).unwrap();
    assert!(f.adapter.geometry(&mut f.k,f.route,999).is_err());
    let old=f.adapter;assert!(old.retire(&mut f.k).is_ok());
    let transport=f.k.sm_provision_transport(f.source,f.s,f.src,f.source).unwrap();
    let route=f.k.sm_reattach(f.source,f.route,f.member_grant,transport).unwrap();
    let emit=f.k.sm_issue_root(f.source,f.source,Scope::Route(route),ROUTE).unwrap();
    let mut adapter=TerminalAdapter::admit(&mut f.k,route,emit,f.receiver,f.dst,f.receive,f.bindings).unwrap();
    let new=adapter.guest_binding();assert_eq!(new.epoch,b.epoch+1);assert_ne!(new.geometry,b.geometry);
    assert!(adapter.geometry(&mut f.k,f.route,999).is_err());
    assert!(f.k.native_peek(f.receiver.process(),new.geometry).unwrap().1.is_none());
    adapter.geometry(&mut f.k,route,100).unwrap();
    f.k.sm_revoke(f.source,f.s,f.member_grant,f.receive).unwrap_err(); // wrong revoker scope
    // Actual receiver grant explicitly retired by its holder's root authority.
    let revoker=f.k.sm_issue_root(f.source,f.source,Scope::Member(f.s,f.dst),REVOKE).unwrap();
    f.k.sm_revoke(f.source,f.s,revoker,f.receive).unwrap();
    assert!(f.k.native_peek(f.receiver.process(),new.geometry).is_err());
    adapter.service_cut(&mut f.k).unwrap();
    assert!(adapter.retire(&mut f.k).is_ok());
}
#[test]
fn sa148_terminal_real_protected_guest_wait_and_interrupt(){
    // Actual protected instructions issue the unchanged syscall 38 POST and
    // then WAIT. Host inserts only the exact trusted grant values in scalar
    // registers before execution; no fabricated trap or new syscall.
    let mut k=machine();
    let agent=AgentId(100);
    let (mut core,domain,text,_,_)=crate::anka64::os::tests::create_process(
        &mut k.fabric,agent,"sa148-terminal",0,0x10000,0x20000);
    k.fabric.register_agent(agent,AgentKind::Cpu(CoreId(0)),domain);
    k.next_agent=101;
    install_trap_handler(&mut k.fabric,0,0x4000);
    let mut asm=Asm64::new();asm.pframe(0);
    asm.movi(R0,SYS_NATIVE_EVENT as i32);asm.movi(R1,1);asm.mov(R2,R8);
    asm.movi(R3,1);asm.movi(R4,0);asm.movi(R5,0);asm.trap(0);
    let after_post=asm.here() as u64*4;
    asm.movi(R0,SYS_NATIVE_EVENT as i32);asm.movi(R1,4);asm.mov(R2,R9);
    asm.movi(R3,0);asm.movi(R4,1);asm.movi(R5,0);asm.trap(0);
    let after_wait=asm.here() as u64*4;asm.punframe();asm.ret();
    let bytes=asm.to_bytes();k.fabric.write_physical(0,&bytes);seal_code_object(&mut k.fabric,text,domain);
    let program=ValidatedPointerProgram::validate(&bytes,vec![FrameManifest{
        entry:0,end:bytes.len() as u64,size:16,exits:vec![after_wait],locals:vec![]}]).unwrap();
    core.admit_pointer_program(&mut k.fabric,program,0,0x20000,0x24000).unwrap();
    let p=k.spawn(core);let mut f=setup(k,p);
    let b=f.adapter.guest_binding();
    f.k.processes[p.slot].core.write_register(8,b.request);f.k.processes[p.slot].core.write_register(9,b.wake);
    f.k.run_process(p.slot,100);
    assert_eq!(f.k.processes[p.slot].core.pc,after_post);
    let ticket=f.adapter.accept_request(&mut f.k).unwrap().unwrap();
    f.k.run_process(p.slot,100);
    assert!(f.k.processes[p.slot].native_wait.is_some());
    assert!(!f.k.processes[p.slot].is_schedulable());
    assert_eq!(f.adapter.attention(&mut f.k,f.route,Some(ticket)),Ok(true));
    assert!(f.k.processes[p.slot].native_wait.is_some());
    assert!(f.k.native_peek(p,b.result).unwrap().1.is_none());
    f.adapter.settle_cancel(&mut f.k,ticket).unwrap();
    assert!(f.k.processes[p.slot].native_wait.is_none());
    assert_eq!(f.k.processes[p.slot].core.pc,after_wait);
    assert!(f.k.processes[p.slot].core.event_frames.is_empty());
    assert!(f.k.processes[p.slot].is_schedulable());
    assert_eq!(result(&mut f),(READ_INTERRUPTED,0));
    assert!(f.k.native_peek(p,b.attention).unwrap().1.is_none()); // no double callback
}
#[test]
fn sa148_terminal_commit_wins_and_stale_ticket_never_retargets(){
    let mut f=fixture();let first=begin(&mut f,true);
    f.adapter.commit_byte(&mut f.k,f.route,first,65).unwrap();
    f.adapter.publish_byte(&mut f.k,first).unwrap();
    assert_eq!(result(&mut f),(READ_VALUE,65));
    let second=begin(&mut f,true);assert_ne!(first,second);
    assert_eq!(f.adapter.attention(&mut f.k,f.route,Some(first)),Ok(false));
    assert!(!f.adapter.status(&f.k,second).unwrap().cancellation_requested);
    assert_eq!(f.adapter.attention(&mut f.k,f.route,Some(second)),Ok(true));
    f.adapter.commit_byte(&mut f.k,f.route,second,66).unwrap();
    assert!(f.adapter.settle_cancel(&mut f.k,second).is_err());
    f.adapter.publish_byte(&mut f.k,second).unwrap();
    assert_eq!(result(&mut f),(READ_VALUE|READ_ATTENTION,66));
}
#[test]
fn sa148_terminal_unarmed_and_independent_native_cancel(){
    let mut f=fixture();let t=begin(&mut f,false);
    assert_eq!(f.adapter.attention(&mut f.k,f.route,Some(t)),Ok(false));
    assert!(!f.adapter.status(&f.k,t).unwrap().cancellation_requested);
    let read=f.adapter.read.unwrap();
    f.k.sm_cancel_operation(f.source,f.s,t.operation,read.cancel).unwrap();
    f.adapter.settle_cancel(&mut f.k,t).unwrap();
    assert_eq!(result(&mut f),(READ_CANCELLED,0));
}
#[test]
fn sa148_terminal_completion_prepaid_despite_exhausted_native_work(){
    let mut f=fixture();let t=begin(&mut f,true);
    assert_eq!(f.adapter.attention(&mut f.k,f.route,Some(t)),Ok(true));
    let p=f.adapter.ports;
    let n=f.k.native_events.as_mut().unwrap();n.work=n.policy.global_work;
    f.adapter.settle_cancel(&mut f.k,t).unwrap();
    let n=f.k.native_events.as_ref().unwrap();
    assert_eq!(n.head(p.result).unwrap().1.value,READ_INTERRUPTED<<32);
    assert!(n.head(p.wake).is_some());
    assert!(f.adapter.read_ticket().is_none());
}
#[test]
fn sa148_terminal_death_no_implicit_session_close_and_cleanup(){
    let mut f=fixture();let t=begin(&mut f,true);
    f.k.finish_process(f.receiver.process().slot,ProcessResult::Forced);
    f.adapter.service_cut(&mut f.k).unwrap();
    assert!(f.adapter.read_ticket().is_none());
    assert!(!f.k.sm_session_closed(f.source,f.s,f.root).unwrap());
    assert!(f.k.sm_registry().unwrap().get(t.operation).is_err());
    assert!(f.adapter.retire(&mut f.k).is_ok());
}
#[test]
fn sa148_terminal_shutdown_is_independent_and_wakes(){
    let mut f=fixture();
    let p=f.adapter.ports;
    let ctl=f.k.native_grant_control(f.source.process(),f.receiver.process(),super::super::super::REQUEST_SHUTDOWN).unwrap();
    f.k.native_control(f.source.process(),ctl,super::super::super::Control::RequestShutdown).unwrap();
    f.adapter.service_cut(&mut f.k).unwrap();
    assert!(f.k.native_shutdown_requested(f.receiver.process()).unwrap());
    assert!(f.k.native_events.as_ref().unwrap().head(p.wake).is_some());
    assert!(f.k.native_events.as_ref().unwrap().head(p.attention).is_none());
    assert!(!f.k.sm_session_closed(f.source,f.s,f.root).unwrap());
}
#[test]
fn sa148_terminal_admission_refusal_atomic(){
    let mut f=fixture();
    let nr=f.k.native_events.as_ref().unwrap().entries.len();
    let before=f.k.sm_session_usage(f.s).unwrap().data.records;
    // Duplicate exact projection cannot be minted merely from a live actor.
    assert!(matches!(TerminalAdapter::admit(&mut f.k,f.route,f.emit,f.receiver,f.dst,f.receive,f.bindings),Err(Error::Busy)));
    assert_eq!(f.k.native_events.as_ref().unwrap().entries.len(),nr);
    assert_eq!(f.k.sm_session_usage(f.s).unwrap().data.records,before);
    // Deliberate tiny remaining quota: ordinary admission must refuse before
    // consuming a source receipt or publishing partial geometry/wake state.
    let n=f.k.native_events.as_mut().unwrap();
    n.policy.owner_records=n.count(Some(f.receiver.process()),false);
    assert_eq!(f.adapter.geometry(&mut f.k,f.route,55),Err(Error::Capacity));
    assert_eq!(f.k.native_events.as_ref().unwrap().entries.len(),nr);
    assert!(f.k.native_events.as_ref().unwrap().head(f.adapter.ports.geometry).is_none());
}

#[test]
#[ignore="selected native-AnkaCC image, actual protected C terminal callback; requires runner fixture"]
fn sa148_terminal_native_c_protected_callback(){
    use crate::anka64::os::{ProcessImageDesc,ProcessLayout,ProcessState};
    use crate::anka64::state::{ObjectKind,Permissions};
    use crate::anka64::dev_runner::DevelopmentRunConfig;
    use crate::anka64::static_storage::StaticManifest;
    // This file is freshly produced by the actual native PP136, both
    // emitters (exact AOM equality), and ankald. This is native-compiled
    // protected guest execution, separate from the old exact self-host witness.
    let path=std::env::var_os("ANKA_TERMINAL_NATIVE_FIXTURE").expect("run terminal acceptance runner first");
    let cfg=DevelopmentRunConfig::from_environment().unwrap();cfg.dispatch_budget().unwrap();
    let max=crate::anka64::compiler_run_config::CompilerRunConfig::from_environment().unwrap().large_application_output_bytes as u64;
    assert!(std::fs::metadata(&path).unwrap().len()<=max.checked_add(32).unwrap());
    let file=std::fs::read(path).unwrap();
    assert!(file.len()>=32);
    let word=|i:usize|u64::from_le_bytes(file[i*8..i*8+8].try_into().unwrap());
    assert_eq!(word(0),0x5341313438544552);
    let image_size=word(1);let code_size=word(2);let entry=word(3);
    assert_eq!(image_size,file.len() as u64-32);
    assert!(image_size<=max&&entry<code_size&&entry%4==0&&code_size%4==0);
    let align=|x:u64|x.checked_add(4095).unwrap()&!4095;
    let lit_start=code_size.checked_add(7).unwrap()&!7;
    assert!(lit_start<image_size);
    let bytes=&file[32..];
    // Physical fixture derives from the selected virtual/stack policy; code
    // placement and stack allocation are checked independently. No restricted
    // application_run envelope is enabled or widened.
    let base=0x1000u64;
    let bump=align(base.checked_add(image_size).unwrap()).max(0x100000);
    let memory=bump.checked_add(cfg.virtual_limit).unwrap();
    let mut fabric=Fabric::new(usize::try_from(memory).unwrap());
    let static_bytes=StaticManifest::image_backing_bytes(&bytes[lit_start as usize..],fabric.structure_limits).unwrap();
    let stack=align(cfg.child_stack_size.checked_add(static_bytes).unwrap());
    let stack_vaddr=align(image_size);
    let trap_vaddr=stack_vaddr.checked_add(stack).unwrap();
    assert!(trap_vaddr.checked_add(4096).unwrap()<=cfg.virtual_limit);
    fabric.prepare_application_trace(cfg.trace_records).unwrap();
    let dom=fabric.create_domain();
    let object=fabric.alloc_object("sa148-terminal-native",image_size,ObjectKind::Memory);
    assert!(fabric.place_object(object,base));
    assert!(fabric.initialize_object(object,0,bytes));assert!(fabric.seal_object(object));
    assert!(fabric.grant(dom,object,0,code_size,Permissions::RX).is_some());
    assert!(fabric.grant(dom,object,lit_start,image_size-lit_start,Permissions::READ).is_some());
    let generation=fabric.objects[&object].generation;
    let mut k=Kernel::new(fabric);k.next_phys=bump;
    k.configure_native_events(super::super::super::Policy::selected().unwrap()).unwrap();
    k.configure_session_authority(Policy::selected().unwrap()).unwrap();
    k.select_callable_application_entry(object,generation,code_size,image_size,entry).unwrap();
    // The sealed selection above owns the actual linked C entry. The
    // ordinary spawn descriptor must start at the image base (entry=0);
    // the protected launcher, not a second raw entry, calls selected main.
    let desc=ProcessImageDesc{code_obj:object,code_offset:0,code_size,lit_start,image_size,entry:0};
    let layout=ProcessLayout{code_vaddr:0,stack_vaddr,stack_size:stack,trap_vaddr};
    let (launcher_pc,launcher)=k.selected_application_startup(&desc,&layout)
        .expect("exact-image startup geometry").expect("selected callable startup");
    let launcher=launcher.expect("ordinary protected CALL launcher");
    let call=crate::anka64::isa::decode(u32::from_le_bytes(launcher[..4].try_into().unwrap()));
    assert_eq!(call.desc.semantics,crate::anka64::desc::Sem::Call);
    assert_eq!(launcher_pc as i128+call.imm as i128*4,layout.code_vaddr as i128+entry as i128);
    let p=k.prepare_process(dom,&desc,&layout,&[]);
    assert_eq!(k.processes[p.slot].state,ProcessState::Running,
        "protected fixture admission failed: {:?}",k.processes[p.slot].result);
    assert_eq!(k.processes[p.slot].core.pc,launcher_pc);
    let mut f=setup(k,p);let b=f.adapter.guest_binding();
    // Backend actor has no guest code in this fixture. Its actual native
    // pause is independently provisioned, not inferred from session rights.
    let ctl=f.k.native_grant_control(p,f.source.process(),super::super::super::PAUSE).unwrap();
    f.k.native_control(p,ctl,super::super::super::Control::Pause).unwrap();
    let input:[u64;8]=[b.epoch,b.source_slot,b.source_generation,b.geometry,b.attention,b.wake,b.request,b.result];
    let mut encoded=[0u8;64];
    for (i,x) in input.into_iter().enumerate(){encoded[i*8..i*8+8].copy_from_slice(&x.to_le_bytes());}
    f.k.provision_process_input(p,&encoded).unwrap();
    let mut rounds=0usize;
    let ticket=loop{
        assert!(rounds<cfg.max_rounds,"guest never reached actual read wait");
        f.adapter.drive_round(&mut f.k,cfg.quantum).unwrap();rounds+=1;
        assert!(!f.k.processes[p.slot].exited(),"guest exited before wait: {:?}",f.k.processes[p.slot].result);
        if f.k.processes[p.slot].native_wait.is_some(){
            if let Some(ticket)=f.adapter.read_ticket(){break ticket;}
        }
    };
    assert_eq!(f.adapter.attention(&mut f.k,f.route,Some(ticket)),Ok(true));
    assert!(f.k.processes[p.slot].native_wait.is_some());
    f.adapter.settle_cancel(&mut f.k,ticket).unwrap();
    while !f.k.processes[p.slot].exited(){
        assert!(rounds<cfg.max_rounds,"guest did not complete callback");
        f.adapter.drive_round(&mut f.k,cfg.quantum).unwrap();rounds+=1;
    }
    assert_eq!(f.k.processes[p.slot].result,Some(ProcessResult::Exited(42)));
    assert!(f.adapter.retire(&mut f.k).is_ok());
    eprintln!("SA148 terminal protected C callback: exact trusted receipt + real native wait + settlement; exit 42");
}
