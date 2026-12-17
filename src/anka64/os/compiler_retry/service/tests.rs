use super::*;
use crate::anka64::source_bundle::{SourceBundle,SourceBundleMember};
fn bundle(source:&[u8])->SourceBundle {
    SourceBundle::new("main.c",[SourceBundleMember::new("main.c",source.to_vec()).unwrap()]).unwrap()
}
#[test]
fn c5_service_boot_quota_is_retained_and_realms_are_distinct() {
    let (a,_,ia)=realm().unwrap();let (b,_,ib)=realm().unwrap();
    assert_ne!(ia,ib);assert_ne!(ia,0);
    assert!(a.fabric.scoped_pointers.total_reserved_bytes()>=70*1024*1024);
    assert_eq!(a.fabric.scoped_pointers.total_reserved_bytes(),b.fabric.scoped_pointers.total_reserved_bytes());
}
#[test]
fn tc138_selected_job_table_reserves_before_allocation_and_refunds_after_drop() {
    let (mut k,_held,_)=realm().unwrap();
    let (_,account)=k.compiler_candidate_account().unwrap();
    let before=k.fabric.scoped_pointers.account_reserved_bytes(account).unwrap();
    for count in [0,usize::MAX,1_000_000_000] {
        assert!(reserve_job_slots(&mut k,count).is_err());
        assert_eq!(k.fabric.scoped_pointers.account_reserved_bytes(account).unwrap(),before);
    }
    let (jobs,held)=reserve_job_slots(&mut k,3).unwrap();
    assert_eq!(jobs.len(),3);assert!(jobs.iter().all(Option::is_none));
    let bytes=(3*std::mem::size_of::<Option<ActiveJob>>() as u64+4095)&!4095;
    assert_eq!(k.fabric.scoped_pointers.account_reserved_bytes(account).unwrap(),before+bytes);
    drop(jobs);
    k.fabric.scoped_pointers.release_host_storage(held).unwrap();
    assert_eq!(k.fabric.scoped_pointers.account_reserved_bytes(account).unwrap(),before);
}
#[test]
fn c5_service_bundle_freezes_exact_names_root_and_bytes() {
    let a=bundle(b"int main(){return 1;}\n");let b=bundle(b"int main(){return 2;}\n");
    let x=canonical_bundle(&a).unwrap();assert_ne!(x,canonical_bundle(&b).unwrap());
    assert_eq!(&x[..8],b"TH141B1\0");
    let mut p=a.policy();p.include_depth+=1;
    assert_ne!(x,canonical_bundle(&a.clone().with_policy(p).unwrap()).unwrap());
    let mut p=a.policy();p.source_bytes=1;assert!(a.with_policy(p).is_err());
}

