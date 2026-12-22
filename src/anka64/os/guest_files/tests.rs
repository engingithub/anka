use super::*;
use crate::anka64::guest_files_demo::{namespace,Lab};
use std::sync::{Arc,atomic::{AtomicBool,Ordering}};
struct Temp(std::path::PathBuf);
impl Temp {fn new()->Self {static N:std::sync::atomic::AtomicU64=std::sync::atomic::AtomicU64::new(1);
    Self(std::env::temp_dir().join(format!("anka-gf130-{}-{}",std::process::id(),N.fetch_add(1,Ordering::Relaxed))))}}
impl Drop for Temp {fn drop(&mut self){let _=std::fs::remove_dir_all(&self.0);}}
struct Policy(Arc<AtomicBool>);
impl Evidence for Policy {fn authorize(&mut self,s:Scope<'_>)->Verdict {
    if self.0.load(Ordering::SeqCst){Lab.authorize(s)}else{Verdict::Invalid}
}}
fn profile()->crate::anka64::authority_persistence::ordinary_file::snapshots::Profile {
    crate::anka64::authority_persistence::ordinary_file::snapshots::Profile::parse(include_str!("../../../../config/ordinary-file-snapshots.conf")).unwrap()
}
fn machine()->(Kernel,ProcessKey,Temp,Arc<AtomicBool>) {
    let tmp=Temp::new();let store=Store::provision(&tmp.0,namespace(),profile()).unwrap();
    let allowed=Arc::new(AtomicBool::new(true));
    let binding=Binding::new(store,"guest-note.txt",READ|WRITE|LOOKUP|CREATE,Box::new(Policy(allowed.clone()))).unwrap();
    let mut k=Kernel::new(Fabric::with_application_heap(0x1000000).unwrap());k.enable_heap_service(0x100000).unwrap();
    let domain=k.fabric.create_domain();
    // The cleanup worker already owns an agent. Reserve a distinct identity
    // from the same monotonic allocator instead of replacing its registration.
    let agent=AgentId(k.next_agent);k.next_agent=k.next_agent.checked_add(1).unwrap();
    assert!(!k.fabric.agents.contains_key(&agent));
    k.fabric.register_agent(agent,AgentKind::Cpu(CoreId(0)),domain);
    let mut core=Anka64Core::new(agent,domain);core.enable_protected_context().unwrap();let key=k.spawn(core);
    let account=k.compiler_heap_account(key).unwrap();let owner=k.processes[key.slot].core.heap_owner().unwrap();
    let storage=k.fabric.scoped_pointers.reserve_host_storage(account,8192,k.fabric.scoped_pointers.revision()).unwrap();
    let scope=k.fabric.scoped_pointers.issue_opaque(owner).unwrap();
    // This unit fixture supplies the trusted binding directly. Real runner
    // binding and protected compiler execution are tested by the guest witness.
    let actor=Actor{caller:crate::anka64::authority_persistence::ordinary_file::Caller{owner:key.slot as u64+1,incarnation:key.generation as u64+1},executor:owner.context,execution:key.generation as u64+1};
    k.guest_files=Some(Service{owner,actor,binding,scope,handle:None,buffer:vec![0;16],storage,reply:Reply::empty(),unsettled:None});
    (k,key,tmp,allowed)
}
fn trap(k:&mut Kernel,key:ProcessKey,n:u64,op:u64,h:Option<ScopedPointer>,b:Option<ScopedPointer>,count:u64) {
    let c=&mut k.processes[key.slot].core;
    for i in 0..8 {c.write_register(i,0);}
    c.write_register(0,n);c.write_register(1,op);c.install_pointer(2,h).unwrap();c.install_pointer(4,b).unwrap();c.write_register(6,count);
    c.enter_event(EventFrame{return_pc:0,return_privilege:Privilege::User,interrupts_were_enabled:false,cause:EventCause::Syscall});c.halted=true;
}
fn call(k:&mut Kernel,key:ProcessKey,n:u64,op:u64,h:Option<ScopedPointer>,b:Option<ScopedPointer>,count:u64)->u64 {
    trap(k,key,n,op,h,b,count);let(w,t)=k.processes[key.slot].core.protected_syscall_image().unwrap();k.handle_guest_file(key.slot,w,t);k.processes[key.slot].core.r[0]
}
fn reference(k:&mut Kernel,key:ProcessKey,op:u64,p:Option<ScopedPointer>)->Option<ScopedPointer> {
    call(k,key,26,op,p,None,0);k.processes[key.slot].core.authenticated_pointer(&k.fabric,0).unwrap()
}
fn allocate(k:&mut Kernel,key:ProcessKey,n:u64)->ScopedPointer {
    trap(k,key,21,n,None,None,0);let(w,t)=k.processes[key.slot].core.protected_syscall_image().unwrap();k.handle_malloc(key.slot,w,t);
    k.processes[key.slot].core.authenticated_pointer(&k.fabric,0).unwrap().unwrap()
}
fn seed(k:&mut Kernel,key:ProcessKey,p:ScopedPointer,b:&[u8]) {let c=&k.processes[key.slot].core;k.fabric.write_heap_bytes(c.heap_owner().unwrap(),c.agent,p,b).unwrap();}
fn protect_runner_fixture(k:&mut Kernel,key:ProcessKey) {
    use crate::anka64::pointer_frames::{ValidatedPointerProgram,FrameManifest};
    let mut a=Asm64::new();a.pframe(0);a.nop();a.punframe();a.nop();a.ret();a.nop();
    let bytes=a.to_bytes();
    let program=ValidatedPointerProgram::validate(&bytes,vec![FrameManifest{
        entry:0,end:bytes.len() as u64,size:16,exits:vec![8],locals:vec![]}]).unwrap();
    let text=k.fabric.alloc_object("gf130-gate-text",4096,ObjectKind::Memory);
    let stack=k.fabric.alloc_object("gf130-gate-stack",4096,ObjectKind::Memory);
    assert!(k.fabric.place_object(text,0x20000));assert!(k.fabric.place_object(stack,0x30000));
    k.fabric.write_physical(0x20000,&bytes);assert!(k.fabric.seal_object(text));
    let c=&mut k.processes[key.slot].core;
    k.fabric.grant(c.domain,text,0,4096,Permissions::RX);
    k.fabric.grant(c.domain,stack,0,4096,Permissions::RW);
    c.address_map.add(0,4096,text);c.address_map.add(0x8000,4096,stack);
    c.admit_pointer_program(&mut k.fabric,program,0,0x8000,0x9000).unwrap();
    k.application_run=Some(super::super::application_run::ApplicationRunEnvelope{
        spawned:true,socket:false,last_socket:None,trace_records:crate::anka64::dev_runner::DevelopmentRunConfig::default().trace_records});
}
#[test]
fn gf130_bounded_runner_dispatches_file_calls_only_with_exact_live_binding() {
    let(mut k,key,_tmp,allowed)=machine();protect_runner_fixture(&mut k,key);
    assert!(k.processes[key.slot].core.protected_application());
    // Use the real outer dispatcher, not the service handler directly.
    trap(&mut k,key,SYS_FILE_REF,0,None,None,0);k.handle_syscall(key.slot);
    let scope=k.processes[key.slot].core.authenticated_pointer(&k.fabric,0).unwrap().unwrap();
    trap(&mut k,key,SYS_FILE_REF,1,Some(scope),None,0);k.handle_syscall(key.slot);
    let h=k.processes[key.slot].core.authenticated_pointer(&k.fabric,0).unwrap().unwrap();
    trap(&mut k,key,SYS_FILE_RESULT,1,None,None,0);k.handle_syscall(key.slot);
    assert_eq!(k.processes[key.slot].core.r[0],1);
    // Dispatch admission does not bypass backend evidence. Close still works
    // after revocation; opening again is denied by the file service.
    allowed.store(false,Ordering::SeqCst);
    trap(&mut k,key,SYS_FILE_IO,3,Some(h),None,0);k.handle_syscall(key.slot);
    assert_eq!(k.processes[key.slot].core.r[0],0);
    trap(&mut k,key,SYS_FILE_REF,2,Some(scope),None,0);k.handle_syscall(key.slot);
    assert!(k.processes[key.slot].core.authenticated_pointer(&k.fabric,0).unwrap().is_none());
    assert_eq!(k.guest_files.as_ref().unwrap().reply.status,1);
    assert_eq!(k.processes[key.slot].state,ProcessState::Running);

    for n in [SYS_FILE_REF,SYS_FILE_IO,SYS_FILE_RESULT] {
        trap(&mut k,key,n,0,None,None,0);
        assert!(k.application_run_syscall_allowed(key.slot));
        // A socket realm does not inherit the local file profile.
        k.application_run.as_mut().unwrap().socket=true;
        assert!(!k.application_run_syscall_allowed(key.slot));
        k.application_run.as_mut().unwrap().socket=false;
        // Merely possessing a Service in the kernel cannot admit another slot,
        // generation, context, missing binding or retired scope.
        let owner=k.guest_files.as_ref().unwrap().owner;
        for changed in 0..3 {
            let mut other=owner;
            if changed==0 {other.process.slot+=1;}
            if changed==1 {other.process.generation+=1;}
            if changed==2 {other.context+=1;}
            k.guest_files.as_mut().unwrap().owner=other;
            assert!(!k.application_run_syscall_allowed(key.slot));
            k.guest_files.as_mut().unwrap().owner=owner;
        }
        let binding=k.guest_files.take();assert!(!k.application_run_syscall_allowed(key.slot));k.guest_files=binding;
        assert!(k.processes[key.slot].core.event_return().is_some());k.processes[key.slot].core.halted=false;
    }
    // Existing disallowed operations remain disallowed even with a file binding.
    trap(&mut k,key,SYS_SPAWN,0,None,None,0);assert!(!k.application_run_syscall_allowed(key.slot));
    assert!(k.processes[key.slot].core.event_return().is_some());k.processes[key.slot].core.halted=false;
    let owner=k.guest_files.as_ref().unwrap().owner;
    k.fabric.scoped_pointers.retire_opaque(scope,owner).unwrap();
    trap(&mut k,key,SYS_FILE_REF,0,None,None,0);assert!(!k.application_run_syscall_allowed(key.slot));
}
#[test]
fn gf130_bounded_runner_faults_each_unbound_file_syscall() {
    for n in [SYS_FILE_REF,SYS_FILE_IO,SYS_FILE_RESULT] {
        let(mut k,key,_tmp,_)=machine();protect_runner_fixture(&mut k,key);
        k.discard_all_guest_files();
        assert!(k.guest_files.is_none() && k.guest_directories.is_none());
        trap(&mut k,key,n,if n==SYS_FILE_IO {4}else{0},None,None,0);
        assert!(k.processes[key.slot].core.protected_syscall_image().is_some());
        assert!(!k.application_run_syscall_allowed(key.slot));
        // Enter through the real dispatcher: calling handle_guest_file directly
        // would bypass this gate and return null/-1 instead of terminating.
        k.handle_syscall(key.slot);
        assert_eq!(k.processes[key.slot].result,Some(ProcessResult::ProtectionFault));
        assert_eq!(k.processes[key.slot].state,ProcessState::Zombie);
        assert!(k.byte_output.is_empty());
    }
}
#[test]
fn gf130_reference_requires_kind_exact_owner_and_cannot_be_dereferenced() {
    let(mut k,key,_tmp,_)=machine();let scope=reference(&mut k,key,0,None).unwrap();
    let c=&k.processes[key.slot].core;
    assert!(c.syscall_read_span(&k.fabric,scope,1).is_err());assert!(c.syscall_write_span(&k.fabric,scope,1).is_err());
    let mut other=Anka64Core::new(AgentId(101),c.domain);
    other.bind_heap_process(key);other.install_pointer(0,Some(scope)).unwrap();
    assert!(other.authenticated_pointer(&k.fabric,0).is_err());
    trap(&mut k,key,26,1,Some(scope),None,0);
    // Strip authentic kind while retaining exact payload bits.
    let c=&mut k.processes[key.slot].core;assert!(c.event_return().is_some());let words=scope.words();c.write_register(2,words[0]);c.write_register(3,words[1]);
    c.enter_event(EventFrame{return_pc:0,return_privilege:Privilege::User,interrupts_were_enabled:false,cause:EventCause::Syscall});
    let(w,t)=c.protected_syscall_image().unwrap();k.handle_guest_file(key.slot,w,t);
    assert_eq!(k.guest_files.as_ref().unwrap().reply.status,1);
    assert!(k.guest_files.as_ref().unwrap().handle.is_none());
}
#[test]
fn gf130_close_invalidates_alias_and_reopen_has_fresh_epoch() {
    let(mut k,key,_tmp,allowed)=machine();let scope=reference(&mut k,key,0,None).unwrap();
    let first=reference(&mut k,key,1,Some(scope)).unwrap();
    allowed.store(false,Ordering::SeqCst);assert_eq!(call(&mut k,key,27,3,Some(first),None,0),0);
    assert!(k.fabric.scoped_pointers.opaque_owner(first).is_none());
    assert!(reference(&mut k,key,2,Some(scope)).is_none());allowed.store(true,Ordering::SeqCst);
    let second=reference(&mut k,key,2,Some(scope)).unwrap();assert_ne!(first,second);
    assert_eq!(call(&mut k,key,27,4,Some(first),None,0),u64::MAX);
}
#[test]
fn gf130_protected_read_write_prefix_zero_eof_and_cleanup() {
    let(mut k,key,_tmp,_)=machine();let scope=reference(&mut k,key,0,None).unwrap();let h=reference(&mut k,key,1,Some(scope)).unwrap();
    let b=allocate(&mut k,key,16);seed(&mut k,key,b,b"abc?????????????");
    assert_eq!(call(&mut k,key,27,5,Some(h),Some(b),3),3);assert_eq!(k.guest_files.as_ref().unwrap().reply.effect,1);
    assert_eq!(call(&mut k,key,27,3,Some(h),None,0),0);let h=reference(&mut k,key,2,Some(scope)).unwrap();seed(&mut k,key,b,&[63;16]);
    assert_eq!(call(&mut k,key,27,4,Some(h),Some(b),16),3);
    assert_eq!(k.guest_files.as_ref().unwrap().reply.revision,2);
    let c=&k.processes[key.slot].core;let mut got=[0;16];k.fabric.read_heap_bytes(c.heap_owner().unwrap(),c.agent,b,&mut got).unwrap();assert_eq!(&got,b"abc?????????????");
    assert_eq!(call(&mut k,key,27,4,Some(h),None,0),0);assert_eq!(k.guest_files.as_ref().unwrap().reply.eof,0);
    assert_eq!(call(&mut k,key,27,4,Some(h),None,1),0);assert_eq!(k.guest_files.as_ref().unwrap().reply.eof,1);
    let owner=k.guest_files.as_ref().unwrap().owner;k.discard_guest_files_owned_by(owner);
    assert!(k.guest_files.is_none());assert!(k.fabric.scoped_pointers.opaque_owner(scope).is_none());assert!(k.fabric.scoped_pointers.opaque_owner(h).is_none());
}
#[test]
fn gf130_revocation_and_capacity_do_not_disclose_bytes() {
    let(mut k,key,_tmp,allowed)=machine();let scope=reference(&mut k,key,0,None).unwrap();let h=reference(&mut k,key,1,Some(scope)).unwrap();
    let b=allocate(&mut k,key,16);seed(&mut k,key,b,b"abc?????????????");assert_eq!(call(&mut k,key,27,5,Some(h),Some(b),3),3);
    call(&mut k,key,27,3,Some(h),None,0);let h=reference(&mut k,key,2,Some(scope)).unwrap();seed(&mut k,key,b,&[63;16]);
    assert_eq!(call(&mut k,key,27,4,Some(h),Some(b),17),u64::MAX);
    allowed.store(false,Ordering::SeqCst);assert_eq!(call(&mut k,key,27,4,Some(h),Some(b),3),u64::MAX);
    let c=&k.processes[key.slot].core;let mut got=[0;16];k.fabric.read_heap_bytes(c.heap_owner().unwrap(),c.agent,b,&mut got).unwrap();assert_eq!(got,[63;16]);
}
#[test]
fn gf130_pointer_cells_cannot_be_serialized_and_unknown_write_blocks_reissue() {
    let(mut k,key,_tmp,allowed)=machine();let scope=reference(&mut k,key,0,None).unwrap();let h=reference(&mut k,key,1,Some(scope)).unwrap();
    let b=allocate(&mut k,key,16);let c=&k.processes[key.slot].core;
    k.fabric.store_heap_pointer_cell(c.heap_owner().unwrap(),c.agent,b,Some(scope)).unwrap();
    assert_eq!(call(&mut k,key,27,5,Some(h),Some(b),16),u64::MAX);assert!(k.guest_files.as_ref().unwrap().unsettled.is_none());
    let plain=allocate(&mut k,key,16);seed(&mut k,key,plain,b"abc");
    k.guest_files.as_mut().unwrap().binding.evidence=EvidenceBox(Box::new(DenyNth{calls:0,n:2}));
    assert_eq!(call(&mut k,key,27,5,Some(h),Some(plain),3),u64::MAX);
    let first=k.guest_files.as_ref().unwrap().reply;assert_eq!((first.status,first.effect),(7,2));
    allowed.store(true,Ordering::SeqCst);call(&mut k,key,27,5,Some(h),Some(plain),3);
    assert_eq!(k.guest_files.as_ref().unwrap().reply.request,first.request);
}

