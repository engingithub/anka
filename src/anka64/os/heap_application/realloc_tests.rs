use super::*;
use crate::anka64::scoped_pointers::heap::StorageAllowance;

fn request(k:&mut Kernel,key:ProcessKey,number:u64,p:Option<ScopedPointer>,n:u64,
           size:u64,align:u64)->(Option<ScopedPointer>,u64) {
    let core=&mut k.processes[key.slot].core;
    core.write_register(0,number);
    core.write_register(1,n);
    core.install_pointer(2,p).unwrap();
    core.write_register(4,size);
    core.write_register(5,align);
    let event=|| EventFrame {return_pc:0,return_privilege:Privilege::User,
        interrupts_were_enabled:false,cause:EventCause::Syscall};
    core.enter_event(event());
    core.halted=true;
    let (image,kinds)=core.protected_syscall_image().unwrap();
    k.handle_realloc(key.slot,image,kinds);
    assert_eq!(k.processes[key.slot].state,ProcessState::Running);
    let core=&mut k.processes[key.slot].core;
    core.enter_event(event());
    let (words,kinds)=core.protected_syscall_image().unwrap();
    assert_eq!(kinds[0].map(|p|p.words()).unwrap_or([0,0]),[words[0],words[1]]);
    assert!(kinds[1].is_none());
    assert_eq!(words[3],0);
    core.event_return().unwrap();
    (kinds[0],words[2])
}
fn resize(k:&mut Kernel,key:ProcessKey,p:ScopedPointer,n:u64)->(Option<ScopedPointer>,u64) {
    request(k,key,SYS_REALLOC,Some(p),n,0,0)
}

#[test]
fn tc162_commit_closes_then_scrubs_before_refunding() {
    let mut k=machine();
    let key=client(&mut k);
    let base=k.fabric.scoped_pointers.total_reserved_bytes();
    let o=owner(&k,key);
    let agent=k.processes[key.slot].core.agent;
    assert_eq!(request(&mut k,key,SYS_REALLOC,None,0,0,0),(None,0));
    let p=request(&mut k,key,SYS_REALLOC,None,3,0,0).0.unwrap();
    k.fabric.write_heap_bytes(o,agent,p,&[7,8,9]).unwrap();
    let account=k.fabric.scoped_pointers.heap_account(o).unwrap();
    let q=resize(&mut k,key,p,17).0.unwrap();
    assert_ne!(p.words()[0],q.words()[0]);
    assert!(k.fabric.authenticate_heap_token(o,agent,p).is_err());
    assert_eq!(read(&k,key,q,5),[7,8,9,0,0]);
    let charged=|k:&Kernel| {
        assert_eq!(k.fabric.scoped_pointers.account_reserved_bytes(account).unwrap(),8192);
        assert_eq!(k.fabric.scoped_pointers.total_reserved_bytes(),base+8192);
    };
    charged(&k);
    for _ in 0..3 { assert!(k.advance_heap_cleanup()); charged(&k); }
    let job=(0..k.fabric.scoped_pointers.heap_cleanup_capacity())
        .find_map(|i| k.fabric.scoped_pointers.heap_job(i)).unwrap();
    let clean=k.fabric.heap_cleanup_snapshot(job).unwrap();
    assert!(clean.is_complete());
    let worker=k.heap_service.unwrap().worker;
    assert!(k.advance_heap_cleanup());
    assert!(k.release_clean_heap(worker,clean).is_err());
    assert!(!k.advance_heap_cleanup());
    assert_eq!(k.fabric.scoped_pointers.total_reserved_bytes(),base+4096);
    assert_eq!(k.fabric.scoped_pointers.account_reserved_bytes(account).unwrap(),4096);
    assert_eq!(read(&k,key,q,3),[7,8,9]);
}