#[test]
fn pp136_canonical_bundle_staging_reserves_before_copy_and_refunds() {
    let mut limited=super::super::tests::machine();
    let (_,account)=limited.compiler_candidate_account().unwrap();
    let before=limited.fabric.scoped_pointers.account_reserved_bytes(account).unwrap();
    let large=bundle(&vec![b' ';2*1024*1024]);
    let mut cursor=POOL_START;let mut objects=0;
    assert!(seal_bundle(&mut limited,&mut cursor,&mut objects,&large).is_err());
    assert_eq!(cursor,POOL_START);assert_eq!(objects,0);
    assert_eq!(limited.fabric.scoped_pointers.account_reserved_bytes(account).unwrap(),before);
    let (mut k,_held,_)=realm().unwrap();
    let (_,account)=k.compiler_candidate_account().unwrap();
    let before=k.fabric.scoped_pointers.account_reserved_bytes(account).unwrap();
    let small=bundle(b"int main(){return 42;}\n");
    let key=seal_bundle(&mut k,&mut cursor,&mut objects,&small).unwrap();
    assert_eq!(k.fabric.objects[&key.object].state,ObjectState::Sealed);
    assert_eq!(k.fabric.scoped_pointers.account_reserved_bytes(account).unwrap(),before);
    cursor=provenance_end(&k).unwrap();
    assert!(seal_bundle(&mut k,&mut cursor,&mut objects,&small).is_err());
    assert_eq!(k.fabric.scoped_pointers.account_reserved_bytes(account).unwrap(),before);
}
#[test]
fn c5_service_plan_preserves_retry_and_directory_words() {
    assert_eq!(binding_id(ObjectId(0)).unwrap(),1);
    assert!(binding_id(ObjectId(u64::MAX)).is_err());
    let w=std::array::from_fn(|i|i as u64+1);let d=std::array::from_fn(|i|i as u64+23);
    let (bytes,n)=plan_bytes(w,Some(d));assert_eq!(n,456);
    for (i,c) in bytes.chunks_exact(8).enumerate() {assert_eq!(u64::from_le_bytes(c.try_into().unwrap()),i as u64+1);}
    assert_eq!(plan_bytes(w,None).1,176);
}
#[test]
fn c5_service_provenance_is_sealed_and_cannot_overlap_heap_or_wrap() {
    let (mut k,_held,_)=realm().unwrap();let mut cursor=POOL_START;let mut count=0;
    let key=seal(&mut k,&mut cursor,&mut count,b"immutable").unwrap();
    assert_eq!(k.fabric.objects[&key.object].state,ObjectState::Sealed);
    assert!(!k.fabric.initialize_object(key.object,0,b"overwrite"));
    assert_eq!(k.fabric.read_physical(POOL_START,9),b"immutable");
    let objects=k.fabric.objects.len();
    for at in [0,POOL_START+1,provenance_end(&k).unwrap(),u64::MAX] {
        cursor=at;assert!(allocate(&mut k,&mut cursor,&mut count,1).is_err());
    }
    assert_eq!(k.fabric.objects.len(),objects);
}
#[test]
fn c5_service_provenance_collision_preserves_peer_and_accounts_burned_slot() {
    let (mut k,_held,_)=realm().unwrap();let mut cursor=POOL_START;let mut count=0;
    let peer=seal(&mut k,&mut cursor,&mut count,b"peer").unwrap();
    cursor=POOL_START;assert!(seal(&mut k,&mut cursor,&mut count,b"evil").is_err());
    assert_eq!(k.fabric.read_physical(POOL_START,4),b"peer");
    assert!(k.fabric.objects.contains_key(&peer.object));assert_eq!(count,2);
    cursor=POOL_START+4096;count=k.fabric.compiler_run_config.service_provenance_objects as u32;
    assert!(seal(&mut k,&mut cursor,&mut count,b"x").is_err());
}
fn stack(s:&RebuildService,p:ProcessKey)->(ObjectId,u64) {
    let (o,off)=s.kernel.processes[p.slot].core.address_map.resolve(0x1000000).unwrap();
    (o,s.kernel.fabric.translate(o,off).unwrap())
}
#[test]
#[ignore="real concurrent ordinary service; run explicitly in release mode"]
fn c5_service_real_concurrent_rebuild() {
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    let lineage=cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    let mut s=RebuildService::new(&lineage,&exec).unwrap();
    let a=s.submit(&bundle(b"int main(){return 0;}\n"),0x40000,512,&exec,&auth).unwrap();
    let b=s.submit(&bundle(b"/* TC120 */int helper(){return 42;}int/**/main(){// service source\nreturn (1||0&&0)*helper();}\n"),0x40000,s.kernel.fabric.compiler_run_config.compile_dispatches as u64,&exec,&auth).unwrap();
    let aj=s.jobs[a.slot].as_ref().unwrap();let ap=aj.process;let old=aj.old;
    let aheap=s.kernel.fabric.diagnostic_heap_extents(old.0);
    let astack=stack(&s,ap);let bp=s.jobs[b.slot].as_ref().unwrap().process;let bstack=stack(&s,bp);
    assert!(s.submit(&bundle(b"int main(){return 9;}\n"),0x40000,s.kernel.fabric.compiler_run_config.compile_dispatches as u64,&exec,&auth).is_err());
    assert!(s.poll(ServiceJobHandle{realm:s.identity+1,..b},&exec,&auth).is_err());
    // Both actual compiler processes execute; only A has a deliberately tiny ledger.
    assert!(s.poll(b,&exec,&auth).unwrap().is_none());
    let mut exhausted=false;
    for _ in 0..16 {match s.poll(a,&exec,&auth) {Err(e)=>{eprintln!("C5 service A exhausted: {e}");exhausted=true;break;},Ok(None)=>{},Ok(Some(_))=>panic!("A unexpectedly compiled within 512 instructions")}}
    assert!(exhausted);assert!(s.poll(a,&exec,&auth).is_err());
    assert!(s.kernel.fabric.compiler_heap_owner_released(old.0));
    assert!(s.kernel.fabric.authenticate_heap_token(old.0,old.1,old.2).is_err());
    assert_eq!(s.kernel.processes[bp.slot].state,ProcessState::Running);assert_eq!(stack(&s,bp),bstack);
    let c=s.submit(&bundle(b"int main(){return 70;}\n"),0x40000,s.kernel.fabric.compiler_run_config.compile_dispatches as u64,&exec,&auth).unwrap();
    let cj=s.jobs[c.slot].as_ref().unwrap();let cp=cj.process;let fresh=cj.old;
    assert_eq!(cp.slot,ap.slot);assert_ne!(cp.generation,ap.generation);
    let cstack=stack(&s,cp);assert_eq!(cstack.1,astack.1);assert_ne!(cstack.0,astack.0);
    assert!(s.kernel.fabric.authenticate_heap_token(fresh.0,fresh.1,old.2).is_err());
    let cheap=s.kernel.fabric.diagnostic_heap_extents(fresh.0);
    assert!(cheap.iter().any(|c|aheap.iter().any(|a|a.base==c.base)),"C must reuse released A heap backing");
    let start=std::time::Instant::now();let mut last=start;let mut epochs=[None,None];
    while epochs.iter().any(Option::is_none) {
        assert!(start.elapsed().as_secs()<1200,"concurrent service diagnostic timeout");
        for (i,h) in [b,c].into_iter().enumerate() {if epochs[i].is_none() {epochs[i]=s.poll(h,&exec,&auth).unwrap();}}
        if last.elapsed().as_secs()>=5 {eprintln!("C5 ordinary service: B/C active {:.1}s",start.elapsed().as_secs_f64());last=std::time::Instant::now();}
    }
    assert!(s.poll(b,&exec,&auth).is_err());assert!(s.poll(c,&exec,&auth).is_err());
    for (e,exit) in epochs.into_iter().zip([42,70]) {
        let linked=s.link(&[e.unwrap()],&exec,&auth).unwrap();
        assert_eq!(s.run(linked,&exec,|bytes|{assert!(bytes.is_empty());Ok(())}).unwrap(),ProcessResult::Exited(exit));
    }
    assert!(s.kernel.fabric.authenticate_heap_token(old.0,old.1,old.2).is_err());
    eprintln!("C5 ordinary service: concurrent B/C, A exhaustion, same backing reuse, stale aliases, receipts and exits 42/70 passed");
    // TC123: real ABI-2 modules with a library before main in either link order.
    let library=s.submit(&bundle(b"int library(){return 40;}\n"),0x40000,s.kernel.fabric.compiler_run_config.compile_dispatches as u64,&exec,&auth).unwrap();
    let application=s.submit(&bundle(b"int library();int decoy(){return 99;}int main(){return library()+2;}\n"),
        0x40000,s.kernel.fabric.compiler_run_config.compile_dispatches as u64,&exec,&auth).unwrap();
    let start=std::time::Instant::now();let mut modules=[None,None];
    while modules.iter().any(Option::is_none) {
        assert!(start.elapsed().as_secs()<1200,"TC123 service module timeout");
        for (i,h) in [library,application].into_iter().enumerate() {
            if modules[i].is_none() {modules[i]=s.poll(h,&exec,&auth).unwrap();}
        }
    }
    let [library,application]=modules.map(Option::unwrap);
    for order in [[library,application],[application,library]] {
        let linked=s.link(&order,&exec,&auth).unwrap();
        assert!(s.kernel.linked_compiler_receipt(linked).unwrap().image.entry>0);
        for _ in 0..2 {
            assert_eq!(s.run(linked,&exec,|bytes|{assert!(bytes.is_empty());Ok(())}).unwrap(),ProcessResult::Exited(42));
        }
    }
    eprintln!("TC123: real ABI-2 service compilation, both module orders and repeated callable execution passed");
    service_language_regressions(s,&lineage,&exec,&auth);

}