struct DenyNth {calls:usize,n:usize}
impl Evidence for DenyNth {fn authorize(&mut self,s:Scope<'_>)->Verdict {
    self.calls+=1;if self.calls>=self.n {Verdict::Invalid}else{Lab.authorize(s)}
}}
struct CountEvidence(Arc<std::sync::atomic::AtomicUsize>);
impl Evidence for CountEvidence {fn authorize(&mut self,s:Scope<'_>)->Verdict {
    self.0.fetch_add(1,Ordering::SeqCst);Lab.authorize(s)
}}
#[test]
fn gf130_heap_cell_overlap_refused_before_io_and_short_read_checks_only_prefix() {
    let(mut k,key,_tmp,_)=machine();let scope=reference(&mut k,key,0,None).unwrap();
    let h=reference(&mut k,key,1,Some(scope)).unwrap();let b=allocate(&mut k,key,48);
    seed(&mut k,key,b,b"Anka64\n?????????????????????????????????????????");
    let owner=k.processes[key.slot].core.heap_owner().unwrap();let agent=k.processes[key.slot].core.agent;
    let cell=k.fabric.scoped_pointers.add_heap_pointer(b,owner,16).unwrap();
    k.fabric.store_heap_pointer_cell(owner,agent,cell,Some(scope)).unwrap();
    // Adjacent plain bytes remain usable despite a tagged cell elsewhere.
    assert_eq!(call(&mut k,key,27,5,Some(h),Some(b),7),7);
    call(&mut k,key,27,3,Some(h),None,0);let h=reference(&mut k,key,2,Some(scope)).unwrap();
    let calls=Arc::new(std::sync::atomic::AtomicUsize::new(0));
    k.guest_files.as_mut().unwrap().binding.evidence=EvidenceBox(Box::new(CountEvidence(calls.clone())));
    let mut before=[0;48];k.fabric.read_heap_bytes(owner,agent,b,&mut before).unwrap();
    let next=k.guest_files.as_ref().unwrap().binding.store.next_request().unwrap();
    // Cover an unaligned partial overlap and both ends of the protected cell.
    for (offset,length) in [(15,2),(16,16),(17,1),(31,1)] {
        let p=k.fabric.scoped_pointers.add_heap_pointer(b,owner,offset).unwrap();
        for op in [4,5] {
            assert_eq!(call(&mut k,key,27,op,Some(h),Some(p),length),u64::MAX);
            let s=k.guest_files.as_ref().unwrap();assert_eq!((s.reply.status,s.reply.effect),(1,0));
            assert!(s.unsettled.is_none());assert_eq!(s.binding.store.head_revision().unwrap(),2);
            assert_eq!(s.binding.store.next_request().unwrap(),next);
            assert_eq!(calls.load(Ordering::SeqCst),0);
            let mut after=[0;48];k.fabric.read_heap_bytes(owner,agent,b,&mut after).unwrap();assert_eq!(after,before);
            assert_eq!(k.fabric.load_heap_pointer_cell(owner,agent,cell).unwrap(),Some(scope));
        }
    }
    assert_eq!(call(&mut k,key,27,4,Some(h),Some(cell),0),0);
    // Requested range crosses the cell, but the actual seven-byte prefix ends
    // immediately before it. Denied reads above must not have advanced cursor.
    let dst=k.fabric.scoped_pointers.add_heap_pointer(b,owner,9).unwrap();
    assert_eq!(call(&mut k,key,27,4,Some(h),Some(dst),16),7);
    let mut after=[0;48];k.fabric.read_heap_bytes(owner,agent,b,&mut after).unwrap();
    assert_eq!(&after[..9],&before[..9]);assert_eq!(&after[9..16],b"Anka64\n");assert_eq!(&after[16..],&before[16..]);
    assert_eq!(k.fabric.load_heap_pointer_cell(owner,agent,cell).unwrap(),Some(scope));
    assert_eq!(call(&mut k,key,27,4,Some(h),Some(cell),1),0);
    assert_eq!(k.guest_files.as_ref().unwrap().reply.eof,1);
}
#[test]
fn gf130_stale_pointer_cell_is_still_not_a_file_byte_buffer() {
    let(mut k,key,_tmp,_)=machine();let scope=reference(&mut k,key,0,None).unwrap();
    let h=reference(&mut k,key,1,Some(scope)).unwrap();let b=allocate(&mut k,key,16);
    seed(&mut k,key,b,b"x");assert_eq!(call(&mut k,key,27,5,Some(h),Some(b),1),1);
    let owner=k.processes[key.slot].core.heap_owner().unwrap();let agent=k.processes[key.slot].core.agent;
    k.fabric.store_heap_pointer_cell(owner,agent,b,Some(h)).unwrap();
    assert_eq!(call(&mut k,key,27,3,Some(h),None,0),0);
    let current=reference(&mut k,key,2,Some(scope)).unwrap();assert_ne!(current,h);
    for op in [4,5] {assert_eq!(call(&mut k,key,27,op,Some(current),Some(b),1),u64::MAX);}
    assert_eq!(k.guest_files.as_ref().unwrap().binding.store.head_revision().unwrap(),2);
    // A regular scalar store deliberately erases kind; it still cannot mint it.
    seed(&mut k,key,b,b"?");
    assert_eq!(call(&mut k,key,27,4,Some(current),Some(b),1),1);
}
#[test]
fn gf130_postcommit_denial_retains_exact_outcome_without_reexecution() {
    let(mut k,key,_tmp,_)=machine();let scope=reference(&mut k,key,0,None).unwrap();let h=reference(&mut k,key,1,Some(scope)).unwrap();
    let b=allocate(&mut k,key,16);seed(&mut k,key,b,b"abc");
    k.guest_files.as_mut().unwrap().binding.evidence=EvidenceBox(Box::new(DenyNth{calls:0,n:3}));
    assert_eq!(call(&mut k,key,27,5,Some(h),Some(b),3),u64::MAX);
    let request=k.guest_files.as_ref().unwrap().unsettled.unwrap();
    assert_eq!(k.guest_files.as_ref().unwrap().binding.store.head_revision().unwrap(),2);
    k.guest_files.as_mut().unwrap().binding.evidence=EvidenceBox(Box::new(Lab));
    assert_eq!(call(&mut k,key,27,7,Some(scope),None,0),3);
    let s=k.guest_files.as_ref().unwrap();assert_eq!(s.reply.effect,1);assert_eq!(s.reply.request,request);assert!(s.unsettled.is_none());
    assert_eq!(s.binding.store.head_revision().unwrap(),2);
}
#[test]
fn gf130_denial_before_submission_is_no_effect_and_allows_later_admission() {
    let(mut k,key,_tmp,allowed)=machine();let scope=reference(&mut k,key,0,None).unwrap();
    allowed.store(false,Ordering::SeqCst);assert!(reference(&mut k,key,1,Some(scope)).is_none());
    let s=k.guest_files.as_ref().unwrap();assert_eq!((s.reply.status,s.reply.effect),(1,0));assert!(s.unsettled.is_none());
    allowed.store(true,Ordering::SeqCst);assert!(reference(&mut k,key,1,Some(scope)).is_some());
}

