use super::*;
use crate::anka64::directories_demo::{Lab,namespace};
use std::sync::{Arc,atomic::{AtomicBool,AtomicU64,Ordering}};
struct Temp(std::path::PathBuf);
impl Temp{fn new()->Self{static N:AtomicU64=AtomicU64::new(1);Self(std::env::temp_dir().join(format!("anka-dr132-bridge-{}-{}",std::process::id(),N.fetch_add(1,Ordering::Relaxed))))}}
impl Drop for Temp{fn drop(&mut self){let _=std::fs::remove_dir_all(&self.0);}}
struct Policy(Arc<AtomicBool>);
impl dr::Evidence for Policy{
 fn authorize(&mut self,s:dr::Scope<'_>)->Verdict{if self.0.load(Ordering::SeqCst){Lab.authorize(s)}else{Verdict::Invalid}}
 fn file(&mut self,s:ordinary_file::snapshots::Scope<'_>)->Verdict{if self.0.load(Ordering::SeqCst){Lab.file(s)}else{Verdict::Invalid}}
}
fn machine()->(Kernel,ProcessKey,Temp,Arc<AtomicBool>){
 let tmp=Temp::new();let profile=dr::Profile::parse(include_str!("../../../../config/directories.conf"),ordinary_file::snapshots::Profile::parse(include_str!("../../../../config/ordinary-file-snapshots.conf")).unwrap()).unwrap();
 let store=dr::Store::provision(&tmp.0,namespace(),profile).unwrap();let allowed=Arc::new(AtomicBool::new(true));
 let mut binding=Binding::new(store,dr::ALL,ordinary_file::READ|ordinary_file::WRITE,Box::new(Policy(allowed.clone())),Vec::new()).unwrap();
 binding.adapters=AdapterProfile::parse(include_str!("../../../../config/nano-adapters.conf")).unwrap();
 let mut k=Kernel::new(Fabric::with_application_heap(0x1000000).unwrap());k.enable_heap_service(0x100000).unwrap();
 let domain=k.fabric.create_domain();let agent=AgentId(k.next_agent);k.next_agent=k.next_agent.checked_add(1).unwrap();k.fabric.register_agent(agent,AgentKind::Cpu(CoreId(0)),domain);
 let mut core=Anka64Core::new(agent,domain);core.enable_protected_context().unwrap();let key=k.spawn(core);let account=k.compiler_heap_account(key).unwrap();let owner=k.processes[key.slot].core.heap_owner().unwrap();
 let actor=dr::Actor{caller:ordinary_file::Caller{owner:key.slot as u64+1,incarnation:key.generation as u64+1},executor:owner.context,execution:key.generation as u64+1};
 let cap=binding.store.root(dr::ALL,actor,&mut binding.evidence).unwrap();let pointer=k.fabric.scoped_pointers.issue_opaque(owner).unwrap();
 let storage=k.fabric.scoped_pointers.reserve_host_storage(account,65536,k.fabric.scoped_pointers.revision()).unwrap();
 k.guest_directories=Some(Service{owner,actor,binding,slots:vec![Slot::new(pointer,Resource::Scope(Arc::new(cap)))],root:pointer,cwd:pointer,buffer:vec![0;4096],storage,reply:Reply::empty(),staged:None,target:None,expected:None,staged_path:None,adapter_work:100000,uncertain:None,file_uncertain:None});
 (k,key,tmp,allowed)
}
fn trap(k:&mut Kernel,key:ProcessKey,n:u64,op:u64,h:Option<ScopedPointer>,b:Option<ScopedPointer>,count:u64) {
    let c=&mut k.processes[key.slot].core;
    for i in 0..8 {c.write_register(i,0);}
    c.write_register(0,n);c.write_register(1,op);c.install_pointer(2,h).unwrap();c.install_pointer(4,b).unwrap();c.write_register(6,count);
    c.enter_event(EventFrame{return_pc:0,return_privilege:Privilege::User,interrupts_were_enabled:false,cause:EventCause::Syscall});c.halted=true;
}
fn call(k:&mut Kernel,key:ProcessKey,n:u64,op:u64,h:Option<ScopedPointer>,b:Option<ScopedPointer>,count:u64)->u64 {
    trap(k,key,n,op,h,b,count);let(w,t)=k.processes[key.slot].core.protected_syscall_image().unwrap();k.handle_guest_directory(key.slot,w,t);k.processes[key.slot].core.r[0]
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
    let text=k.fabric.alloc_object("dr132-gate-text",4096,ObjectKind::Memory);
    let stack=k.fabric.alloc_object("dr132-gate-stack",4096,ObjectKind::Memory);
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
fn mkdir(k:&mut Kernel,key:ProcessKey,root:ScopedPointer,name:ScopedPointer){
    assert_eq!(call(k,key,27,19,Some(root),None,0),0);
    assert_eq!(call(k,key,27,11,Some(root),Some(name),1),0);
}
#[test] fn dr132_guest_buffer_kind_checked_before_namespace_mutation(){
    let(mut k,key,_t,_)=machine();let root=reference(&mut k,key,0,None).unwrap();let b=allocate(&mut k,key,256);
    assert_eq!(call(&mut k,key,27,19,Some(root),None,0),0);
    let owner=k.processes[key.slot].core.heap_owner().unwrap();let agent=k.processes[key.slot].core.agent;
    k.fabric.store_heap_pointer_cell(owner,agent,b,Some(root)).unwrap();
    let before=k.guest_directories.as_ref().unwrap().binding.store.revision().unwrap();
    assert_eq!(call(&mut k,key,27,11,Some(root),Some(b),1),u64::MAX);
    assert_eq!(k.guest_directories.as_ref().unwrap().reply.status,1);assert_eq!(k.guest_directories.as_ref().unwrap().binding.store.revision().unwrap(),before);
    assert_eq!(k.fabric.load_heap_pointer_cell(owner,agent,b).unwrap(),Some(root));
}
#[test] fn dr132_guest_lookup_kind_forgery_stale_staging_and_close(){
    let(mut k,key,_t,_)=machine();let root=reference(&mut k,key,0,None).unwrap();let b=allocate(&mut k,key,256);seed(&mut k,key,b,b"a");mkdir(&mut k,key,root,b);
    assert_eq!(call(&mut k,key,27,10,Some(root),Some(b),1),0);let child=reference(&mut k,key,10,Some(root)).unwrap();
    assert!(k.processes[key.slot].core.syscall_read_span(&k.fabric,child,1).is_err());
    assert_eq!(call(&mut k,key,27,3,Some(child),None,0),0);assert!(k.fabric.scoped_pointers.opaque_owner(child).is_none());
    assert_eq!(call(&mut k,key,27,19,Some(child),None,0),u64::MAX);
    trap(&mut k,key,27,10,Some(root),Some(b),1);let c=&mut k.processes[key.slot].core;assert!(c.event_return().is_some());let words=root.words();c.write_register(2,words[0]);c.write_register(3,words[1]);
    c.enter_event(EventFrame{return_pc:0,return_privilege:Privilege::User,interrupts_were_enabled:false,cause:EventCause::Syscall});let(w,t)=c.protected_syscall_image().unwrap();k.handle_guest_directory(key.slot,w,t);assert_eq!(k.guest_directories.as_ref().unwrap().reply.status,1);
}
#[test] fn dr132_guest_stale_page_denial_and_short_buffer_do_not_disclose(){
    let(mut k,key,_t,allowed)=machine();let root=reference(&mut k,key,0,None).unwrap();let name=allocate(&mut k,key,256);seed(&mut k,key,name,b"a");mkdir(&mut k,key,root,name);
    let small=allocate(&mut k,key,16);assert_eq!(call(&mut k,key,27,17,Some(root),None,0),0);
    assert_eq!(call(&mut k,key,27,18,Some(root),Some(small),168),u64::MAX);
    seed(&mut k,key,name,&[63;256]);allowed.store(false,Ordering::SeqCst);assert_eq!(call(&mut k,key,27,18,Some(root),Some(name),168),u64::MAX);
    let c=&k.processes[key.slot].core;let mut got=[0;256];k.fabric.read_heap_bytes(c.heap_owner().unwrap(),c.agent,name,&mut got).unwrap();assert_eq!(got,[63;256]);
    allowed.store(true,Ordering::SeqCst);seed(&mut k,key,name,b"b");mkdir(&mut k,key,root,name);
    seed(&mut k,key,name,&[63;256]);assert_eq!(call(&mut k,key,27,18,Some(root),Some(name),168),u64::MAX);assert_eq!(k.guest_directories.as_ref().unwrap().reply.status,4);assert_eq!(k.guest_directories.as_ref().unwrap().reply.eof,0);
    let c=&k.processes[key.slot].core;k.fabric.read_heap_bytes(c.heap_owner().unwrap(),c.agent,name,&mut got).unwrap();assert_eq!(got,[63;256]);
}
#[test] fn dr132_guest_outer_dispatch_checks_exact_delegate_and_cleanup(){
    let(mut k,key,_t,_)=machine();protect_runner_fixture(&mut k,key);
    trap(&mut k,key,SYS_FILE_REF,0,None,None,0);k.handle_syscall(key.slot);let root=k.processes[key.slot].core.authenticated_pointer(&k.fabric,0).unwrap().unwrap();
    trap(&mut k,key,SYS_FILE_IO,19,Some(root),None,0);assert!(k.application_run_syscall_allowed(key.slot));
    k.application_run.as_mut().unwrap().socket=true;assert!(!k.application_run_syscall_allowed(key.slot));k.application_run.as_mut().unwrap().socket=false;
    let owner=k.guest_directories.as_ref().unwrap().owner;k.guest_directories.as_mut().unwrap().owner.context+=1;assert!(!k.application_run_syscall_allowed(key.slot));k.guest_directories.as_mut().unwrap().owner=owner;
    k.discard_guest_directories_owned_by(owner);assert!(!k.application_run_syscall_allowed(key.slot));assert!(k.fabric.scoped_pointers.opaque_owner(root).is_none());
}
struct DenyDisclosure{calls:usize,file:bool}
impl dr::Evidence for DenyDisclosure{
    fn authorize(&mut self,s:dr::Scope<'_>)->Verdict{
        if !self.file && s.action==dr::Action::Create && s.request!=0{self.calls+=1;if self.calls>=3{return Verdict::Invalid}}
        Lab.authorize(s)
    }
    fn file(&mut self,s:ordinary_file::snapshots::Scope<'_>)->Verdict{
        if self.file && s.action==ordinary_file::snapshots::Action::Write{self.calls+=1;if self.calls>=3{return Verdict::Invalid}}
        Lab.file(s)
    }
}
#[test] fn dr132_guest_uncertain_namespace_request_is_observed_not_reissued(){
    let(mut k,key,_t,_)=machine();let root=reference(&mut k,key,0,None).unwrap();let b=allocate(&mut k,key,256);seed(&mut k,key,b,b"a");
    call(&mut k,key,27,19,Some(root),None,0);k.guest_directories.as_mut().unwrap().binding.evidence=EvidenceBox(Box::new(DenyDisclosure{calls:0,file:false}));
    assert_eq!(call(&mut k,key,27,11,Some(root),Some(b),1),u64::MAX);let first=k.guest_directories.as_ref().unwrap().reply;assert_eq!((first.status,first.effect),(7,2));
    k.guest_directories.as_mut().unwrap().binding.evidence=EvidenceBox(Box::new(Lab));
    call(&mut k,key,27,19,Some(root),None,0);seed(&mut k,key,b,b"b");
    assert_eq!(call(&mut k,key,27,11,Some(root),Some(b),1),u64::MAX);assert_eq!(k.guest_directories.as_ref().unwrap().reply.request,first.request);
    assert_eq!(call(&mut k,key,27,7,Some(root),None,0),0);assert_eq!(k.guest_directories.as_ref().unwrap().reply.effect,1);
    assert_eq!(k.guest_directories.as_ref().unwrap().binding.store.usage().unwrap().nodes,1);
    mkdir(&mut k,key,root,b);assert_eq!(k.guest_directories.as_ref().unwrap().binding.store.usage().unwrap().nodes,2);
}
#[test] fn dr132_guest_uncertain_file_request_blocks_reissue_until_observed(){
    let(mut k,key,_t,_)=machine();let root=reference(&mut k,key,0,None).unwrap();let b=allocate(&mut k,key,256);seed(&mut k,key,b,b"f");
    call(&mut k,key,27,19,Some(root),None,0);assert_eq!(call(&mut k,key,27,12,Some(root),Some(b),1),0);
    call(&mut k,key,27,10,Some(root),Some(b),1);let scope=reference(&mut k,key,10,Some(root)).unwrap();let file=reference(&mut k,key,2,Some(scope)).unwrap();
    seed(&mut k,key,b,b"abc");k.guest_directories.as_mut().unwrap().binding.evidence=EvidenceBox(Box::new(DenyDisclosure{calls:0,file:true}));
    assert_eq!(call(&mut k,key,27,5,Some(file),Some(b),3),u64::MAX);let first=k.guest_directories.as_ref().unwrap().reply;assert_eq!((first.status,first.effect),(7,2));
    k.guest_directories.as_mut().unwrap().binding.evidence=EvidenceBox(Box::new(Lab));
    assert_eq!(call(&mut k,key,27,5,Some(file),Some(b),3),u64::MAX);assert_eq!(k.guest_directories.as_ref().unwrap().reply.request,first.request);
    assert_eq!(call(&mut k,key,27,7,Some(scope),None,0),3);assert_eq!(k.guest_directories.as_ref().unwrap().reply.effect,1);
    call(&mut k,key,27,3,Some(file),None,0);let reader=reference(&mut k,key,2,Some(scope)).unwrap();assert_eq!(call(&mut k,key,27,4,Some(reader),Some(b),16),3);
}