#[test]
fn tc162_abort_preserves_bytes_liveness_and_ledger() {
    let mut k=machine();
    let key=client(&mut k);
    let o=owner(&k,key);
    let agent=k.processes[key.slot].core.agent;
    let p=malloc(&mut k,key,16).0.unwrap();
    k.fabric.write_heap_bytes(o,agent,p,&[42]).unwrap();
    let total=k.fabric.scoped_pointers.total_reserved_bytes();
    assert_eq!(resize(&mut k,key,p,0),(None,2));
    assert_eq!(resize(&mut k,key,p,4097),(None,1));
    assert_eq!(resize(&mut k,key,p,u64::MAX),(None,1));
    let inner=k.fabric.scoped_pointers.add_heap_pointer(p,o,1).unwrap();
    assert_eq!(resize(&mut k,key,inner,32),(None,2));
    assert_eq!(resize(&mut k,key,p.narrow(0,8).unwrap(),32),(None,2));
    let ticket=k.register_heap_cpu_read(key,Some(p),1,k.fabric.scoped_pointers.revision()).unwrap();
    assert_eq!(resize(&mut k,key,p,32),(None,1));
    k.fabric.cancel_heap_cpu_work(ticket).unwrap();
    assert_eq!(resize(&mut k,key,p,32),(None,1));
    k.fabric.finish_heap_cpu_work(ticket).unwrap();
    assert_eq!(k.fabric.scoped_pointers.total_reserved_bytes(),total);
    assert!(!k.advance_heap_cleanup());
    assert_eq!(read(&k,key,p,1),[42]);
    let q=resize(&mut k,key,p,16).0.unwrap();
    assert_ne!(p,q);
    assert_eq!(read(&k,key,q,1),[42]);
}

#[test]
fn tc162_rust_layout_refuses_mismatch_and_preserves_one_page() {
    let mut k=machine();
    let key=client(&mut k);
    let p=request(&mut k,key,SYS_ALLOC_LAYOUT,None,24,0,64).0.unwrap();
    let o=owner(&k,key);
    let agent=k.processes[key.slot].core.agent;
    k.fabric.write_heap_bytes(o,agent,p,&[73]).unwrap();
    assert_eq!(request(&mut k,key,SYS_REALLOC,None,32,24,64),(None,2));
    for (n,s,a) in [(0,24,64),(64,23,64),(64,24,32),(64,24,3),(i64::MAX as u64,24,64)] {
        assert_eq!(request(&mut k,key,SYS_REALLOC,Some(p),n,s,a),(None,2));
    }
    assert_eq!(request(&mut k,key,SYS_REALLOC,Some(p),4097,24,64),(None,1));
    assert_eq!(read(&k,key,p,1),[73]);
    let q=request(&mut k,key,SYS_REALLOC,Some(p),8,24,64).0.unwrap();
    assert_eq!(k.fabric.replacement_source(o,agent,q).unwrap().2,64);
    assert_eq!(read(&k,key,q,1),[73]);
    assert!(k.fabric.authenticate_heap_token(o,agent,p).is_err());
}

#[test]
fn tc162_complete_and_partial_cells_and_stale_source_rollback() {
    let mut k=machine();
    let key=client(&mut k);
    let o=owner(&k,key);
    let agent=k.processes[key.slot].core.agent;
    // Four placement pages, one used by the pointed-to object.
    k.heap_service.as_mut().unwrap().owner_limit=16384;
    let p=malloc(&mut k,key,32).0.unwrap();
    let target=malloc(&mut k,key,8).0.unwrap();
    let interior=k.fabric.scoped_pointers.add_heap_pointer(target,o,3).unwrap();
    let second=k.fabric.scoped_pointers.add_heap_pointer(p,o,16).unwrap();
    for cell in [p,second] {
        k.fabric.store_heap_pointer_cell(o,agent,cell,Some(interior)).unwrap();
    }
    let prefix=read(&k,key,p,24);
    let q=resize(&mut k,key,p,24).0.unwrap();
    assert_eq!(read(&k,key,q,24),prefix);
    assert_eq!(k.fabric.load_heap_pointer_cell(o,agent,q).unwrap(),Some(interior));
    drain(&mut k);
    let r=resize(&mut k,key,q,32).0.unwrap();
    let tail=k.fabric.scoped_pointers.add_heap_pointer(r,o,16).unwrap();
    assert_eq!(read(&k,key,r,24),prefix);
    assert!(k.fabric.load_heap_pointer_cell(o,agent,tail).is_err());
    drain(&mut k);
    free(&mut k,key,Some(target));
    drain(&mut k);
    let total=k.fabric.scoped_pointers.total_reserved_bytes();
    assert_eq!(resize(&mut k,key,r,64),(None,1));
    assert_eq!(k.fabric.scoped_pointers.total_reserved_bytes(),total);
    assert_eq!(read(&k,key,r,24),prefix);
    assert!(k.fabric.load_heap_pointer_cell(o,agent,r).is_err());
    assert!(!k.advance_heap_cleanup());
}