#[test]
fn tc145_file_queries_and_seek_reuse_authenticated_snapshot_operations() {
    let(mut k,key,_tmp,allowed)=machine();let scope=reference(&mut k,key,0,None).unwrap();
    let h=reference(&mut k,key,1,Some(scope)).unwrap();let b=allocate(&mut k,key,16);
    seed(&mut k,key,b,b"abc");assert_eq!(call(&mut k,key,27,5,Some(h),Some(b),3),3);
    assert_eq!(call(&mut k,key,27,22,Some(h),None,2),3);
    assert_eq!(call(&mut k,key,27,22,Some(h),None,1),3);
    assert_eq!(call(&mut k,key,27,23,Some(h),None,1),0);
    assert_eq!(call(&mut k,key,27,23,Some(h),None,u64::MAX),u64::MAX);
    assert_eq!(call(&mut k,key,27,22,Some(h),None,1),1);
    assert_eq!(call(&mut k,key,27,22,Some(scope),None,1),u64::MAX);
    assert_eq!(call(&mut k,key,27,22,Some(h),Some(b),1),u64::MAX);
    allowed.store(false,Ordering::SeqCst);
    assert_eq!(call(&mut k,key,27,22,Some(h),None,1),u64::MAX);
    allowed.store(true,Ordering::SeqCst);
    assert_eq!(call(&mut k,key,27,3,Some(h),None,0),0);
    assert_eq!(call(&mut k,key,27,22,Some(h),None,1),u64::MAX);
}

