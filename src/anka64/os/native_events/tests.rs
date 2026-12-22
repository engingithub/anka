use super::*;
use crate::anka64::guest_compiler::{install_trap_handler,seal_code_object};
use crate::anka64::pointer_frames::{ValidatedPointerProgram,FrameManifest};

fn policy(records:usize,channel:usize)->Policy {
    Policy{records,control_records:4,owner_records:records,owner_control_records:4,
        channel_records:channel,global_bytes:records.checked_add(4).unwrap()*size_of::<Entry>(),
        owner_bytes:records*size_of::<Entry>(),channel_bytes:channel*size_of::<Entry>(),
        global_work:100_000_000,owner_work:50_000_000}
}
fn kernel(p:Policy)->Kernel {
    let mut k=Kernel::new(Fabric::new(0x400000));k.configure_native_events(p).unwrap();k
}
fn spawn(k:&mut Kernel)->ProcessKey {
    let domain=k.fabric.create_domain();
    let agent=AgentId(k.next_agent);k.next_agent+=1;
    k.fabric.register_agent(agent,AgentKind::Cpu(CoreId(0)),domain);
    k.spawn(Anka64Core::new(agent,domain))
}
fn trap(k:&mut Kernel,key:ProcessKey,args:[u64;5]) {
    let c=&mut k.processes[key.slot].core;
    for i in 0..6 {c.write_register(i,0);}
    c.write_register(0,SYS_NATIVE_EVENT);
    for (i,w) in args.into_iter().enumerate(){c.write_register(i+1,w);}
    c.enter_event(EventFrame{return_pc:0x80,return_privilege:Privilege::User,
        interrupts_were_enabled:true,cause:EventCause::Syscall});
    c.halted=true;
    k.handle_syscall(key.slot);
}
fn code(k:&Kernel,key:ProcessKey)->u64 {k.processes[key.slot].core.r[0]}
fn raw_count(k:&Kernel)->usize{k.native_events.as_ref().unwrap().entries.len()}

#[test]
fn ne147_ordered_and_latest_receipts_and_exact_source() {
    let mut k=kernel(policy(32,2));let receiver=spawn(&mut k);let sender=spawn(&mut k);let stranger=spawn(&mut k);
    let root=k.native_create(receiver,ChannelKind::Ordered).unwrap();
    let post=k.native_delegate(receiver,root,sender,POST).unwrap();
    assert_eq!(k.native_post(stranger,post,99),Err(Error::Denied));
    assert_eq!(k.native_delegate(sender,post,stranger,POST),Err(Error::Denied));
    assert_eq!(k.native_delegate(receiver,root,stranger,FORCE_END),Err(Error::Denied));
    assert_eq!(k.native_post(sender,post,5),Ok(1));assert_eq!(k.native_post(sender,post,5),Ok(2));
    let used=raw_count(&k);assert_eq!(k.native_post(sender,post,6),Err(Error::Capacity));
    assert_eq!(raw_count(&k),used);
    assert_eq!(k.native_peek(receiver,root),Ok((2,Some(Occurrence{sequence:1,source:sender,value:5}))));
    assert_eq!(k.native_take(receiver,root,2),Err(Error::Stale));
    assert_eq!(k.native_take(receiver,root,1).unwrap().source,sender);
    assert_eq!(k.native_take(receiver,root,1),Err(Error::Stale));
    assert_eq!(k.native_take(receiver,root,2).unwrap().sequence,2);
    assert_eq!(k.native_peek(receiver,root),Ok((2,None)));
    let latest=k.native_create(receiver,ChannelKind::Latest).unwrap();
    let write=k.native_delegate(receiver,latest,sender,POST).unwrap();
    k.native_post(sender,write,10).unwrap();let n=raw_count(&k);
    k.native_post(sender,write,20).unwrap();assert_eq!(raw_count(&k),n);
    assert_eq!(k.native_take(receiver,latest,1),Err(Error::Stale));
    assert_eq!(k.native_take(receiver,latest,2).unwrap().value,20);
    k.native_close(receiver,root).unwrap();
    assert_eq!(k.native_post(sender,post,1),Err(Error::Stale));
    let reopened=k.native_create(receiver,ChannelKind::Ordered).unwrap();
    assert_ne!(root,reopened);
}

