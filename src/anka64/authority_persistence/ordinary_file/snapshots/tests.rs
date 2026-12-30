use super::*;
use std::sync::atomic::{AtomicU64,Ordering};
static SERIAL:AtomicU64=AtomicU64::new(0);
struct Fixture(PathBuf);
impl Fixture{fn new()->Self{Self(std::env::temp_dir().join(format!("anka-fs129-{}-{}",std::process::id(),SERIAL.fetch_add(1,Ordering::Relaxed))))}}
impl Drop for Fixture{fn drop(&mut self){let _=fs::remove_dir_all(&self.0);}}
fn ns()->Namespace{Namespace{anchor:129,installation:2,directory:3,policy:4,object:5}}
fn actor(n:u64)->Actor{Actor{caller:Caller{owner:n,incarnation:1},executor:n+10,execution:1}}
fn profile()->Profile{Profile{handles:4,operations:3,versions:8,max_payload:16384,window:1024,owner_bytes:1048576,total_bytes:2097152,other_bytes:4096,work:1000}}
struct Permit{calls:usize,deny_at:usize,rights:u64,read_version:Option<u64>}
impl Permit{fn all()->Self{Self{calls:0,deny_at:usize::MAX,rights:READ|WRITE|LOOKUP|CREATE,read_version:None}}}
impl Evidence for Permit{fn authorize(&mut self,s:Scope<'_>)->Verdict{
    self.calls+=1;
    if self.calls>=self.deny_at || s.namespace!=ns() || s.name!="note.txt" || s.actor!=actor(s.actor.caller.owner)
        || s.rights&self.rights!=s.rights || (s.action==Action::Read && self.read_version.is_some_and(|v|v!=s.version)) {Verdict::Invalid}else{Verdict::Valid}
}}
fn seeded_with(p:Profile)->(Fixture,Store,Permit,Handle){
    let f=Fixture::new();let mut s=Store::provision(&f.0,ns(),p).unwrap();let mut e=Permit::all();
    s.create_file("note.txt",1,actor(1),&mut e).unwrap();let h=s.open_file("note.txt",READ|WRITE,actor(1),&mut e).unwrap();
    s.write(&h,actor(1),2,1,b"abcdef",&mut e).unwrap();s.seek(&h,actor(1),0,&mut e).unwrap();(f,s,e,h)
}
fn seeded()->(Fixture,Store,Permit,Handle){seeded_with(profile())}
fn read(s:&mut Store,h:&Handle,a:Actor,e:&mut Permit)->Vec<u8>{let mut b=[0;32];let r=s.read(h,a,&mut b,32,Some(0),e).unwrap();b[..r.bytes].to_vec()}
#[test] fn fs129_snapshot_readers_survive_publish_and_new_open_sees_new_head(){
    let (_f,mut s,mut e,w)=seeded();let r=s.open_file("note.txt",READ,actor(2),&mut e).unwrap();
    s.write(&w,actor(1),3,2,b"NEW",&mut e).unwrap();
    assert_eq!(read(&mut s,&r,actor(2),&mut e),b"abcdef");
    let new=s.open_file("note.txt",READ,actor(3),&mut e).unwrap();assert_eq!(read(&mut s,&new,actor(3),&mut e),b"NEWdef");
    assert_eq!(s.reclaim(2),Err(Error::Conflict));s.close(&r,actor(2)).unwrap();s.reclaim(2).unwrap();assert!(!s.dir.join("snapshot-0000000000000002.bytes").exists());
}
#[test] fn fs129_close_retains_inflight_pin_and_completion_does_not_reopen(){
    let (_f,mut s,mut e,w)=seeded();let r=s.open_file("note.txt",READ,actor(2),&mut e).unwrap();let mut b=[0;6];
    let mut t=s.begin_read(&r,actor(2),&mut b,6,None,&mut e).unwrap();s.close(&r,actor(2)).unwrap();
    s.write(&w,actor(1),3,2,b"NEW",&mut e).unwrap();assert_eq!(s.reclaim(2),Err(Error::Conflict));
    assert_eq!(s.finish_read(&mut t,actor(2),&mut e).unwrap().bytes,6);drop(t);assert_eq!(&b,b"abcdef");
    assert_eq!(s.close(&r,actor(2)),Err(Error::Authority));s.reclaim(2).unwrap();
}
#[test] fn fs129_positioned_reads_independent_cursors_and_busy_seek(){
    let (_f,mut s,mut e,w)=seeded();let r=s.open_file("note.txt",READ,actor(2),&mut e).unwrap();let mut b=[0;2];
    s.read(&w,actor(1),&mut b,2,None,&mut e).unwrap();assert_eq!(&b,b"ab");
    let mut t=s.begin_read(&w,actor(1),&mut b,2,Some(4),&mut e).unwrap();assert_eq!(s.seek(&w,actor(1),0,&mut e),Err(Error::Conflict));
    s.finish_read(&mut t,actor(1),&mut e).unwrap();drop(t);assert_eq!(&b,b"ef");
    s.read(&w,actor(1),&mut b,2,None,&mut e).unwrap();assert_eq!(&b,b"cd");
    s.read(&r,actor(2),&mut b,2,None,&mut e).unwrap();assert_eq!(&b,b"ab");
}
#[test] fn fs129_revoked_finish_preserves_buffer_and_pin_until_cancel(){
    let (_f,mut s,mut e,w)=seeded();let r=s.open_file("note.txt",READ,actor(2),&mut e).unwrap();let mut b=[77;6];
    let mut t=s.begin_read(&r,actor(2),&mut b,6,None,&mut e).unwrap();s.close(&r,actor(2)).unwrap();
    s.write(&w,actor(1),3,2,b"NEW",&mut e).unwrap();e.deny_at=e.calls+2;
    assert_eq!(s.finish_read(&mut t,actor(2),&mut e),Err(Error::Authority));assert_eq!(&*t.out,&[77;6]);assert_eq!(s.reclaim(2),Err(Error::Conflict));
    s.cancel_read(&mut t,actor(2)).unwrap();assert_eq!(s.cancel_read(&mut t,actor(2)),Err(Error::Authority));drop(t);s.reclaim(2).unwrap();
}
#[test] fn fs129_wrong_execution_token_instance_and_current_snapshot_scope(){
    struct Unknown;impl Evidence for Unknown{}
    let (_f,mut s,mut e,h)=seeded();let mut b=[0;6];let before=s.state.clone();
    assert_eq!(s.read(&h,actor(2),&mut b,6,None,&mut e),Err(Error::Authority));
    assert_eq!(s.read(&h,Actor{execution:2,..actor(1)},&mut b,6,None,&mut e),Err(Error::Authority));
    assert_eq!(s.read(&h,actor(1),&mut b,6,None,&mut Unknown),Err(Error::Authority));assert_eq!(s.state,before);
    let fake=Handle{binding:Arc::new(()),session:h.session,slot:h.slot,epoch:h.epoch};assert_eq!(s.close(&fake,actor(1)),Err(Error::Authority));
    e.read_version=Some(1);assert_eq!(s.read(&h,actor(1),&mut b,6,None,&mut e),Err(Error::Authority));
    e.read_version=Some(2);assert_eq!(read(&mut s,&h,actor(1),&mut e),b"abcdef");
}
#[test] fn fs129_two_writers_conflict_without_rebase_or_mutation(){
    let (_f,mut s,mut e,a)=seeded();let b=s.open_file("note.txt",WRITE,actor(2),&mut e).unwrap();
    s.write(&a,actor(1),3,2,b"A",&mut e).unwrap();let before=s.state.clone();
    assert_eq!(s.write(&b,actor(2),4,2,b"B",&mut e),Err(Error::Conflict));assert_eq!(s.state,before);
    assert_eq!(s.write(&a,actor(1),4,2,b"B",&mut e),Err(Error::Conflict));assert_eq!(s.state,before);
}
#[test] fn fs129_capacities_are_configurable_and_closed_busy_slot_is_not_reused(){
    let p=Profile{handles:2,operations:1,..profile()};let (_f,mut s,mut e,w)=seeded_with(p);
    let r=s.open_file("note.txt",READ,actor(2),&mut e).unwrap();let before=s.state.clone();
    assert!(matches!(s.open_file("note.txt",READ,actor(3),&mut e),Err(Error::Capacity)));assert_eq!(s.state,before);
    let mut b=[0;6];let mut t=s.begin_read(&r,actor(2),&mut b,6,None,&mut e).unwrap();s.close(&r,actor(2)).unwrap();
    assert!(matches!(s.open_file("note.txt",READ,actor(3),&mut e),Err(Error::Capacity)));
    assert_eq!(s.write(&w,actor(1),3,2,b"X",&mut e),Err(Error::Capacity));
    s.cancel_read(&mut t,actor(2)).unwrap();let new=s.open_file("note.txt",READ,actor(3),&mut e).unwrap();assert_eq!(new.slot,r.slot);assert_ne!(new.epoch,r.epoch);
    let (_f,mut s,mut e,_w)=seeded_with(Profile{handles:9,operations:7,versions:10,..profile()});
    let mut handles=Vec::new();for id in 2..=9{handles.push(s.open_file("note.txt",READ,actor(id),&mut e).unwrap());}assert_eq!(s.usage().unwrap().handles,9);
}
#[test] fn fs129_capacity_is_live_versions_not_lifetime_request_limit(){
    let (_f,mut s,mut e,w)=seeded_with(Profile{versions:2,..profile()});
    assert_eq!(s.write(&w,actor(1),3,2,b"X",&mut e),Err(Error::Capacity));s.reclaim(1).unwrap();
    for request in 3..12{let old=s.state.head;s.seek(&w,actor(1),0,&mut e).unwrap();s.write(&w,actor(1),request,request-1,b"X",&mut e).unwrap();s.reclaim(old).unwrap();}
    assert_eq!(s.state.high,11);assert_eq!(s.usage().unwrap().versions,1);
    let before=s.state.clone();assert!(s.reclaim(1).is_err());assert_eq!(s.state,before);
}
#[test] fn fs129_reclaim_head_pins_and_exact_refund_once(){
    let (_f,mut s,_e,_w)=seeded();let before=s.usage().unwrap();assert_eq!(s.reclaim(2),Err(Error::Conflict));s.reclaim(1).unwrap();
    let after=s.usage().unwrap();assert_eq!(before.owner-after.owner,profile().charge(0).unwrap());assert_eq!(before.global-after.global,profile().charge(0).unwrap());
    let state=s.state.clone();assert!(s.reclaim(1).is_err());assert_eq!(s.state,state);
}
#[test] fn fs129_zero_short_eof_and_bad_destination_leave_state_intact(){
    let (_f,mut s,mut e,h)=seeded();let before=s.state.clone();
    assert!(matches!(s.begin_read(&h,actor(1),&mut[0;2],6,None,&mut e),Err(Error::Capacity)));assert_eq!(s.state,before);
    assert_eq!(s.read(&h,actor(1),&mut[],0,None,&mut e).unwrap(),ReadOutcome{bytes:0,eof:false});
    assert_eq!(s.read(&h,actor(1),&mut[],1,Some(6),&mut e).unwrap(),ReadOutcome{bytes:0,eof:true});
    let mut b=[99;9];assert_eq!(s.read(&h,actor(1),&mut b,9,None,&mut e).unwrap().bytes,6);assert_eq!(&b[..6],b"abcdef");assert_eq!(&b[6..],&[99;3]);
}
#[test] fn fs129_prepublication_cuts_recover_abort_without_reusing_ids(){
    for cut in [Cut::Reserved,Cut::PartialPayload,Cut::PayloadSynced]{
        let (f,mut s,mut e,h)=seeded();let used=s.state.used;let remaining=s.state.remaining;s.cut=Some(cut);
        assert_eq!(s.write(&h,actor(1),3,2,b"NEW",&mut e),Err(Error::CommitUncertain));drop(s);
        let mut s=Store::open_existing(&f.0,ns(),profile()).unwrap();assert_eq!(s.state.used,used);assert_eq!(s.state.high,3);assert_eq!(s.state.remaining,remaining-1);
        assert!(!s.outcome(3,actor(1),&mut e).unwrap().committed);assert!(s.close(&h,actor(1)).is_err());
        let h=s.open_file("note.txt",READ|WRITE,actor(1),&mut e).unwrap();assert_eq!(read(&mut s,&h,actor(1),&mut e),b"abcdef");
        assert_eq!(s.write(&h,actor(1),3,2,b"X",&mut e),Err(Error::Conflict));s.write(&h,actor(1),4,2,b"X",&mut e).unwrap();
    }
}
#[test] fn fs129_publication_cuts_and_revocation_observe_committed_outcome(){
    for cut in [Cut::PublishRenamed,Cut::PublishDurable]{
        let (f,mut s,mut e,h)=seeded();s.cut=Some(cut);assert_eq!(s.write(&h,actor(1),3,2,b"NEW",&mut e),Err(Error::CommitUncertain));drop(s);
        let mut s=Store::open_existing(&f.0,ns(),profile()).unwrap();assert!(s.outcome(3,actor(1),&mut e).unwrap().committed);
        let h=s.open_file("note.txt",READ,actor(1),&mut e).unwrap();assert_eq!(read(&mut s,&h,actor(1),&mut e),b"NEWdef");
    }
    for after in [false,true]{let (f,mut s,mut e,h)=seeded();e.deny_at=e.calls+if after {3}else{2};
        assert_eq!(s.write(&h,actor(1),3,2,b"NEW",&mut e),Err(Error::Authority));drop(s);e=Permit::all();
        let mut s=Store::open_existing(&f.0,ns(),profile()).unwrap();assert_eq!(s.outcome(3,actor(1),&mut e).unwrap().committed,after);
    }
}
#[test] fn fs129_deletion_and_refund_cuts_are_exact_and_restartable(){
    for cut in [Cut::DeleteAdmitted,Cut::Deleted,Cut::RefundRenamed,Cut::RefundDurable]{
        let (f,mut s,_e,_h)=seeded();let used=s.state.used;let high=s.state.high;s.cut=Some(cut);
        assert_eq!(s.reclaim(1),Err(Error::CommitUncertain));drop(s);
        let bytes=fs::read(f.0.join(HEAD)).unwrap();let raw=codec::decode(&bytes,ns(),profile()).unwrap();
        assert_eq!(raw.used,if matches!(cut,Cut::DeleteAdmitted|Cut::Deleted){used}else{used-profile().charge(0).unwrap()});
        let s=Store::open_existing(&f.0,ns(),profile()).unwrap();assert_eq!(s.state.used,used-profile().charge(0).unwrap());assert_eq!(s.state.high,high);drop(s);
        let s=Store::open_existing(&f.0,ns(),profile()).unwrap();assert_eq!(s.state.used,used-profile().charge(0).unwrap());
    }
}
#[test] fn fs129_recovery_deletion_can_itself_be_interrupted(){
    let (f,mut s,mut e,h)=seeded();let used=s.state.used;s.cut=Some(Cut::PartialPayload);assert!(s.write(&h,actor(1),3,2,b"NEW",&mut e).is_err());drop(s);
    assert!(Store::open_inner(&f.0,ns(),profile(),Some(Cut::Deleted)).is_err());
    let raw=codec::decode(&fs::read(f.0.join(HEAD)).unwrap(),ns(),profile()).unwrap();assert!(raw.used>used);
    let s=Store::open_existing(&f.0,ns(),profile()).unwrap();assert_eq!(s.state.used,used);assert_eq!(s.state.high,3);
}
#[test] fn fs129_restart_fences_live_handles_and_tickets_without_refilling_work(){
    let (f,mut s,mut e,h)=seeded();let mut b=[44;6];let mut ticket=s.begin_read(&h,actor(1),&mut b,6,None,&mut e).unwrap();let before=s.state.clone();drop(s);
    let mut s=Store::open_existing(&f.0,ns(),profile()).unwrap();assert_eq!(s.state.read_high,before.read_high);assert_eq!(s.state.remaining,before.remaining);
    assert_eq!(s.finish_read(&mut ticket,actor(1),&mut e),Err(Error::Authority));assert_eq!(&*ticket.out,&[44;6]);assert!(s.close(&h,actor(1)).is_err());
}
#[test] fn fs129_owner_global_work_and_counter_exhaustion_fail_before_change(){
    for global in [false,true]{let base=profile();let enough=base.service().unwrap()+2*base.charge(6).unwrap();
        let p=if global{Profile{total_bytes:base.owner_bytes,other_bytes:base.owner_bytes-enough,..base}}else{Profile{owner_bytes:enough,..base}};
        let (_f,mut s,mut e,h)=seeded_with(p);let before=s.state.clone();assert_eq!(s.write(&h,actor(1),3,2,b"X",&mut e),Err(Error::Capacity));assert_eq!(s.state,before);
    }
    let (_f,mut s,mut e,h)=seeded();let mut n=s.state.clone();n.remaining=0;s.commit(n,Commit::Ordinary).unwrap();let before=s.state.clone();
    assert_eq!(s.read(&h,actor(1),&mut[0;6],6,None,&mut e),Err(Error::Capacity));assert_eq!(s.state,before);assert_eq!(s.reclaim(1),Err(Error::Capacity));s.close(&h,actor(1)).unwrap();
    let (_f,mut s,mut e,h)=seeded();let mut n=s.state.clone();n.read_high=u64::MAX;s.commit(n,Commit::Ordinary).unwrap();let before=s.state.clone();
    assert_eq!(s.read(&h,actor(1),&mut[0;6],6,None,&mut e),Err(Error::Exhausted));assert_eq!(s.state,before);
}
#[test] fn fs129_profiles_are_exact_immutable_and_strict(){
    let text=include_str!("../../../../../config/ordinary-file-snapshots.conf");let p=Profile::parse(text).unwrap();assert_eq!(p.handles,8);
    for bad in [format!("{text}\nhandles=9"),format!("{text}\nunknown=1"),text.replace("operations=4","operations=9"),text.replace("handles=8","handles=0"),text.replace("window=4096","window=18446744073709551615")]{assert!(Profile::parse(&bad).is_err());}
    let (f,s,_e,_h)=seeded();drop(s);assert!(Store::open_existing(&f.0,ns(),Profile{handles:5,..profile()}).is_err());
    assert!(Store::provision(&f.0,ns(),profile()).is_err());assert!(Store::open_existing(&f.0,Namespace{anchor:9,..ns()},profile()).is_err());
}
#[test] fn fs129_backend_lock_unknown_files_and_corrupt_snapshot_refuse(){
    let (f,mut s,mut e,w)=seeded();assert!(matches!(Store::open_existing(&f.0,ns(),profile()),Err(Error::BackendBusy)));
    let r=s.open_file("note.txt",READ,actor(2),&mut e).unwrap();s.write(&w,actor(1),3,2,b"NEW",&mut e).unwrap();
    fs::write(f.0.join("snapshot-0000000000000002.bytes"),b"BROKEN").unwrap();let mut b=[77;6];
    assert_eq!(s.read(&r,actor(2),&mut b,6,None,&mut e),Err(Error::CorruptRecord));assert_eq!(b,[77;6]);
    drop(s);fs::write(f.0.join("unknown"),b"x").unwrap();assert!(Store::open_existing(&f.0,ns(),profile()).is_err());
}
#[test] fn fs129_catalog_reserved_bytes_and_selected_payload_loss_refuse(){
    let (f,s,_e,_h)=seeded();let mut raw=codec::encode(&s.state).unwrap();raw[370]=1;let end=raw.len()-8;let crc=checksum(&raw[..end]);raw[end..].copy_from_slice(&crc.to_le_bytes());assert!(codec::decode(&raw,ns(),profile()).is_err());drop(s);
    fs::remove_file(f.0.join("snapshot-0000000000000002.bytes")).unwrap();assert!(Store::open_existing(&f.0,ns(),profile()).is_err());
}
#[test] fn fs129_create_denials_do_not_bind_name_or_consume_identifiers(){
    struct Unknown;impl Evidence for Unknown{}
    let f=Fixture::new();let mut s=Store::provision(&f.0,ns(),profile()).unwrap();let before=s.state.clone();let mut e=Permit::all();
    assert_eq!(s.create_file("note.txt",1,actor(1),&mut Unknown),Err(Error::Authority));assert_eq!(s.state,before);
    assert_eq!(s.create_file("note.txt",2,actor(1),&mut e),Err(Error::Conflict));assert_eq!(s.state,before);
    for name in ["", "..", "a/b", "/note.txt", "a\\b"]{assert_eq!(s.create_file(name,1,actor(1),&mut e),Err(Error::InvalidRequest));assert_eq!(s.state,before);}
}
#[test] fn fs129_symlink_cannot_turn_reclamation_into_external_deletion(){
    let (f,mut s,_e,_h)=seeded();let p=f.0.join("snapshot-0000000000000001.bytes");
    fs::remove_file(&p).unwrap();std::os::unix::fs::symlink("snapshot-0000000000000002.bytes",&p).unwrap();let used=s.state.used;
    assert_eq!(s.reclaim(1),Err(Error::CorruptRecord));assert_eq!(s.state.used,used);assert!(s.usage().is_err());assert!(f.0.join("snapshot-0000000000000002.bytes").is_file());
}
#[test] fn fs129_outcome_is_exact_actor_bound_and_never_replays(){
    let (_f,mut s,mut e,h)=seeded();let before=s.state.clone();
    assert_eq!(s.outcome(2,actor(2),&mut e),Err(Error::Authority));assert_eq!(s.outcome(1,actor(1),&mut e),Err(Error::Authority));assert_eq!(s.state,before);
    assert!(s.outcome(2,actor(1),&mut e).unwrap().committed);let used=s.state.used;
    assert_eq!(s.write(&h,actor(1),2,2,b"X",&mut e),Err(Error::Conflict));assert_eq!(s.state.used,used);assert_eq!(s.state.high,2);
}
#[test] fn fs129_existing_r1_store_is_not_implicitly_migrated(){
    let f=Fixture::new();let limits=super::super::Limits{max_payload:16384,window:1024,owner_bytes:1048576,total_bytes:2097152,other_bytes:0,max_versions:8,work:1000};
    let old=super::super::OrdinaryFileStore::provision(&f.0,ns(),limits).unwrap();drop(old);let before=fs::read(f.0.join("ordinary.record")).unwrap();
    assert!(Store::provision(&f.0,ns(),profile()).is_err());assert!(Store::open_existing(&f.0,ns(),profile()).is_err());
    assert_eq!(fs::read(f.0.join("ordinary.record")).unwrap(),before);assert!(!f.0.join(HEAD).exists());
}

