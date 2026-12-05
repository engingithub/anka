use super::*;
fn id(n:u8)->Id {let mut d=[0x93;32];d[0]=n;d}
fn initial()->State {State{revision:7,value:id(8),boot:0,last:None}}
fn after()->State {State{revision:8,value:id(8),boot:1,last:Some(Request{anchor:id(1),installation:id(2),
    policy:id(3),caller:id(4),incarnation:id(5),sequence:1,expected:7,operation:Operation::ReserveBoot,argument:id(8),attempt:id(6)})}}
#[test] fn hb110_boot_record_roundtrip_retains_all_identity_bytes() {
    for s in [initial(),after()] {let b=encode(id(1),id(2),&s).unwrap();
        assert_eq!(b.len(),392);assert_eq!(decode(&b,id(1),id(2)),Ok(s));}
}
#[test] fn hb110_boot_record_rejects_every_truncation_tail_and_damage() {
    let b=encode(id(1),id(2),&after()).unwrap();
    for n in 0..b.len(){assert!(decode(&b[..n],id(1),id(2)).is_err());}
    let mut tail=b.to_vec();tail.push(0);assert!(decode(&tail,id(1),id(2)).is_err());
    for offset in 0..b.len(){let mut bad=b;bad[offset]^=1;assert!(decode(&bad,id(1),id(2)).is_err());}
}
#[test] fn hb110_boot_record_refuses_other_upper_namespace_bits() {
    let b=encode(id(1),id(2),&after()).unwrap();
    for byte in 8..32 {let mut root=id(1);root[byte]^=1;let mut installation=id(2);installation[byte]^=1;
        assert_eq!(decode(&b,root,id(2)),Err(Error::Authority));
        assert_eq!(decode(&b,id(1),installation),Err(Error::Authority));}
}
#[test] fn hb110_boot_record_never_accepts_legacy_numeric_format() {
    let mut b=[0;152];b[..8].copy_from_slice(b"ANKAPS1\0");
    assert_eq!(decode(&b,id(1),id(2)),Err(Error::CorruptRecord));
    let mut b=encode(id(1),id(2),&after()).unwrap();b[..8].copy_from_slice(b"ANKAPS1\0");
    let crc=checksum(&b[..384]);b[384..].copy_from_slice(&crc.to_le_bytes());
    assert_eq!(decode(&b,id(1),id(2)),Err(Error::CorruptRecord));
}
struct Temp(PathBuf);
impl Temp {fn new()->Self {static NEXT:std::sync::atomic::AtomicU64=std::sync::atomic::AtomicU64::new(1);
    let path=std::env::temp_dir().join(format!("anka-wide-boot-{}-{}",std::process::id(),NEXT.fetch_add(1,std::sync::atomic::Ordering::Relaxed)));
    assert!(!path.exists());Self(path)}}
impl Drop for Temp {fn drop(&mut self){let _=fs::remove_dir_all(&self.0);}}
#[test] fn hb110_boot_record_actual_file_commit_and_reopen() {
    let t=Temp::new();let mut f=FileRecord::create(&t.0,id(1),id(2),&initial()).unwrap();
    f.commit(id(1),id(2),&initial(),&after()).unwrap();drop(f);
    let mut f=FileRecord::open(&t.0,id(1),id(2)).unwrap();assert_eq!(f.load(id(1),id(2)),Ok(after()));
    let mut changed=id(2);changed[31]^=1;assert_eq!(f.load(id(1),changed),Err(Error::Authority));drop(f);
    assert!(FileRecord::open(&t.0,id(1),changed).is_err());
}
#[test] fn hb110_boot_record_uncertain_commit_is_retained_after_reopen() {
    let t=Temp::new();let mut f=FileRecord::create(&t.0,id(1),id(2),&initial()).unwrap();f.cut=Some(Cut::Renamed);
    assert_eq!(f.commit(id(1),id(2),&initial(),&after()),Err(Error::CommitUncertain));
    assert_eq!(f.load(id(1),id(2)),Err(Error::CommitUncertain));drop(f);
    let mut f=FileRecord::open(&t.0,id(1),id(2)).unwrap();assert_eq!(f.load(id(1),id(2)),Ok(after()));
}
#[test] fn hb110_boot_record_upper_image_change_cannot_pass_successor_check() {
    let mut n=after();n.value[31]^=1;assert!(!valid_successor(&initial(),&n));
    let mut n=after();n.last.as_mut().unwrap().argument[31]^=1;assert!(!valid_successor(&initial(),&n));
}