#[test]
fn ne147_atomic_wait_pause_wake_and_revocation() {
    let mut k=kernel(policy(32,4));let p=spawn(&mut k);let s=spawn(&mut k);
    let cap=k.native_create(p,ChannelKind::Ordered).unwrap();
    let post=k.native_delegate(p,cap,s,POST).unwrap();
    let ctl=k.native_grant_control(s,p,PAUSE|RESUME|REQUEST_SHUTDOWN).unwrap();
    trap(&mut k,p,[4,cap,0,1,0]);
    let token=k.processes[p.slot].native_wait.unwrap().token;
    assert!(!k.processes[p.slot].is_schedulable());
    assert_eq!(k.processes[p.slot].core.event_frames.len(),1);
    k.native_control(s,ctl,Control::Pause).unwrap();
    k.native_control(s,ctl,Control::RequestShutdown).unwrap();
    assert_eq!(k.native_shutdown_requested(p),Ok(true));
    k.native_post(s,post,77).unwrap();
    assert_eq!(k.processes[p.slot].native_wait,None);
    assert!(!k.processes[p.slot].is_schedulable());
    assert!(k.processes[p.slot].core.event_frames.is_empty());
    assert_eq!(k.processes[p.slot].core.pc,0x80);
    assert_eq!(code(&k,p),0);
    assert_eq!(k.processes[p.slot].core.r[1],1);
    assert_eq!(k.native_events.as_ref().unwrap().get(token),Err(Error::Stale));
    k.native_control(s,ctl,Control::Resume).unwrap();
    assert!(k.processes[p.slot].is_schedulable());
    // Ready-before-wait returns without installing another token.
    trap(&mut k,p,[4,cap,1,1,0]);assert_eq!(code(&k,p),0);
    assert_eq!(k.processes[p.slot].native_wait,None);
    k.native_take(p,cap,1).unwrap();
    trap(&mut k,p,[4,cap,0,1,0]);assert_eq!(code(&k,p),Error::Stale as u64);
    trap(&mut k,p,[4,cap,1,0,0]);assert_eq!(code(&k,p),Error::WouldBlock as u64);
    trap(&mut k,p,[4,cap,1,1,0]);assert!(k.processes[p.slot].native_wait.is_some());
    k.native_revoke_grant(cap).unwrap();
    assert_eq!(k.processes[p.slot].native_wait,None);
    assert_eq!(code(&k,p),Error::Stale as u64);
}

#[test]
fn ne147_control_survives_full_data_and_exhausted_work() {
    let mut p=policy(4,2);let cost=p.attempt_work().unwrap();p.owner_work=cost*3;p.global_work=cost*3;
    let mut k=kernel(p);let victim=spawn(&mut k);let ctl=spawn(&mut k);let other=spawn(&mut k);
    let cap=k.native_create(victim,ChannelKind::Ordered).unwrap();
    let grant=k.native_grant_control(ctl,victim,FORCE_END|PAUSE).unwrap();
    k.native_post(victim,cap,1).unwrap();k.native_post(victim,cap,2).unwrap();
    assert_eq!(k.native_post(victim,cap,3),Err(Error::Work));
    assert_eq!(raw_count(&k),5);
    assert_eq!(k.native_control(other,grant,Control::ForceEnd),Err(Error::Denied));
    assert_eq!(k.native_control(ctl,grant,Control::Resume),Err(Error::Denied));
    k.native_control(ctl,grant,Control::Pause).unwrap();
    k.native_control(ctl,grant,Control::ForceEnd).unwrap();
    assert_eq!(k.processes[victim.slot].result,Some(ProcessResult::Forced));
    assert_eq!(encode_wait_result(&ProcessResult::Forced),(3,0));
    k.finish_process(victim.slot,ProcessResult::Exited(0));
    assert_eq!(k.processes[victim.slot].result,Some(ProcessResult::Forced));
    k.reclaim_process(victim.slot);let fresh=spawn(&mut k);
    assert_eq!(fresh.slot,victim.slot);assert_ne!(fresh.generation,victim.generation);
    assert!(k.processes[fresh.slot].is_schedulable());
    assert!(k.native_control(ctl,grant,Control::ForceEnd).is_err());
    assert_eq!(raw_count(&k),0);
    assert_eq!(k.native_events.as_ref().unwrap().work,cost*3);
}

