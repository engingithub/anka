use super::*;
use crate::anka64::directories_demo::{Lab,namespace};
use std::sync::atomic::{AtomicU64,Ordering};
static NEXT:AtomicU64=AtomicU64::new(1);
struct Temp(PathBuf);
impl Temp{fn new()->Self{Self(std::env::temp_dir().join(format!("anka-dr132-{}-{}",std::process::id(),NEXT.fetch_add(1,Ordering::Relaxed))))}}
impl Drop for Temp{fn drop(&mut self){let _=fs::remove_dir_all(&self.0);}}
fn profile()->Profile{Profile::parse(include_str!("../../../../../config/directories.conf"),fs129::Profile::parse(include_str!("../../../../../config/ordinary-file-snapshots.conf")).unwrap()).unwrap()}
fn actor(n:u64)->Actor{Actor{caller:Caller{owner:n,incarnation:1},executor:n,execution:1}}
fn fixture()->(Temp,Store,Capability){let t=Temp::new();let mut s=Store::provision(&t.0,namespace(),profile()).unwrap();let c=s.root(ALL,actor(1),&mut Lab).unwrap();(t,s,c)}
fn make(s:&mut Store,c:&Capability,name:&[u8],kind:Kind)->Capability{let v=s.revision().unwrap();s.mutate(c,c,Mutation::Create(kind),name,&[],v,actor(1),&mut Lab).unwrap();s.descend(c,name,ALL,actor(1),&mut Lab).unwrap()}
#[test] fn dr132_tree_move_preserves_identity_and_rejects_cycles(){
    let(_t,mut s,root)=fixture();let a=make(&mut s,&root,b"a",Kind::Directory);let b=make(&mut s,&a,b"b",Kind::Directory);let f=make(&mut s,&b,b"f",Kind::File);let id=f.id();
    let revision=s.revision().unwrap();assert_eq!(s.mutate(&root,&b,Mutation::Rename,b"a",b"loop",revision,actor(1),&mut Lab),Err(Error::Conflict));
    assert_eq!(s.mutate(&a,&b,Mutation::Rename,b"b",b"self",revision,actor(1),&mut Lab),Err(Error::Conflict));
    s.mutate(&a,&root,Mutation::Rename,b"b",b"moved",revision,actor(1),&mut Lab).unwrap();
    assert!(s.lookup(&a,b"b",actor(1),&mut Lab).unwrap().is_none());
    assert_eq!(s.lookup(&b,b"f",actor(1),&mut Lab).unwrap().unwrap().id,id);
    assert_eq!(s.lookup(&root,b"moved",actor(1),&mut Lab).unwrap().unwrap().id,b.id());
}
#[test] fn dr132_opposing_moves_fence_stale_and_fresh_cycle_retries(){
    for reverse in [false,true]{let(_t,mut s,root)=fixture();let a=make(&mut s,&root,b"a",Kind::Directory);let b=make(&mut s,&root,b"b",Kind::Directory);let old=s.revision().unwrap();
        let(first,destination,second,other)=if reverse{(b"a".as_slice(),&b,b"b".as_slice(),&a)}else{(b"b".as_slice(),&a,b"a".as_slice(),&b)};
        s.mutate(&root,destination,Mutation::Rename,first,first,old,actor(1),&mut Lab).unwrap();
        assert_eq!(s.mutate(&root,other,Mutation::Rename,second,second,old,actor(1),&mut Lab),Err(Error::Conflict));
        let fresh=s.revision().unwrap();assert_eq!(s.mutate(&root,other,Mutation::Rename,second,second,fresh,actor(1),&mut Lab),Err(Error::Conflict));assert!(s.state.valid());
    }
}
#[test] fn dr132_real_threads_compete_for_one_name(){
    let t=Temp::new();let s=Store::provision(&t.0,namespace(),profile()).unwrap();let owner=Arc::new(std::sync::Mutex::new(s));let barrier=Arc::new(std::sync::Barrier::new(2));
    let jobs:Vec<_>=(1..=2).map(|id|{let owner=owner.clone();let barrier=barrier.clone();std::thread::spawn(move||{
        let a=actor(id);let cap=owner.lock().unwrap().root(ALL,a,&mut Lab).unwrap();barrier.wait();
        let result=owner.lock().unwrap().mutate(&cap,&cap,Mutation::Create(Kind::Directory),b"same",&[],1,a,&mut Lab);result
    })}).collect();
    let results:Vec<_>=jobs.into_iter().map(|j|j.join().unwrap()).collect();assert_eq!(results.iter().filter(|r|r.is_ok()).count(),1);
    assert_eq!(results.iter().filter(|r|**r==Err(Error::Conflict)).count(),1);assert_eq!(owner.lock().unwrap().state.nodes.len(),1);
}
#[test] fn dr132_owner_lock_excludes_second_process_custodian(){
    let(t,_s,_c)=fixture();assert!(matches!(Store::open_existing(&t.0,namespace(),profile()),Err(Error::BackendBusy)));
}
#[test] fn dr132_nested_depth_limit_and_subtree_depth_are_checked(){
    let t=Temp::new();let mut p=profile();p.depth=8;let mut s=Store::provision(&t.0,namespace(),p).unwrap();let root=s.root(ALL,actor(1),&mut Lab).unwrap();
    let mut parent=s.attenuate(&root,ALL,actor(1)).unwrap();for _ in 0..8{parent=make(&mut s,&parent,b"d",Kind::Directory);}
    let v=s.revision().unwrap();assert_eq!(s.mutate(&parent,&parent,Mutation::Create(Kind::Directory),b"deep",&[],v,actor(1),&mut Lab),Err(Error::Conflict));
    let other=make(&mut s,&root,b"other",Kind::Directory);let v=s.revision().unwrap();
    assert_eq!(s.mutate(&root,&other,Mutation::Rename,b"d",b"d",v,actor(1),&mut Lab),Err(Error::Conflict));assert!(s.state.valid());
}
#[test] fn dr132_codec_rejects_cycles_duplicates_corruption_and_profile_substitution(){
    let(_t,mut s,root)=fixture();let a=make(&mut s,&root,b"a",Kind::Directory);let b=make(&mut s,&a,b"b",Kind::Directory);
    let bytes=codec::encode(&s.state).unwrap();assert_eq!(codec::decode(&bytes,namespace(),profile()).unwrap(),s.state);
    let mut bad=bytes.clone();bad[20]^=1;assert!(codec::decode(&bad,namespace(),profile()).is_err());
    let mut p=profile();p.depth-=1;assert_eq!(codec::decode(&bytes,namespace(),p),Err(Error::Authority));
    let mut bad=s.state.clone();bad.nodes[0].entry.parent=b.id();assert!(!bad.valid());assert!(codec::encode(&bad).is_err());
    let mut bad=s.state.clone();bad.nodes[1].entry.id=a.id();assert!(!bad.valid());
    let mut bad=s.state.clone();bad.nodes[1].entry.parent=1;bad.nodes[1].entry.name=bad.nodes[0].entry.name;assert!(!bad.valid());
}
#[test] fn dr132_names_are_exact_components_not_host_paths(){
    let(_t,mut s,root)=fixture();for n in [b"".as_slice(),b".",b"..",b"a/b",b"a\0b",&[b'x';129]]{assert!(Name::new(n).is_err());}
    for n in [b"a b".as_slice(),b"a\\b",b"\xff",&[b'x';128]]{let cap=make(&mut s,&root,n,Kind::Directory);assert_eq!(s.lookup(&root,n,actor(1),&mut Lab).unwrap().unwrap().id,cap.id());}
}
struct Deny;
impl Evidence for Deny{}
#[test] fn dr132_authority_attenuation_and_actor_binding(){
    let(_t,mut s,root)=fixture();make(&mut s,&root,b"a",Kind::Directory);
    let c=s.attenuate(&root,LOOKUP,actor(1)).unwrap();assert!(s.attenuate(&c,ALL,actor(1)).is_err());
    assert_eq!(s.lookup(&root,b"a",actor(2),&mut Lab),Err(Error::Authority));
    assert_eq!(s.lookup(&root,b"absent",actor(1),&mut Deny),Err(Error::Authority));
    assert_eq!(s.stat(&c,b"a",actor(1),&mut Lab),Err(Error::Authority));
    let v=s.revision().unwrap();assert_eq!(s.mutate(&c,&c,Mutation::Create(Kind::Directory),b"b",&[],v,actor(1),&mut Lab),Err(Error::Authority));
}
#[test] fn dr132_enumeration_is_bounded_revocation_and_revision_bound(){
    let(_t,mut s,root)=fixture();make(&mut s,&root,b"a",Kind::Directory);make(&mut s,&root,b"b",Kind::Directory);
    let mut cursor=s.scan(&root,actor(1),&mut Lab).unwrap();assert_eq!(s.page(&root,&mut cursor,actor(1),&mut Deny),Err(Error::Authority));
    assert_eq!(s.page(&root,&mut cursor,actor(1),&mut Lab).unwrap().unwrap().name.bytes(),b"a");
    make(&mut s,&root,b"c",Kind::Directory);assert_eq!(s.page(&root,&mut cursor,actor(1),&mut Lab),Err(Error::Conflict));
    let mut cursor=s.scan(&root,actor(1),&mut Lab).unwrap();for _ in 0..3{assert!(s.page(&root,&mut cursor,actor(1),&mut Lab).unwrap().is_some())}assert!(s.page(&root,&mut cursor,actor(1),&mut Lab).unwrap().is_none());
}
#[test] fn dr132_file_snapshots_survive_unlink_and_refund_waits_for_pins(){
    let(t,mut s,root)=fixture();let file=make(&mut s,&root,b"file",Kind::File);let id=file.id();
    let writer=s.open_file(&file,super::super::WRITE,actor(1),&mut Lab).unwrap();s.write_file(&writer,actor(1),b"retained\n",&mut Lab).unwrap();s.close_file(&writer,actor(1)).unwrap();
    let reader=s.open_file(&file,super::super::READ,actor(1),&mut Lab).unwrap();let v=s.revision().unwrap();
    s.mutate(&root,&root,Mutation::Unlink,b"file",&[],v,actor(1),&mut Lab).unwrap();
    assert!(s.lookup(&root,b"file",actor(1),&mut Lab).unwrap().is_none());assert!(s.open_file(&file,super::super::READ,actor(1),&mut Lab).is_err());
    let mut bytes=[0;16];assert_eq!(s.read_file(&reader,actor(1),&mut bytes,16,&mut Lab).unwrap().bytes,9);assert_eq!(&bytes[..9],b"retained\n");
    assert_eq!(s.reclaim(id),Err(Error::Conflict));drop(file);assert_eq!(s.reclaim(id),Err(Error::Conflict));s.close_file(&reader,actor(1)).unwrap();
    let before=s.usage().unwrap().reserved_bytes;s.reclaim(id).unwrap();assert!(s.usage().unwrap().reserved_bytes<before);assert!(s.reclaim(id).is_err());
    assert!(!s.object_path(id).exists());let new=make(&mut s,&root,b"file",Kind::File);assert!(new.id()>id);drop(new);drop(root);drop(s);
    assert!(Store::open_existing(&t.0,namespace(),profile()).is_ok());
}
#[test] fn dr132_nonempty_rmdir_and_directory_references_block_retirement(){
    let(_t,mut s,root)=fixture();let d=make(&mut s,&root,b"d",Kind::Directory);let f=make(&mut s,&d,b"f",Kind::Directory);let id=f.id();let v=s.revision().unwrap();
    assert_eq!(s.mutate(&root,&root,Mutation::Rmdir,b"d",&[],v,actor(1),&mut Lab),Err(Error::Conflict));
    s.mutate(&d,&d,Mutation::Rmdir,b"f",&[],v,actor(1),&mut Lab).unwrap();assert!(s.lookup(&f,b"x",actor(1),&mut Lab).is_err());
    assert_eq!(s.reclaim(id),Err(Error::Conflict));drop(f);s.reclaim(id).unwrap();
}
struct Revoke{checks:usize}
impl Evidence for Revoke{fn authorize(&mut self,s:Scope<'_>)->Verdict{if s.action==Action::Create && s.request!=0{self.checks+=1;if self.checks>=2{return Verdict::Invalid}}Verdict::Valid}}
#[test] fn dr132_revocation_at_publication_retains_uncertainty_until_recovery(){
    let(t,mut s,root)=fixture();let mut e=Revoke{checks:0};assert_eq!(s.mutate(&root,&root,Mutation::Create(Kind::Directory),b"denied",&[],1,actor(1),&mut e),Err(Error::Authority));
    assert_eq!(s.revision(),Err(Error::CommitUncertain));drop(s);
    let mut s=Store::open_existing(&t.0,namespace(),profile()).unwrap();let out=s.outcome(1,actor(1),&mut Lab).unwrap();assert!(!out.committed);
    let root=s.root(ALL,actor(1),&mut Lab).unwrap();assert!(s.lookup(&root,b"denied",actor(1),&mut Lab).unwrap().is_none());
    let next=make(&mut s,&root,b"next",Kind::Directory);assert!(next.id()>2);
}
#[test] fn dr132_crash_cuts_create_exact_commit_or_no_effect_and_preserve_ids(){
    for cut in [Cut::Reserved,Cut::ObjectReady,Cut::PublishRenamed,Cut::PublishDurable]{
        let(t,mut s,root)=fixture();s.cut=Some(cut);
        assert!(s.mutate(&root,&root,Mutation::Create(Kind::File),b"file",&[],1,actor(1),&mut Lab).is_err());drop(s);
        let mut s=Store::open_existing(&t.0,namespace(),profile()).unwrap();let committed=matches!(cut,Cut::PublishRenamed|Cut::PublishDurable);
        assert_eq!(s.outcome(1,actor(1),&mut Lab).unwrap().committed,committed);
        assert!(s.lookup(&root,b"file",actor(1),&mut Lab).is_err());let root=s.root(ALL,actor(1),&mut Lab).unwrap();
        assert_eq!(s.lookup(&root,b"file",actor(1),&mut Lab).unwrap().is_some(),committed);
        let next=make(&mut s,&root,b"next",Kind::Directory);assert!(next.id()>2);assert!(s.state.valid());
    }
}
#[test] fn dr132_crash_cuts_rename_never_publish_half_a_move(){
    for cut in [Cut::Reserved,Cut::ObjectReady,Cut::PublishRenamed,Cut::PublishDurable]{
        let(t,mut s,root)=fixture();let d=make(&mut s,&root,b"d",Kind::Directory);let f=make(&mut s,&root,b"f",Kind::File);let id=f.id();let v=s.revision().unwrap();s.cut=Some(cut);
        assert!(s.mutate(&root,&d,Mutation::Rename,b"f",b"g",v,actor(1),&mut Lab).is_err());drop(s);
        let mut s=Store::open_existing(&t.0,namespace(),profile()).unwrap();let root=s.root(ALL,actor(1),&mut Lab).unwrap();let d=s.descend(&root,b"d",ALL,actor(1),&mut Lab).unwrap();
        let old=s.lookup(&root,b"f",actor(1),&mut Lab).unwrap();let new=s.lookup(&d,b"g",actor(1),&mut Lab).unwrap();assert_ne!(old.is_some(),new.is_some());assert_eq!(old.or(new).unwrap().id,id);
    }
}
#[test] fn dr132_delete_cuts_refund_only_after_verified_removal(){
    for cut in [Cut::DeleteIntent,Cut::Deleted,Cut::RefundRenamed]{let(t,mut s,root)=fixture();let f=make(&mut s,&root,b"f",Kind::File);let id=f.id();drop(f);let v=s.revision().unwrap();s.mutate(&root,&root,Mutation::Unlink,b"f",&[],v,actor(1),&mut Lab).unwrap();s.cut=Some(cut);
        assert!(s.reclaim(id).is_err());drop(s);let mut s=Store::open_existing(&t.0,namespace(),profile()).unwrap();assert!(!s.object_path(id).exists());assert!(s.state.nodes.is_empty());assert!(s.reclaim(id).is_err());assert_eq!(s.usage().unwrap().reserved_bytes,profile().service_bytes().unwrap());
    }
}
#[test] fn dr132_parent_ledger_prevents_oversubscribed_file_budgets(){
    let t=Temp::new();let mut p=profile();p.owner_bytes=p.service_bytes().unwrap()+512+p.file.owner_bytes;p.total_bytes=p.owner_bytes;
    let mut s=Store::provision(&t.0,namespace(),p).unwrap();let root=s.root(ALL,actor(1),&mut Lab).unwrap();make(&mut s,&root,b"one",Kind::File);
    let v=s.revision().unwrap();assert_eq!(s.mutate(&root,&root,Mutation::Create(Kind::File),b"two",&[],v,actor(1),&mut Lab),Err(Error::Capacity));assert_eq!(s.usage().unwrap().nodes,1);
}
#[test] fn dr132_reopen_rejects_unknown_layout_and_symlinks(){
    let(t,s,_)=fixture();drop(s);let unknown=t.0.join("intruder");File::create(&unknown).unwrap();assert!(Store::open_existing(&t.0,namespace(),profile()).is_err());fs::remove_file(unknown).unwrap();
    std::os::unix::fs::symlink("directories.record",t.0.join(TEMP)).unwrap();assert!(Store::open_existing(&t.0,namespace(),profile()).is_err());
}
#[test] fn dr132_work_and_capability_limits_fail_closed(){
    let t=Temp::new();let mut p=profile();p.work=1;p.capabilities=1;let mut s=Store::provision(&t.0,namespace(),p).unwrap();let root=s.root(ALL,actor(1),&mut Lab).unwrap();assert!(s.attenuate(&root,LOOKUP,actor(1)).is_err());
    assert!(s.lookup(&root,b"missing",actor(1),&mut Lab).unwrap().is_none());assert_eq!(s.lookup(&root,b"missing",actor(1),&mut Lab),Err(Error::Capacity));
}