#[test]
fn c5_http_source_places_main_before_helpers() {
    // Preserve the historical HTTP fixture layout. TC123 permits helpers before
    // main; this fixture need not be reordered to exercise that separate gate.
    let source=include_str!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/services/net/httpd_protected.c"));
    let first_definition=source.lines().find(|line|line.contains('{')).unwrap();
    assert_eq!(first_definition.trim(),"int main() {");
    for helper in ["getbyte", "putbyte", "reqok", "put200", "put404"] {
        let declaration=source.lines().find(|line|line.starts_with(&format!("int {}(",helper))).unwrap();
        assert!(declaration.ends_with(';'),"helper needs a forward declaration: {}",helper);
    }
}

#[test]
fn c5_http_read_loop_uses_supported_scalar_conjunction() {
    let source=include_str!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/services/net/httpd_protected.c"));
    // Preserve the accepted HTTP source. CC2 now supports short-circuit logic,
    // but this fixture intentionally retains bitwise &. Keep both comparisons
    // parenthesized so & receives scalar 0/1 results, never an address.
    assert!(source.contains("while ((used<1024) & (done==0))"));
    assert!(!source.contains("&&") && !source.contains("||"));
    for (used,done,expected) in [(0,0,true),(23,0,true),(23,1,false),(1024,0,false),(1024,1,false)] {
        assert_eq!(((used<1024) as u64 & (done==0) as u64)!=0,expected);
    }
}

fn http_bundle(root:&[u8],socket:bool)->SourceBundle {
    let mut members=vec![
        SourceBundleMember::new("main.c",root.to_vec()).unwrap(),
        SourceBundleMember::new("http_reply.h",include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),
            "/userspace/system/services/net/http_reply.h")).to_vec()).unwrap(),
    ];
    if socket {members.push(SourceBundleMember::new("stdlib.h",include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),
        "/userspace/include/stdlib.h")).to_vec()).unwrap());}
    SourceBundle::new("main.c",members).unwrap()
}

#[test]
#[ignore="real protected HTTP ordinary rebuild; run explicitly in release mode"]
fn c5_http_real_protected_application() {
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    let input_auth=dev_runner::DeveloperInputAuthority::provision();
    let lineage=cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    let mut s=RebuildService::new(&lineage,&exec).unwrap();
    let source=include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/services/net/httpd_protected.c"));
    let h=s.submit(&http_bundle(source,false),0x40000,s.kernel.fabric.compiler_run_config.compile_dispatches as u64,&exec,&auth).unwrap();
    // Capture the authentic workspace through the actual ABI request. Read it
    // only for diagnostics, through the current heap lifetime checks.
    let job=s.jobs[h.slot].as_ref().unwrap();let (owner,agent,_)=job.old;
    let request=s.kernel.processes[job.process.slot].core.authenticated_pointer(&s.kernel.fabric,R0).unwrap().unwrap();
    let cell=s.kernel.fabric.scoped_pointers.add_heap_pointer(request,owner,288).unwrap();
    let workspace=s.kernel.fabric.load_heap_pointer_cell(owner,agent,cell).unwrap().unwrap();
    let start=std::time::Instant::now();let mut last=start;
    let module=loop {
        assert!(start.elapsed().as_secs()<1200,"HTTP compilation diagnostic timeout");
        if let Some(e)=s.poll(h,&exec,&auth).unwrap(){break e;}
        if last.elapsed().as_secs()>=5 {
            let job=s.jobs[h.slot].as_ref().unwrap();let process=&s.kernel.processes[job.process.slot];
            let (frames,locals)=process.core.diagnostic_frame_usage();
            let mut bytes=[0u8;16];
            let cursor=s.kernel.fabric.read_heap_bytes(owner,agent,workspace,&mut bytes).ok().map(|_|(
                u64::from_le_bytes(bytes[..8].try_into().unwrap()),u64::from_le_bytes(bytes[8..].try_into().unwrap())));
            eprintln!("C5 HTTP compile: {:.1}s polls={} retries={} pc={:#x} state={:?} frames={} live_locals={}/{} source_cursor_and_length={:?}",
                start.elapsed().as_secs_f64(),job.polls,job.retries,process.core.pc,process.state,
                frames,locals,s.kernel.fabric.structure_limits.compiler_live_locals,cursor);
            last=std::time::Instant::now();
        }
    };
    eprintln!("C5 HTTP compile completed in {:.2}s",start.elapsed().as_secs_f64());
    let linked=s.link(&[module],&exec,&auth).unwrap();
    let ok=&b"HTTP/1.1 200 OK\r\nContent-Length: 16\r\nConnection: close\r\n\r\nAnka64 is alive."[..];
    let missing=&b"HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\nConnection: close\r\n\r\n"[..];
    let good=b"GET /alive HTTP/1.1\r\n\r\n".to_vec();
    let mut boundary=b"GET /alive HTTP/1.1\r\n".to_vec();boundary.resize(1020,b'x');boundary.extend_from_slice(b"\r\n\r\n");
    let mut too_large=boundary.clone();too_large.push(b'x');
    let cases=[(good.clone(),0,ok),(b"GET /other HTTP/1.1\r\n\r\n".to_vec(),0,missing),
        (b"GET /alive HTTP/1.1\r\nX: \0\xff\r\n\r\n".to_vec(),0,ok),
        (b"GET /alive HTTP/1.1\r\n".to_vec(),0,missing),
        (boundary,0,ok),(too_large,14,&b""[..]),(Vec::new(),11,&b""[..]),(good,0,ok)];
    let held=s.kernel.fabric.scoped_pointers.total_reserved_bytes();
    for (case,(request,code,expected)) in cases.into_iter().enumerate() {
        // Compare while the charged report is borrowed, retaining only scalar
        // diagnostics. Check exit status first so empty output cannot hide it.
        let mut output_matches=false;let mut output_len=0;
        let result=s.run_with_input(linked,&exec,&input_auth,&request,|actual|{
            output_matches=actual==expected;output_len=actual.len();Ok(())
        }).unwrap();
        eprintln!("C5 HTTP case {}: input={} result={:?} output={}/{}",case,request.len(),result,output_len,expected.len());
        assert_eq!(result,ProcessResult::Exited(code),"HTTP case {} input={} output={}",case,request.len(),output_len);
        assert!(output_matches,"HTTP case {}: response bytes differ (actual length {}, expected {})",case,output_len,expected.len());
        assert_eq!(s.kernel.fabric.scoped_pointers.total_reserved_bytes(),held);
        assert!(s.kernel.linked_compiler_receipt(linked).is_ok());
    }
    eprintln!("C5 protected HTTP: ordinary rebuild, exact 200/404, binary headers, 1024-byte boundary, oversize/empty rejection, fresh input and refund passed");
}

