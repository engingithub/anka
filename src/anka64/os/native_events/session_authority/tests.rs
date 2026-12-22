use super::*;
use super::super::super::{Fabric,Anka64Core,AgentId,AgentKind,CoreId,ProcessResult,ProcessState};

const WHOLE:u64=ADMIT|REMOVE|CLOSE|DELEGATE|REVOKE|COLLECT;
const MEMBER:u64=ATTACH|BIND|RECEIVE|DELEGATE|REVOKE|COLLECT;
const ROUTE:u64=DETACH|EMIT|DELEGATE|REVOKE|COLLECT;
fn native_policy(records:usize,channel:usize)->super::super::Policy{
    super::super::Policy{records,control_records:4,owner_records:records,owner_control_records:4,
        channel_records:channel,global_bytes:(records+4)*size_of::<super::super::Entry>(),
        owner_bytes:records*size_of::<super::super::Entry>(),channel_bytes:channel*size_of::<super::super::Entry>(),
        global_work:100_000_000_000,owner_work:10_000_000_000}
}
fn policy()->Policy{
    // Deliberate bounded fixture, separate from the selected service profile.
    let b=|records,bytes|Budget{records,bytes,work:10_000_000_000};
    Policy{global:b(256,1<<20),owner:b(128,1<<19),session:b(128,1<<19),
        global_control:b(32,1<<16),owner_control:b(8,1<<15),session_control:b(2,1<<14),
        subjects:16,actors:32,actors_per_subject:8,max_lineage:4,arena_bytes:1<<21}
}
fn machine(p:Policy,native:super::super::Policy)->Kernel{
    let mut k=Kernel::new(Fabric::new(0x400000));k.configure_native_events(native).unwrap();
    k.configure_session_authority(p).unwrap();k
}
fn spawn(k:&mut Kernel)->ProcessKey{
    let domain=k.fabric.create_domain();
    let agent=AgentId(k.next_agent);k.next_agent+=1;
    k.fabric.register_agent(agent,AgentKind::Cpu(CoreId(0)),domain);
    k.spawn(Anka64Core::new(agent,domain))
}
fn actor(k:&mut Kernel)->Actor{
    let sub=k.sm_new_subject().unwrap();let key=spawn(k);
    k.sm_register_actor(sub,key).unwrap()
}
fn ncount(k:&Kernel)->usize{k.native_events.as_ref().unwrap().entries.len()}
fn entry(k:&Kernel,id:Id)->Item{k.sm_registry().unwrap().item(id).unwrap()}
#[derive(Clone,Copy)]
struct Fixture{
    a:Actor,b:Actor,s:Id,root:Id,src:Id,dst:Id,ag:Id,bg:Id,route:Route,rg:Id,
}
fn fixture(k:&mut Kernel)->Fixture{
    let a=actor(k);let b=actor(k);
    let (s,root)=k.sm_create_session(a,WHOLE).unwrap();
    let src=k.sm_admit_member(a,s,root,a.subject).unwrap();
    let dst=k.sm_admit_member(a,s,root,b.subject).unwrap();
    let ag=k.sm_issue_root(a,a,Scope::Member(s,src),MEMBER).unwrap();
    let bg=k.sm_issue_root(a,b,Scope::Member(s,dst),MEMBER).unwrap();
    let transport=k.sm_provision_transport(a,s,src,a).unwrap();
    let route=k.sm_attach(a,s,src,ag,transport).unwrap();
    let rg=k.sm_issue_root(a,a,Scope::Route(route),ROUTE).unwrap();
    Fixture{a,b,s,root,src,dst,ag,bg,route,rg}
}
fn bind(k:&mut Kernel,f:Fixture,p:Delivery)->Id{
    k.sm_bind(f.a,f.s,f.src,f.ag,f.dst,f.b,f.bg,17,p).unwrap()
}