#[test]
fn ne147_cancel_commit_races_and_death_quiescence() {
    let mut k=kernel(policy(64,4));let p=spawn(&mut k);let service=spawn(&mut k);let other=spawn(&mut k);
    let (a,c)=k.native_accept_operation(p,service).unwrap();
    assert_eq!(k.native_cancel_operation(other,c),Err(Error::Denied));
    k.native_cancel_operation(p,c).unwrap();
    assert_eq!(k.native_service_status(service,a).unwrap().phase,OperationPhase::Pending);
    assert_eq!(k.native_settle_operation(other,a,OperationAction::CancelNoEffect),Err(Error::Denied));
    k.native_settle_operation(service,a,OperationAction::Commit(42)).unwrap();
    assert_eq!(k.native_operation_result(p,a).unwrap().phase,OperationPhase::Pending);
    assert_eq!(k.native_operation_result(p,a).unwrap().value,0);
    assert_eq!(k.native_settle_operation(service,a,OperationAction::CancelNoEffect),Err(Error::Busy));
    k.native_settle_operation(service,a,OperationAction::Publish).unwrap();
    assert_eq!(k.native_collect_operation(p,a).unwrap().value,42);
    assert!(k.native_collect_operation(p,a).is_err());
    let (b,d)=k.native_accept_operation(p,service).unwrap();
    k.native_cancel_operation(p,d).unwrap();
    k.native_settle_operation(service,b,OperationAction::CancelNoEffect).unwrap();
    assert_eq!(k.native_settle_operation(service,b,OperationAction::Commit(42)),Err(Error::Busy));
    assert_eq!(k.native_collect_operation(p,b).unwrap().phase,OperationPhase::Cancelled);
    let (job,_)=k.native_accept_operation(p,service).unwrap();
    let grant=k.native_grant_control(other,p,FORCE_END).unwrap();
    k.native_control(other,grant,Control::ForceEnd).unwrap();
    assert!(!k.native_reap_ready(p));k.reclaim_process(p.slot);
    assert_eq!(k.processes[p.slot].state,ProcessState::Zombie);
    assert!(k.native_service_status(service,job).unwrap().cancellation_requested);
    k.native_settle_operation(service,job,OperationAction::CancelNoEffect).unwrap();
    assert!(k.native_reap_ready(p));k.reclaim_process(p.slot);
    assert_eq!(k.processes[p.slot].state,ProcessState::Free);
    assert!(k.native_service_status(service,job).is_err());
}