#[test]
fn c5_http_frame_service_charges_expanded_fixed_registry() {
    let (k,_held,_)=realm().unwrap();
    let old=crate::anka64::scoped_pointers::ScopedPointers::with_limits(RegistryLimits{
        slots:4096,scopes:4096,owners:64,cleanup:512,global_bytes:0x20000000}).unwrap();
    assert!(k.fabric.scoped_pointers.fixed_metadata_bytes()>old.fixed_metadata_bytes());
    assert!(k.fabric.scoped_pointers.total_reserved_bytes()>=70*1024*1024+k.fabric.scoped_pointers.fixed_metadata_bytes());
}

#[test]
#[ignore="real CC2 socket HTTP over ordered bytes; run explicitly in release mode"]
fn s2_real_socket_http() {
    use crate::anka64::dev_compiler::{self,DevelopmentCompileError};
    use dev_runner::{DeveloperSocketAuthority,OrderedStream,StreamProgress};
    let exec=DeveloperExecutionAuthority::provision();
    let auth=RebuildPublicationAuthority::provision();
    let socket=DeveloperSocketAuthority::provision();
    let lineage=cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    let sample=b"int main(){char b[1];return ssend(b,srecv(b,1));}\n";
    dev_compiler::compile_protected_application_aom_with_linked_compiler(&lineage.cc2_2,sample,&exec).unwrap();
    assert!(matches!(dev_compiler::compile_application_aom_with_linked_compiler(&lineage.cc2_2,sample,&exec),
        Err(DevelopmentCompileError::CompilerRejected(9))));
    for bad in [b"int main(){return srecv(0,1);}\n".as_slice(),
                b"int main(){int b[1];return ssend(b,1);}\n",
                b"int main(){char b[1];return ssend(b,b);}\n"] {
        assert!(matches!(dev_compiler::compile_protected_application_aom_with_linked_compiler(
            &lineage.cc2_2,bad,&exec),Err(DevelopmentCompileError::CompilerRejected(9))));
    }
    let mut s=RebuildService::new(&lineage,&exec).unwrap();
    let h=s.submit(&http_bundle(include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),
        "/userspace/system/services/net/httpd_socket.c")),true),0x40000,s.kernel.fabric.compiler_run_config.compile_dispatches as u64,&exec,&auth).unwrap();
    let start=std::time::Instant::now();let mut last=start;
    let module=loop {
        assert!(start.elapsed().as_secs()<300,"socket HTTP compile exceeded diagnostic bound");
        if let Some(e)=s.poll(h,&exec,&auth).unwrap(){break e;}
        if last.elapsed().as_secs()>=5 {eprintln!("S2 guest compilation: {}s",start.elapsed().as_secs());last=std::time::Instant::now();}
    };
    let linked=s.link(&[module],&exec,&auth).unwrap();
    let ok=b"HTTP/1.1 200 OK\r\nContent-Length: 16\r\nConnection: close\r\n\r\nAnka64 is alive.".as_slice();
    let missing=b"HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\nConnection: close\r\n\r\n".as_slice();
    let charge=s.kernel.fabric.scoped_pointers.total_reserved_bytes();
    let mut boundary=[b'x';1024];boundary[..21].copy_from_slice(b"GET /alive HTTP/1.1\r\n");
    boundary[1020..].copy_from_slice(b"\r\n\r\n");
    for (a,b,fin,window,code,expected,stats) in [
        // Each nonfinal short send fills 7 bytes, followed by a real -2 before drain.
        (b"GET /alive HTTP/1.1\r\nX: \0\xff\r\n\r".as_slice(),b"\n".as_slice(),false,7,0,ok,(1,10,10)),
        (b"GET /other HTTP/1.1\r".as_slice(),b"\n\r\n".as_slice(),false,1024,0,missing,(1,0,0)),
        (&boundary[..1022],&boundary[1022..],false,1024,0,ok,(1,0,0)),
        (b"GET /alive HTTP/1.1\r\n".as_slice(),b"".as_slice(),true,7,11,b"".as_slice(),(0,0,0)),
        (&[b'x';1024][..],b"".as_slice(),false,7,14,b"".as_slice(),(0,0,0)),
    ] {
        let mut actual_len=0;let mut matched=false;
        let (status,progress)=s.run_with_socket(linked,&exec,OrderedStream::new(&socket,a,b,fin,window).unwrap(),
            |wire|{actual_len=wire.len();matched=wire==expected;Ok(())}).unwrap();
        assert_eq!(status,ProcessResult::Exited(code),"response {actual_len} bytes; {progress:?}");
        assert!(matched,"response mismatch: expected {}, got {actual_len}; {progress:?}",expected.len());
        assert_eq!(progress,StreamProgress{receive_waits:stats.0,send_waits:stats.1,short_sends:stats.2});
        assert_eq!(s.kernel.fabric.scoped_pointers.total_reserved_bytes(),charge);
        assert!(s.kernel.linked_compiler_receipt(linked).is_ok());
    }
    eprintln!("S2 passed: protected CC2 HTTP, split header before FIN, exact wire response across short sends, truncated FIN and full prefix");
}