mod adapters;

// FM150 fixture supplies explicitly synthetic, exact-scope evidence. It is
// never used by the native runtime outside tests or interpreted as host time.
struct MetadataPolicy{realm:u64,allowed:Arc<AtomicBool>,known:bool}
impl dr::Evidence for MetadataPolicy{
    fn authorize(&mut self,s:dr::Scope<'_>)->Verdict{Lab.authorize(s)}
    fn file(&mut self,s:ordinary_file::snapshots::Scope<'_>)->Verdict{Lab.file(s)}
    fn metadata_realm(&mut self,n:ordinary_file::Namespace)->Option<u64>{(n==namespace()).then_some(self.realm)}
    fn metadata_authorize(&mut self,r:fm::Request)->Verdict{
        if self.allowed.load(Ordering::SeqCst) && r.namespace==namespace() && r.view.key.realm==self.realm &&
            r.session!=0 && r.actor.execution!=0 && r.view.key.generation==1 && r.view.revision!=0 && r.view.version!=0{
            Verdict::Valid
        }else{Verdict::Invalid}
    }
    fn metadata_time(&mut self,r:fm::Request,field:fm::Field)->Option<fm::TimeEvidence>{
        if self.known && self.metadata_authorize(r)==Verdict::Valid{
            Some(fm::TimeEvidence{request:r,field,time:fm::WallTime{seconds:0,nanoseconds:42,source:1,sample:1},verdict:Verdict::Valid})
        }else{None}
    }
}
fn metadata_machine(known:bool)->(Kernel,ProcessKey,Temp,Arc<AtomicBool>){
    let(mut k,key,temp,allowed)=machine();
    k.guest_directories.as_mut().unwrap().binding.evidence=EvidenceBox(Box::new(MetadataPolicy{realm:123,allowed:allowed.clone(),known}));
    (k,key,temp,allowed)
}
fn meta_bytes(k:&mut Kernel,key:ProcessKey,b:ScopedPointer)->[u8;fm::BYTES]{
    let c=&k.processes[key.slot].core;let mut out=[0;fm::BYTES];
    k.fabric.read_heap_bytes(c.heap_owner().unwrap(),c.agent,b,&mut out).unwrap();out
}
fn meta_word(bytes:&[u8],n:usize)->u64{u64::from_le_bytes(bytes[n*8..n*8+8].try_into().unwrap())}
fn create_file(k:&mut Kernel,key:ProcessKey,root:ScopedPointer,b:ScopedPointer)->ScopedPointer{
    seed(k,key,b,b"f");
    assert_eq!(call(k,key,27,19,Some(root),None,0),0);
    assert_eq!(call(k,key,27,12,Some(root),Some(b),1),0);
    assert_eq!(call(k,key,27,10,Some(root),Some(b),1),0);
    reference(k,key,10,Some(root)).unwrap()
}
#[test] fn fm150_path_missing_denial_and_unknown_time(){
    let(mut k,key,_t,allowed)=metadata_machine(false);
    let root=reference(&mut k,key,0,None).unwrap();let b=allocate(&mut k,key,256);
    seed(&mut k,key,b,b"/\0");
    assert_eq!(call(&mut k,key,27,24,Some(root),Some(b),2),fm::BYTES as u64);
    let r=meta_bytes(&mut k,key,b);
    assert_eq!((meta_word(&r,0),meta_word(&r,3),meta_word(&r,4),meta_word(&r,8)),(1,123,1,0));
    assert_eq!((meta_word(&r,11),meta_word(&r,14)),(0,0));
    let mut sentinel=[0x5a;fm::BYTES];sentinel[..3].copy_from_slice(b"/x\0");seed(&mut k,key,b,&sentinel);
    assert_eq!(call(&mut k,key,27,24,Some(root),Some(b),3),0);
    assert_eq!(k.guest_directories.as_ref().unwrap().reply.eof,1);
    assert_eq!(meta_bytes(&mut k,key,b),sentinel);
    allowed.store(false,Ordering::SeqCst);sentinel[..2].copy_from_slice(b"/\0");seed(&mut k,key,b,&sentinel);
    assert_eq!(call(&mut k,key,27,24,Some(root),Some(b),2),u64::MAX);
    assert_eq!(k.guest_directories.as_ref().unwrap().reply.eof,0);
    assert_eq!(meta_bytes(&mut k,key,b),sentinel);
}
#[test] fn fm150_pinned_exact_version_guarded_save_and_type(){
    let(mut k,key,_t,_)=metadata_machine(true);
    let root=reference(&mut k,key,0,None).unwrap();let b=allocate(&mut k,key,256);
    let scope=create_file(&mut k,key,root,b);
    let first=reference(&mut k,key,2,Some(scope)).unwrap();let second=reference(&mut k,key,2,Some(scope)).unwrap();
    seed(&mut k,key,b,b"/f\0");
    assert_eq!(call(&mut k,key,27,24,Some(root),Some(b),3),fm::BYTES as u64);
    let expected=meta_bytes(&mut k,key,b);
    assert_eq!((meta_word(&expected,0),meta_word(&expected,8),meta_word(&expected,9)),(0,1,0));
    assert_eq!((meta_word(&expected,11),meta_word(&expected,12),meta_word(&expected,13)),(1,0,42));
    assert_eq!(call(&mut k,key,27,26,Some(first),Some(b),fm::BYTES as u64),0);
    // AOM-looking ordinary bytes remain ordinary; neither the write nor
    // observing metadata enters the published-artifact namespace.
    seed(&mut k,key,b,b"AOM6");
    assert_eq!(call(&mut k,key,27,5,Some(first),Some(b),4),4);
    assert_eq!(call(&mut k,key,27,25,Some(second),Some(b),fm::BYTES as u64),fm::BYTES as u64);
    let pinned=meta_bytes(&mut k,key,b);assert_eq!(meta_word(&pinned,7),meta_word(&expected,7));assert_eq!(meta_word(&pinned,9),0);
    seed(&mut k,key,b,b"/f\0");assert_eq!(call(&mut k,key,27,24,Some(root),Some(b),3),fm::BYTES as u64);
    let head=meta_bytes(&mut k,key,b);
    assert_eq!(meta_word(&head,4),meta_word(&expected,4));assert_ne!(meta_word(&head,7),meta_word(&expected,7));assert_eq!(meta_word(&head,9),4);
    // Both an old pinned writer and a refreshed writer presented with the
    // old expectation refuse. A failed guard stays armed, no fallback.
    for h in [first,second]{
        seed(&mut k,key,b,&expected);assert_eq!(call(&mut k,key,27,26,Some(h),Some(b),fm::BYTES as u64),0);
        seed(&mut k,key,b,b"x");assert_eq!(call(&mut k,key,27,5,Some(h),Some(b),1),u64::MAX);
        assert_eq!(call(&mut k,key,27,5,Some(h),Some(b),1),u64::MAX);
    }
    seed(&mut k,key,b,b"/f\0");assert_eq!(call(&mut k,key,27,24,Some(root),Some(b),3),fm::BYTES as u64);
    assert_eq!(meta_bytes(&mut k,key,b),head);
}
#[test] fn fm150_rejects_short_or_typed_output_and_write_only_handle(){
    let(mut k,key,_t,_)=metadata_machine(true);
    let root=reference(&mut k,key,0,None).unwrap();
    let small=allocate(&mut k,key,8);seed(&mut k,key,small,b"/\0");
    assert_eq!(call(&mut k,key,27,24,Some(root),Some(small),2),u64::MAX);
    let b=allocate(&mut k,key,256);let scope=create_file(&mut k,key,root,b);
    k.guest_directories.as_mut().unwrap().binding.file_rights=ordinary_file::WRITE;
    let h=reference(&mut k,key,2,Some(scope)).unwrap();
    assert_eq!(call(&mut k,key,27,25,Some(h),Some(b),fm::BYTES as u64),u64::MAX);
    let owner=k.processes[key.slot].core.heap_owner().unwrap();let agent=k.processes[key.slot].core.agent;
    k.fabric.store_heap_pointer_cell(owner,agent,b,Some(root)).unwrap();
    assert_eq!(call(&mut k,key,27,24,Some(root),Some(b),2),u64::MAX);
    assert_eq!(k.fabric.load_heap_pointer_cell(owner,agent,b).unwrap(),Some(root));
}
#[test] fn fm150_resource_work_exhaustion_has_no_disclosure(){
    let(mut k,key,_t,_)=metadata_machine(true);
    let root=reference(&mut k,key,0,None).unwrap();let b=allocate(&mut k,key,256);
    let mut sentinel=[9;fm::BYTES];sentinel[..2].copy_from_slice(b"/\0");seed(&mut k,key,b,&sentinel);
    k.guest_directories.as_mut().unwrap().adapter_work=0;
    assert_eq!(call(&mut k,key,27,24,Some(root),Some(b),2),u64::MAX);
    assert_eq!(k.guest_directories.as_ref().unwrap().reply.status,5);
    assert_eq!(meta_bytes(&mut k,key,b),sentinel);
}
#[test] fn fm150_clock_binding_exact_field_and_view(){
    struct WrongClock;
    impl dr::Evidence for WrongClock{
        fn authorize(&mut self,s:dr::Scope<'_>)->Verdict{Lab.authorize(s)}
        fn file(&mut self,s:ordinary_file::snapshots::Scope<'_>)->Verdict{Lab.file(s)}
        fn metadata_realm(&mut self,n:ordinary_file::Namespace)->Option<u64>{(n==namespace()).then_some(123)}
        fn metadata_authorize(&mut self,_:fm::Request)->Verdict{Verdict::Valid}
        fn metadata_time(&mut self,mut r:fm::Request,field:fm::Field)->Option<fm::TimeEvidence>{
            // Trust boundary receives real evidence, but not for this exact
            // operation. One has the wrong field, one a different version.
            if field==fm::Field::Modification{r.view.version=r.view.version.checked_add(1)?;}
            Some(fm::TimeEvidence{request:r,field:fm::Field::Modification,
                time:fm::WallTime{seconds:12,nanoseconds:10,source:1,sample:2},verdict:Verdict::Valid})
        }
    }
    let(mut k,key,_t,_)=machine();k.guest_directories.as_mut().unwrap().binding.evidence=EvidenceBox(Box::new(WrongClock));
    let root=reference(&mut k,key,0,None).unwrap();let b=allocate(&mut k,key,256);
    seed(&mut k,key,b,b"/\0");
    assert_eq!(call(&mut k,key,27,24,Some(root),Some(b),2),fm::BYTES as u64);
    let r=meta_bytes(&mut k,key,b);assert_eq!((meta_word(&r,11),meta_word(&r,14)),(0,0));
}

#[test]
fn tc208_cwd_rechecks_evidence_and_retires_only_after_commit() {
    let (mut k,key,_temp,allowed)=machine();
    let root=reference(&mut k,key,0,None).unwrap();
    let b=allocate(&mut k,key,256);
    seed(&mut k,key,b,b"a\0");
    mkdir(&mut k,key,root,b);
    assert_eq!(call(&mut k,key,27,40,Some(root),Some(b),2),0);
    let cwd=reference(&mut k,key,40,None).unwrap();
    assert_ne!(cwd,root);
    assert_eq!(call(&mut k,key,27,3,Some(cwd),None,0),u64::MAX);
    assert_eq!(call(&mut k,key,27,41,Some(cwd),None,0),3);
    assert_eq!(call(&mut k,key,27,41,Some(cwd),Some(b),2),u64::MAX);
    assert_eq!(call(&mut k,key,27,41,Some(cwd),Some(b),3),3);
    let c=&k.processes[key.slot].core;
    let mut bytes=[0;3];
    k.fabric.read_heap_bytes(c.heap_owner().unwrap(),c.agent,b,&mut bytes).unwrap();
    assert_eq!(&bytes,b"/a\0");
    allowed.store(false,Ordering::SeqCst);
    assert!(reference(&mut k,key,40,None).is_none());
    assert_eq!(call(&mut k,key,27,40,Some(root),Some(b),3),u64::MAX);
    assert_eq!(k.guest_directories.as_ref().unwrap().cwd,cwd);
    allowed.store(true,Ordering::SeqCst);
    assert_eq!(reference(&mut k,key,40,None),Some(cwd));
    seed(&mut k,key,b,b"/\0");
    assert_eq!(call(&mut k,key,27,40,Some(root),Some(b),2),0);
    assert!(k.fabric.scoped_pointers.opaque_owner(cwd).is_none());
    assert_eq!(reference(&mut k,key,40,None),Some(root));
    assert_eq!(k.guest_directories.as_ref().unwrap().slots.len(),1);
}

#[test]
fn tc208_cwd_follows_identity_across_rename_and_refuses_reparenting() {
    let (mut k,key,_temp,_allowed)=machine();
    let root=reference(&mut k,key,0,None).unwrap();
    let b=allocate(&mut k,key,256);
    seed(&mut k,key,b,b"b");mkdir(&mut k,key,root,b);
    seed(&mut k,key,b,b"a\0");mkdir(&mut k,key,root,b);
    assert_eq!(call(&mut k,key,27,40,Some(root),Some(b),2),0);
    let cwd=reference(&mut k,key,40,None).unwrap();
    assert_eq!(reference(&mut k,key,11,Some(root)),Some(root));
    seed(&mut k,key,b,b"a\0z");
    assert_eq!(call(&mut k,key,27,19,Some(root),None,0),0);
    assert_eq!(call(&mut k,key,27,15,Some(root),Some(b),3),0);
    assert_eq!(call(&mut k,key,27,41,Some(cwd),Some(b),3),3);
    let c=&k.processes[key.slot].core;
    let mut bytes=[0;3];
    k.fabric.read_heap_bytes(c.heap_owner().unwrap(),c.agent,b,&mut bytes).unwrap();
    assert_eq!(&bytes,b"/z\0");
    seed(&mut k,key,b,b"b");
    assert_eq!(call(&mut k,key,27,10,Some(root),Some(b),1),0);
    let other=reference(&mut k,key,10,Some(root)).unwrap();
    assert_eq!(reference(&mut k,key,11,Some(other)),Some(other));
    seed(&mut k,key,b,b"z\0z");
    assert_eq!(call(&mut k,key,27,19,Some(root),None,0),0);
    assert_eq!(call(&mut k,key,27,15,Some(root),Some(b),3),0);
    mkdir(&mut k,key,root,b);
    assert!(reference(&mut k,key,40,None).is_none());
    assert_eq!(k.guest_directories.as_ref().unwrap().cwd,cwd);
    seed(&mut k,key,b,b"/\0");
    assert_eq!(call(&mut k,key,27,40,Some(root),Some(b),2),0);
    assert_eq!(reference(&mut k,key,40,None),Some(root));
}

#[test]
fn tc208_cwd_quota_and_invalid_buffers_leave_binding_unchanged() {
    let (mut k,key,_temp,_allowed)=machine();
    let root=reference(&mut k,key,0,None).unwrap();
    let b=allocate(&mut k,key,256);
    seed(&mut k,key,b,b"a\0");mkdir(&mut k,key,root,b);
    k.guest_directories.as_mut().unwrap().binding.adapters.paths=1;
    assert_eq!(call(&mut k,key,27,20,Some(root),Some(b),2),0);
    let held=reference(&mut k,key,20,Some(root)).unwrap();
    assert_eq!(call(&mut k,key,27,40,Some(root),Some(b),2),u64::MAX);
    assert_eq!(reference(&mut k,key,40,None),Some(root));
    assert_eq!(call(&mut k,key,27,3,Some(held),None,0),0);
    for _ in 0..4 {
        assert_eq!(call(&mut k,key,27,40,Some(root),Some(b),2),0);
        assert_eq!(k.guest_directories.as_ref().unwrap().slots.len(),2);
    }
    let cwd=reference(&mut k,key,40,None).unwrap();
    let c=&k.processes[key.slot].core;
    let owner=c.heap_owner().unwrap();
    k.fabric.store_heap_pointer_cell(owner,c.agent,b,Some(root)).unwrap();
    assert_eq!(call(&mut k,key,27,40,Some(root),Some(b),2),u64::MAX);
    assert_eq!(call(&mut k,key,27,41,Some(cwd),Some(b),3),u64::MAX);
    let agent=k.processes[key.slot].core.agent;
    assert_eq!(k.fabric.load_heap_pointer_cell(owner,agent,b).unwrap(),Some(root));
    seed(&mut k,key,b,b"/\0");
    k.guest_directories.as_mut().unwrap().adapter_work=0;
    assert_eq!(call(&mut k,key,27,40,Some(root),Some(b),2),u64::MAX);
    assert_eq!(k.guest_directories.as_ref().unwrap().cwd,cwd);
}

#[test]
fn tc208_cwd_nested_delegation_hides_ancestors_and_siblings() {
    let (mut k,key,_temp,_allowed)=machine();
    let root=reference(&mut k,key,0,None).unwrap();
    let b=allocate(&mut k,key,256);
    seed(&mut k,key,b,b"x");mkdir(&mut k,key,root,b);
    seed(&mut k,key,b,b"a");mkdir(&mut k,key,root,b);
    // As in bind_guest_directories, retain only the supplied subtree.
    {
        let s=k.guest_directories.as_mut().unwrap();
        let Resource::Scope(top)=&s.slots[0].resource else { panic!() };
        let child=s.binding.store.descend(top,b"a",s.binding.rights,s.actor,&mut s.binding.evidence).unwrap();
        s.slots[0].resource=Resource::Scope(Arc::new(child));
    }
    seed(&mut k,key,b,b"d\0");mkdir(&mut k,key,root,b);
    assert_eq!(call(&mut k,key,27,40,Some(root),Some(b),2),0);
    let cwd=reference(&mut k,key,40,None).unwrap();
    assert_eq!(call(&mut k,key,27,41,Some(cwd),Some(b),3),3);
    let c=&k.processes[key.slot].core;
    let mut bytes=[0;3];
    k.fabric.read_heap_bytes(c.heap_owner().unwrap(),c.agent,b,&mut bytes).unwrap();
    assert_eq!(&bytes,b"/d\0");
    for path in [b"../../x\0".as_slice(),b"/x\0"] {
        seed(&mut k,key,b,path);
        assert_eq!(call(&mut k,key,27,40,Some(cwd),Some(b),path.len() as u64),0);
        assert_eq!(k.guest_directories.as_ref().unwrap().reply.eof,1);
        assert_eq!(reference(&mut k,key,40,None),Some(cwd));
    }
    seed(&mut k,key,b,b"../..\0");
    assert_eq!(call(&mut k,key,27,40,Some(cwd),Some(b),6),0);
    assert_eq!(reference(&mut k,key,40,None),Some(root));
}