#[test]
fn ne147_dead_service_retains_committed_outcome_and_orphan_order() {
    let mut k=kernel(policy(64,4));let parent=spawn(&mut k);let p=spawn(&mut k);let service=spawn(&mut k);
    k.processes[p.slot].parent=Some(parent);
    let (job,_)=k.native_accept_operation(p,service).unwrap();
    k.native_settle_operation(service,job,OperationAction::Commit(91)).unwrap();
    k.finish_process(parent.slot,ProcessResult::Exited(0));
    k.finish_process(service.slot,ProcessResult::Exited(0));
    assert_eq!(k.processes[p.slot].state,ProcessState::Zombie);
    assert!(!k.native_reap_ready(parent));assert!(!k.native_reap_ready(service));
    k.reclaim_process(service.slot);assert_eq!(k.processes[service.slot].state,ProcessState::Zombie);
    assert_eq!(k.native_service_status(service,job).unwrap().value,91);
    // Trusted reconciliation, not a guest-provided boolean or fabricated cancel.
    k.native_settle_operation(service,job,OperationAction::Publish).unwrap();
    assert_eq!(k.processes[p.slot].state,ProcessState::Free);
    assert!(k.native_reap_ready(parent));assert!(k.native_reap_ready(service));
}

#[test]
fn ne147_terminal_session_epochs_and_no_ambient_control() {
    let mut k=kernel(policy(64,4));let app=spawn(&mut k);let terminal=spawn(&mut k);let other=spawn(&mut k);
    let g=k.native_create(app,ChannelKind::Latest).unwrap();
    let a=k.native_create(app,ChannelKind::Ordered).unwrap();
    let c=k.native_create(app,ChannelKind::Ordered).unwrap();
    let gp=k.native_delegate(app,g,terminal,POST).unwrap();
    let ap=k.native_delegate(app,a,terminal,POST).unwrap();
    let cp=k.native_delegate(app,c,terminal,POST).unwrap();
    let session=k.native_bind_session(app,terminal,gp,ap,cp).unwrap();
    assert_eq!(k.native_post(terminal,cp,0),Err(Error::Denied));
    assert_eq!(k.native_terminal_post(terminal,session,1,TerminalKind::CloseNotice,0),Err(Error::Denied));
    k.native_terminal_post(terminal,session,1,TerminalKind::Geometry,123).unwrap();
    k.native_session_detach(terminal,session,1).unwrap();
    assert!(k.processes[app.slot].is_schedulable());
    assert_eq!(k.native_terminal_post(terminal,session,1,TerminalKind::Attention,1),Err(Error::Stale));
    assert_eq!(k.native_session_reattach(other,session),Err(Error::Denied));
    assert_eq!(k.native_session_reattach(terminal,session),Ok(2));
    assert_eq!(k.native_session_detach(terminal,session,1),Err(Error::Stale));
    k.native_terminal_post(terminal,session,2,TerminalKind::Geometry,456).unwrap();
    assert_eq!(k.native_take(app,g,1),Err(Error::Stale));assert_eq!(k.native_take(app,g,2).unwrap().value,456);
    assert_eq!(k.native_session_close(terminal,session,2),Ok(true));
    assert_eq!(k.native_session_close(terminal,session,2),Err(Error::Stale));
    assert_eq!(k.native_take(app,c,1).unwrap().source,terminal);
    assert!(k.processes[app.slot].is_schedulable());
    assert_eq!(k.native_control(terminal,session,Control::ForceEnd),Err(Error::Denied));
    k.native_session_collect(terminal,session).unwrap();
    assert_eq!(k.native_post(terminal,cp,0),Err(Error::Denied));
}