#[test]
fn tc122_service_registry_configuration_is_charged_before_admission() {
    let (default, _, _) = realm().unwrap();
    let registry = CompilerRegistryConfig::new(40960,8192,536870912).unwrap();
    let (larger, _, _) = realm_with_registry(registry).unwrap();
    assert!(larger.fabric.scoped_pointers.fixed_metadata_bytes()
        > default.fabric.scoped_pointers.fixed_metadata_bytes());
    assert!(larger.fabric.scoped_pointers.total_reserved_bytes()
        >= 70*1024*1024 + larger.fabric.scoped_pointers.fixed_metadata_bytes());
    assert!(realm_with_registry(CompilerRegistryConfig::application()).is_err());
    assert!(realm_with_registry(CompilerRegistryConfig::new(40960,8192,1).unwrap()).is_err());
}

// Finish only after all work and scoped execution/report storage are released.
// Publications intentionally remain charged until the owned test realm is dropped.
pub(super) fn finish_service_test_realm(mut s:RebuildService,label:&str)->u64 {
    assert!(s.jobs.iter().all(Option::is_none),"{label}: active job at test boundary");
    let (_,account)=s.kernel.compiler_candidate_account().unwrap();
    let usage=s.kernel.fabric.scoped_pointers.storage_usage(account).unwrap();
    assert_eq!(usage.owner_limit,s.storage_profile.custodian().total(),
        "{label}: pinned owner limit changed");
    assert_eq!(usage.transient_used,0,"{label}: transient storage was not refunded");
    let identity=s.identity;
    drop(s);
    identity
}

// The receipt runner has no file binding. Its outer dispatcher must reject
// each file trap, before the bridge's null/-1 fallback can run. Keep separate
// programs so a reference fault cannot hide missing I/O or result enforcement.
const GF130_UNBOUND_CASES:&[(&[u8],ProcessResult)]=&[
    (b"int main(){void *s=anka_file_ref(0,0);return s!=0;}\n",ProcessResult::ProtectionFault),
    (b"int main(){return anka_file_io(4,0,0,0);}\n",ProcessResult::ProtectionFault),
    (b"int main(){return syscall(28,0,0,0);}\n",ProcessResult::ProtectionFault),
];

// Share only the fixed-point lineage across independent default-profile suites.
// C5/TC123 receipts must not consume TC124's execution headroom. Finish that
// complete workload before starting subscripting, then use the same boundary
// for TC125 and GF130. These are unconditional test lifetimes, not quota retries.
fn service_language_regressions(s:RebuildService,
    lineage:&cc2_fixed_point::Cc2FixedPointWitness,exec:&DeveloperExecutionAuthority,
    auth:&RebuildPublicationAuthority) {
    use crate::anka64::userspace_rebuild::{subscript_tests as ix,unary_minus_tests as neg};
    let completed_realm=finish_service_test_realm(s,"C5/TC123");
    let mut s=RebuildService::new(lineage,exec).unwrap();
    assert_ne!(s.identity,completed_realm);
    eprintln!("TC124: fresh accounted service realm after completed C5/TC123 workload");
    service_language_cases(&mut s,exec,auth,"TC124",ix::PROBE,42,ix::PROTECTED_CASES,ix::INVALID);
    let completed_realm=finish_service_test_realm(s,"TC124");
    let mut fresh=RebuildService::new(lineage,exec).unwrap();
    assert_ne!(fresh.identity,completed_realm);
    assert!(fresh.jobs.iter().all(Option::is_none));
    eprintln!("TC125: fresh accounted service realm; same lineage and unchanged resource configuration");
    service_language_cases(&mut fresh,exec,auth,"TC125",neg::PROBE,0,neg::PROTECTED_CASES,neg::INVALID);
    let completed_realm=finish_service_test_realm(fresh,"TC125");
    let mut files=RebuildService::new(lineage,exec).unwrap();
    assert_ne!(files.identity,completed_realm);
    // A normal exit is the positive control; each unbound file call must fault.
    // Successful bound file I/O remains covered by the GF130 guest lifecycle.
    service_language_cases(&mut files,exec,auth,"GF130",
        b"int main(){return 0;}\n",0,GF130_UNBOUND_CASES,&[]);
    finish_service_test_realm(files,"GF130");
}

// Exercise the actual ABI-2 compiler, not Stage-3's protected-output profile.
fn service_language_cases(s:&mut RebuildService,exec:&DeveloperExecutionAuthority,
    auth:&RebuildPublicationAuthority,label:&str,probe:&[u8],success:u64,
    cases:&[(&[u8],ProcessResult)],invalid:&[&[u8]]) {
    for (case,(source,want)) in std::iter::once((probe,ProcessResult::Exited(success)))
        .chain(cases.iter().map(|(source,want)|(*source,want.clone()))).enumerate() {
        eprintln!("{label} ABI-2 case {case}: compiling {} bytes, expected {want:?}\n{}",
            source.len(),String::from_utf8_lossy(source));
        let handle=s.submit(&bundle(source),0x40000,s.kernel.fabric.compiler_run_config.compile_dispatches as u64,exec,auth).unwrap();
        let start=std::time::Instant::now();
        let epoch=loop {
            assert!(start.elapsed().as_secs()<1200,"{label} ABI-2 compilation timeout");
            match s.poll(handle,exec,auth) {
                Ok(Some(epoch))=>break epoch,
                Ok(None)=>{},
                Err(error)=>panic!("{label} ABI-2 case {case}: compilation failed after {:?}: {error}",start.elapsed()),
            }
        };
        eprintln!("{label} ABI-2 case {case}: published epoch {epoch}; linking and running twice");
        let linked=s.link(&[epoch],exec,auth).unwrap();
        let retained=s.kernel.fabric.scoped_pointers.total_reserved_bytes();
        for execution in 0..2 {
            assert_eq!(s.run(linked,exec,|bytes|{assert!(bytes.is_empty());Ok(())})
                .unwrap_or_else(|error|panic!("{label} ABI-2 case {case}, execution {execution}: {error}; retained charge={retained}")),want,
                "{label} ABI-2 {}",String::from_utf8_lossy(source));
            assert_eq!(s.kernel.fabric.scoped_pointers.total_reserved_bytes(),retained,
                "{label} ABI-2 case {case}: temporary run/report storage must be refunded");
            assert!(s.kernel.linked_compiler_receipt(linked).is_ok(),
                "{label} ABI-2 case {case}: repeated execution must preserve the retained receipt");
        }
        eprintln!("{label} ABI-2 case {case}: passed both executions");
    }
    for (case,source) in invalid.iter().enumerate() {
        eprintln!("{label} ABI-2 invalid case {case}: compiling for rejection\n{}",String::from_utf8_lossy(source));
        let handle=s.submit(&bundle(source),0x40000,s.kernel.fabric.compiler_run_config.compile_dispatches as u64,exec,auth).unwrap();
        let start=std::time::Instant::now();
        loop {
            assert!(start.elapsed().as_secs()<1200,"{label} ABI-2 rejection timeout");
            match s.poll(handle,exec,auth) {
                Ok(None)=>{},
                Ok(Some(_))=>panic!("{label} invalid source published: {}",String::from_utf8_lossy(source)),
                Err(error)=>{
                    assert!(error.contains("TerminalMetadata(SourceRejected"),
                        "{label} invalid case {case} requires a compiler syntax/type rejection, not an unrelated failure: {error}");
                    break;
                },
            }
        }
        assert!(s.poll(handle,exec,auth).is_err());
    }
    eprintln!("{label}: real ABI-2 service execution and invalid-source rejection passed");
}