#[test]
fn sm149_configurable_policy_and_atomic_install(){
    let selected=Policy::selected().unwrap();selected.validate().unwrap();
    let source=include_str!("../../../../../config/session-authority.conf");
    assert!(Policy::parse(&(source.to_owned()+"\nsubjects=1\n")).is_err());
    assert!(Policy::parse(&(source.to_owned()+"\nunknown=1\n")).is_err());
    let change=|key:&str,value:&str|source.lines().map(|line|{
        if line.split_once('=').is_some_and(|(name,_)|name.trim()==key){format!("{key}={value}")}
        else{line.to_owned()}
    }).collect::<Vec<_>>().join("\n");
    assert!(Policy::parse(&change("subjects","0")).is_err());
    assert!(Policy::parse(&change("arena_bytes","1")).is_err());
    let mut k=Kernel::new(Fabric::new(0x400000));
    // Test invalid policy with no native registry installed.
    let mut bad=policy();bad.arena_bytes=1;
    assert_eq!(k.configure_session_authority(bad),Err(Error::Policy));
    assert!(k.session_authority.is_none());assert!(k.native_events.is_none());
    let n=native_policy(128,4);k.configure_native_events(n).unwrap();
    let mut p=policy();p.global.records=512;p.max_lineage=8;
    k.configure_session_authority(p).unwrap();
    assert_eq!(k.sm_registry().unwrap().policy,p);
    assert_eq!(k.configure_session_authority(p),Err(Error::Busy));
    assert_eq!(k.native_events.as_ref().unwrap().policy,n);
    let r=k.sm_registry().unwrap();
    assert!(p.arena_size(r.entries.capacity(),r.accounts.capacity(),r.actors.capacity()).unwrap()<=p.arena_bytes);
}
#[test]
fn sm149_exact_membership_delegation_revocation_and_isolation(){
    let mut k=machine(policy(),native_policy(128,4));let a=actor(&mut k);let b=actor(&mut k);let c=actor(&mut k);
    let (s,root)=k.sm_create_session(a,WHOLE).unwrap();let (other,other_root)=k.sm_create_session(b,WHOLE).unwrap();
    let m=k.sm_admit_member(a,s,root,c.subject).unwrap();
    let other_m=k.sm_admit_member(b,other,other_root,c.subject).unwrap();assert_ne!(m,other_m);
    let before=k.sm_session_usage(s).unwrap();let b_before=k.sm_owner_usage(b.subject).unwrap();
    assert_eq!(k.sm_admit_member(b,s,root,b.subject),Err(Error::Denied));
    assert_eq!(k.sm_session_usage(s).unwrap(),before);
    assert!(k.sm_owner_usage(b.subject).unwrap().data.work>b_before.data.work);
    let parent=k.sm_delegate(a,s,root,b,ADMIT|DELEGATE).unwrap();
    let child=k.sm_delegate(b,s,parent,c,ADMIT).unwrap();
    assert_eq!(k.sm_delegate(b,s,parent,c,CLOSE),Err(Error::Denied));
    assert_eq!(k.sm_close_session(c,s,child),Err(Error::Denied));
    assert_eq!(k.sm_admit_member(c,other,child,c.subject),Err(Error::Denied));
    k.sm_admit_member(c,s,child,b.subject).unwrap();
    k.sm_revoke(a,s,root,parent).unwrap();
    let before=k.sm_session_usage(s).unwrap();
    assert_eq!(k.sm_admit_member(c,s,child,c.subject),Err(Error::Denied));
    let after=k.sm_session_usage(s).unwrap();assert_eq!(after.data.records,before.data.records);assert!(after.data.work>before.data.work);
    assert_eq!(k.sm_reclaim_grant(parent),Err(Error::Busy));
    k.sm_revoke(a,s,root,child).unwrap();k.sm_reclaim_grant(child).unwrap();k.sm_reclaim_grant(parent).unwrap();
    k.sm_remove_member(a,s,root,m).unwrap();assert_eq!(k.sm_registry().unwrap().member(s,m),Ok((c.subject,false)));
    assert_eq!(k.sm_registry().unwrap().member(other,other_m),Ok((c.subject,true)));
    assert_eq!(k.sm_close_session(b,s,other_root),Err(Error::Denied));
    assert!(!k.sm_session_closed(a,s,root).unwrap());
}
#[test]
fn sm149_lineage_limit_and_invalid_direct_takeover(){
    let mut p=policy();p.max_lineage=1;
    let mut k=machine(p,native_policy(128,4));let f=fixture(&mut k);
    let g=k.sm_delegate(f.a,f.s,f.root,f.b,ADMIT|DELEGATE).unwrap();
    assert_eq!(k.sm_delegate(f.b,f.s,g,f.a,ADMIT),Err(Error::Capacity));
    let t=k.sm_provision_transport(f.a,f.s,f.src,f.a).unwrap();
    assert_eq!(k.sm_reattach(f.a,f.route,f.ag,t),Err(Error::Stale));
    assert_eq!(k.sm_registry().unwrap().lane(f.route.lane),Ok((f.route,true)));
    assert_eq!(entry(&k,t),Item::Transport{member:f.src,actor:f.a,phase:TransportPhase::Ready});
    assert_eq!(k.sm_attach(f.a,f.s,f.src,f.ag,f.route.transport),Err(Error::Denied));
    assert_eq!(k.sm_transport_lost(f.route,TransportLoss::ReceiveEof),Ok(false));
    assert_eq!(k.sm_registry().unwrap().lane(f.route.lane),Ok((f.route,true)));
    assert_eq!(k.sm_transport_lost(f.route,TransportLoss::WholeLink),Ok(true));
    let next=k.sm_reattach(f.a,f.route,f.ag,t).unwrap();
    assert_eq!(next.epoch,2);assert_eq!(next.lane,f.route.lane);
    assert_eq!(k.sm_transport_lost(f.route,TransportLoss::WholeLink),Err(Error::Stale));
    assert_eq!(k.sm_detach(f.a,next,f.rg),Err(Error::Denied));
    assert_eq!(k.sm_registry().unwrap().lane(next.lane),Ok((next,true)));
}
#[test]
fn sm149_receipts_order_exact_policy_and_sealed_native_namespace(){
    let mut k=machine(policy(),native_policy(128,4));let f=fixture(&mut k);
    let current=bind(&mut k,f,Delivery::CurrentOnly);let historical=bind(&mut k,f,Delivery::RetainOriginal);
    let r1=k.sm_emit(f.a,f.route,f.rg,current,10).unwrap();let r2=k.sm_emit(f.a,f.route,f.rg,current,20).unwrap();
    let h=k.sm_emit(f.a,f.route,f.rg,historical,30).unwrap();
    let Item::Binding(b)=entry(&k,current) else{panic!()};
    // Exact native endpoint/record IDs are deliberately known in this
    // hostile host fixture. Ordinary dispatcher APIs still cannot use them.
    assert_eq!(k.native_peek(f.b.process,b.endpoint),Err(Error::Denied));
    assert_eq!(k.native_take(f.b.process,b.endpoint,r1.sequence),Err(Error::Denied));
    assert_eq!(k.native_close(f.b.process,b.endpoint),Err(Error::Denied));
    assert_eq!(k.native_post(f.a.process,b.endpoint,99),Err(Error::Denied));
    assert_eq!(k.sm_take(f.b,f.bg,r2),Err(Error::Stale));
    let fake=Receipt{payload:999,..r1};assert_eq!(k.sm_take(f.b,f.bg,fake),Err(Error::Stale));
    let fake=Receipt{binding:historical,..r1};assert_eq!(k.sm_take(f.b,f.bg,fake),Err(Error::Stale));
    assert_eq!(k.sm_take(f.b,f.bg,r1),Ok(r1));
    assert_eq!(k.sm_take(f.b,f.bg,r1),Err(Error::Stale));
    k.sm_reclaim_receipt(r1).unwrap();
    k.sm_detach(f.a,f.route,f.rg).unwrap();let t=k.sm_provision_transport(f.a,f.s,f.src,f.a).unwrap();
    let next=k.sm_reattach(f.a,f.route,f.ag,t).unwrap();
    assert_eq!(k.sm_emit(f.a,f.route,f.rg,current,99),Err(Error::Stale));
    assert_eq!(k.sm_take(f.b,f.bg,r2),Err(Error::Stale));
    assert_eq!(k.sm_take(f.b,f.bg,h),Ok(h));assert_eq!(h.origin,f.route);
    k.sm_discard_receipt(r2).unwrap();assert_eq!(k.sm_discard_receipt(r2),Err(Error::Stale));
    k.sm_reclaim_receipt(r2).unwrap();k.sm_reclaim_receipt(h).unwrap();
    let grant=k.sm_issue_root(f.a,f.a,Scope::Route(next),ROUTE).unwrap();
    let r3=k.sm_emit(f.a,next,grant,current,40).unwrap();assert_eq!(r3.sequence,3);
    k.sm_revoke(f.b,f.s,f.bg,f.bg).unwrap();assert_eq!(k.sm_take(f.b,f.bg,r3),Err(Error::Denied));
    let receive=k.sm_issue_root(f.a,f.b,Scope::Member(f.s,f.dst),RECEIVE).unwrap();
    assert_eq!(k.sm_take(f.b,receive,r3),Ok(r3));
}
#[test]
fn sm149_native_channel_capacity_refusal_is_atomic(){
    let mut k=machine(policy(),native_policy(128,1));let f=fixture(&mut k);let b=bind(&mut k,f,Delivery::CurrentOnly);
    let r=k.sm_emit(f.a,f.route,f.rg,b,1).unwrap();
    let before=k.sm_session_usage(f.s).unwrap();let n=ncount(&k);
    assert_eq!(k.sm_emit(f.a,f.route,f.rg,b,2),Err(Error::Capacity));
    let after=k.sm_session_usage(f.s).unwrap();
    assert_eq!(after.data.records,before.data.records);assert_eq!(after.data.bytes,before.data.bytes);
    assert_eq!(after.control,before.control);assert!(after.data.work>before.data.work);assert_eq!(ncount(&k),n);
    k.sm_discard_receipt(r).unwrap();k.sm_reclaim_receipt(r).unwrap();
    let next=k.sm_emit(f.a,f.route,f.rg,b,2).unwrap();assert_eq!(next.sequence,2);
}
#[test]
fn sm149_sm_capacity_refusal_does_not_publish_native_event(){
    let mut p=policy();p.session.records=12;
    let mut k=machine(p,native_policy(128,4));let f=fixture(&mut k);let id=bind(&mut k,f,Delivery::CurrentOnly);
    let before=k.sm_session_usage(f.s).unwrap();assert_eq!(before.data.records,11);
    let n=ncount(&k);let Item::Binding(b)=entry(&k,id) else{panic!()};
    assert_eq!(k.sm_emit(f.a,f.route,f.rg,id,10),Err(Error::Capacity));
    assert_eq!(k.native_events.as_ref().unwrap().sm_endpoint(b.endpoint,id,f.b),Ok(0));
    assert_eq!(ncount(&k),n);let after=k.sm_session_usage(f.s).unwrap();
    assert_eq!(after.data.records,11);assert_eq!(after.control,before.control);assert!(after.data.work>before.data.work);
}
#[test]
fn sm149_control_and_collection_survive_exhausted_data_work(){
    let n=native_policy(64,4);let mut p=policy();p.session.records=2;
    let cost=p.attempt_work(n.reserved_records().unwrap()).unwrap();p.session.work=cost*2;
    let mut k=machine(p,n);let a=actor(&mut k);
    let baseline=k.sm_global_usage().unwrap();let (s,root)=k.sm_create_session(a,WHOLE).unwrap();
    assert_eq!(k.sm_admit_member(a,s,root,a.subject),Err(Error::Capacity));
    assert_eq!(k.sm_admit_member(a,s,root,a.subject),Err(Error::Work));
    let used=k.sm_session_usage(s).unwrap();assert_eq!(used.data.work,p.session.work);assert_eq!(used.control.records,1);
    assert_eq!(k.sm_collect_session(a,s,root),Err(Error::Busy));
    k.sm_close_session(a,s,root).unwrap();assert_eq!(k.sm_close_session(a,s,root),Err(Error::Stale));
    assert!(k.sm_session_closed(a,s,root).unwrap());assert_eq!(k.sm_session_usage(s).unwrap(),used);
    assert_eq!(k.processes[a.process.slot].state,ProcessState::Running);
    let before=k.sm_global_usage().unwrap();k.sm_collect_session(a,s,root).unwrap();
    let after=k.sm_global_usage().unwrap();assert_eq!(after.data.records,baseline.data.records);
    assert_eq!(after.data.bytes,baseline.data.bytes);assert_eq!(after.control.records,0);
    assert_eq!(after.data.work,before.data.work);assert_eq!(after.control.work,before.control.work);
    assert!(k.sm_collect_session(a,s,root).is_err());
}
#[test]
fn sm149_operation_cancel_commit_and_closed_session_custody(){
    let mut k=machine(policy(),native_policy(128,4));let f=fixture(&mut k);let service=actor(&mut k);
    let (op,cancel,result)=k.sm_begin_operation(f.a,service,f.s,f.src,Extent::Route(f.route)).unwrap();
    let Item::Operation(o)=entry(&k,op) else{panic!()};
    assert_eq!(k.native_operation_result(f.a.process,o.native),Err(Error::Denied));
    assert_eq!(k.native_service_status(service.process,o.native),Err(Error::Denied));
    assert_eq!(k.native_collect_operation(f.a.process,o.native),Err(Error::Denied));
    assert_eq!(k.native_grant_cancel(o.native,f.a.process),Err(Error::Denied));
    assert_eq!(k.sm_cancel_operation(f.b,f.s,op,cancel),Err(Error::Denied));
    assert_eq!(k.sm_cancel_operation(f.a,f.s,op,result),Err(Error::Denied));
    assert_eq!(k.sm_collect_operation(f.a,f.s,op,result),Err(Error::Busy));
    k.sm_detach(f.a,f.route,f.rg).unwrap();
    assert_eq!(k.sm_begin_operation(f.a,service,f.s,f.src,Extent::Route(f.route)),Err(Error::Stale));
    let (op2,c2,r2)=k.sm_begin_operation(f.a,service,f.s,f.src,Extent::Session).unwrap();
    let other=k.sm_grant_cancel(f.a,f.s,op,f.b).unwrap();
    k.sm_cancel_operation(f.b,f.s,op,other).unwrap();
    k.sm_cancel_operation(f.a,f.s,op2,c2).unwrap();
    k.sm_close_session(f.a,f.s,f.root).unwrap();
    assert_eq!(k.sm_collect_session(f.a,f.s,f.root),Err(Error::Busy));
    assert_eq!(k.sm_settle_operation(f.b,f.s,op,OperationAction::Commit(99)),Err(Error::Denied));
    k.sm_settle_operation(service,f.s,op,OperationAction::Commit(42)).unwrap();
    assert_eq!(k.sm_settle_operation(service,f.s,op,OperationAction::CancelNoEffect),Err(Error::Busy));
    assert_eq!(k.sm_operation_result(f.a,f.s,op,result),Err(Error::Busy));
    k.sm_settle_operation(service,f.s,op,OperationAction::Publish).unwrap();
    assert_eq!(k.sm_settle_operation(service,f.s,op2,OperationAction::CancelNoEffect),Ok(()));
    assert_eq!(k.sm_settle_operation(service,f.s,op2,OperationAction::Commit(5)),Err(Error::Busy));
    assert_eq!(k.sm_operation_result(f.a,f.s,op,result).unwrap().value,42);
    assert_eq!(k.sm_operation_result(f.b,f.s,op,result),Err(Error::Denied));
    assert_eq!(k.sm_reclaim_transport(f.s,f.route.transport),Err(Error::Busy));
    assert_eq!(k.sm_collect_operation(f.a,f.s,op,result).unwrap().phase,OperationPhase::Done);
    assert_eq!(k.sm_collect_operation(f.a,f.s,op2,r2).unwrap().phase,OperationPhase::Cancelled);
    assert!(k.sm_collect_operation(f.a,f.s,op,result).is_err());
}
#[test]
fn sm149_exact_incarnation_death_reconnect_and_orphan_settlement(){
    let mut k=machine(policy(),native_policy(128,4));let f=fixture(&mut k);let service=actor(&mut k);
    // An independent administrator survives the requester's death.
    let admin=k.sm_issue_root(f.a,f.b,Scope::Whole(f.s),WHOLE).unwrap();
    let (op,_,result)=k.sm_begin_operation(f.a,service,f.s,f.src,Extent::Route(f.route)).unwrap();
    k.finish_process(f.a.process.slot,ProcessResult::Forced);
    assert!(k.validate_process_key(&f.a.process).is_some());
    k.reclaim_process(f.a.process.slot);
    assert!(k.validate_process_key(&f.a.process).is_some());
    assert_eq!(k.sm_registry().unwrap().lane(f.route.lane),Ok((f.route,false)));
    assert!(k.sm_service_status(service,f.s,op).unwrap().cancellation_requested);
    k.sm_settle_operation(service,f.s,op,OperationAction::Commit(7)).unwrap();
    k.sm_settle_operation(service,f.s,op,OperationAction::Publish).unwrap();
    k.reclaim_process(f.a.process.slot);
    let key=spawn(&mut k);assert_eq!(key.slot,f.a.process.slot);assert_ne!(key.generation,f.a.process.generation);
    let replacement=k.sm_register_actor(f.a.subject,key).unwrap();
    assert_eq!(k.sm_operation_result(replacement,f.s,op,result),Err(Error::Denied));
    let g=k.sm_issue_root(f.b,replacement,Scope::Member(f.s,f.src),MEMBER).unwrap();
    let t=k.sm_provision_transport(f.b,f.s,f.src,replacement).unwrap();
    assert_eq!(k.sm_reattach(replacement,f.route,f.ag,t),Err(Error::Denied));
    let route=k.sm_reattach(replacement,f.route,g,t).unwrap();
    assert_eq!(route.actor,replacement);assert_eq!(route.epoch,2);
    assert_eq!(k.sm_reclaim_operation(service,f.s,op).unwrap().value,7);
    assert!(k.sm_reclaim_operation(service,f.s,op).is_err());
    k.sm_close_session(f.b,f.s,admin).unwrap();
    assert_eq!(k.processes[key.slot].state,ProcessState::Running);
}
#[test]
fn sm149_actual_cleanup_exact_once_and_no_implicit_process_control(){
    let mut k=machine(policy(),native_policy(128,4));let f=fixture(&mut k);
    let b=bind(&mut k,f,Delivery::CurrentOnly);let receipt=k.sm_emit(f.a,f.route,f.rg,b,5).unwrap();
    // A whole-session administrator has no native process-control grant.
    assert!(k.native_control(f.a.process,f.root.0,super::super::Control::ForceEnd).is_err());
    assert_eq!(k.processes[f.b.process.slot].state,ProcessState::Running);
    assert_eq!(k.sm_reclaim_binding(f.s,b),Err(Error::Busy));assert_eq!(k.sm_reclaim_transport(f.s,f.route.transport),Err(Error::Busy));
    k.sm_close_session(f.a,f.s,f.root).unwrap();let before=k.sm_global_usage().unwrap();
    assert!(k.sm_take(f.b,f.bg,receipt).is_err()); // failed attempt charged, receipt retained
    assert_eq!(k.sm_reclaim_member(f.s,f.src),Err(Error::Busy));assert_eq!(k.sm_collect_session(f.a,f.s,f.root),Err(Error::Busy));
    k.sm_discard_receipt(receipt).unwrap();k.sm_reclaim_receipt(receipt).unwrap();
    assert!(k.sm_reclaim_receipt(receipt).is_err());k.sm_reclaim_binding(f.s,b).unwrap();
    k.sm_reclaim_transport(f.s,f.route.transport).unwrap();k.sm_reclaim_lane(f.route).unwrap();
    k.sm_reclaim_member(f.s,f.src).unwrap();k.sm_reclaim_member(f.s,f.dst).unwrap();
    let work=k.sm_global_usage().unwrap();k.sm_collect_session(f.a,f.s,f.root).unwrap();
    let after=k.sm_global_usage().unwrap();
    assert_eq!(after.data.records,0);assert_eq!(after.control.records,0);assert_eq!(ncount(&k),0);
    assert_eq!(after.data.work,work.data.work);assert_eq!(after.control.work,before.control.work);
    assert_eq!(k.processes[f.a.process.slot].state,ProcessState::Running);
    assert_eq!(k.processes[f.b.process.slot].state,ProcessState::Running);
    assert!(!k.native_shutdown_requested(f.a.process).unwrap());assert!(!k.native_shutdown_requested(f.b.process).unwrap());
}
#[test]
fn sm149_generation_and_identity_overflow_refuse_without_publication(){
    let mut k=machine(policy(),native_policy(128,4));let f=fixture(&mut k);
    k.sm_detach(f.a,f.route,f.rg).unwrap();
    let t=k.sm_provision_transport(f.a,f.s,f.src,f.a).unwrap();
    let end=Route{epoch:u64::MAX,..f.route};
    k.sm_registry_mut().unwrap().put(end.lane,Item::Lane{route:end,attached:false});
    assert_eq!(k.sm_reattach(f.a,end,f.ag,t),Err(Error::Exhausted));
    assert_eq!(k.sm_registry().unwrap().lane(end.lane),Ok((end,false)));
    let before=k.sm_global_usage().unwrap();k.sm_registry_mut().unwrap().next=Some(u64::MAX);
    assert_eq!(k.sm_create_session(f.a,WHOLE),Err(Error::Exhausted));
    let after=k.sm_global_usage().unwrap();assert_eq!(before.data.records,after.data.records);assert_eq!(before.control,after.control);
    assert_eq!(k.sm_registry().unwrap().next,Some(u64::MAX));
}
#[test]
fn sm149_subject_actor_ceiling_and_owner_work_persists_across_reuse(){
    let mut p=policy();p.subjects=1;p.actors=2;p.actors_per_subject=1;
    let mut k=machine(p,native_policy(64,4));let a=actor(&mut k);let key=spawn(&mut k);
    assert_eq!(k.sm_new_subject(),Err(Error::Capacity));
    let before=k.sm_owner_usage(a.subject).unwrap();
    assert_eq!(k.sm_register_actor(a.subject,key),Err(Error::Capacity));
    assert!(k.sm_owner_usage(a.subject).unwrap().data.work>before.data.work);
    k.finish_process(a.process.slot,ProcessResult::Forced);k.reclaim_process(a.process.slot);
    let new=k.sm_register_actor(a.subject,key).unwrap();assert_ne!(new,a);
    assert!(k.sm_owner_usage(a.subject).unwrap().data.work>before.data.work);
    assert_eq!(k.sm_create_session(a,WHOLE),Err(Error::Denied));
    assert!(k.sm_create_session(new,WHOLE).is_ok());
}
#[test]
fn sm149_historical_origin_death_and_receiver_replacement(){
    let mut k=machine(policy(),native_policy(128,4));let f=fixture(&mut k);
    let b=bind(&mut k,f,Delivery::RetainOriginal);
    let first=k.sm_emit(f.a,f.route,f.rg,b,1).unwrap();
    let second=k.sm_emit(f.a,f.route,f.rg,b,2).unwrap();
    // Neither death nor replacement can erase or relabel accepted receipts.
    let admin=k.sm_issue_root(f.a,f.b,Scope::Whole(f.s),WHOLE).unwrap();
    k.finish_process(f.a.process.slot,ProcessResult::Forced);k.reclaim_process(f.a.process.slot);
    assert_eq!(k.sm_take_next(f.b,f.s,f.bg,b),Ok(first));
    k.sm_reclaim_receipt(first).unwrap();
    k.finish_process(f.b.process.slot,ProcessResult::Forced);k.reclaim_process(f.b.process.slot);
    let key=spawn(&mut k);let replacement=k.sm_register_actor(f.b.subject,key).unwrap();
    let g=k.sm_issue_root(replacement,replacement,Scope::Member(f.s,f.dst),RECEIVE).unwrap();
    assert_eq!(k.sm_take_next(replacement,f.s,g,b),Err(Error::Denied));
    assert_eq!(k.sm_close_session(replacement,f.s,admin),Err(Error::Denied));
    assert_eq!(k.sm_discard_head(f.s,b),Ok(second));k.sm_reclaim_receipt(second).unwrap();
    k.sm_reclaim_binding(f.s,b).unwrap();assert_eq!(ncount(&k),0);
}
#[test]
fn sm149_settle_and_collect_with_exhausted_ordinary_work(){
    let n=native_policy(128,4);let mut p=policy();let cost=p.attempt_work(n.reserved_records().unwrap()).unwrap();
    p.session.work=cost*10;
    let mut k=machine(p,n);let f=fixture(&mut k);let service=actor(&mut k);
    let (op,cancel,result)=k.sm_begin_operation(f.a,service,f.s,f.src,Extent::Route(f.route)).unwrap();
    k.sm_cancel_operation(f.a,f.s,op,cancel).unwrap();
    assert_eq!(k.sm_session_usage(f.s).unwrap().data.work,p.session.work);
    assert_eq!(k.sm_cancel_operation(f.a,f.s,op,cancel),Err(Error::Work));
    k.sm_close_session(f.a,f.s,f.root).unwrap();
    let before=k.sm_session_usage(f.s).unwrap();
    k.sm_settle_operation(service,f.s,op,OperationAction::Commit(99)).unwrap();
    k.sm_settle_operation(service,f.s,op,OperationAction::Publish).unwrap();
    let status=k.sm_collect_operation(f.a,f.s,op,result).unwrap();assert_eq!(status.value,99);
    let after=k.sm_session_usage(f.s).unwrap();assert!(after.data.records<before.data.records);
    assert_eq!(after.data.work,before.data.work);assert_eq!(after.control.work,before.control.work);
}
#[test]
fn sm149_reserved_control_capacity_is_independent_and_reusable(){
    let mut p=policy();p.owner_control.records=1;
    let mut k=machine(p,native_policy(128,4));let a=actor(&mut k);
    let (s,root)=k.sm_create_session(a,WHOLE).unwrap();
    let before=k.sm_owner_usage(a.subject).unwrap();
    assert_eq!(k.sm_create_session(a,WHOLE),Err(Error::Capacity));
    let after=k.sm_owner_usage(a.subject).unwrap();
    assert_eq!(after.control,before.control);assert_eq!(after.data.records,before.data.records);assert!(after.data.work>before.data.work);
    k.sm_close_session(a,s,root).unwrap();k.sm_collect_session(a,s,root).unwrap();
    let restored=k.sm_owner_usage(a.subject).unwrap();assert_eq!(restored.control.records,0);assert_eq!(restored.control.work,before.control.work);
    let (new,_) = k.sm_create_session(a,WHOLE).unwrap();assert_ne!(new,s);
}