#[test]
fn ne147_configured_capacity_identity_exhaustion_and_wait_refusal() {
    let mut k=kernel(policy(3,1));let p=spawn(&mut k);
    let cap=k.native_create(p,ChannelKind::Ordered).unwrap();
    k.native_post(p,cap,1).unwrap();
    assert_eq!(k.native_post(p,cap,2),Err(Error::Capacity));
    // No second endpoint or partial grant.
    assert_eq!(k.native_create(p,ChannelKind::Ordered),Err(Error::Capacity));
    assert_eq!(raw_count(&k),3);
    k.native_take(p,cap,1).unwrap();
    // When a fully admitted record holds the last slot, block cannot
    // install a token on a distinct empty endpoint. Test with a fresh arena.
    let m=k.native_events.as_mut().unwrap();
    m.next=Some(u64::MAX);
    assert_eq!(m.insert(p,Item::CancelGrant{operation:0}),Ok(u64::MAX));
    m.remove(u64::MAX);
    assert_eq!(k.native_create(p,ChannelKind::Ordered),Err(Error::Capacity)); // only one spare
    // Closing and re-creation cannot wrap the identity even with free space.
    k.native_close(p,cap).unwrap();
    assert_eq!(k.native_create(p,ChannelKind::Ordered),Err(Error::Exhausted));
    let mut k=kernel(policy(4,1));let p=spawn(&mut k);
    let a=k.native_create(p,ChannelKind::Ordered).unwrap();
    let _b=k.native_create(p,ChannelKind::Ordered).unwrap();
    trap(&mut k,p,[4,a,0,1,0]);assert_eq!(code(&k,p),Error::Capacity as u64);
    assert_eq!(k.processes[p.slot].native_wait,None);assert_eq!(raw_count(&k),4);
    assert!(Policy::parse("records=3").is_err());
    assert!(Policy::parse(include_str!("../../../../config/native-events.conf")).is_ok());
    let mut bad=policy(8,4);bad.global_bytes-=1;assert!(Registry::new(bad).is_err());
}

#[test]
fn ne147_real_guest_trap_legacy_and_protected_context() {
    for protected in [false,true] {
        let mut k=kernel(policy(32,4));
        let agent=AgentId(100);
        let (mut core,domain,text,_,_)=crate::anka64::os::tests::create_process(
            &mut k.fabric,agent,"ne147-guest",0,0x10000,0x20000);
        k.fabric.register_agent(agent,AgentKind::Cpu(CoreId(0)),domain);
        k.next_agent=101;
        install_trap_handler(&mut k.fabric,0,0x4000);
        let mut asm=Asm64::new();
        if protected{asm.pframe(0);}
        asm.movi(R0,SYS_NATIVE_EVENT as i32);asm.movi(R1,0);asm.movi(R2,0);asm.trap(0);
        let after=asm.here() as u64*4;
        asm.mov(R2,R1);asm.movi(R0,SYS_NATIVE_EVENT as i32);asm.movi(R1,4);
        asm.movi(R3,0);asm.movi(R4,1);asm.movi(R8,77);asm.trap(0);
        let wake_pc=asm.here() as u64*4;
        if protected{asm.punframe();asm.ret();}else{asm.halt();}
        let bytes=asm.to_bytes();k.fabric.write_physical(0,&bytes);
        seal_code_object(&mut k.fabric,text,domain);
        if protected{
            let program=ValidatedPointerProgram::validate(&bytes,vec![FrameManifest{
                entry:0,end:bytes.len() as u64,size:16,exits:vec![wake_pc],locals:vec![]}]).unwrap();
            core.admit_pointer_program(&mut k.fabric,program,0,0x20000,0x24000).unwrap();
        }
        let key=k.spawn(core);
        k.run_process(key.slot,100);
        assert_eq!(code(&k,key),0,"real syscall result, protected={protected}");
        assert_eq!(k.processes[key.slot].core.pc,after);
        assert_eq!(k.processes[key.slot].core.privilege,Privilege::User);
        assert!(k.processes[key.slot].core.event_frames.is_empty());
        let id=k.processes[key.slot].core.r[1];
        assert_eq!(k.native_peek(key,id),Ok((0,None)));
        assert!(k.processes[key.slot].is_schedulable());
        let sender=spawn(&mut k);
        let post=k.native_delegate(key,id,sender,POST).unwrap();
        k.run_process(key.slot,100);
        assert!(k.processes[key.slot].native_wait.is_some());
        assert!(!k.processes[key.slot].is_schedulable());
        assert_eq!(k.processes[key.slot].core.event_frames.len(),1);
        k.native_post(sender,post,42).unwrap();
        assert!(k.processes[key.slot].is_schedulable());
        assert_eq!(k.processes[key.slot].core.pc,wake_pc);
        assert_eq!(k.processes[key.slot].core.r[8],77);
        assert_eq!(k.processes[key.slot].core.r[1],1);
        assert!(k.processes[key.slot].core.event_frames.is_empty());
        assert_eq!(k.native_take(key,id,1).unwrap().value,42);
    }
}