#[test]
fn tc145_stream_query_and_seek_authenticate_snapshot_and_preserve_failed_position(){
    let(_f,mut s,mut e,h)=seeded();
    assert_eq!(s.stream_info(&h,actor(1),0,&mut e),Ok(READ|WRITE));
    assert_eq!(s.stream_info(&h,actor(1),2,&mut e),Ok(6));
    assert_eq!(s.stream_info(&h,actor(1),4,&mut e),Ok(profile().window as u64));
    s.seek(&h,actor(1),3,&mut e).unwrap();let before=s.state.clone();
    assert!(s.seek(&h,actor(1),u64::MAX,&mut e).is_err());assert_eq!(s.state,before);
    assert_eq!(s.stream_info(&h,actor(1),1,&mut e),Ok(3));
    assert_eq!(s.stream_info(&h,actor(2),1,&mut e),Err(Error::Authority));
    e.deny_at=e.calls+1;assert_eq!(s.stream_info(&h,actor(1),1,&mut e),Err(Error::Authority));
    e=Permit::all();s.close(&h,actor(1)).unwrap();assert_eq!(s.stream_info(&h,actor(1),1,&mut e),Err(Error::Authority));
}

#[test]
fn tc187_truncate_keeps_pins_and_requires_current_writable_head(){
    let (_f,mut s,mut e,h)=seeded();
    let r=s.open_file("note.txt",READ,actor(2),&mut e).unwrap();
    let stale=s.open_file("note.txt",WRITE,actor(3),&mut e).unwrap();
    assert_eq!(s.truncate(&r,actor(2),3,&mut e),Err(Error::Authority));
    e.rights=READ;
    assert_eq!(s.truncate(&h,actor(1),3,&mut e),Err(Error::Authority));
    e.rights=READ|WRITE|LOOKUP|CREATE;
    s.seek(&h,actor(1),4,&mut e).unwrap();
    assert_eq!(s.truncate(&h,actor(1),3,&mut e).unwrap().length,0);
    assert_eq!(s.truncate(&stale,actor(3),4,&mut e),Err(Error::Conflict));
    s.write(&h,actor(1),4,3,b"x",&mut e).unwrap();
    assert_eq!(read(&mut s,&h,actor(1),&mut e),b"x");
    assert_eq!(read(&mut s,&r,actor(2),&mut e),b"abcdef");
}

