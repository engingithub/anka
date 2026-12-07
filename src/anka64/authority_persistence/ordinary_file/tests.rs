use super::*;
use std::sync::atomic::{AtomicU64,Ordering};
static SERIAL:AtomicU64=AtomicU64::new(0);
struct Fixture(PathBuf);
impl Fixture {fn new()->Self {Self(std::env::temp_dir().join(format!("anka-of128-{}-{}",std::process::id(),SERIAL.fetch_add(1,Ordering::Relaxed))))}}
impl Drop for Fixture {fn drop(&mut self){let _=fs::remove_dir_all(&self.0);}}
fn ns()->Namespace {Namespace{anchor:128,installation:2,directory:3,policy:4,object:5}}
fn who()->Caller {Caller{owner:6,incarnation:7}}
fn limits()->Limits {Limits{max_payload:16384,window:1024,owner_bytes:262144,total_bytes:524288,other_bytes:4096,max_versions:16,work:1000}}
struct Permit {rights:u64,calls:usize,deny_at:usize}
impl Permit {fn all()->Self {Self{rights:READ|WRITE|LOOKUP|CREATE,calls:0,deny_at:usize::MAX}}}
impl Evidence for Permit {fn authorize(&mut self,s:Scope<'_>)->Verdict {
    self.calls+=1;
    if self.calls>=self.deny_at || s.namespace!=ns() || s.caller!=who() || s.name!="note.txt" || s.required_rights&self.rights!=s.required_rights {Verdict::Invalid} else {Verdict::Valid}
}}
fn fresh()->(Fixture,OrdinaryFileStore,Permit) {let f=Fixture::new();let s=OrdinaryFileStore::provision(&f.0,ns(),limits()).unwrap();(f,s,Permit::all())}
fn seeded()->(Fixture,OrdinaryFileStore,Permit,Handle) {
    let (f,mut s,mut e)=fresh();s.create_file("note.txt",1,who(),&mut e).unwrap();
    let h=s.open_file("note.txt",READ|WRITE,who(),&mut e).unwrap();s.write(&h,who(),2,1,b"abcdef",&mut e).unwrap();s.seek(&h,who(),0,&mut e).unwrap();(f,s,e,h)
}
fn bytes(s:&mut OrdinaryFileStore,e:&mut Permit)->Vec<u8> {
    let h=s.open_file("note.txt",READ,who(),e).unwrap();let mut b=[0u8;64];let r=s.read(&h,who(),&mut b,64,e).unwrap();s.close(&h,who()).unwrap();b[..r.bytes].to_vec()
}
#[test] fn of128_create_write_close_reopen_read_and_restart() {
    let (f,mut s,mut e,h)=seeded();let id=s.identity();let old=Handle{binding:h.binding.clone(),namespace:h.namespace,session:h.session,epoch:h.epoch};
    s.close(&h,who()).unwrap();assert_eq!(bytes(&mut s,&mut e),b"abcdef");let epoch=s.state.session;drop(s);
    let mut s=OrdinaryFileStore::open_existing(&f.0,ns(),limits()).unwrap();assert!(s.state.session>epoch);assert_eq!(s.identity(),id);
    let h=s.open_file("note.txt",READ,who(),&mut e).unwrap();assert_eq!(s.read(&old,who(),&mut [0;6],6,&mut e),Err(Error::Authority));s.close(&h,who()).unwrap();assert_eq!(bytes(&mut s,&mut e),b"abcdef");
    assert_eq!(fs::read(f.0.join("version-0000000000000001.bytes")).unwrap(),b"");assert_eq!(fs::read(f.0.join("version-0000000000000002.bytes")).unwrap(),b"abcdef");
}
#[test] fn of128_empty_zero_read_short_read_eof_and_bounds() {
    let (_f,mut s,mut e)=fresh();s.create_file("note.txt",1,who(),&mut e).unwrap();let h=s.open_file("note.txt",READ|WRITE,who(),&mut e).unwrap();
    assert_eq!(s.read(&h,who(),&mut [],0,&mut e).unwrap(),ReadOutcome{bytes:0,eof:false});
    assert_eq!(s.read(&h,who(),&mut [],1,&mut e).unwrap(),ReadOutcome{bytes:0,eof:true});
    assert_eq!(s.seek(&h,who(),1,&mut e),Err(Error::InvalidRequest));
    s.write(&h,who(),2,1,b"abc",&mut e).unwrap();s.seek(&h,who(),0,&mut e).unwrap();let before=s.state.clone();
    assert_eq!(s.read(&h,who(),&mut [0;1],3,&mut e),Err(Error::Capacity));assert_eq!(s.state,before);
    let mut b=[99;8];assert_eq!(s.read(&h,who(),&mut b,8,&mut e).unwrap(),ReadOutcome{bytes:3,eof:false});assert_eq!(&b[..3],b"abc");assert_eq!(&b[3..],&[99;5]);
    assert!(s.read(&h,who(),&mut b,8,&mut e).unwrap().eof);
}
#[test] fn of128_overwrite_retains_suffix_and_extension_has_no_holes() {
    let (_f,mut s,mut e,h)=seeded();s.seek(&h,who(),2,&mut e).unwrap();s.write(&h,who(),3,2,b"XY",&mut e).unwrap();
    s.seek(&h,who(),6,&mut e).unwrap();s.write(&h,who(),4,3,b"!",&mut e).unwrap();s.close(&h,who()).unwrap();assert_eq!(bytes(&mut s,&mut e),b"abXYef!");
}
#[test] fn of128_authority_unknown_rights_caller_and_revoked_disclosure() {
    struct Unknown;impl Evidence for Unknown {}
    let (_f,mut s,mut e,h)=seeded();let before=s.state.clone();let mut out=[77;6];
    assert_eq!(s.read(&h,who(),&mut out,6,&mut Unknown),Err(Error::Authority));assert_eq!(s.state,before);
    assert_eq!(s.read(&h,Caller{owner:8,incarnation:7},&mut out,6,&mut e),Err(Error::Authority));
    e.rights=WRITE;assert_eq!(s.read(&h,who(),&mut out,6,&mut e),Err(Error::Authority));
    e.rights=READ|WRITE|LOOKUP|CREATE;e.deny_at=e.calls+2;
    assert_eq!(s.read(&h,who(),&mut out,6,&mut e),Err(Error::Authority));assert_eq!(out,[77;6]);assert_eq!(s.opened.unwrap().position,0);
    s.close(&h,who()).unwrap(); // Revocation cannot prevent local handle cleanup.
}
#[test] fn of128_stale_handle_and_readonly_handle_cannot_write() {
    let (_f,mut s,mut e,h)=seeded();s.close(&h,who()).unwrap();let read=s.open_file("note.txt",READ,who(),&mut e).unwrap();
    assert_eq!(s.seek(&h,who(),0,&mut e),Err(Error::Authority));assert_eq!(s.write(&read,who(),3,2,b"x",&mut e),Err(Error::Authority));
    let foreign=Handle{binding:read.binding.clone(),namespace:Namespace{object:999,..ns()},session:read.session,epoch:read.epoch};assert_eq!(s.close(&foreign,who()),Err(Error::Authority));
}
#[test] fn of128_no_overwrite_traversal_symlinks_or_second_writer() {
    let (f,mut s,mut e)=fresh();for name in ["","..","a/b","/a","a\\b","a\0b"] {assert_eq!(s.create_file(name,1,who(),&mut e),Err(Error::InvalidRequest));}
    assert!(OrdinaryFileStore::provision(&f.0,ns(),limits()).is_err());assert!(matches!(OrdinaryFileStore::open_existing(&f.0,ns(),limits()),Err(Error::BackendBusy)));
    s.create_file("note.txt",1,who(),&mut e).unwrap();assert_eq!(s.create_file("note.txt",2,who(),&mut e),Err(Error::Conflict));drop(s);
    let p=f.0.join("version-0000000000000001.bytes");fs::remove_file(&p).unwrap();std::os::unix::fs::symlink("ordinary.record",p).unwrap();assert!(OrdinaryFileStore::open_existing(&f.0,ns(),limits()).is_err());
}
#[test] fn of128_exact_outcome_never_reexecutes_mutation() {
    let (_f,mut s,mut e,h)=seeded();let used=s.state.used;
    assert_eq!(s.write(&h,who(),2,2,b"x",&mut e),Err(Error::Conflict));assert_eq!(s.state.used,used);
    assert!(s.outcome(2,who(),&mut e).unwrap().committed);assert_eq!(s.state.high,2);assert_eq!(s.state.used,used);
    assert!(s.outcome(1,who(),&mut e).is_err());assert!(s.outcome(2,Caller{owner:9,incarnation:7},&mut e).is_err());
}
#[test] fn of128_prepublication_cuts_recover_old_head_and_refund_only_private_stage() {
    for cut in [Cut::AfterReserve,Cut::PartialPayload,Cut::PayloadSynced] {
        let (f,mut s,mut e,h)=seeded();let used=s.state.used;let work=s.state.remaining;s.cut=Some(cut);
        assert_eq!(s.write(&h,who(),3,2,b"NEW",&mut e),Err(Error::CommitUncertain));assert!(s.state.used>used);assert!(s.usage().is_err());drop(s);
        let mut s=OrdinaryFileStore::open_existing(&f.0,ns(),limits()).unwrap();assert_eq!(s.state.used,used);assert_eq!(s.state.high,3);assert_eq!(s.state.remaining,work-1);
        assert!(!s.outcome(3,who(),&mut e).unwrap().committed);assert_eq!(bytes(&mut s,&mut e),b"abcdef");assert!(!f.0.join("version-0000000000000003.bytes").exists());
        let h=s.open_file("note.txt",WRITE,who(),&mut e).unwrap();assert_eq!(s.write(&h,who(),3,2,b"new",&mut e),Err(Error::Conflict));s.write(&h,who(),4,2,b"new",&mut e).unwrap();
    }
}
#[test] fn of128_publication_cuts_recover_committed_exactly_once() {
    for cut in [Cut::PublishRenamed,Cut::PublishDurable] {
        let (f,mut s,mut e,h)=seeded();s.cut=Some(cut);assert_eq!(s.write(&h,who(),3,2,b"NEW",&mut e),Err(Error::CommitUncertain));drop(s);
        let mut s=OrdinaryFileStore::open_existing(&f.0,ns(),limits()).unwrap();let r=s.outcome(3,who(),&mut e).unwrap();assert!(r.committed);assert_eq!(r.revision,3);assert_eq!(bytes(&mut s,&mut e),b"NEWdef");
    }
}
#[test] fn of128_recovery_deletion_cut_keeps_charge_until_durable_refund() {
    let (f,mut s,mut e,h)=seeded();let used=s.state.used;s.cut=Some(Cut::PartialPayload);assert!(s.write(&h,who(),3,2,b"x",&mut e).is_err());let charged=s.state.used;drop(s);
    assert!(OrdinaryFileStore::open_inner(&f.0,ns(),limits(),Some(Cut::RecoveryDeleted)).is_err());
    let raw=fs::read(f.0.join(HEAD)).unwrap();assert_eq!(codec::decode(&raw,ns(),limits()).unwrap().used,charged);
    let mut s=OrdinaryFileStore::open_existing(&f.0,ns(),limits()).unwrap();assert_eq!(s.state.used,used);assert_eq!(bytes(&mut s,&mut e),b"abcdef");
}
#[test] fn of128_revocation_before_and_after_publication_has_distinct_outcome() {
    for after in [false,true] {
        let (f,mut s,mut e,h)=seeded();e.deny_at=e.calls+if after {3} else {2};
        assert_eq!(s.write(&h,who(),3,2,b"NEW",&mut e),Err(Error::Authority));drop(s);e=Permit::all();
        let mut s=OrdinaryFileStore::open_existing(&f.0,ns(),limits()).unwrap();assert_eq!(s.outcome(3,who(),&mut e).unwrap().committed,after);
        assert_eq!(bytes(&mut s,&mut e),if after {b"NEWdef"} else {b"abcdef"});
    }
}
#[test] fn of128_budget_denial_before_mutation_and_no_refill_on_reopen() {
    let f=Fixture::new();let mut l=limits();l.max_versions=1;let mut s=OrdinaryFileStore::provision(&f.0,ns(),l).unwrap();let mut e=Permit::all();s.create_file("note.txt",1,who(),&mut e).unwrap();let h=s.open_file("note.txt",WRITE,who(),&mut e).unwrap();let before=s.state.clone();
    assert_eq!(s.write(&h,who(),2,1,b"x",&mut e),Err(Error::Capacity));assert_eq!(s.state,before);drop(s);
    let s=OrdinaryFileStore::open_existing(&f.0,ns(),l).unwrap();assert_eq!(s.state.remaining,before.remaining);
    let mut bad=limits();bad.window=u64::MAX;bad.max_payload=u64::MAX;assert!(!bad.valid());
}
#[test] fn of128_owner_and_global_reservations_are_independent() {
    for global in [false,true] {
        let f=Fixture::new();let mut l=limits();let min=l.service().unwrap()+l.charge(0).unwrap();
        if global {l.total_bytes=l.owner_bytes;l.other_bytes=l.total_bytes-min;} else {l.owner_bytes=min;l.max_versions=2;}
        let mut s=OrdinaryFileStore::provision(&f.0,ns(),l).unwrap();let mut e=Permit::all();s.create_file("note.txt",1,who(),&mut e).unwrap();let h=s.open_file("note.txt",WRITE,who(),&mut e).unwrap();let before=s.state.clone();
        assert_eq!(s.write(&h,who(),2,1,b"x",&mut e),Err(Error::Capacity));assert_eq!(s.state,before);
    }
}
#[test] fn of128_corruption_config_mismatch_and_unknown_files_fail_closed() {
    let (f,s,_e,_h)=seeded();drop(s);let mut wrong=limits();wrong.work+=1;
    assert!(matches!(OrdinaryFileStore::open_existing(&f.0,ns(),wrong),Err(Error::Authority)));
    assert!(matches!(OrdinaryFileStore::open_existing(&f.0,Namespace{object:99,..ns()},limits()),Err(Error::Authority)));
    fs::write(f.0.join("version-0000000000000002.bytes"),b"abcdeg").unwrap();assert!(matches!(OrdinaryFileStore::open_existing(&f.0,ns(),limits()),Err(Error::CorruptRecord)));
    let (g,s,_)=fresh();drop(s);let mut raw=fs::read(g.0.join(HEAD)).unwrap();raw[950]=1;let crc=checksum(&raw[..RECORD_BYTES-8]);raw[RECORD_BYTES-8..].copy_from_slice(&crc.to_le_bytes());fs::write(g.0.join(HEAD),raw).unwrap();assert!(OrdinaryFileStore::open_existing(&g.0,ns(),limits()).is_err());
}
#[test] fn of128_aborted_create_retains_identity_selector_and_request_fence() {
    let (f,mut s,mut e)=fresh();s.cut=Some(Cut::AfterReserve);assert!(s.create_file("note.txt",1,who(),&mut e).is_err());drop(s);
    let mut s=OrdinaryFileStore::open_existing(&f.0,ns(),limits()).unwrap();assert!(!s.outcome(1,who(),&mut e).unwrap().committed);
    assert_eq!(s.create_file("note.txt",1,who(),&mut e),Err(Error::Conflict));assert_eq!(s.create_file("note.txt",2,who(),&mut e).unwrap().identity.generation,1);
}
#[test] fn of128_streaming_crc_is_identical_to_existing_d110_crc() {
    let b=b"ordinary byte payload";assert_eq!(checksum(b),checksum_extend(checksum(&b[..5]),&b[5..]));
}
#[test] fn of128_equal_namespace_numbers_do_not_transfer_a_live_handle() {
    let (_a,mut one,mut e,h1)=seeded();let (_b,mut two,mut e2,h2)=seeded();
    assert_eq!(h1.session,h2.session);assert_eq!(h1.epoch,h2.epoch);
    assert_eq!(one.seek(&h2,who(),0,&mut e),Err(Error::Authority));
    assert_eq!(two.seek(&h1,who(),0,&mut e2),Err(Error::Authority));
}
#[test] fn of128_work_exhaustion_and_unknown_directory_entry_do_not_reset_state() {
    let f=Fixture::new();let mut l=limits();l.work=1;
    let mut s=OrdinaryFileStore::provision(&f.0,ns(),l).unwrap();let mut e=Permit::all();s.create_file("note.txt",1,who(),&mut e).unwrap();let before=s.state.clone();
    assert!(matches!(s.open_file("note.txt",READ,who(),&mut e),Err(Error::Capacity)));assert_eq!(s.state,before);drop(s);
    let mut s=OrdinaryFileStore::open_existing(&f.0,ns(),l).unwrap();assert_eq!(s.state.remaining,0);assert!(matches!(s.open_file("note.txt",READ,who(),&mut e),Err(Error::Capacity)));drop(s);
    let mut extra=OpenOptions::new().write(true).create_new(true).mode(0o600).open(f.0.join("untracked.bytes")).unwrap();extra.write_all(b"retain me").unwrap();drop(extra);
    assert!(matches!(OrdinaryFileStore::open_existing(&f.0,ns(),l),Err(Error::CorruptRecord)));assert_eq!(fs::read(f.0.join("untracked.bytes")).unwrap(),b"retain me");
}