#[test]
fn ne147_wait_collection_is_deferred_until_service_settlement() {
    let mut k=kernel(policy(64,4));let parent=spawn(&mut k);let child=spawn(&mut k);let service=spawn(&mut k);
    k.processes[child.slot].parent=Some(parent);
    let (job,_)=k.native_accept_operation(child,service).unwrap();
    let lifecycle=k.install_lifecycle(parent.slot,child);
    let core=&mut k.processes[parent.slot].core;
    core.write_register(0,SYS_WAIT);core.write_register(1,lifecycle.as_u64());
    core.enter_event(EventFrame{return_pc:0x84,return_privilege:Privilege::User,
        interrupts_were_enabled:true,cause:EventCause::Syscall});
    core.halted=true;
    k.handle_syscall(parent.slot);
    assert!(k.processes[parent.slot].waiting_on.is_some());
    let grant=k.native_grant_control(service,child,FORCE_END).unwrap();
    k.native_control(service,grant,Control::ForceEnd).unwrap();
    k.wake_waiters();
    assert!(k.processes[parent.slot].waiting_on.is_some());
    assert_eq!(k.processes[child.slot].state,ProcessState::Zombie);
    k.native_settle_operation(service,job,OperationAction::CancelNoEffect).unwrap();
    assert!(k.processes[parent.slot].is_schedulable());
    assert_eq!(k.processes[parent.slot].core.r[0],3);
    assert_eq!(k.processes[parent.slot].core.pc,0x84);
    assert_eq!(k.processes[child.slot].state,ProcessState::Free);
}

#[test]
fn ne147_protected_pointer_kind_is_not_a_scalar_capability() {
    use crate::anka64::pointer_frames::LocalStorage;
    let mut k=kernel(policy(32,4));
    let agent=AgentId(100);
    let (mut core,domain,text,_,_)=crate::anka64::os::tests::create_process(
        &mut k.fabric,agent,"ne147-kind",0,0x10000,0x20000);
    k.fabric.register_agent(agent,AgentKind::Cpu(CoreId(0)),domain);
    install_trap_handler(&mut k.fabric,0,0x4000);
    let mut asm=Asm64::new();
    asm.pframe(0);asm.plocal(R2,0);asm.movi(R0,SYS_NATIVE_EVENT as i32);
    asm.movi(R1,0);asm.trap(0);
    let exit=asm.here() as u64*4;
    asm.punframe();asm.ret();
    let bytes=asm.to_bytes();k.fabric.write_physical(0,&bytes);seal_code_object(&mut k.fabric,text,domain);
    let program=ValidatedPointerProgram::validate(&bytes,vec![FrameManifest{
        entry:0,end:bytes.len() as u64,size:16,exits:vec![exit],
        locals:vec![LocalStorage{offset:0,length:8,alignment:8,writable:true,pointer_slot:false}]}]).unwrap();
    core.admit_pointer_program(&mut k.fabric,program,0,0x20000,0x24000).unwrap();
    let key=k.spawn(core);
    k.run_process(key.slot,100);
    assert_eq!(code(&k,key),Error::Denied as u64);
    assert_eq!(k.processes[key.slot].core.pc,exit);
    assert!(k.processes[key.slot].is_schedulable());
    assert_eq!(raw_count(&k),0);
}