#[test]
fn tc203_access_masks_preserve_delegation_and_revision() {
    let (_t,mut s,root)=fixture();
    let f=make(&mut s,&root,b"note",Kind::File);
    let rev=s.revision().unwrap();
    let a=actor(1);
    let r=super::super::READ;
    let w=super::super::WRITE;
    for grant in [0,r,w,r|w] {
        for mode in 0..8 {
            let allowed=mode & 1==0 && (mode & 2==0 || grant & w!=0)
                && (mode & 4==0 || grant & r!=0);
            assert_eq!(s.check_access(&f,mode,grant,a,&mut Lab).is_ok(),allowed);
        }
    }
    for grant in [LOOKUP,LOOKUP|CREATE,LOOKUP|ENUM,ALL] {
        let dir=s.attenuate(&root,grant,a).unwrap();
        for mode in 0..8 {
            let allowed=(mode & 2==0 || grant & CREATE!=0) && (mode & 4==0 || grant & ENUM!=0);
            assert_eq!(s.check_access(&dir,mode,0,a,&mut Lab).is_ok(),allowed);
        }
    }
    assert!(matches!(s.check_access(&f,8,r|w,a,&mut Lab),Err(Error::InvalidRequest)));
    assert!(matches!(s.check_access(&f,0,r|w,actor(2),&mut Lab),Err(Error::Authority)));
    assert_eq!(s.revision().unwrap(),rev);
}

#[test]
fn tc203_access_rechecks_file_evidence_without_opening() {
    struct DenyWrite;
    impl Evidence for DenyWrite {
        fn authorize(&mut self,s:Scope<'_>)->Verdict { Lab.authorize(s) }
        fn file(&mut self,s:fs129::Scope<'_>)->Verdict {
            if s.action==fs129::Action::Write { Verdict::Unknown } else { Lab.file(s) }
        }
    }
    let (_t,mut s,root)=fixture();
    let f=make(&mut s,&root,b"note",Kind::File);
    let a=actor(1);
    let rw=super::super::READ|super::super::WRITE;
    let handles:Vec<_>=(0..s.profile().file.handles).map(|_|s.open_file(&f,rw,a,&mut Lab).unwrap()).collect();
    assert!(matches!(s.open_file(&f,rw,a,&mut Lab),Err(Error::Capacity)));
    s.check_access(&f,6,rw,a,&mut Lab).unwrap();
    assert!(matches!(s.check_access(&f,6,rw,a,&mut DenyWrite),Err(Error::Authority)));
    s.check_access(&f,4,rw,a,&mut DenyWrite).unwrap();
    for h in &handles { s.close_file(h,a).unwrap(); }
}