#[test]
fn tc126_service_profile_is_pinned_and_boot_storage_is_retained() {
    let profile=CompilerStorageProfile::default();
    let (mut k,_held,_)=realm_with_storage(CompilerRegistryConfig::service(),profile).unwrap();
    let (_,account)=k.compiler_candidate_account().unwrap();
    let usage=k.fabric.scoped_pointers.storage_usage(account).unwrap();
    assert_eq!(usage.owner_limit,256<<20);assert_eq!(usage.retained_used,70<<20);
    assert_eq!(usage.transient_used,0);
    let before=k.fabric.scoped_pointers.total_reserved_bytes();
    assert!(k.enable_heap_service_with_storage(512<<20,profile.custodian()).is_err());
    assert_eq!(k.fabric.scoped_pointers.total_reserved_bytes(),before);
    assert_eq!(k.fabric.scoped_pointers.storage_usage(account).unwrap(),usage);
    let small=CompilerStorageProfile::new(4096,4096,4096,4096,512<<20).unwrap();
    assert_eq!(realm_with_storage(CompilerRegistryConfig::service(),small).err().unwrap(),
        "selected service RAM/provenance exceeds custodian storage allowance");
}

#[test]
fn th141_service_selected_storage_reaches_registry_and_owner() {
    let (registry,_,profile)=RebuildService::selected_profiles().unwrap();
    assert_eq!(profile,CompilerStorageProfile::from_environment().unwrap());
    assert_eq!(registry.limits().global_bytes,profile.global_bytes());
    let (mut k,_,_)=realm_with_storage(registry,profile).unwrap();
    let (_,account)=k.compiler_candidate_account().unwrap();
    let u=k.fabric.scoped_pointers.storage_usage(account).unwrap();
    assert_eq!(u.owner_limit,profile.custodian().total());
    assert_eq!(u.retained_limit,profile.custodian().retained());
    assert_eq!(u.transient_limit,profile.custodian().transient());
    assert_eq!(u.global_limit,profile.global_bytes());
    let mismatch=profile.with_global(if profile.global_bytes()==1024<<20 {512<<20}else{1024<<20});
    if let Ok(mismatch)=mismatch {assert!(mismatch.validate_registry(registry).is_err());}
}

#[test]
#[ignore="TC126 real ABI-2 compiler and retained language suites under explicit storage profile"]
fn tc126_storage_profile_real_service() {
    use crate::anka64::userspace_rebuild::{subscript_tests as ix,unary_minus_tests as neg};
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    let lineage=cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    let profile=CompilerStorageProfile::parse(include_str!(concat!(env!("CARGO_MANIFEST_DIR"),"/config/compiler-storage-large.conf"))).unwrap();
    let mut s=RebuildService::new_with_storage(&lineage,&exec,profile).unwrap();let identity=s.identity;
    let (_,account)=s.kernel.compiler_candidate_account().unwrap();
    assert_eq!(s.kernel.fabric.scoped_pointers.storage_usage(account).unwrap().owner_limit,512<<20);
    service_language_cases(&mut s,&exec,&auth,"TC126/subscript",ix::PROBE,42,ix::PROTECTED_CASES,ix::INVALID);
    let held=s.kernel.fabric.scoped_pointers.storage_usage(account).unwrap().retained_used;
    service_language_cases(&mut s,&exec,&auth,"TC126/unary",neg::PROBE,0,neg::PROTECTED_CASES,neg::INVALID);
    let usage=s.kernel.fabric.scoped_pointers.storage_usage(account).unwrap();
    assert_eq!(s.identity,identity);assert!(usage.retained_used>held);
    assert_eq!(usage.transient_used,0);assert!(usage.owner_used<=usage.owner_limit);
    eprintln!("TC126: explicit larger profile retained both language suites in one service: {usage:?}");
}

#[test]
#[ignore="TC127 actual ABI-2 greater-than comparisons under the selected storage profile"]
fn tc127_comparisons_real_service() {
    use crate::anka64::userspace_rebuild::comparison_tests as cmp;
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    let lineage=cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    let profile=CompilerStorageProfile::from_environment().unwrap();
    let mut s=RebuildService::new_with_storage(&lineage,&exec,profile).unwrap();
    let identity=s.identity;
    service_language_cases(&mut s,&exec,&auth,"TC127",cmp::PROBE,0,cmp::PROTECTED_CASES,cmp::INVALID);
    let (_,account)=s.kernel.compiler_candidate_account().unwrap();
    let usage=s.kernel.fabric.scoped_pointers.storage_usage(account).unwrap();
    assert_eq!(s.identity,identity);assert_eq!(usage.owner_limit,profile.custodian().total());
    assert_eq!(usage.transient_used,0);assert!(s.jobs.iter().all(Option::is_none));
    eprintln!("TC127: real ABI-2 comparisons passed with preserved receipts and refunded transients: {usage:?}");
}