#[test]
fn tc162_retained_cap_and_existing_transient_reservation() {
    for (cap,allowed) in [(4096,false),(8192,true)] {
        let mut k=machine();
        let key=client(&mut k);
        let o=owner(&k,key);
        let reg=&mut k.fabric.scoped_pointers;
        let account=reg.admit_owner_with_storage(o,StorageAllowance::new(12288,cap,4096).unwrap()).unwrap();
        let tmp=reg.reserve_transient_host_storage(account,1,reg.revision()).unwrap();
        let p=malloc(&mut k,key,16).0.unwrap();
        let before=k.fabric.scoped_pointers.storage_usage(account).unwrap();
        let (q,status)=resize(&mut k,key,p,32);
        assert_eq!(q.is_some(),allowed);
        assert_eq!(status,if allowed {0}else{1});
        let peak=k.fabric.scoped_pointers.storage_usage(account).unwrap();
        assert_eq!(peak.transient_used,4096);
        assert_eq!(peak.retained_used,if allowed {8192}else{4096});
        drain(&mut k);
        assert_eq!(k.fabric.scoped_pointers.storage_usage(account).unwrap(),before);
        k.fabric.scoped_pointers.release_host_storage(tmp).unwrap();
    }
}

#[test]
fn tc162_raw_pair_faults_and_event_types_are_separate() {
    let mut k=machine();
    let key=client(&mut k);
    let o=owner(&k,key);
    let total=k.fabric.scoped_pointers.total_reserved_bytes();
    let core=&mut k.processes[key.slot].core;
    core.write_register(0,SYS_REALLOC);
    core.write_register(1,16);
    core.write_register(2,4096);
    core.enter_event(EventFrame {return_pc:0,return_privilege:Privilege::User,
        interrupts_were_enabled:false,cause:EventCause::Syscall});
    core.halted=true;
    assert!(core.prepare_heap_event(o).is_err());
    let (w,kinds)=core.protected_syscall_image().unwrap();
    k.handle_realloc(key.slot,w,kinds);
    assert_eq!(k.processes[key.slot].result,Some(ProcessResult::ProtectionFault));
    assert_eq!(k.fabric.scoped_pointers.total_reserved_bytes(),total);
}

#[test]
fn tc162_multi_page_shrink_charges_until_clean() {
    let mut k=machine();
    k.heap_service.as_mut().unwrap().owner_limit=12288;
    let key=client(&mut k);
    let baseline=k.fabric.scoped_pointers.total_reserved_bytes();
    let p=malloc(&mut k,key,4097).0.unwrap();
    let q=resize(&mut k,key,p,33).0.unwrap();
    for _ in 0..4 {
        assert!(k.advance_heap_cleanup());
        assert_eq!(k.fabric.scoped_pointers.total_reserved_bytes(),baseline+12288);
    }
    assert!(k.advance_heap_cleanup());
    assert_eq!(k.fabric.scoped_pointers.total_reserved_bytes(),baseline+4096);
    assert_eq!(read(&k,key,q,33),vec![0;33]);
}

#[test]
fn tc162_growth_peak_includes_old_pages_and_other_owners() {
    let mut k = machine();
    let a = client(&mut k);
    let b = client(&mut k);
    let baseline = k.fabric.scoped_pointers.total_reserved_bytes();
    k.heap_service.as_mut().unwrap().owner_limit = 12288;
    k.heap_service.as_mut().unwrap().alignment_limit = 64;
    assert_eq!(request(&mut k,a,SYS_ALLOC_LAYOUT,None,33,0,128),(None,1));
    let other = malloc(&mut k,b,1).0.unwrap();
    let p = malloc(&mut k,a,33).0.unwrap();
    let account = k.fabric.scoped_pointers.heap_account(owner(&k,a)).unwrap();
    let usage = |k:&Kernel| {
        let u = k.fabric.scoped_pointers.storage_usage(account).unwrap();
        (u.owner_used,u.global_used-baseline,u.transient_used)
    };
    assert_eq!(usage(&k),(4096,8192,0));
    assert!(resize(&mut k,b,p,8).0.is_none());
    assert_eq!(usage(&k),(4096,8192,0));
    let q = resize(&mut k,a,p,8192).0.unwrap();
    assert_eq!(usage(&k),(12288,16384,0));
    drain(&mut k);
    assert_eq!(usage(&k),(8192,12288,0));
    let second = k.fabric.scoped_pointers.add_heap_pointer(q,owner(&k,a),4096).unwrap();
    for page in [q,second] {
        assert_eq!(read(&k,a,page,4096),vec![0;4096]);
    }
    assert_eq!(read(&k,b,other,1),vec![0]);
}