#[test]
fn tc187_truncate_recovers_exact_publication(){
    for (cut,published) in [(Cut::Reserved,false),(Cut::PayloadSynced,false),
                             (Cut::PublishRenamed,true),(Cut::PublishDurable,true)]{
        let (f,mut s,mut e,h)=seeded();
        s.cut=Some(cut);
        assert_eq!(s.truncate(&h,actor(1),3,&mut e),Err(Error::CommitUncertain));
        drop(s);
        let mut s=Store::open_existing(&f.0,ns(),profile()).unwrap();
        assert_eq!(s.outcome(3,actor(1),&mut e).unwrap().committed,published);
        let h=s.open_file("note.txt",READ,actor(1),&mut e).unwrap();
        assert_eq!(read(&mut s,&h,actor(1),&mut e),if published {Vec::new()} else {b"abcdef".to_vec()});
    }
}

#[test]
fn tc187_truncate_distinct_catalog_tag(){
    let (_f,mut s,mut e,h)=seeded();
    let ordinary=codec::encode(&s.state).unwrap();
    assert_eq!(codec::decode(&ordinary,ns(),profile()).unwrap(),s.state);
    s.truncate(&h,actor(1),3,&mut e).unwrap();
    let mut b=codec::encode(&s.state).unwrap();
    assert_eq!(codec::decode(&b,ns(),profile()).unwrap(),s.state);
    // Even with a correct checksum, a legacy write with zero count
    // cannot be interpreted as an empty successor.
    let start=8+34*8;
    assert_eq!(&b[start..start+8],&2u64.to_le_bytes());
    b[start..start+8].copy_from_slice(&1u64.to_le_bytes());
    let end=b.len()-8;
    let crc=checksum(&b[..end]);
    b[end..].copy_from_slice(&crc.to_le_bytes());
    assert_eq!(codec::decode(&b,ns(),profile()),Err(Error::CorruptRecord));
}