#[test]
#[ignore="TC133 actual ABI-2 division/remainder under the selected storage profile"]
fn tc133_division_remainder_real_service() {
    use crate::anka64::userspace_rebuild::division_remainder_tests as cmp;
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    let lineage=cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    // Retain the original fresh-realm workload partition and all cases, but
    // honor the selected profile instead of pinning an obsolete 256-MiB fixture.
    // Never retry a quota denial or enlarge an already admitted account.
    let profile=CompilerStorageProfile::from_environment().unwrap();
    const CASES_PER_REALM:usize=8;
    let mut previous_realm=None;
    for (batch,cases) in cmp::PROTECTED_CASES.chunks(CASES_PER_REALM).enumerate() {
        let mut s=RebuildService::new_with_storage(&lineage,&exec,profile).unwrap();
        let identity=s.identity;
        assert_ne!(Some(identity),previous_realm);
        let label=format!("TC133 batch {}",batch+1);
        // Repeat the complete arithmetic probe in each realm; run every invalid
        // source once. Every accepted/faulting program still executes twice.
        let invalid=if batch==0 {cmp::INVALID}else{&[]};
        service_language_cases(&mut s,&exec,&auth,&label,cmp::PROBE,0,cases,invalid);
        let (_,account)=s.kernel.compiler_candidate_account().unwrap();
        let usage=s.kernel.fabric.scoped_pointers.storage_usage(account).unwrap();
        assert_eq!(s.identity,identity);assert_eq!(usage.owner_limit,profile.custodian().total());
        assert_eq!(usage.transient_used,0);assert!(s.jobs.iter().all(Option::is_none));
        eprintln!("{label}: receipts preserved, transients refunded, selected profile unchanged: {usage:?}");
        previous_realm=Some(identity);
        drop(s); // Destroy the completed test realm before constructing the next.
    }
    eprintln!("TC133: all real ABI-2 division/remainder cases and source rejections passed");
}

// Each realm retains its library and application receipts. Bound the workload
// up front so the 256-MiB default owner quota is not consumed cumulatively.
#[test]
#[ignore="TC134 actual ABI-2 compiler, separate string module, relocation and guest faults"]
fn tc134_strings_real_service() {
    use crate::anka64::userspace_rebuild::strings_tests as strings;
    let config=dev_runner::DevelopmentRunConfig::from_environment().unwrap();
    eprintln!("TC134 ABI-2 run configuration: {config:?}");
    fn compile(s:&mut RebuildService,input:&SourceBundle,exec:&DeveloperExecutionAuthority,
        auth:&RebuildPublicationAuthority)->u64 {
        let handle=s.submit(input,0x40000,s.kernel.fabric.compiler_run_config.compile_dispatches as u64,exec,auth).unwrap();
        let start=std::time::Instant::now();
        loop {
            assert!(start.elapsed().as_secs()<1200,"TC134 ABI-2 compilation timeout");
            if let Some(epoch)=s.poll(handle,exec,auth).unwrap() {return epoch;}
        }
    }
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    let lineage=cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    for cases in strings::CASES.chunks(4) {
        let mut s=RebuildService::new(&lineage,&exec).unwrap();
        assert_eq!(s.run_config,config);
        let lib=compile(&mut s,&bundle(strings::LIBRARY),&exec,&auth);
        for (case,(label,source,want)) in std::iter::once(("complete probe",strings::PROBE,ProcessResult::Exited(0)))
            .chain(cases.iter().map(|(label,source,want)|(*label,*source,want.clone()))).enumerate() {
            eprintln!("TC134 ABI-2: {label}");
            let epoch=compile(&mut s,&strings::bundle(source,false),&exec,&auth);
            // Exercise the actual guest linker with both module orders.
            let order=if case%2==0 {[epoch,lib]}else{[lib,epoch]};
            let linked=s.link(&order,&exec,&auth).unwrap();
            let retained=s.kernel.fabric.scoped_pointers.total_reserved_bytes();
            for _ in 0..2 {
                assert_eq!(s.run(linked,&exec,|bytes|{assert!(bytes.is_empty());Ok(())}).unwrap(),want,
                    "TC134 ABI-2: {label}");
                assert_eq!(s.kernel.fabric.scoped_pointers.total_reserved_bytes(),retained);
                assert!(s.kernel.linked_compiler_receipt(linked).is_ok());
            }
        }
        finish_service_test_realm(s,"TC134 strings");
    }
}

#[test]
#[ignore="TC135 actual ABI-2 structures and guest lifetime/failure checks"]
fn tc135_structures_real_service() {
    use crate::anka64::userspace_rebuild::structures_tests as structures;
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    let lineage=cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    for cases in structures::CASES.chunks(4) {
        let mut s=RebuildService::new(&lineage,&exec).unwrap();
        for (label,source,want) in cases {
            eprintln!("TC135 ABI-2: {label}: compile");
            let handle=s.submit(&structures::bundle(source),0x40000,s.kernel.fabric.compiler_run_config.compile_dispatches as u64,&exec,&auth).unwrap();
            let epoch=loop {if let Some(epoch)=s.poll(handle,&exec,&auth).unwrap(){break epoch;}};
            let linked=s.link(&[epoch],&exec,&auth).unwrap();
            eprintln!("TC135 ABI-2: {label}: execute");
            for _ in 0..2 {assert_eq!(&s.run(linked,&exec,|b|{assert!(b.is_empty());Ok(())}).unwrap(),want,"{label}");}
        }
        finish_service_test_realm(s,"TC135 structures");
    }
}