fn stdio_call(k:&mut Kernel,key:ProcessKey,n:u64,op:u64,p:Option<ScopedPointer>,count:u64)->u64 {
    trap(k,key,n,op,p,None,count);let(w,t)=k.processes[key.slot].core.protected_syscall_image().unwrap();
    k.handle_stdio(key.slot,w,t);k.processes[key.slot].core.r[0]
}
#[test]
fn tc145_stdio_public_close_private_retirement_and_owner_custody() {
    let(mut k,key,_tmp,_)=machine();let state=allocate(&mut k,key,32);
    k.fabric.stdio_limits.values[0]=1;
    let base=stdio_call(&mut k,key,SYS_STDIO_IO,7,None,0);assert_ne!(base,u64::MAX);
    stdio_call(&mut k,key,SYS_STDIO_REF,1,Some(state),32);
    let token=k.processes[key.slot].core.authenticated_pointer(&k.fabric,0).unwrap().unwrap();
    assert_eq!(stdio_call(&mut k,key,SYS_STDIO_IO,7,None,0),base+32);
    assert!(k.processes[key.slot].core.syscall_read_span(&k.fabric,token,1).is_err());
    stdio_call(&mut k,key,SYS_STDIO_REF,2,Some(token),0);
    assert_eq!(k.processes[key.slot].core.authenticated_pointer(&k.fabric,0).unwrap(),Some(state));
    let owner=k.processes[key.slot].core.heap_owner().unwrap();
    let foreign=k.fabric.scoped_pointers.issue_opaque(AllocationOwner{context:owner.context+1,..owner}).unwrap();
    stdio_call(&mut k,key,SYS_STDIO_REF,2,Some(foreign),0);
    assert!(k.processes[key.slot].core.authenticated_pointer(&k.fabric,0).unwrap().is_none());
    assert_eq!(stdio_call(&mut k,key,SYS_STDIO_IO,3,Some(token),0),0);
    stdio_call(&mut k,key,SYS_STDIO_REF,2,Some(token),0);
    assert!(k.processes[key.slot].core.authenticated_pointer(&k.fabric,0).unwrap().is_none());
    // Closing entries still occupy the selected slot and retain their charge.
    stdio_call(&mut k,key,SYS_STDIO_REF,1,Some(state),32);
    assert!(k.processes[key.slot].core.authenticated_pointer(&k.fabric,0).unwrap().is_none());
    assert_eq!(stdio_call(&mut k,key,SYS_STDIO_IO,7,None,0),base+32);
    assert_eq!(stdio_call(&mut k,key,SYS_STDIO_IO,4,Some(state),0),0);
    assert_eq!(stdio_call(&mut k,key,SYS_STDIO_IO,7,None,0),base);
    assert_eq!(stdio_call(&mut k,key,SYS_STDIO_IO,4,Some(state),0),u64::MAX);
    k.discard_stdio_owned_by(owner);assert!(k.stdio_instances.is_empty());
}