#[test]
fn ne147_independent_owner_and_byte_budget_and_sequence_wrap() {
    let mut p=policy(16,4);
    p.owner_records=4;p.owner_bytes=3*size_of::<Entry>();
    p.channel_bytes=size_of::<Entry>();
    let mut k=kernel(p);let a=spawn(&mut k);let b=spawn(&mut k);
    let cap=k.native_create(a,ChannelKind::Ordered).unwrap();
    k.native_post(a,cap,1).unwrap();
    assert_eq!(k.native_post(a,cap,2),Err(Error::Capacity));
    assert_eq!(k.native_create(a,ChannelKind::Ordered),Err(Error::Capacity));
    let other=k.native_create(b,ChannelKind::Ordered).unwrap();
    k.native_post(b,other,2).unwrap();
    k.native_take(a,cap,1).unwrap();
    let r=k.native_events.as_mut().unwrap();
    let (endpoint,e)=r.event_grant(a,cap,POST).unwrap();
    assert!(matches!(e.item,Item::Endpoint{..}));
    r.get_mut(endpoint).unwrap().item=Item::Endpoint{kind:ChannelKind::Ordered,cursor:u64::MAX,session:None};
    assert_eq!(k.native_post(a,cap,3),Err(Error::Exhausted));
    assert_eq!(k.native_peek(a,cap),Ok((u64::MAX,None)));
}

#[test]
fn ne147_close_notice_capacity_is_not_process_control() {
    let mut k=kernel(policy(32,1));let app=spawn(&mut k);let terminal=spawn(&mut k);
    let g=k.native_create(app,ChannelKind::Latest).unwrap();
    let a=k.native_create(app,ChannelKind::Ordered).unwrap();
    let c=k.native_create(app,ChannelKind::Ordered).unwrap();
    // Reserve one existing ordered record before the endpoint is bound.
    k.native_post(app,c,55).unwrap();
    let gp=k.native_delegate(app,g,terminal,POST).unwrap();
    let ap=k.native_delegate(app,a,terminal,POST).unwrap();
    let cp=k.native_delegate(app,c,terminal,POST).unwrap();
    let s=k.native_bind_session(app,terminal,gp,ap,cp).unwrap();
    assert_eq!(k.native_session_close(terminal,s,1),Ok(false));
    assert_eq!(k.native_session_close(terminal,s,1),Err(Error::Stale));
    assert_eq!(k.native_take(app,c,1).unwrap().value,55);
    assert_eq!(k.native_peek(app,c),Ok((1,None)));
    assert_eq!(k.native_session_reattach(terminal,s),Err(Error::Closed));
    assert!(k.processes[app.slot].is_schedulable());
}

#[test]
fn ne147_selected_policy_reaches_lazy_native_dispatch() {
    let selected=Policy::selected().unwrap();
    let mut k=Kernel::new(Fabric::new(0x400000));
    let p=spawn(&mut k);
    assert!(k.native_events.is_none());
    trap(&mut k,p,[0,0,0,0,0]);
    assert_eq!(code(&k,p),0);
    let r=k.native_events.as_ref().unwrap();
    assert_eq!(r.policy,selected);
    assert_eq!(r.work,selected.attempt_work().unwrap());
    assert!(r.entries.capacity()*size_of::<Entry>()<=selected.global_bytes);
}

#[test]
fn ne147_wait_cannot_resume_replaced_or_corrupted_trap() {
    let mut k=kernel(policy(32,4));let p=spawn(&mut k);let s=spawn(&mut k);
    let cap=k.native_create(p,ChannelKind::Ordered).unwrap();
    let post=k.native_delegate(p,cap,s,POST).unwrap();
    trap(&mut k,p,[4,cap,0,1,0]);
    assert!(k.processes[p.slot].native_wait.is_some());
    // Trusted hostile fixture: a public header is not the saved private image.
    k.processes[p.slot].core.event_frames.last_mut().unwrap().return_pc=0x999;
    k.native_post(s,post,99).unwrap();
    assert_eq!(k.processes[p.slot].result,Some(ProcessResult::ProtectionFault));
    assert_ne!(k.processes[p.slot].core.pc,0x999);
    assert_eq!(k.processes[p.slot].native_wait,None);
}