#[test]
#[ignore="TC137 actual ABI-2 producer, type semantics and source beyond the former one-MiB limit"]
fn tc137_types_real_service() {
    use crate::anka64::userspace_rebuild::types_tests as types;
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    let lineage=cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    for cases in types::CASES.chunks(4) {
        let mut s=RebuildService::new(&lineage,&exec).unwrap();
        for (label,source,want) in cases {
            eprintln!("TC137 ABI-2: {label}: compile and execute");
            let handle=s.submit(&types::bundle(source),0x40000,s.kernel.fabric.compiler_run_config.compile_dispatches as u64,&exec,&auth).unwrap();
            let epoch=loop {if let Some(epoch)=s.poll(handle,&exec,&auth).unwrap(){break epoch;}};
            let linked=s.link(&[epoch],&exec,&auth).unwrap();
            assert_eq!(&s.run(linked,&exec,|b|{assert!(b.is_empty());Ok(())}).unwrap(),want,"{label}");
        }
        finish_service_test_realm(s,"TC137 types");
    }
    let mut s=RebuildService::new(&lineage,&exec).unwrap();
    let mut large=vec![b' ';1048577];large.extend_from_slice(b"int main(){return 42;}\n");
    assert!(s.kernel.fabric.compiler_source_policy.service>=large.len() as u64+8);
    eprintln!("TC137 ABI-2: source payload={} exceeds the old one-MiB transport",large.len());
    let handle=s.submit(&types::bundle(&large),0x40000,s.kernel.fabric.compiler_run_config.compile_dispatches as u64,&exec,&auth).unwrap();
    let epoch=loop {if let Some(epoch)=s.poll(handle,&exec,&auth).unwrap(){break epoch;}};
    let linked=s.link(&[epoch],&exec,&auth).unwrap();
    assert_eq!(s.run(linked,&exec,|b|{assert!(b.is_empty());Ok(())}).unwrap(),ProcessResult::Exited(42));
    finish_service_test_realm(s,"TC137 large source");
}

#[test]
#[ignore="TC138 actual ABI-2 producer, control flow, checked updates and lexical lifetimes"]
fn tc138_control_flow_real_service() {
    use crate::anka64::userspace_rebuild::control_flow_tests as types;
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    let lineage=cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    for cases in types::CASES.chunks(4) {
        let mut s=RebuildService::new(&lineage,&exec).unwrap();
        for (label,source,want) in cases {
            eprintln!("TC138 ABI-2: {label}: compile and execute");
            let handle=s.submit(&types::bundle(source),0x40000,s.kernel.fabric.compiler_run_config.compile_dispatches as u64,&exec,&auth).unwrap();
            let epoch=loop {if let Some(epoch)=s.poll(handle,&exec,&auth).unwrap(){break epoch;}};
            let linked=s.link(&[epoch],&exec,&auth).unwrap();
            assert_eq!(&s.run(linked,&exec,|b|{assert!(b.is_empty());Ok(())}).unwrap(),want,"{label}");
        }
        finish_service_test_realm(s,"TC138 control flow");
    }
}

#[test]
#[ignore="TC139 actual ABI-2 producer, public type graph and delegated directory execution"]
fn tc139_nano_adapters_real_service(){
    use crate::anka64::userspace_rebuild::nano_adapters_tests as adapters;
    fn module(s:&mut RebuildService,source:&[u8],exec:&DeveloperExecutionAuthority,auth:&RebuildPublicationAuthority)->u64{
        let handle=s.submit(&adapters::bundle(source),0x40000,s.kernel.fabric.compiler_run_config.compile_dispatches as u64,exec,auth).unwrap();
        loop{if let Some(epoch)=s.poll(handle,exec,auth).unwrap(){return epoch}}
    }
    let exec=DeveloperExecutionAuthority::provision();let auth=RebuildPublicationAuthority::provision();
    let lineage=cc2_fixed_point::witness_cc2_fixed_point(Some(&exec),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankacc2_stage3.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankapp.c")),
        include_bytes!(concat!(env!("CARGO_MANIFEST_DIR"),"/userspace/system/compiler/ankald.c"))).unwrap();
    // Each independent test program gets a fresh service realm. Its compile,
    // publication and execution retain one selected budget without retries.
    for (label,source,want) in adapters::CASES{
        eprintln!("TC139 ABI-2: {label}: compile/link/run");let mut s=RebuildService::new(&lineage,&exec).unwrap();
        let epoch=module(&mut s,source,&exec,&auth);let linked=s.link(&[epoch],&exec,&auth).unwrap();
        let retained=s.kernel.fabric.scoped_pointers.total_reserved_bytes();let ns=adapters::Namespace::new();
        assert_eq!(&s.run_with_directories(linked,&exec,ns.binding(),|b|{assert!(b.is_empty());Ok(())}).unwrap(),want,"{label}");
        assert_eq!(s.kernel.fabric.scoped_pointers.total_reserved_bytes(),retained);
        assert!(s.kernel.linked_compiler_receipt(linked).is_ok());finish_service_test_realm(s,label);
    }
    for (label,tail) in adapters::BORROW_CASES{
        eprintln!("TC139 ABI-2: {label}: compile/link/run");let mut s=RebuildService::new(&lineage,&exec).unwrap();
        let epoch=module(&mut s,&adapters::borrow_source(tail),&exec,&auth);let linked=s.link(&[epoch],&exec,&auth).unwrap();
        let ns=adapters::Namespace::new();assert_eq!(s.run_with_directories(linked,&exec,ns.binding(),|_|Ok(())).unwrap(),ProcessResult::ProtectionFault,"{label}");
        finish_service_test_realm(s,label);
    }
    let mut s=RebuildService::new(&lineage,&exec).unwrap();
    let provider=module(&mut s,adapters::PROVIDER,&exec,&auth);let caller=module(&mut s,adapters::CALLER,&exec,&auth);
    for order in [[provider,caller],[caller,provider]]{
        let linked=s.link(&order,&exec,&auth).unwrap();
        assert_eq!(s.run(linked,&exec,|b|{assert!(b.is_empty());Ok(())}).unwrap(),ProcessResult::Exited(42));
    }
    finish_service_test_realm(s,"TC139 public record graph");
}
